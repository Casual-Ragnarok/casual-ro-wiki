"""Check references and decodability of the generated offline artwork."""
import json
from pathlib import Path
from PIL import Image

base = Path(__file__).resolve().parents[2] / 'assets/wiki'
art = json.loads((base/'index.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
for group, size in [('item',28),('collection',84)]:
    pages = {i//100 for i in art[group].values()}
    for n in pages:
        with Image.open(base/f'{group}{n}.webp') as im:
            assert im.size == (size*10,size*10)
            im.load()
    print(group, len(art[group]), len(pages), 'sheets')
for group in ('npc','mobs','maps'):
    animated = 0
    for key in art[group]:
        with Image.open(base/('%s%s.webp'%('map-' if group=='maps' else group,key))) as im:
            animated += im.n_frames > 1
            im.load()
    print(group, len(art[group]), animated, 'animated')
assert all(v in art['npc'] for v in art['actors'].values())
assert all(str(i) in art['item'] for i in [512,657,972,7033])
assert '1002' in art['mobs']
print(len(art['actors']), 'NPC matches')

world = json.loads((base.parents[1]/'data/world.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
codes = set()
for region in world['regions']:
    with Image.open(base/'world'/region['image']) as image:
        assert image.size == (region['width'], region['height'])
        image.load()
    for cell in region['cells']:
        x, y, width, height = cell['box']
        assert 0 <= x < x+width <= region['width'] and 0 <= y < y+height <= region['height']
        assert cell['maps'] or cell.get('label')
        if len(cell['maps']) > 1:
            assert len(cell['heading']) == 2 and all(cell['heading'])
            assert all(len(m['short']) == 2 and all(m['short']) for m in cell['maps'])
            for lang in (0, 1):
                assert len({m['short'][lang] for m in cell['maps']}) == len(cell['maps']), cell['heading']
        for entry in cell['maps']:
            assert entry['id'] not in codes, entry['id']
            codes.add(entry['id'])
assert {'prontera', 'prt_sewb4', 'icecastle'} <= codes
groups = {c['maps'][0]['id']: c for r in world['regions'] for c in r['cells'] if c.get('heading')}
assert [m['short'][0] for m in groups['pay_dun00']['maps']] == [f'{n}层' for n in range(1,6)]
assert [m['short'][1] for m in groups['moc_pryd01']['maps']] == ['1F','2F','3F','4F','B1F','B2F']
assert not groups['gl_cas01']['floors'] and not groups['ra_san01']['floors']
assert set(world['extra']) <= codes
for key in world['extra']:
    with Image.open(base/'world'/(key+'.bmp')) as image:
        image.load()
missing = codes - set(art['maps']) - set(world['extra'])
print(len(world['regions']), 'world sheets,', len(codes), 'maps, missing minimaps:', sorted(missing))

data = json.loads((base.parents[1]/'data/dimensions.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
pokemon = data['pokemon']
assert pokemon['prontera']['art'] == 'prontera2' and pokemon['prontera']['name'] == '和风首都'
assert len(pokemon) == 516 and len(data['species']) == 1934
assert sum(m['town'] for m in pokemon.values()) == 49
event_ids = {k for k,v in data['species'].items() if v.get('festival')}
assert len(event_ids)==337
assert all(data['species'][k]['durationDays']==7 for k in event_ids)
assert {data['species'][k]['annual'] for k in event_ids}=={'02-26', '03-21'}
assert {str(s[0]) for m in pokemon.values() for s in m['spawns']} == data['species'].keys() - event_ids
for code, entry in pokemon.items():
    assert entry['town'] == (not entry['spawns']), code
    for name, x, y in entry['npcs']:
        assert 0 <= x < entry['size'][0] and 0 <= y < entry['size'][1], (code, name)
    for key, level, count, delay, spread in entry['spawns']:
        assert min(level,count)>0 and min(delay,spread)>=0
for name in data['custom'].keys() | {m['art'] for m in pokemon.values() if 'art' in m}:
    with Image.open(base/'dimensions'/(name+'.bmp')) as im:
        im.load()
        if name in data['custom']:
            assert list(im.size) == data['custom'][name]['size']
print(len(pokemon.keys() & codes),'Pokémon atlas maps,',len(pokemon.keys()-codes),'list only,',len(data['custom']),'custom maps')

dex = json.loads((base.parents[1]/'data/pokemon.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
assert dex['mobs'].keys()==data['species'].keys() and dex['maps'].keys()==pokemon.keys()
assert len(dex['items'])==2665 and dex['npcs']['gate-ro']['world']==0
assert sum(r['world']==1 for r in dex['npcs'].values())==sum(len(r['npcs']) for r in pokemon.values())
balls = {str(i) for i in range(1500001,1500007)}
assert '1500007' not in dex['items']
for key,row in dex['mobs'].items():
    assert {e[2] for e in row['links'] if e[0]=='捕捉道具'}==(balls if row['catchable'] else set()),key
    rels = [edge[0] for edge in row['links']]
    assert ('栖息地' in rels)==(key not in event_ids) and ('活动地点' in rels)==(key in event_ids)
    assert '宠物蛋' in rels and ('捕捉道具' in rels)==row['catchable'], key
for group,rows in dex.items():
    for key,row in rows.items():
        for relation,target,reference,note in row['links']:
            assert reference in dex[target],(group,key,relation,reference)
print('Pokémon items, forms, services and map references verified')


icons = json.loads((base.parents[1]/'data/pokemon_art.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
assert icons.keys()==dex['items'].keys()
eggs = json.loads((base.parents[1]/'data/pokemon_eggs.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
assert len(eggs)==1934 and len({number for _,number,_ in eggs.values()})==708
assert eggs.keys()=={key for key,row in dex['items'].items() if row['kind']=='宠物蛋'}
assert {mob for mob,num,form in eggs.values()}==dex['mobs'].keys()
for key,(mob,num,form) in eggs.items():
    assert icons[key]==int(key) and dex['mobs'][mob]['dex']==num and form,key
    assert ['孵化','mobs',mob,''] in dex['items'][key]['links'],key
    assert ['宠物蛋','items',key,''] in dex['mobs'][mob]['links'],key
print(len(eggs),'individual egg pairs')
cards = {key for key,row in dex['items'].items() if row['kind']=='卡片'}
for group,keys in [('mobs',dex['mobs'].keys()),('cards',cards)]:
    folder = base/'pokemon'/group
    assert {f.stem for f in folder.glob('*.webp')}==set(keys)
    for key in keys:
        with Image.open(folder/f'{key}.webp') as im:
            im.load()
            if group=='mobs':
                assert max(im.size)<=152 and im.convert('RGBA').getchannel('A').getextrema()[0]==0, key
                assert im.getbbox(), key
            else:
                assert im.size==(300,400),key
for ref in set(icons.values()):
    for group in ('item','collection'):
        if ref<0:
            assert str(-ref) in art[group]
        else:
            with Image.open(base/'pokemon'/group/f'{ref}.webp') as im:
                im.load()
                assert im.getbbox(),ref
                if str(ref) in eggs:
                    assert im.size==((24,24) if group=='item' else (75,100)),ref
                    if group=='item':
                        assert im.convert('RGBA').getchannel('A').getextrema()==(0,255),ref
print(len(dex['mobs']),'standing portraits,',len(cards),'card illustrations,',len(icons),'item mappings')
