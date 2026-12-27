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
