"""Apply display names only. Never change source IDs, URLs or upstream records."""
import re
from wiki_index import ROOT, read, pack

NAMES={p.stem:read(p) for p in (ROOT/'sources/zh-CN').glob('*.json')}

def npc_label(record):
    """Preserve raw script names. Only static portal commands prove a destination."""
    raw=record['name']
    if record['kind'] in ('warp','warp2'):
        portal=next((e for e in record['events'] if e[0]=='portal'),None)
        if portal:
            target=portal[1]
            title=NAMES['maps'].get(target,target)
            return f'传送至{title}（{target} {portal[2]}）' if title!=target else f'传送至 {target}（{portal[2]}）'
    original=NAMES['npcs'].get('{map},{x},{y},{name}'.format_map(record))
    if original or han(raw):return original or raw
    base=re.split(r'#|::',raw)[0].strip()
    labels=NAMES['npc-labels']
    if record['file']=='npc/re/guild3/te_aldecas5.txt' and re.fullmatch(r'W#\d+',raw):
        return ('城堡信息旗帜 ' if record['map']=='te_aldecas5' else '公会传送旗帜 ')+raw
    if raw=='¡¡#crypt' and record['file'].endswith('/assassin_skills.txt'):return '刺客技能任务·墓室触发点'
    if raw=='K#ep16wal' and record['map']=='veins':return '菲音斯的 K'
    if base in labels:return labels[base]
    if re.fullmatch(r'\?+',base):return '身份未公开（'+base+'）'
    if m:=re.fullmatch(r'Lv(\d+) Waiting Room',base):return m[1]+' 级等候室'
    if m:=re.fullmatch(r'(.+?)\s*(\d+)',base):
        if m[1] in labels:return labels[m[1]]+' '+m[2]
    if re.fullmatch('trap_[a-z][0-9]*',base):return '陷阱 '+base[5:]
    if m:=re.fullmatch(r'(\d+)FGate(\d+)tower(?:-\d+)?',base):return m[1]+' 层塔门'
    for prefix,zh in [('Cleaning Robot','清洁机器人'),('Mansion Manager','宅邸管理员'),('Child Manager','儿童管理员')]:
        if base.startswith(prefix+' '):return zh
    # Numbered trigger cells are not NPC names. Keep the script ID searchable.
    file=record['file']
    if re.fullmatch(r'\d+-\d+',base) and file.endswith('/hunter.txt'):return '猎人考试区域 '+base
    if re.fullmatch(r'\d+_\d+',base) and file.endswith('/assassin.txt'):return '刺客考试区域 '+base
    if re.fullmatch(r'\d+[a-e]',base) and file.endswith('/hugel_bingo.txt'):return '宾果格 '+base
    if re.fullmatch(r'ep\d+_warp_\w+',base):return '章节传送触发点 '+base
    if re.fullmatch(r'(?:mob|mob_rogue|mob_monk|fire|timer|trace|boom|key|plate|snake)[_\d-]*',base):
        word=re.match('[a-z]+',base)[0]
        return {'mob':'魔物','fire':'火焰','timer':'计时器','trace':'痕迹','boom':'爆炸','key':'钥匙',
                'plate':'踏板','snake':'蛇'}[word]+' · '+base
    if re.fullmatch(r'[A-Za-z0-9_-]+',base) and ('_' in base or re.search(r'\d',base)):
        # Technical identifier only, never claim this is a server display name.
        return NAMES['maps'].get(record['map'],record['map'])+' · 脚本节点 '+base
    return ''


def regional_name(region,group,key,original):
    # Community translations are pinned to both ID and source name.
    pair=NAMES['regional'].get(region,{}).get(group,{}).get(str(key))
    return pair[1] if pair and pair[0]==original else None


def reference_name(key,entry):
    if entry.get('casualRO'):return entry['casualRO']['name']
    label=regional_name('iRO','mobs',key,entry['name'])
    if label:return label
    if entry.get('renewalComparison',{}).get('sameName'):
        return NAMES['mobs'].get(key)


def han(s):
    return bool(re.search('[一-龥]',s or ''))


JOBS={}


def prepare(rows):
    JOBS.clear()
    for r in rows:
        if r['title'].endswith(' Job Change Guide') and r.get('aliases') and han(r['aliases'][0]):
            JOBS[r['title'].removesuffix(' Job Change Guide').casefold()]=r['aliases'][0].removesuffix('转职')
    JOBS.update(NAMES['jobs'])


def guide(r):
    title=r['title']
    aliases=r.get('aliases',[])
    en=next((x for x in aliases if x.isascii() and re.search('[a-zA-Z]',x)),title) if han(title) else title
    if r.get('zhTitle'):return r['zhTitle'],title
    if r.get('careerTitle'):return r['careerTitle'],title
    if han(title):
        return title,en+(' Job Change' if title.endswith('转职') and en!=title else '')
    for w in r.get('walkthroughs',[]):
        if w['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区','ro-docs')):
            return w['title'].removeprefix('国际服'),title
    if r['category']=='职业相关' and title.casefold() in JOBS:
        return JOBS[title.casefold()],title
    alias=next((x for x in aliases if han(x)),None)
    if alias and title.endswith(' Job Change Guide'):
        return alias.removesuffix('转职')+'转职',title
    if title.casefold() in NAMES['instances']:
        return NAMES['instances'][title.casefold()],title
    for suffix,cn in [(' Skill Quest','任务技能'),(' Job Change Guide','转职'),('','')]:
        if title.endswith(suffix):
            job=title.removesuffix(suffix).casefold()
            if job in JOBS:return JOBS[job]+cn,title
    return title,title


def guide_rows(rows,recipes):
    prepare(rows)
    mentions={k:v for k,v in read('data/acquisition.json')['monsters'].items() if v.get('references')}
    for r in rows:
        r['zh'],r['en']=guide(r)
        if r.get('inputs'):
            recipe=recipes[r['id']]
            r['inputLabels']=recipe['inputLabels']
            r['requiresZh']=recipe['requiresZh']
        for kind,items in r.get('facts',{}).get('entities',{}).items():
            names=NAMES.get({'monster':'mobs','mob':'mobs','item':'items','skill':'skills'}.get(kind),{})
            for key,name in items.items():
                zh=names.get(key)
                if kind=='monster' and key in mentions:
                    ref=mentions[key]
                    zh=reference_name(key,ref) if name==ref['name'] else None
                if zh and zh!=name:
                    r.setdefault('entityNames',{}).setdefault(kind,{})[key]=zh
    return rows


def lookup_rows(data):
    for kind,table in [('items','items'),('monsters','mobs'),('shops','shops')]:
        for key,row in data[kind].items():
            zh=regional_name('iRO',table,key,row.get('name') or row.get('display_hint')) or NAMES.get(table,{}).get(key)
            if row.get('references'):zh=reference_name(key,row)
            if zh:
                row['zh']=zh
    for obj in data['items'].values():
        if not (recipe:=obj.get('recipe')):continue
        requirement=recipe['requires']
        for skill,key in [('Create Deadly Poison','407'),('Aqua Benedicta','31')]:
            requirement=requirement.replace(skill,NAMES['skills'][key])
        recipe['requiresZh']=requirement
        labels=[]
        for i,n in recipe['ingredients'].items():
            item=data['items'][i]
            alias=next(iter(item.get('aliases',[])),None)
            labels.append([i,n,item.get('zh') or alias or item['name'],item.get('name') or alias])
        recipe['inputLabels']=labels
    return data


def export(rows):
    from collections import defaultdict
    groups=defaultdict(list)
    missing=defaultdict(list)
    for r in rows:
        group,src,name,key,hint,fields,url,en=r
        if not han(name):
            bucket='warps' if group=='npcs' and fields.get('类型')=='传送点' else group
            missing[bucket].append([src,key,name,hint if group=='npcs' else ''])
        groups[group].append(r)
    out=ROOT/'data/portal'
    out.mkdir(exist_ok=True)
    files={}
    for group,records in sorted(groups.items()):
        files[group]=[]
        size=1500 if group=='items' else 2000
        for start in range(0,len(records),size):
            path=out/f'{group}-{start//size}.js'
            files[group].append(path.name)
            path.write_text('register('+pack(group)+','+str(start)+','+pack(records[start:start+size])+');\n','utf8',newline='\n')
    current={f for parts in files.values() for f in parts}
    for p in out.glob('*.js'):
        if re.fullmatch('[a-z]+-[0-9]+[.]js',p.name) and p.name not in current:
            p.unlink()
    counts={k:len(v) for k,v in groups.items()}
    totals=counts.copy()
    for key in ('items','mobs','maps'):
        totals[key]=len({r[3] for r in groups[key]})
    manifest=dict(files=files,total=sum(totals.values()),counts=counts,totals=totals)
    (ROOT/'sources/zh-pending.json').write_text(pack(missing)+'\n','utf8',newline='\n')
    print('Pending translations:',{k:len(v) for k,v in missing.items()})
    return pack(manifest).replace('<',r'\u003c')
