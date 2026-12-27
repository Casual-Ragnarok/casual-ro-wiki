"""Build the offline Pokédex and its typed edges alongside import_dimensions."""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def export_pokemon(dlc, data, monsters):
    def text(name):
        return (dlc / name).read_text('utf-8-sig')

    def db(name):
        return yaml.load(text('db/'+name+'_db.yml'), Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))['Body']

    def names(kind):
        return json.loads((ROOT/f'sources/zh-CN/{kind}.json').read_text('utf8'))

    catalog = {k:{} for k in ('maps','npcs','items','mobs','base')}
    def add(group, key, name, kind, **extra):
        key = str(key)
        assert key not in catalog[group]
        row = dict(name=name, kind=kind, links=[], **extra)
        catalog[group][key] = row
        return group,key

    def pair(a, b, relation, reverse, note=''):
        catalog[a[0]][a[1]]['links'].append([relation,*b,note])
        if reverse:
            catalog[b[0]][b[1]]['links'].append([reverse,*a,note])

    item_types = dict(Petegg='宠物蛋', Card='卡片', Usable='消耗品', Etc='材料', Armor='防具', Petarmor='宠物装备', Healing='恢复道具')
    items = {}
    for i in db('item'):
        props = {k:i[k] for k in ('Script','Trade','Weight','EquipLevelMin','Slots') if k in i}
        items[i['AegisName']] = add('items', i['Id'], i['Name'], item_types[i['Type']], alias=i['AegisName'], properties=props)
    drops = {d['Item'] for m in monsters.values() for d in m.get('Drops',[])}
    needed = drops-items.keys()
    labels = names('items')
    for file in sorted((ROOT/'database/rathena').glob('item_db_*.yml')):
        for line in file.read_text('utf8').splitlines():
            if not line.startswith('- {'):
                continue
            i = json.loads(line[2:])
            if i['AegisName'] in needed:
                items[i['AegisName']] = add('base', i['Id'], labels.get(str(i['Id']),i['Name']), '通用道具')
    pets = {p['Mob']:p for p in db('pet')}
    forms = {m['AegisName']:add('mobs',key,alias=m['AegisName'],**data['species'][key],
            stats={k:m[k] for k in ('Level','Hp','Defense','MagicDefense','BaseExp','JobExp')}) for key,m in monsters.items()}
    maps = names('maps')
    for code,r in data['pokemon'].items():
        location = add('maps', code, r['name'] if code=='prontera' else maps.get(code,r['name']),
                       '城镇' if r['town'] else '野外及洞穴', world=1, landing=r['landing'], art=r.get('art',code))
        for key,lv,count,delay,spread in r['spawns']:
            rotate = data['species'][key]['kind']=='闪光小首领'
            note = f'Lv. {lv} '+('轮换' if rotate else f'×{count}')
            pair(('mobs',str(key)),location,'栖息地','出没',note)
        for title,x,y in r.get('npcs',[]):
            role = {'次元向导':'guide','异空间引路人':'gate','宝可梦补给员':'supplies'}[title]
            desc = {'guide':'免费传送至次元城镇和练级地图','gate':'返回原世界','supplies':'购买捕捉、喂养与进化用品'}[role]
            npc = add('npcs',role+'-'+code,title,desc,map=code,coords=[x,y],world=1,location=catalog['maps'][code]['name'])
            pair(npc,location,'所在地图','次元服务',f'{x}, {y}')
    for key,m in data['species'].items():
        if 'annual' in m:
            note = f"{m['festival']} · 每年 {m['annual']} 起连续 {m['durationDays']} 天 · Lv. {m['eventLevel']} ×{m['eventCount']}"
            pair(('mobs',str(key)),('maps',m['eventMap']),'活动地点','活动限定',note)
    gate = text('npc/warps/dimension_gate.txt')
    assert 'prontera,154,185,' in gate and 'dimensionwarp(1,"prontera",156,185)' in gate
    entry = add('npcs','gate-ro','异空间引路人','进入宝可梦世界',map='prontera',world=0,coords=[154,185],location='普隆德拉')
    pair(entry,('maps','prontera'),'到达地图',None,'156, 185')
    shop = text('npc/merchants/pokemon_supplies.txt')
    stock = re.search(r'(?m)^prontera,160,185,\d+\tshop\t宝可梦补给员\t\d+,(.+)$',shop)[1]
    for offer in stock.split(','):
        key,price = offer.split(':')
        pair(('npcs','supplies-prontera'),('items',key),'出售','购买地点',f'{int(price):,} Zeny')
    # Group capture ignores the species-specific TameItem. Index all eligible balls.
    balls = [('items',key) for key,row in catalog['items'].items()
             if re.fullmatch(r'\s*catchpet\s+'+key+r'\s*,\s*PET_CATCH_POKEMON\s*;\s*',row['properties'].get('Script',''))]
    assert balls
    for m in monsters.values():
        form = forms[m['AegisName']]
        pet = pets[m['AegisName']]
        for field,rel,back in [('EggItem','宠物蛋','孵化'),('FoodItem','食物','喂养对象')]:
            if field in pet:
                pair(form,items[pet[field]],rel,back)
        catchable = pet.get('CaptureRate',0)>0
        assert catalog['mobs'][form[1]]['catchable']==catchable,form
        if catchable:
            assert items[pet['TameItem']] in balls,form
            for ball in balls:
                pair(form,ball,'捕捉道具','可捕捉对象')
        for evo in pet.get('Evolution',[]):
            req = evo['ItemRequirements']
            note = ' + '.join(catalog['items'][items[x['Item']][1]]['name']+' ×'+str(x['Amount']) for x in req)
            pair(form,forms[evo['Target']],'进化为','进化自',note)
            for x in req:
                pair(form,items[x['Item']],'进化材料','用于进化',f"×{x['Amount']} → {monsters[int(forms[evo['Target']][1])]['Name']}")
        for d in m.get('Drops',[]):
            pair(form,items[d['Item']],'掉落','掉落来源',f"{d['Rate']/100:g}%")
    # Additional pet equipment rules are implemented in src/map/pokemon_pet_rules.hpp.
    for key in [31159,31160,31161,*range(45089,45104),46497,46498]:
        form = ('mobs',str(key))
        if key not in (46497,46498):
            pair(form,('items','1550000'),'专属装备','适用形态','宠物 ATK、MATK 翻倍')
        for hat in ('1520172','1550011'):
            pair(form,('items',hat),'专属装备','适用形态','羁绊形态，宠物六维翻倍')
    out = 'globalThis.wikiPokemon='+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+';\n'
    (ROOT/'data/pokemon.js').write_text(out,'utf8',newline='\n')
    print('0307', {k:len(v) for k,v in catalog.items()})

