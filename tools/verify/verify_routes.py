"""Check local guide source files and explicit map positions against the development DLC."""
from pathlib import Path
import json
import hashlib
import re
import sys
import yaml
from wiki_index import source

ROOT = Path(__file__).resolve().parents[2]
server = Path(sys.argv[1])
dlc = server/'_cro/dlc'
encounters = json.loads((ROOT/'content/casualro/monster-encounters.json').read_text('utf8'))
reviewed = {}
for path, digest in encounters['reviewed'].items():
    script = (server/path).read_text('utf-8-sig')
    if hashlib.sha256(script.encode()).hexdigest() != digest:
        raise SystemExit('请重新核对魔物召唤脚本 ' + path)
    reviewed[path] = script.splitlines()
base_mobs = (server/'db/re/mob_db.yml').read_text('utf-8-sig')
for key, mob in encounters['monsters'].items():
    if mob.get('database'):
        records = yaml.safe_load((server/mob['database']).read_text('utf-8-sig'))['Body']
        record, = [r for r in records if r['Id']==int(key)]
        assert (record['AegisName'],record['Level'],record['Hp'])==(mob['code'],mob['level'],mob['hp']),key
    else:
        prefix = '#' if mob.get('reserved') else ''
        assert f"{prefix}  - Id: {key}\n{prefix}    AegisName: {mob['code']}\n" in base_mobs,key
    for spawn in mob.get('spawns',[]):
        lines = [reviewed[spawn['file']][n-1].strip() for n in spawn['lines']]
        if spawn['kind']=='map':
            assert lines[-1].split('\t')[1]=='monster' and lines[-1].split('\t')[-1].split(',')[0]==key,key
        elif key in ('20667','20668'):
            assert f"'mode = {int(key)-20667};" in lines and "(20667+'mode)" in lines[-1],key
        elif key in ('20386','20387'):
            assert f'set_instance_var("schmidt",{key});' in lines and 'get_instance_var("schmidt")' in lines[1] and ',.@boss,' in lines[-1],key
        else:
            assert re.search(r'\b(?:area)?monster\s.*,\s*'+key+',', lines[-1]),(key,lines)
print(len(encounters['monsters']),'monster IDs checked against development databases and scripts')
import episode_timeline
timeline = episode_timeline.chronology()
chapters = timeline['chapters']
assert [r['code'] for r in chapters] == [f'EP{i:02}' for i in range(22)]+['CH01','CH02']
episode_dir = dlc/'0201-episodes'
overview = (episode_dir/'README.md').read_text('utf-8-sig')
assert timeline['renewal']['date'] in overview and timeline['renewal']['url'] in overview
for r in chapters:
    code = r['code']
    entry = next(line for line in overview.splitlines() if line.startswith('| ['+code+']'))
    assert [v.strip() for v in entry.split('|')[2:6]] == [r['title'],r['events'][0]['date'],r['era'],r['package']],code
    chapter = (episode_dir/'EPs'/code.lower()/'README.md').read_text('utf-8-sig')
    releases = [line for line in chapter.splitlines() if re.match(r'^\| [^|]+\| \d{4}-',line)]
    assert len(releases)==len(r['events']), code
    for line,event in zip(releases,r['events']):
        assert line.startswith(f"| {event['label']} | {event['date']} | {event['era']}"),line
        assert all(f'[{label}]({url})' in chapter for label,url in event['sources']),line
for path,digest in timeline['reviewed'].items():
    assert hashlib.sha256((server/path).read_text('utf-8-sig').encode()).hexdigest()==digest, '章节脚本有变化 '+path
assert (ROOT/'episodes.html').read_text('utf8')==episode_timeline.render()
print(len(chapters),'chapters and',sum(len(r['events']) for r in chapters),'release entries checked')
points = json.loads((ROOT/'content/casualro/points.json').read_text('utf8'))
for path, digest in points['reviewed'].items():
    script = (server/path).read_text('utf-8-sig')
    if hashlib.sha256(script.encode()).hexdigest() != digest:
        raise SystemExit('请重新核对转生筹款攻略和脚本 ' + path)
fishing = json.loads((ROOT/'content/casualro/fishing.json').read_text('utf8'))
for path, digest in fishing['reviewed'].items():
    script = (server/path).read_text('utf-8-sig')
    if hashlib.sha256(script.encode()).hexdigest() != digest:
        raise SystemExit('请重新核对钓鱼攻略和渔获表 ' + path)
rows = json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
routes = [w for row in rows for w in row.get('walkthroughs',[])
          if w['source'].startswith(('本服流程','rAthena 复兴版'))]
coordinates = re.compile(r'(?<![a-zA-Z0-9_@-])([a-z0-9_@-]{2,20})\s+(\d+)[,，](\d+)')
declarations = re.compile(r'(?m)^([a-zA-Z0-9_@-]+),(\d+),(\d+),\d+\s+[^ \t\n]+\t')
destinations = re.compile(r'["\x27]?([a-z0-9_@-]+)["\x27]?\s*,\s*(\d+)\s*,\s*(\d+)')
assigned = re.compile(r'\.@map\$\s*=\s*"([a-z0-9_@-]+)";\s*\.@x\s*=\s*(\d+);\s*\.@y\s*=\s*(\d+);')
def triples(pattern, text):
    return {(k,int(x),int(y)) for k,x,y in pattern.findall(text)}
placed, referenced = set(),set()
for folder in ('0101-zh-cn','0201-episodes/EPs/ep20','0203-maps','0204-job','0205-merchants'):
    for path in (dlc/folder/'npc').rglob('*.txt'):
        script = path.read_text(encoding='utf-8-sig')
        script = re.sub(r'/\*.*?\*/','',script,flags=re.S)
        script = re.sub(r'(?m)^\s*//.*','',script)
        placed.update(triples(declarations,script))
        referenced.update(triples(destinations,script))
        if 'warp .@map$, .@x, .@y;' in script:
            referenced.update(triples(assigned,script))

errors=[]
direct=other=0
for w in routes:
    folder='0204-job' if w['source'].endswith('0204') else '0101-zh-cn'
    for f in [w['file'],*w.get('relatedFiles',[]),w.get('instance')]:
        if f and not ((server if f.startswith('_cro/dlc/') else dlc/folder)/f).is_file():
            errors.append((w['title'],f))
    for point in sorted(triples(coordinates,' '.join([w.get('requires',''),*w['steps']]))):
        if point in placed:direct+=1
        elif point in referenced:other+=1
        else:errors.append((w['title'],point))
print(len(routes),'routes,',direct,'placements,',other,'other script references')
if errors:raise SystemExit(str(errors))

# Match the two local alternatives to the loaded 0101 scripts, not the iRO stubs.
def records(path):
    return yaml.load(path.read_text('utf-8-sig'),Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))['Body']

def verify_recipes(db):
    # Use the server's own item IDs, including when two regions use different names.
    ids = {r['AegisName']:r['Id'] for group in ('etc','usable','equip')
           for r in records(db/'re'/f'item_db_{group}.yml')}
    arrows = {}
    for path in (db/'create_arrow_db.yml', db/'import/create_arrow_db.yml'):
        doc = yaml.safe_load(path.read_text('utf-8-sig'))
        for row in doc.get('Body') or []:
            name = row['Source']
            key = ids[name]
            outputs = arrows.setdefault((key,name), {})
            for output in row['Make']:
                item = output['Item']
                pair = ids[item],item
                if output['Amount']:
                    outputs[pair] = output['Amount']
                else:
                    outputs.pop(pair,None)
    snapshot = {(r['Id'],r['Source']):{(p['Id'],p['Item']):p['Amount'] for p in r['Make']}
                for r in source('arrows')}
    assert arrows == snapshot, [(k,arrows.get(k),snapshot.get(k)) for k in arrows.keys()|snapshot.keys()
                                if arrows.get(k)!=snapshot.get(k)]
    recipes = {}
    for folder in ('re','import'):
        for line in (db/folder/'produce_db.txt').read_text('utf-8-sig').splitlines():
            line = line.split('//',1)[0].strip().rstrip(',')
            if not line:continue
            key,item,tier,skill,level,*pairs = map(int,line.split(','))
            if not item:
                recipes.pop(key,None)
                continue
            assert len(pairs)%2==0,line
            recipes[key] = dict(Id=key,Item=item,Tier=tier,Skill=skill,Level=level,
                                Inputs=[pairs[i:i+2] for i in range(0,len(pairs),2)])
    snapshot = {r['Id']:r for r in source('recipes')}
    assert recipes == snapshot, [(k,recipes.get(k),snapshot.get(k)) for k in recipes.keys()|snapshot.keys()
                                 if recipes.get(k)!=snapshot.get(k)]
    skills = {r['Skill'] for r in recipes.values()} | {147}
    def costs(rows):
        return {r['Id']:r.get('Requires',{}).get('ItemCost',[]) for r in rows if r['Id'] in skills}
    actual = costs(records(db/'re/skill_db.yml'))
    assert actual == costs(source('skill_db')), '制作技能的道具消耗有变化'
    print(len(recipes),'Renewal recipes,',len(arrows),'arrow recipes, IDs and skill costs verified')

verify_recipes(server/'db')

snapshot=json.loads((ROOT/'database/casualro-dlc.json').read_text('utf8'))
scripts={r['source']:r for r in snapshot['scripts']}
for w in routes:
    if w['file'] not in ('npc/quests/quests_ein.txt','npc/re/guild/mission_main.txt'):
        continue
    for filename in [w['file'],*w.get('relatedFiles',[])]:
        ref='_cro/dlc/0101-zh-cn/'+filename
        script=(server/ref).read_text('utf-8-sig')
        assert scripts[ref]['status']=='formal',ref
        assert scripts[ref]['sha256']==hashlib.sha256(script.encode()).hexdigest(),ref

quests={r['Id']:r for r in records(server/'db/re/quest_db.yml')}
for quest,cooldown,targets in [(7541,7559,{'L_SEYREN','L_EREMES','L_HARWORD'}),(7542,7560,{'L_KATRINN','L_MAGALETA','L_SHECIL'})]:
    assert {r['Mob']:r['Count'] for r in quests[quest]['Targets']}==dict.fromkeys(targets,30)
    assert quests[cooldown]['TimeLimit']=='4h'
print('Cavitar and Gloria scripts, Renewal targets and daily resets verified')

# An egg ID must hatch exactly the mapped DLC monster, even for alternate artwork.
db=dlc/'0307-pokemon/db'
items={r['AegisName']:r for r in records(db/'item_db.yml')}
mobs={r['AegisName']:r for r in records(db/'mob_db.yml')}
pets=records(db/'pet_db.yml')
def pokemon_data(name):
    return json.loads((ROOT/'data'/name).read_text('utf8').split('=',1)[1].strip().removesuffix(';'))

eggs=pokemon_data('pokemon_eggs.js')
dex=pokemon_data('pokemon.js')
from pokemon_cards import card_details
cards=card_details(items.values(),db.parent/'client')
if len(sys.argv)>2:
    assert cards==card_details(items.values(),Path(sys.argv[2]),active=True)
assert cards.keys()=={k for k,r in dex['items'].items() if r['kind']=='卡片'}
for key,info in cards.items():
    record=dex['items'][key]
    original=items[record['alias']]
    assert str(original['Id'])==key and original['Name']==record['name'],key
    assert record['card']==info and record['properties']['Script']==original['Script'],key
    assert record['properties']['Weight']==original['Weight'],key
print(len(cards),'DLC cards,',sum(len(c['effects']) for c in cards.values()),'effects checked against RA and client')
from import_pokemon import item_descriptions
def descriptions(client):
    return item_descriptions(db.parent,client,items.values(),{p['Mob']:p for p in pets},
                             {m['Id']:m for m in mobs.values()})
details=descriptions(db.parent/'client')
if len(sys.argv)>2:
    assert details==descriptions(Path(sys.argv[2]))
assert set(details)|set(cards)==dex['items'].keys()
for key,lines in details.items():
    assert lines and dex['items'][key]['description']==lines,key
print(len(details),'egg and item descriptions checked against DLC 0307')
assert len(eggs)==len(pets)==len({p['EggItem'] for p in pets})
for pet in pets:
    item=items[pet['EggItem']]
    mob=mobs[pet['Mob']]
    key=str(item['Id'])
    target,number,form=eggs[key]
    assert target==str(mob['Id']) and form,key
    assert dex['items'][key]['name']==item['Name'],key
    assert dex['mobs'][target]['name']==mob['Name'],key
    match=re.match(r'(?:No\.|PKM_)(\d+)_',pet['Mob'])
    assert match and int(match[1])==number,(key,pet['Mob'])
    assert dex['items'][key]['alias']==pet['EggItem'],key
    assert ['孵化','mobs',target,''] in dex['items'][key]['links'],key
print(len(eggs),'DLC 0307 eggs checked against pet, monster and item databases')

# Some festival-only forms live in the shiny rotation instead of the festival script.
from import_dimensions import arrays
festival=(db.parent/'npc/mobs/pokemon_festivals.txt').read_text('utf-8-sig')
shiny=(db.parent/'npc/mobs/pokemon_shiny.txt').read_text('utf-8-sig')
events=dict(zip(arrays(festival,'species'),arrays(festival,'date'),strict=True))
events.update((mob,day) for mob,day in zip(arrays(shiny,'pool'),arrays(shiny,'festival'),strict=True) if day)
assert events=={int(key):int(m['annual'].replace('-','')) for key,m in dex['mobs'].items() if m.get('festival')}
print(len(events),'festival forms checked against both spawn scripts')
