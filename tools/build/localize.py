"""Apply display names only. Never change source IDs, URLs or upstream records."""
import re
from wiki_index import ROOT, read, pack

NAMES={p.stem:read(p) for p in (ROOT/'sources/zh-CN').glob('*.json')}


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
        if w['source'].startswith(('iRO Wiki','ro-docs')):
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
    for r in rows:
        r['zh'],r['en']=guide(r)
        if r.get('inputs'):
            recipe=recipes[r['id']]
            r['inputLabels']=recipe['inputLabels']
            r['requiresZh']=recipe['requiresZh']
        for kind,items in r.get('facts',{}).get('entities',{}).items():
            names=NAMES.get({'monster':'mobs','mob':'mobs','item':'items','skill':'skills'}.get(kind),{})
            for key,name in items.items():
                if key in names and names[key]!=name:
                    r.setdefault('entityNames',{}).setdefault(kind,{})[key]=names[key]
    return rows


def lookup_rows(data):
    for kind,table in [('items','items'),('monsters','mobs')]:
        for key,row in data[kind].items():
            zh=NAMES[table].get(key)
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
    featured=[r for r in rows if r[2] in ('剑士转职','帝国圣卫军转职','毒药瓶','飞空艇坠落地','圣水','毕莱特','波利','十字军转职')][:12]
    total=len(rows)-sum(len(groups[k])-len({r[3] for r in groups[k]}) for k in ('items','mobs','maps'))
    manifest=dict(files=files,total=total,counts={k:len(v) for k,v in groups.items()},featured=featured)
    (ROOT/'sources/zh-pending.json').write_text(pack(missing)+'\n','utf8',newline='\n')
    print('Pending translations:',{k:len(v) for k,v in missing.items()})
    return pack(manifest).replace('<',r'\u003c')
