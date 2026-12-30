"""Offline map layers from DLC 0307 and a local plain custom-map GRF."""
import csv
import json
import re
import struct
import sys
import zlib
from collections import Counter
from io import BytesIO
from pathlib import Path

import yaml
from PIL import Image
from grf_images import files, index, read

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'assets/wiki'
UI = 'data\\texture\\유저인터페이스\\map\\'.encode('cp949')


def arrays(text, name):
    values = []
    for start, args in re.findall(r'setarray \.' + re.escape(name) + r'\[(\d+)\],(.+);', text):
        if int(start) != len(values):
            raise ValueError(name)
        values.extend(json.loads('[' + args + ']'))
    return values


def custom_maps(grf, names, out):
    index(grf, (b'.gat', b'.rsw', b'.gnd'))
    result = {}
    for path in sorted(files):
        if not path.startswith(UI) or not path.endswith(b'.bmp'):
            continue
        stem = b'data\\' + path[len(UI):-4]
        if not all(stem + ext in files for ext in (b'.rsw', b'.gat', b'.gnd')):
            continue
        code = path[len(UI):-4].decode('ascii')
        if not re.fullmatch(r'[\w@-]+', code):
            raise ValueError(code)
        raw = read(path)
        with Image.open(BytesIO(raw)) as im:
            size = im.size
            im.verify()
        assert size == struct.unpack_from('<ii', read(stem + b'.gat'), 6), code
        (out / (code + '.bmp')).write_bytes(raw)
        result[code] = dict(name=names.get(code,code), size=size)
    return result


def build(dlc, patch, grf, client=None):
    def text(name):
        return (dlc / name).read_text('utf-8-sig')
    def table(name):
        return csv.DictReader(text('doc/' + name + '.csv').splitlines())
    names = dict(re.findall(r'^([\w@-]+)\.rsw#([^#\n]+)#',
                            (patch / 'data/mapnametable.txt').read_text('gb18030'), re.M))
    info = (patch/'System/_/mis/base/mapInfo.lua').read_text('gbk')
    for code, title in re.findall(r'\["([^"]+)\.rsw"\]\s*=\s*\{\s*displayName\s*=\s*"([^"]+)"', info):
        if re.search('[一-龥]', title):
            names.setdefault(code, title.strip())
    out = ART / 'dimensions'
    out.mkdir(exist_ok=True)
    # The DLC 0202 tower script labels this destination in the eighth scene.
    if (dlc.parent/'0202-instances/tower/thanatos_tower-180/npc/tt.txt').is_file():
        names.setdefault('8@thts', '达纳托斯塔（副本）')
    custom = custom_maps(grf, names, out)
    if client:
        for source in ['data.grf', 'rdata.grf']:
            index(client / source)
    cache = (dlc / 'db/map_cache_prontera2.dat').read_bytes()
    capital, w, h, length = struct.unpack_from('<12sHHI', cache, 8)
    capital = capital.rstrip(b'\0').decode()
    terrain = zlib.decompress(cache[28:])
    assert len(terrain) == w*h and length == len(cache)-28 and custom[capital]['size'] == (w,h)
    guide = text('npc/warps/pokemon_travel.txt')
    maps = arrays(guide, 'maps$')
    xs, ys = arrays(guide, 'x'), arrays(guide, 'y')
    routes = {r['地图']: r for r in table('dimension_routes')}
    assert len(maps) == len(xs) == len(ys) == len(routes) and set(maps) == routes.keys()
    sizes = {}
    for source in [dlc.parents[2]/'db/map_cache.dat',dlc.parents[2]/'db/re/map_cache.dat',
                   dlc.parent/'0201-episodes/EPs/ch02/map_cache_ch02.dat']:
        raw = source.read_bytes()
        pos = 8
        while pos < len(raw):
            name, width, height, length = struct.unpack_from('<12sHHI',raw,pos)
            sizes[name.rstrip(b'\0').decode('ascii','ignore')] = [width,height]
            pos += 20 + length
    world = {}
    for code, x, y in zip(maps, xs, ys):
        row = routes[code]
        assert (x,y) == (int(row['向导传送X']),int(row['向导传送Y']))
        town = row['类型'] != '野外及地牢'
        world[code] = dict(name=names.get(code, code), town=town, size=sizes[code], landing=[x,y] if town else None,
                           npcs=[], spawns=[])
    world['prontera'].update(name='和风首都', art=capital, size=[w,h])
    custom[capital]['name'] = '和风首都'
    shops = text('npc/merchants/pokemon_supplies.txt')
    for code,x,y,name in re.findall(r'^(\w+),(\d+),(\d+),\d+\t[^\t]+\t([^:\t]+)',guide+'\n'+shops,re.M):
        world[code]['npcs'].append([name,int(x),int(y)])
    for code, record in world.items():
        if record['town']:
            assert len(record['npcs']) >= 2, code
    for x,y in [world['prontera']['landing']] + [a[1:] for a in world['prontera']['npcs']]:
        assert terrain[y*w+x] in (0,3,6)
    monsters = {m['Id']:m for m in yaml.load(text('db/mob_db.yml'),
                Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))['Body']}
    species = {}
    for r in table('habitats'):
        code = int(r['服务端编号'])
        m = monsters[code]
        assert m['Name'] == r['形态'] and m['Level'] == int(r['等级'])
        species[code] = dict(name=m['Name'], dex=int(r['全国编号']), types=r['属性'],
                             kind=r['野外定位'], catchable=r['可捕捉']=='是')
        if r['怀旧祭地图']:
            species[code].update(festival=r['出没方式'], eventMap=r['怀旧祭地图'])
    assert species.keys() == monsters.keys()
    event = text('npc/mobs/pokemon_festivals.txt')
    days = {226: '02-26', 321: '03-21'}
    duration = int(re.search(r'\.@duration\s*=\s*(\d+);', event)[1])
    def limited(key, date, code, lv, count):
        m = species[key]
        assert m['eventMap']==code and 'annual' not in m
        m.update(annual=days[date], durationDays=duration, eventLevel=lv, eventCount=count)
    for args in zip(*(arrays(event,k) for k in ('species','date','map$','level','quantity')), strict=True):
        limited(*args)
    for file in ['habitats','training']:
        for line in text('npc/mobs/pokemon_'+file+'.txt').splitlines():
            if not line or line.startswith('//') or '\t' not in line:
                continue
            point, op, name, data = line.split('\t')
            code = point.split(',')[0]
            args = data.split(',')
            key, count, delay, spread = map(int,args[:4])
            lv = int(args[7]) if len(args)==8 else monsters[key]['Level']
            assert (op=='monster') == (species[key]['kind']=='普通') and name==species[key]['name']
            world[code]['spawns'].append([key,lv,count,delay//1000,spread//1000])
    shiny = text('npc/mobs/pokemon_shiny.txt')
    places, offsets, pool, delay, spread = [arrays(shiny,k) for k in ('maps$','offset','pool','delay','spread')]
    assert len(places)+1 == len(offsets) and offsets[-1] == len(pool) == len(delay) == len(spread)
    festival = arrays(shiny, 'festival')
    assert len(festival)==len(pool)
    for i, code in enumerate(places):
        for j in range(offsets[i],offsets[i+1]):
            key = pool[j]
            assert species[key]['kind']=='闪光小首领'
            if festival[j]:
                limited(key, festival[j], code, monsters[key]['Level'], 1)
                continue
            world[code]['spawns'].append([key,monsters[key]['Level'],1,delay[j],spread[j]])
    assert all(('festival' in m)==('annual' in m) for m in species.values())
    assert {k for r in world.values() for k,*_ in r['spawns']}=={k for k,m in species.items() if 'annual' not in m}
    for code, record in world.items():
        levels = [lv for key,lv,*_ in record['spawns'] if species[key]['kind']=='普通']
        if record['town']:
            assert not record['spawns'],code
        else:
            assert [min(levels),max(levels)] == [int(routes[code][col]) for col in ('普通最低等级','普通最高等级')],code
            record['levels'] = [min(levels),max(levels)]
    # Only extra field thumbnails are needed. Existing WebP and atlas art is reused.
    known = set(json.loads((ART/'index.js').read_text('utf8').split('=',1)[1].strip()[:-1])['maps'])
    known.update(json.loads((ROOT/'data/world.js').read_text('utf8').split('=',1)[1].strip()[:-1])['extra'])
    for code in world.keys()-known-{'prontera'}:
        k = UI+code.encode()+b'.bmp'
        if k in files:
            raw = read(k)
            with Image.open(BytesIO(raw)) as im:
                im.load()
            (out/(code+'.bmp')).write_bytes(raw)
            world[code]['art']=code
    from import_pokemon import export_pokemon
    data = dict(custom=custom, pokemon=world, species=species)
    export_pokemon(dlc, data, monsters, patch)
    (ROOT/'data/dimensions.js').write_text('globalThis.wikiDimensions='+json.dumps(
        data, ensure_ascii=False, separators=(',',':'))+';\n','utf8',newline='\n')
    print(len(custom),len(world),len(species),Counter(species[s[0]]['kind'] for r in world.values() for s in r['spawns']))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))

