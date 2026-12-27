"""Import the local client's world sheets, hit boxes and dungeon groups."""
import csv
import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from grf_images import files, index, read
from world_labels import describe

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'assets/wiki'
UI = 'data\\texture\\유저인터페이스\\'.encode('cp949')
REGIONS = {
    'worldtable_main': 'Midgard', 'worldtable_north': 'Northern Midgard',
    'worldtable_dimensions': 'New World', 'worldtable_Crack_of_Dimension1': 'Dimensional Gap',
    'worldtable_localizing1': 'Regional maps 01', 'worldtable_localizing2': 'Regional maps 02',
    'worldtable_Doram': 'Lasagna', 'worldtable_Isgard': 'Isgard',
}


def rows(text, key):
    table = re.search(r'^' + re.escape(key) + r'\s*=\s*\{(.*?)^\}', text, re.M | re.S)
    if not table:
        raise ValueError(key)
    for row in re.findall(r'\{([^{}]+)\}', table[1]):
        yield next(csv.reader([row.strip()], skipinitialspace=True))


def import_world(client, patch):
    data = patch / 'data'
    config = data / 'luafiles514/lua files/worldviewdata'
    def load(key):
        return (config / ('worldviewdata_' + key + '.lub')).read_text('gb18030').replace('= {}', '= {\n}')
    tables = load('table')
    labels = dict(re.findall(r'(\w+)\s*=\s*"([^"]+)"', load('language')))
    names = dict(re.findall(r'^([\w@-]+)\.rsw#([^#\n]+)#', (data / 'mapnametable.txt').read_text('gb18030'), re.M))
    present = json.loads((ART / 'index.js').read_text('utf8').split('=', 1)[1].strip().rstrip(';'))['maps']
    for archive in ['data.grf', 'rdata.grf']:
        index(client / archive)
    output = ART / 'world'
    output.mkdir(exist_ok=True)
    regions, extra = [], []
    for name, key, dungeon, asset in rows(load('list'), 'World_List'):
        asset = asset.lower()
        if not re.fullmatch(r'[\w-]+\.(jpg|bmp)', asset):
            raise ValueError(asset)
        raw = read(UI + asset.encode())
        with Image.open(BytesIO(raw)) as im:
            width, height = im.size
            im.verify()
        (output / asset).write_bytes(raw)
        def bounds(values):
            x, y, right, bottom = map(int, values)
            if not (0 <= x < right <= width and 0 <= y < bottom <= height):
                raise ValueError((asset, values))
            return [x, y, right - x, bottom - y]

        # Each dungeon uses one marker. Its rows contain menu coordinates,
        # not geographic coordinates. Group numbers restart on each sheet.
        markers = {}
        for number, *values, message, level in rows(tables, dungeon):
            markers[number] = dict(box=bounds(values), maps=[], marker=True)
            if message.endswith('_MARKET'):
                markers[number]['label'] = labels[message.split('.')[-1]]
        cells = []
        for number, filename, *values, message, level in rows(tables, key):
            code = filename.removesuffix('.rsw')
            if not re.fullmatch(r'[\w@-]+', code):
                raise ValueError(filename)
            entry = dict(id=code, name=names.get(code, code), level=level)
            if number in markers:
                entry['worldTitle'] = labels.get(message.split('.')[-1], '')
                markers[number]['maps'].append(entry)
            else:
                cells.append(dict(box=bounds(values), maps=[entry]))
            pic = UI + b'map\\' + code.encode() + b'.bmp'
            if code not in present and pic in files:
                (output / (code + '.bmp')).write_bytes(read(pic))
                extra.append(code)
        for marker in markers.values():
            if not marker['maps'] and not marker.get('label'):
                raise ValueError((key, marker))
            if len(marker['maps']) > 1:
                describe(marker)
            elif marker['maps']:
                marker['maps'][0].pop('worldTitle')
            cells.append(marker)
        regions.append(dict(name=name, en=REGIONS[key], image=asset, width=width, height=height, cells=cells))
    atlas = dict(regions=regions, extra=extra)
    (ROOT / 'data/world.js').write_text('globalThis.wikiWorld=' + json.dumps(
        atlas, ensure_ascii=False, separators=(',', ':')) + ';\n', 'utf8', newline='\n')
    print(len(regions), 'regions,', sum(len(r['cells']) for r in regions), 'areas,', len(extra), 'extra minimaps')


if __name__ == '__main__':
    import_world(*map(Path, sys.argv[1:]))
