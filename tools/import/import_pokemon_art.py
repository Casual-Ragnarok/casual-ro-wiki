"""Export only referenced 0307 portraits, shared item icons and card illustrations."""
import csv
import hashlib
import io
import json
import re
import struct
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageChops
from grf_images import files, index, read
from item_descriptions import pools, read_pool

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'assets/wiki/pokemon'
UI = 'data\\texture\\유저인터페이스\\'.encode('cp949')
SPR = 'data\\sprite\\몬스터\\'.encode('cp949')


def sprite_frame(data, number, rgba):
    """Decode the referenced SPR 2.0/2.1 frame. RGBA indices start after indexed frames."""
    assert data[:4] in (b'SP\x00\x02',b'SP\x01\x02')
    indexed,colour = struct.unpack_from('<HH',data,4)
    assert 0 <= number < (colour if rgba else indexed)
    pos = 8
    for n in range(indexed):
        w,h = struct.unpack_from('<HH',data,pos)
        pos += 4
        size = w*h
        if data[2]:
            size, = struct.unpack_from('<H',data,pos)
            pos += 2
        if not rgba and n==number:
            raw = data[pos:pos+size]
            if data[2]:
                raw = re.sub(b'\x00(.)',lambda m:bytes(max(1,m[1][0])),raw,flags=re.S)
            if len(raw)!=w*h:
                raise ValueError('Invalid indexed frame size')
            im = Image.frombytes('P',(w,h),raw)
            palette = data[-1024:]
            im.putpalette(b''.join(palette[i:i+3] for i in range(0,1024,4)))
            im.info['transparency'] = 0
            return im.convert('RGBA')
        pos += size
    for n in range(number+1):
        w,h = struct.unpack_from('<HH',data,pos)
        pos += 4
        if n==number:
            # True-colour RO frames are bottom-up ABGR.
            raw = data[pos:pos+w*h*4]
            # Six true-colour costume poses carry the BMP magenta key with fully opaque alpha.
            if raw[:4]==b'\xff\xff\x00\xff' and raw[::4]==b'\xff'*(w*h):
                raw = b''.join(bytes(4) if pixel==b'\xff\xff\x00\xff' else pixel
                               for pixel, in struct.iter_unpack('4s',raw))
            channels = Image.frombytes('RGBA',(w,h),raw).split()
            return Image.merge('RGBA',channels[::-1]).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        pos += w*h*4


def portrait(path):
    """Read the first standing pose, including multi-layer sprites and ACT transforms."""
    act, spr = read(path[:-3]+b'act'), read(path)
    version = act[2]
    assert act[:2]==b'AC' and act[3]==2 and version in (3,4,5)
    count, = struct.unpack_from('<I',act,52)
    layers = []
    for n in range(count):
        pos = 56+n*{3:32,4:36,5:44}[version]
        x,y,j,flip,colour,sx = struct.unpack_from('<iiii4sf',act,pos)
        sy = struct.unpack_from('<f',act,pos+24)[0] if version>=4 else sx
        angle,rgba = struct.unpack_from('<ii',act,pos+(28 if version>=4 else 24))
        if j<0:
            continue
        frame = sprite_frame(spr,j,rgba)
        if flip:
            frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if colour!=b'\xff'*4:
            frame = ImageChops.multiply(frame,Image.new('RGBA',frame.size,tuple(colour)))
        if (sx,sy)!=(1,1):
            frame = frame.resize((max(1,round(sx*frame.width)),max(1,round(sy*frame.height))),Image.Resampling.NEAREST)
        if angle:
            frame = frame.rotate(-angle,expand=True)
        layers.append((x-frame.width//2,y-frame.height//2,frame))
    left,top = min(x for x,y,f in layers),min(y for x,y,f in layers)
    w = max(x+f.width for x,y,f in layers)-left
    h = max(y+f.height for x,y,f in layers)-top
    image = Image.new('RGBA',(w,h))
    for x,y,frame in layers:
        image.alpha_composite(frame,(x-left,y-top))
    if not image.getbbox():
        raise ValueError('Empty pose '+repr(path))
    return image.crop(image.getbbox())


def bitmap(path):
    with Image.open(io.BytesIO(read(path))) as raw:
        im = raw.convert('RGBA')
    diff = ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,(255,0,255)))
    r,g,b = diff.split()
    im.putalpha(ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda v:255 if v else 0))
    return im.crop(im.getbbox())


def load_js(path):
    return json.loads((ROOT/path).read_text('utf8').split('=',1)[1].strip().rstrip(';'))


def egg_art(dex, atlas, source=None):
    manifest = ROOT/'tools/art/pokemon_eggs/eggs.tsv'
    with manifest.open(encoding='utf-8-sig') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    eggs = {k for k,v in dex['items'].items() if v['kind']=='宠物蛋'}
    if len(rows)!=len(eggs) or {r['ItemId'] for r in rows}!=eggs:
        raise ValueError('Egg manifest does not match the DLC item database')
    names = {r['Resource'].lower() for r in rows}
    if len(names)!=len(rows) or any(r['Folder']!='data' for r in rows):
        raise ValueError('Expected unique egg resources in a single GRF data tree')
    forms = {}
    for r in rows:
        key, mob = r['ItemId'], r['MobId']
        item = dex['items'][key]
        if (['孵化','mobs',mob,''] not in item['links'] or item['alias']!=r['AegisName']
                or dex['mobs'][mob]['dex']!=int(r['Dex'])):
            raise ValueError('Egg and hatchling disagree: '+key)
        forms[key] = [mob,int(r['Dex']),r['Form']]
        for group, size in [('item',(24,24)),('collection',(75,100))]:
            target = OUT/group/f'{key}.webp'
            if source is None:
                if not target.is_file():
                    raise FileNotFoundError(f'{target}: run import_pokemon_art --eggs <pokeegg>')
                continue
            path = source/r['Folder']/'texture'/'蜡历牢磐其捞胶'/group/(r['Resource']+'.bmp')
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest()!=r[group.title()+'Hash']:
                raise ValueError('Unexpected BMP: '+str(path))
            with Image.open(io.BytesIO(data)) as image:
                if image.size!=size:
                    raise ValueError('Wrong egg size: '+key)
                image = image.convert('RGBA')
            if group=='item':
                # Backpacks use a colour key. Collection art has a white background.
                image.putdata([(0,0,0,0) if p[:3]==(255,0,255) else p for p in image.get_flattened_data()])
            image.save(target,lossless=True,method=1)
        atlas[key] = int(key)
    (ROOT/'data/pokemon_eggs.js').write_text('globalThis.wikiPokemonEggs='+json.dumps(
        forms,separators=(',',':'))+';\n','utf8',newline='\n')
    print('Eggs',len(forms),'species',len({v[1] for v in forms.values()}))


def save_atlas(atlas):
    (ROOT/'data/pokemon_art.js').write_text('globalThis.wikiPokemonArt='+json.dumps(
        atlas,separators=(',',':'))+';\n','utf8',newline='\n')


def check_sprite(key, record, look):
    # A different art style (e.g. normal_hd2024) does not imply a shiny palette.
    if record['kind'].startswith('闪光') != (b'shiny' in look.lower().split(b'_')):
        raise ValueError(f"Shiny sprite mismatch for #{key}: {look!r}")


def build(dlc, patch, archive, source=None):
    index(archive)
    dex = load_js('data/pokemon.js')
    base = load_js('assets/wiki/index.js')
    info = patch/'data/luafiles514/lua files/datainfo'
    codes = dict(re.findall(rb'JT_(\w+)\s*=\s*(\d+)',(info/'npcidentity.lub').read_bytes()))
    looks = {codes[k]:v.lower() for k,v in re.findall(rb'jobtbl.JT_(\w+)\]\s*=\s*"([^"]+)"',
             (info/'jobname.lub').read_bytes()) if k in codes}
    table = {i.decode():k.lower() for i,k in re.findall(rb'(?m)^\s*(\d+)#([^#]+)#',
             (patch/'data/num2cardillustnametable.txt').read_bytes())}
    for group in ('mobs','cards','item','collection'):
        (OUT/group).mkdir(exist_ok=True,parents=True)
    db = yaml.load((dlc/'db/mob_db.yml').read_text('utf-8-sig'),Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))['Body']
    # Validate all mappings before writing any portrait.
    for mob in db:
        key = str(mob['Id'])
        view = str(mob.get('ClientId',mob['Id'])).encode()
        check_sprite(key, dex['mobs'][key], looks[view])
    seen = set()
    for mob in db:
        key = str(mob['Id'])
        assert dex['mobs'][key]['alias']==mob['AegisName']
        view = str(mob.get('ClientId',mob['Id'])).encode()
        path = SPR+looks[view]+b'.spr'
        frame = portrait(path)
        frame.thumbnail((152,152),Image.Resampling.LANCZOS)
        frame.save(OUT/'mobs'/f'{key}.webp',lossless=True,method=1)
        seen.add(key)
    assert seen==dex['mobs'].keys()
    print('Standing portraits',len(seen),flush=True)

    seen, resources, shared = set(),{},{}
    for f in pools(patch):
        if not f.exists():
            continue
        for key,_,__,block in read_pool(f,seen):
            match = re.search(r'\bidentifiedResourceName\s*=\s*"([^"]+)"',block)
            if not match:
                continue
            key = str(key)
            name = match[1].encode('gbk').lower()
            if key in dex['items']:
                resources[key] = name
            elif key in base['item'] and key in base['collection']:
                shared.setdefault(name,key)
    assert resources.keys()==dex['items'].keys()
    # Use one copy per resource. Negative ids refer to an exact resource already in the RO sheets.
    atlas, unique = {},{}
    for key,name in sorted(resources.items(),key=lambda pair:int(pair[0])):
        if dex['items'][key]['kind']=='宠物蛋':
            continue
        if name not in unique:
            if UI+b'item\\'+name+b'.bmp' in files:
                for group in ('item','collection'):
                    image = bitmap(UI+group.encode()+b'\\'+name+b'.bmp')
                    image.save(OUT/group/f'{key}.webp',lossless=True,method=1)
                unique[name] = int(key)
            else:
                unique[name] = -int(shared[name])
        atlas[key] = unique[name]
    egg_art(dex,atlas,source)
    print('Item icons',len(atlas),'distinct',len(unique),'reused',sum(v<0 for v in unique.values()),flush=True)
    cards = {key:table[key] for key,row in dex['items'].items() if row['kind']=='卡片'}
    for key,name in cards.items():
        with Image.open(io.BytesIO(read(UI+b'cardbmp\\'+name+b'.bmp'))) as im:
            assert im.size==(300,400)
            im.save(OUT/'cards'/f'{key}.webp',quality=92,method=3)
    print('Card illustrations',len(cards))
    save_atlas(atlas)


if __name__=='__main__':
    if sys.argv[1:2]==['--eggs']:
        atlas = load_js('data/pokemon_art.js')
        egg_art(load_js('data/pokemon.js'),atlas,Path(sys.argv[2]))
        save_atlas(atlas)
    else:
        build(*map(Path,sys.argv[1:]))
