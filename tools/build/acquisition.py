"""Build a read-only, source-qualified lookup. No server data is required."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
from collections import Counter
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[2]
def read(p):
    return (ROOT/p).read_text(encoding='utf8')
def dump(p,data):
    (ROOT/p).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
from functools import lru_cache
@lru_cache(maxsize=1)
def iro_local(mtime):
    return json.loads((ROOT/'sources/iro-local.json').read_text(encoding='utf8'))

@lru_cache(maxsize=1)
def read_atlas():
    path=ROOT/'assets/wiki/index.js'
    if not path.is_file():return {}
    return json.loads(path.read_text(encoding='utf8').split('=',1)[1].rstrip(';\r\n'))['item']

@lru_cache(maxsize=1)
def references():
    return json.loads(read('sources/iro-references.json'))

def media(raw):
    manifest=ROOT/'sources/iro-local.json'
    local=iro_local(manifest.stat().st_mtime_ns) if manifest.exists() else {}
    # These pages use the apple icon as a placeholder for assorted equipment.
    # Retain the original archive but omit those illustrations in the local guide.
    if raw.get('url','').rsplit('/',1)[-1] in {"Orc's_Memory","PvP","War_of_Emperium_Training_Edition"}:
        raw['images']=[img for img in raw.get('images',[]) if img['src']!='https://irowiki.org/images/db/item/512.png']
    # Malformed navi templates and an interface icon are not guide images.
    invalid={'https://db.irowiki.org/image/map/normal/?.png',
             'https://db.irowiki.org/image/map/normal/VIP.png',
             'https://irowiki.org/images/db/item/id.png',
             'https://irowiki.org/w/images/c/c5/WikimediaUI-Search.svg'}
    raw['images']=[i for i in raw.get('images',[]) if i['src'] not in invalid]
    if 'coordinates' in raw:
        raw['coordinates']=[v for v in raw['coordinates'] if v[0] not in ('VIP','?') and v[1:]!=[0,0]]
    # The village guide uses 'near' as a proximity note in the Skull navi template.
    if raw.get('url')=='https://irowiki.org/wiki/Umbala':
        raw['coordinates']=[v for v in raw.get('coordinates',[]) if v[0]!='near']
    # Limit corrections to the exact source page and position checked against NPC scripts.
    corrected={
        'https://irowiki.org/wiki/Nightmare_Biolabs_Headgear_Quests':(['lhz_dun_en',145,265],'lhz_dun_n'),
        'https://irowiki.org/wiki/Rock_Ridge':(['harboror1',324,124],'harboro1'),
        'https://irowiki.org/wiki/Cute_Pet_Equipment':(['alde_in',168,175],'aldeba_in'),
        'https://irowiki.org/wiki/Undying':(['jor_safy1',328,150],'jor_safty1'),
        'https://irowiki.org/wiki/Jawaii':(['near',183,173],'jawaii'),
    }.get(raw.get('url'))
    if corrected:
        wrong,actual=corrected
        raw['coordinates']=[[actual,*v[1:]] if v==wrong else v for v in raw.get('coordinates',[])]
    for img in raw['images']:
        src=img['src']
        # OCP 85 lists Thorn Armor [1] with a broken numeric image token.
        # https://www.divine-pride.net/database/item/450516/iRO
        if (src=='https://irowiki.org/images/db/item/0.png'
                and raw.get('url')=='https://irowiki.org/wiki/Overseas_Care_Package'
                and raw.get('revision')==86926 and img.get('section')=='Overseas Care Package 85'):
            img['alt']='Thorn Armor [1] #450516'
            src=img['src']='https://irowiki.org/images/db/item/450516.png'
        if (src=='https://db.irowiki.org/image/map/normal/near.png'
                and raw.get('url')=='https://irowiki.org/wiki/Jawaii'
                and (ROOT/'assets/wiki/map-jawaii.webp').is_file()):
            img.update(local='assets/wiki/map-jawaii.webp',diagram='蜜月岛客户端底图。原文 near 表示冰淇淋商人在 jawaii 183,173 附近。')
            continue
        if (src=='https://db.irowiki.org/image/map/normal/near.png'
                and raw.get('url')=='https://irowiki.org/wiki/Umbala'
                and (ROOT/'assets/wiki/map-umbala.webp').is_file()):
            img.update(local='assets/wiki/map-umbala.webp',diagram='汶巴拉客户端底图。原页的 near 表示附近，骷髅门在 umbala 219,191 一带，底图无标记。')
            continue
        if src in local and (ROOT/local[src]['local']).is_file():
            img.update(local[src])
            continue
        if src in references():
            ref=references()[src]
            if ref.get('itemIcon') in read_atlas() or (ref.get('local') and (ROOT/ref['local']).is_file()):
                img.update(ref)
                continue
        icon=re.fullmatch(r'https?://(?:irowiki[.]org/images/db|db[.]irowiki[.]org/image)/item/(\d+)[.]png',src)
        if icon:
            slot=read_atlas().get(icon[1])
            if slot is not None and (ROOT/f'assets/wiki/item{slot//100}.webp').is_file():
                img.update(itemIcon=icon[1],diagram='本地客户端同编号道具图标 #'+icon[1]+'，原图未存档。')
                continue
        path='assets/maps/'+hashlib.sha256(src.encode()).hexdigest()[:32]+'.png'
        name=unquote(urlsplit(img.get('original',src)).path.rsplit('/',1)[-1])
        if (ROOT/path).is_file():img['local']=path
        elif name=='glast01.png' and raw.get('url','').endswith('/Geffenia') and (ROOT/'assets/wiki/map-glast_01.webp').is_file():
            img.update(local='assets/wiki/map-glast_01.webp',diagram='原图失效，使用本地客户端的克雷斯特汉姆古城 glast_01 底图，不含任务标注。')
        elif src=='http://i75.photobucket.com/albums/i309/aditya_010790/thana_boss.png':
            variant='https://db.irowiki.org/image/map/normal/thana_boss.png'
            alternate='assets/maps/'+hashlib.sha256(variant.encode()).hexdigest()[:32]+'.png'
            if (ROOT/alternate).is_file():
                img.update(local=alternate,local_source=variant,diagram='外链未存档，代用同名地图底图，不含原图标注。')
        elif src.startswith('https://db.irowiki.org/image/map/'):
            variant=src.rsplit('/',1)[0]+'/'+src.rsplit('/',1)[1].lower()
            if src=='https://db.irowiki.org/image/map/normal/Lutie.png':
                # npc/warps/cities/lutie.txt places this town on xmas.
                variant=src.rsplit('/',1)[0]+'/xmas.png'
            alternate='assets/maps/'+hashlib.sha256(variant.encode()).hexdigest()[:32]+'.png'
            alternative={'juno.png':'yuno','morroc.png':'morocc','ve_fild.png':'ve_fild02'}.get(name)
            if alternative and (name!='ve_fild.png' or raw.get('url','').endswith('/Abyss_Chaser_Job_Change_Guide')):
                variant=src.rsplit('/',1)[0]+'/'+alternative+'.png'
                alternate='assets/maps/'+hashlib.sha256(variant.encode()).hexdigest()[:32]+'.png'
                if (ROOT/alternate).is_file():
                    note='原站地名拼写不同，使用梦罗克 morocc 底图。' if name=='morroc.png' else '原站仅写 ve_fild，按前一步孩子所在位置提供 ve_fild02 参考图。'
                    if name=='juno.png':note='原站将朱诺写作 juno，使用 yuno 底图。'
                    img.update(local=alternate,local_source=variant,diagram=note)
                    continue
            if name=='dic_dun0.png' and raw.get('url','').rsplit('/',1)[-1] in {
                    'Scaraba_Hall','El_Dicastes','Kamidal_Tunnel','Nightmare_Mode_Scaraba_Hall'}:
                # quests_dicastes.txt places Dirty Vigilante next to the ordinary guard.
                variant=src.rsplit('/',1)[0]+'/dic_dun01.png'
                alternate='assets/maps/'+hashlib.sha256(variant.encode()).hexdigest()[:32]+'.png'
                if (ROOT/alternate).is_file():
                    img.update(local=alternate,local_source=variant,diagram='原文地图名 dic_dun0 缺末位。按 rAthena 守卫坐标 dic_dun01 284,102 使用一层底图。')
                    continue
            from map_diagrams import MAPS
            mapped=MAPS.get(name.rsplit('.',1)[0].lower())
            if mapped and (ROOT/'assets/diagrams'/(mapped+'.png')).is_file():
                img['local']='assets/diagrams/'+mapped+'.png'
                img['diagram']='原图失效，按 rAthena 地图缓存绘制通行示意图，地图 '+mapped+'。'
                if mapped=='1@ch_t':img['diagram']='社区原图失效，仅提供本服星座之塔入口层 1@ch_t 示意图。未验证与 c_tower 对应，不可套用社区坐标。'
                if mapped=='abyss_03':img['diagram']+='国际服页面的地图拼写与本服不同，图中未标注任务点。'
                if mapped!=name[:-4].lower():
                    img['diagram']+='原站标为 '+name[:-4]+'，此图只作地形参考，不标记任务坐标。'
                if mapped=='job_gun':img['diagram']+='社区页写作 job_dun，此处根据反叛者转职任务的自动铁砧位置推定。'
            elif (ROOT/alternate).is_file():
                img['local']=alternate
                img['local_source']=variant
        elif src.startswith('https://irowiki.org/w/images/') and re.fullmatch(r'[\w .()@-]+\.(?:png|jpg|jpeg|gif|webp)',name,re.I):
            path='assets/manual/'+name
            if (ROOT/path).is_file():img['local']=path
def correct_monsters(rows,encounters):
    """Resolve only reviewed links. The same Wiki number can be valid on another page."""
    pages={r['id']:r for r in rows}
    for old,rule in encounters['corrections'].items():
        key=rule['target']
        mob=encounters['monsters'][key]
        for slug,(revision,label) in rule['pages'].items():
            facts=pages['iro.link.'+slug]['facts']
            targets=facts['entities']['monster']
            if (facts['revision'],targets.get(old))!=(revision,label) or targets.get(key,label)!=label:
                raise ValueError(f'Review monster {old} on {slug}')
            targets[key]=targets.pop(old)
            facts.setdefault('monsterCorrections',[]).append(dict(
                sourceId=old,sourceLabel=label,id=key,name=mob['name'],note=rule['note']))

def build(rows,report,encounters):
    names=json.loads(read('sources/item-zh.json'))
    ids={n:k for k,ns in names.items() for n in ns}
    items={};shops={};mobs={};guides={}
    def item(k,name=None):
        if not k.isdigit():raise ValueError(k)
        v=items.setdefault(k,{'aliases':names.get(k,[])})
        if name and not re.fullmatch(r'\(\d+\)',name):v.setdefault('name',name)
        return v
    def records(kind):
        for path in sorted((ROOT/'database/iro'/kind).glob('*.json')):
            data=json.loads(read(path))
            if data['url']!='https://db.irowiki.org/db/'+kind+'-info/'+path.stem+'/':
                raise ValueError(path)
            yield path.stem,data
    for k,d in records('item'):
        v=item(k,d['name'])
        v.update(url=d['url'],fetched=d['fetched'])
        if d['quests']:v['db_quests']=d['quests']
    for k,d in records('monster'):
        d['drops']=[line for line in d['drops'] if line[0]!='0']
        mobs[k]=dict(d,aliases={'1032':['木乃伊犬','犬妖木乃伊'],'2355':['噩梦木乃伊犬'],'1055':['摩卡','魔卡'],'1041':['木乃伊']}.get(k,[]))
        for i,name,rate in d['drops']:
            positive=re.fullmatch(r'(?:\d+)(?:\.\d+)?%',rate) and 0<float(rate[:-1])<=100
            key='drops' if positive and d['maps'] and not re.fullmatch(r'\(\d+\)',name) else 'drop_hints'
            item(i,name).setdefault(key,[]).append([k,rate])
        for i,name,rate,section in d.get('special',[]):
            item(i,name).setdefault('special',[]).append([k,rate,section])
    for k,d in records('shop'):
        shops[k]=d
        for i,name,*prices in d['stock']:
            item(i,name).setdefault('shops',[]).append([k,*prices])
    for r in rows:
        if r.get('inputs'):
            k=ids[r['title']]
            rec={key:r[key] for key in ('id','title','requires','steps','url','region','source')}
            rec['ingredients']={}
            for text,count in r['inputs'].items():
                name=text.split(' #')[0];i=ids[name]
                if ' #' in text and i!=text.split(' #')[1]:raise ValueError(text)
                rec['ingredients'][i]=count
                item(i).setdefault('used_in',[]).append(k)
            if r.get('manual'):
                i=ids[r['manual']];rec['manual']=i
                item(i).setdefault('guides_for',[]).append(k)
            item(k)['recipe']=rec
            r['item_id']=k
        f=r.get('facts',{})
        for i,label in f.get('entities',{}).get('item',{}).items():
            guides[r['id']]={'url':r['url'],'title':r['title'],'revision':f['revision']}
            if r.get('iroUnavailable'):
                guides[r['id']]['iroUnavailable']=True
            item(i).setdefault('mentions',[]).append([r['id'],label])
        # Retain historical mentions for search, without suggesting a current source or sink.
        if r.get('iroUnavailable'):continue
        for rel in f.get('relations',[]):
            guides[r['id']]={'url':r['url'],'title':r['title'],'revision':f['revision']}
            key='rewards' if rel['group']=='Rewards' else 'required'
            for i,name in rel['items'].items():
                item(i,name).setdefault(key,[]).append([r['id'],rel['table'],rel['key'],rel['condition']])
    # These seven drop-table links have numeric captions only. Names were
    # checked in the iRO region of Divine Pride. They do not prove a drop.
    captions={'22699':'Test Reagent','23076':'Build Up Potion SS','23077':'Build Up Potion SC',
              '23078':'Build Up Potion AC','25156':'Piece of Chimera',
              '25157':'Fallen Leaves Branch','25158':'Core Jelly'}
    for key,v in items.items():
        if key in captions and not v.get('name'):
            v.update(name=captions[key],nameSource='https://www.divine-pride.net/database/item/'+key)
        if not v.get('name') and v.get('mentions'):
            v['display_hint']=Counter(x[1] for x in v['mentions']).most_common(1)[0][0]
        if not (v.get('name') or v.get('display_hint') or v.get('aliases')) and v.get('drop_hints'):
            v['unidentified']=True
            v['aliases']=['未具名掉落物（魔物 '+v['drop_hints'][0][0]+' 的掉落表）']
    # A Wiki mention is searchable evidence, not an iRO database record. The same
    # numeric ID can refer to an unrelated monster in the Renewal database.
    from wiki_index import source
    from localize import regional_name
    renewal={str(v['Id']):v for v in source('mob_db')}
    comparisons=json.loads(read('sources/iro-monster-stats.json'))
    names_in_db={}
    for mob,record in mobs.items():
        names_in_db.setdefault(record['name'].casefold(),[]).append(mob)
    references={}
    for r in rows:
        facts=r.get('facts',{})
        revised={c['id']:c['sourceId'] for c in facts.get('monsterCorrections',[])}
        for key,label in facts.get('entities',{}).get('monster',{}).items():
            if key in mobs:continue
            ref=dict(guide=r['id'],label=label,revision=facts['revision'],url=r['url'],
                     title=r.get('zhTitle',r['title']))
            if key in revised:ref['sourceId']=revised[key]
            references.setdefault(key,[]).append(ref)
        # Retain a real database record at a conflicting source ID, never redirect it.
        for c in facts.get('monsterCorrections',[]):
            old=c['sourceId']
            if old in comparisons and old not in mobs:
                references.setdefault(old,[]).append(dict(guide=r['id'],label=c['sourceLabel'],
                    revision=facts['revision'],url=r['url'],title=r.get('zhTitle',r['title']),correctedTo=c['id']))
    for key,refs in references.items():
        labels=list(dict.fromkeys(p['label'] for p in refs if 'correctedTo' not in p and re.search('[a-zA-Z]',p['label'])))
        stats=comparisons.get(key)
        if not labels and stats:labels=[stats['name']]
        entry=dict(referenceOnly=not stats,references=refs,aliases=labels[1:],
                   name=labels[0] if labels else '#'+key,level=None,maps=[],drops=[])
        if matches:=names_in_db.get(entry['name'].casefold()):
            entry['sameNameOtherIds']=matches
        if stats:
            if stats['region']!='iRO' or stats['url']!='https://www.divine-pride.net/database/monster/'+key:
                raise ValueError('Invalid iRO comparison '+key)
            entry['communityStats']=stats
            entry['aliases'].extend(n for n in (stats['name'],stats['code']) if n not in labels)
            # A community article may link a different name to this numeric ID.
            # Keep third-party stats qualified, never attach them to a conflicting name.
            if labels and all(name.casefold()==stats['name'].casefold() for name in labels):
                entry['level']=stats['level']
        if key in renewal:
            ra=renewal[key]
            entry['renewalComparison']=dict(name=ra['Name'],code=ra['AegisName'],level=ra.get('Level'),
                hp=ra.get('Hp'),query='ra:monster:'+key,
                sameName=bool(labels) and all(name.casefold()==ra['Name'].casefold() for name in labels))
        mobs[key]=entry
    for key,mob in encounters['monsters'].items():
        if key in renewal:
            if renewal[key]['AegisName']!=mob['code']:raise ValueError('RA monster changed '+key)
        elif not (mob.get('database') or mob.get('reserved')):
            raise ValueError('Missing RA monster '+key)
        entry=mobs[key]
        entry['casualRO']=dict(mob,id=key,source='CasualRO 开发服配置',liveVerified=False)
        if mob['name'] not in entry.get('aliases',[]):entry.setdefault('aliases',[]).append(mob['name'])
    for old,rule in encounters['corrections'].items():
        if old in mobs or old in renewal:continue
        target=mobs[rule['target']]
        target.setdefault('formerWikiIds',[]).append(old)
        for _,label in rule['pages'].values():
            if label!=target['name'] and label not in target['aliases']:target['aliases'].append(label)
    for group,table in [('items',items),('mobs',mobs),('shops',shops)]:
        for key,entry in table.items():
            zh=regional_name('iRO',group,key,entry.get('name') or entry.get('display_hint') or key)
            if zh and zh not in entry.get('aliases',[]):
                entry.setdefault('aliases',[]).append(zh)
    data=dict(items=items,monsters=mobs,shops=shops,guides=guides)
    dump('data/acquisition.json',data)
    images=[i for r in rows for i in r.get('images',r.get('facts',{}).get('images',[]))]
    report['map_case_variants']=sorted({i['src'] for i in images if i.get('local_source') and i.get('local','').startswith('assets/maps/')})
    report['image_pages']=sum(bool(r.get('images',r.get('facts',{}).get('images',[]))) for r in rows)
    report['kro_pages_missing_images']=[r['id'] for r in rows if r['source']=='韩服官方' and not r.get('images')]
    report['kro_external']=[i['src'] for r in rows for i in r.get('images',[]) if not i.get('local')]
    report['map_external']=sorted({i['src'] for i in images if i['src'].startswith('https://db.irowiki.org/image/map/') and 'local' not in i})
    report['kro_screenshots']=sum(1 for r in rows for img in r.get('images',[]) if 'local' in img)
    report['kro_unresolved']={k:[v['order'] for v in values if not v.get('src')] for k,values in json.loads(read('sources/kro-images.json')).items() if any(not v.get('src') for v in values)}
    missing={}
    for row in rows:
        for img in row.get('images',row.get('facts',{}).get('images',[])):
            if img.get('local') or img.get('itemIcon'):continue
            pages=missing.setdefault(img['src'],[])
            if row['id'] not in pages:pages.append(row['id'])
    dump('sources/missing-images.json',dict(sorted(missing.items())))
    report['images']={'references':len(images),'unique_urls':len(set(i['src'] for i in images)),
                      'offline_unique':len(set(i['local'] for i in images if i.get('local'))),
                      'offline_icon_ids':len({i['itemIcon'] for i in images if i.get('itemIcon')}),
                      'unresolved_urls':len(missing),
                      'unresolved_pages':sum(any(not i.get('local') and not i.get('itemIcon')
                                               for i in r.get('images',r.get('facts',{}).get('images',[]))) for r in rows),
                      'external_by_host':dict(Counter(urlsplit(i['src']).netloc for i in images if not i.get('local') and not i.get('itemIcon')))}
    report['lookup']={k:len(v) for k,v in data.items()}
    report['lookup'].update({'items_with_'+k:sum(bool(v.get(k)) for v in items.values()) for k in ('drops','drop_hints','special','shops','recipe','rewards','required')})
    report['lookup']['mentions_only']=sum(not any(k in v for k in ('url','shops','recipe','drops','special','drop_hints','rewards','required','used_in','guides_for')) for v in items.values())
    report['lookup']['drop_links']=sum(len(v.get('drops',[])) for v in items.values())
    report['lookup']['spawn_records']=sum(len(v['maps']) for v in mobs.values())
    report['lookup']['map_ids']=len({m[0] for v in mobs.values() for m in v['maps']})
    report['lookup']['stock_rows']=sum(len(v['stock']) for v in shops.values())
    report['lookup']['recipe_count_by_region']=dict(Counter(v['recipe']['region'] for v in items.values() if 'recipe' in v))
    report['lookup']['missing_seed_items']=sorted(set(names)-{k for k,v in items.items() if 'url' in v})
    report['lookup']['missing_shops']=sorted({x for _,v in records('item') for x in v['shops']}-shops.keys())
    required={x for _,v in records('item') for x in v['monsters']} | set(references)
    report['lookup']['missing_monsters']=sorted(required-mobs.keys())
    unmatched=references.keys()-comparisons.keys()
    verified={key for key in unmatched if mobs[key].get('casualRO',{}).get('spawns')}
    report['lookup']['server_monsters']=sorted(verified,key=int)
    report['lookup']['reference_only_monsters']=sorted(unmatched-verified,key=int)
    report['lookup']['corrected_monster_links']=sum(len(r['pages']) for r in encounters['corrections'].values())
    report['lookup']['community_monsters']=sorted(references.keys()&comparisons.keys(),key=int)
    report['lookup']['unnamed_items']=sorted(k for k,v in items.items() if not (v.get('name') or v.get('display_hint') or names.get(k)))
    report['lookup']['monsters_without_db_record']=sorted((required-mobs.keys())|references.keys(),key=int)
    template=ROOT/'web/lookup.html'
    if template.exists():
        from localize import lookup_rows
        inline=json.dumps(lookup_rows(data),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        (ROOT/'lookup.html').write_text(read(template).replace('/*DATA*/',inline),encoding='utf8',newline='\n')
    return {v["recipe"]["id"]:v["recipe"] for v in items.values() if "recipe" in v}
