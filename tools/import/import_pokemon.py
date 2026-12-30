"""Build the offline Pokédex and its typed edges alongside import_dimensions."""
import json
import re
from pathlib import Path

import yaml
from pokemon_cards import card_details, POOL
from item_descriptions import read_pool, QUOTED, tidy, effect

ROOT = Path(__file__).resolve().parents[2]


def item_descriptions(dlc, client, rows, pets, monsters):
    """Read the identified text, using the actual pet form and RA rules for each egg."""
    by_id = {r['Id']:r for r in rows if r['Type']!='Card'}
    items = {r['AegisName']:r for r in rows}
    by_egg = {pet['EggItem']:pet for pet in pets.values()}
    mob_ids = {r['AegisName']:r['Id'] for r in monsters.values()}
    rules = (dlc.parents[2]/'src/map/pokemon_pet_data.hpp').read_text('utf8')
    moves = {int(key):re.findall(r'(\d+), u8"([^"]+)"',body)
             for key,body in re.findall(r'^\s*\{(\d+), \d+, \d+, \d+, \{\{(.+)$',rules,re.M)}
    special = {(int(a),int(b)) for a,b in re.findall(r'\{(\d+), (\d+)\}',rules.split('pokemon_special_evolutions[] = {',1)[1])}
    out = {}
    for key,_,body,block in read_pool(client/POOL,set()):
        if key not in by_id:
            continue
        row = by_id[key]
        name = re.search(r'\bidentifiedDisplayName\s*=\s*"([^"]*)"',block)
        lines = [tidy(s) for s in QUOTED.findall(body) if tidy(s)]
        if not name or name[1]!=row['Name'] or not lines:
            raise ValueError(('宝可梦道具说明不匹配',key))
        if row['Type']=='Petegg':
            pet = by_egg[row['AegisName']]
            mob = mob_ids[pet['Mob']]
            attacks = moves[mob]
            if not attacks or '招式：'+'/'.join(s for n,s in attacks) not in lines or (
                    '招式解锁亲密度：'+'/'.join(n for n,s in attacks) not in lines):
                raise ValueError(('招式或解锁亲密度不一致',key))
            if (pet.get('CaptureRate',0)>0)!=any(s.startswith(('可野外捕获','可在活动期间捕获')) for s in lines):
                raise ValueError(('捕获条件不一致',key))
            text = [s for s in lines if s.startswith('野外限定')]
            text.append('招式（解锁亲密度）　'+'、'.join(f'{s}（{n}）' for n,s in attacks))
            text.append('用洛托姆图鉴孵化，喂食'+items[pet['FoodItem']]['Name']+'。亲密度达到 600 后可助战。')
            text.extend(s.split('；')[0].rstrip('。')+'。' for s in lines if s.startswith(('可野外捕获','可在活动期间捕获','无法野外捕获')))
            if pet.get('Evolution'):
                text.append('进化前请卸下宠物装备。')
            for route in pet.get('Evolution',[]):
                target = items[pets[route['Target']]['EggItem']]
                cost = '、'.join(items[r['Item']]['Name']+' ×'+str(r['Amount']) for r in route['ItemRequirements'])
                required = 1000 if (mob,mob_ids[route['Target']]) in special else 910
                text.append(f"亲密度 {required} → {target['Name']} #{target['Id']}（{cost}）")
            lines = text
        else:
            # The four costume entries print raw Weight (tenths) in the client.
            lines = [re.sub(r'\s*重量\s*[:：]\s*\d+(?:\.\d+)?$','',s) for s in lines]
            lines = [s for s in lines if s]
            if fx:=effect(row):
                lines = [fx,*lines]
        out[str(key)] = lines
    if len(out)!=len(by_id):
        raise ValueError(('缺少宝可梦道具说明',set(map(str,by_id))-out.keys()))
    return out


def export_pokemon(dlc, data, monsters, patch):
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
    item_rows = db('item')
    cards = card_details(item_rows,patch,active=True)
    for i in item_rows:
        props = {k:i[k] for k in ('Script','Trade','Weight','EquipLevelMin','Slots') if k in i}
        items[i['AegisName']] = add('items', i['Id'], i['Name'], item_types[i['Type']], alias=i['AegisName'], properties=props)
        if i['Type']=='Card':
            catalog['items'][str(i['Id'])]['card'] = cards[str(i['Id'])]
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
    for key,lines in item_descriptions(dlc,patch,item_rows,pets,monsters).items():
        catalog['items'][key]['description']=lines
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

