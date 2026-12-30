"""Build the GitHub Pages artifact from tracked static files, without altering offline files."""
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image
from pages_seo import entry_metadata, publish_guides

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / '_site'
LICENSE = 'content/community/iro/GFDL-1.3.txt'
ENTRY = {'index.html', 'guides.html', 'lookup.html'}
PNG = re.compile(rb'assets/(?:iro|maps)/[0-9a-f]+\.png')
PORTAL = re.compile(r'data/portal/[a-z]+-\d+\.js')


def pack(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def write(name, text):
    path = SITE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')


def guides(rows, art):
    # Images and relations are excluded by the guide search index.
    icons = set()
    for i, row in enumerate(rows):
        icons.update(str(label[0]) for label in row.get('inputLabels', []))
        facts = row.get('facts', {})
        facts.pop('relations', None)
        owner = row if row.get('images') else facts
        images = owner.get('images')
        if not images:
            continue
        icons.update(str(img['itemIcon']) for img in images if img.get('itemIcon'))
        file = f'data/gallery/{i}.json'
        write(file, pack(images))
        owner['images'] = dict(file=file, length=len(images),
                               local=sum(bool(img.get('local')) for img in images),
                               icons=sum(bool(img.get('itemIcon')) for img in images))

    directory = dict(first=rows[:18], total=len(rows), files=[], byId={}, batchSize=300,
                     routes=sum(bool(row.get('walkthroughs')) for row in rows))
    for key in ('source', 'category'):
        directory[key] = list(dict.fromkeys(row[key] for row in rows))
    for start in range(18, len(rows), directory['batchSize']):
        part = rows[start:start + directory['batchSize']]
        number = len(directory['files'])
        file = f'data/guides/{number}.json'
        write(file, pack(part))
        directory['files'].append(file)
        for row in part:
            directory['byId'][row['id']] = number
    return directory, {'item': {i: art['item'][i] for i in sorted(icons) if i in art['item']}}


def lookup(db, art):
    # These keys are internal joins only. Repeated guide IDs dominate the mentions lists.
    ids = {key: i for i, key in enumerate(db['guides'])}
    db['guides'] = list(db['guides'].values())
    for row in db['items'].values():
        for field in ('mentions', 'required', 'rewards'):
            for ref in row.get(field, []):
                ref[0] = ids[ref[0]]
    tables = {key: {i: table[i] for i in db['items'] if i in table}
              for key, table in art.items() if key in ('item', 'collection')}
    tables['mobs'] = art['mobs']
    return db, tables


def portal(catalogue, art, names, local_guides):
    # Retain the offline register() format and offsets, coalescing small requests.
    sources, items, drops = {}, {}, set()
    for group in sorted(catalogue['files']):
        files = catalogue['files'][group]
        bundles = []
        for file in files:
            name = 'data/portal/' + file
            if name not in names or not PORTAL.fullmatch(name):
                raise ValueError('Invalid portal file: ' + file)
            code = (ROOT / name).read_text('utf8')
            rows = json.loads(code.split(',', 2)[2].rstrip().removesuffix(');'))
            if group == 'local':
                local_guides.extend(rows)
            for kind, source, title, key, _, fields, _, english in rows:
                sources.setdefault(source, set()).add(group)
                if kind == 'items':
                    items[f'{source}/items/{key}'] = (title, english or title)
                elif kind == 'mobs':
                    for field in ('掉落道具', '任务限定掉落'):
                        drops.update(f'{source}/items/{pair[0]}' for pair in fields.get(field, []))
            if not bundles or len(bundles[-1]) >= 4:
                bundles.append([])
            bundles[-1].append(code)
        if group == 'mobs':
            labels = {key: items[key] for key in sorted(drops) if key in items}
            bundles[0].append('catalogue.labels=' + pack(labels) + ';\n')
        catalogue['files'][group] = []
        for i, codes in enumerate(bundles):
            file = f'{group}-bundle-{i}.js'
            write('data/portal/' + file, ''.join(codes))
            catalogue['files'][group].append(file)
    catalogue['labels'] = {}
    catalogue['sources'] = {src: [g for g in catalogue['files'] if g in groups]
                            for src, groups in sources.items()}
    catalogue['art'] = {}
    initial = {key: art[key] for key in ('maps', 'mobs', 'npc')}
    for group, keys in [('items', ['item', 'collection']), ('npcs', ['actors'])]:
        file = f'art-{group}.js'
        catalogue['art'][group] = file
        part = {key: art[key] for key in keys}
        write('data/portal/' + file, 'Object.assign(wikiArt,' + pack(part) + ');\n')
    return catalogue, initial


def optimize(names):
    art = json.loads((SITE / 'assets/wiki/index.js').read_text('utf8').split('=', 1)[1].strip().rstrip(';'))
    # Small styles and scripts are cheaper inline, especially on high-latency connections.
    def inline(match):
        path = match[1] or match[2]
        code = (SITE / path).read_text('utf8')
        if match[1]:
            return '<style>' + code + '</style>'
        return '<script>' + code.replace('</script', r'<\/script') + '</script>'

    import egg_guide
    write('eggs.html',egg_guide.render(SITE))
    local_guides = []
    for name, variable in [('index.html', 'catalogue'), ('guides.html', 'rows'), ('lookup.html', 'db')]:
        html = (SITE / name).read_text('utf8')
        start = html.index('const ' + variable + '=') + len('const ' + variable + '=')
        data, end = json.JSONDecoder().raw_decode(html, start)
        if name == 'index.html':
            data, tables = portal(data, art, names, local_guides)
        elif name == 'guides.html':
            publish_guides(data, local_guides, write)
            data, tables = guides(data, art)
        else:
            data, tables = lookup(data, art)
        html = html[:start] + pack(data) + html[end:]
        html = html.replace('<script src="assets/wiki/index.js"></script>',
                            '<script>globalThis.wikiArt=' + pack(tables) + ';</script>')
        html = re.sub(r'<link rel="stylesheet" href="(web/[\w-]+\.css)">|'
                      r'<script src="(web/[\w-]+\.js|data/world\.js)"></script>', inline, html)
        write(name, entry_metadata(name, html))


def public(name):
    return (name in (LICENSE, 'episodes.html') or name in ENTRY or name.startswith('assets/')
            or name.startswith('data/') and name.endswith(('.js', '.html'))
            or name.startswith('web/') and name.endswith(('.js', '.css')))


def stage(name):
    src, dest = ROOT / name, SITE / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if PNG.fullmatch(name.encode()):
        with Image.open(src) as im:
            if not getattr(im, 'is_animated', False):
                out = io.BytesIO()
                im.save(out, 'WEBP', lossless=True, method=2, quality=92)
                if out.tell() < src.stat().st_size:
                    dest = dest.with_name(dest.name + '.webp')
                    dest.write_bytes(out.getbuffer())
                    return name.encode()
    shutil.copyfile(src, dest)
    return None


def main():
    # Never publish untracked files, local indexes, original databases, or API sources.
    tracked = subprocess.check_output(['git', 'ls-files', '-z', '--', *sorted(ENTRY), 'episodes.html',
                                       'assets', 'web', 'data', LICENSE], cwd=ROOT).decode().split('\0')
    names = {n for n in tracked if public(n)}
    if not ENTRY <= names or any((ROOT / n).is_symlink() for n in names):
        raise ValueError('Missing entry point or unexpected symlink')
    SITE.mkdir(exist_ok=False)
    assets = [n for n in names if n.startswith('assets/')]
    with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        converted = set(filter(None, pool.map(stage, assets)))

    def rewrite(match):
        key = match.group()
        if key.decode() not in names:
            raise ValueError('Missing image: ' + key.decode())
        return key + b'.webp' if key in converted else key

    for name in names.difference(assets):
        if PORTAL.fullmatch(name):
            continue
        target = SITE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(PNG.sub(rewrite, (ROOT / name).read_bytes()))
    optimize(names)
    files = [p for p in SITE.rglob('*') if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    print(f'{len(files)} files, {len(converted)} lossless WebP conversions, {size:,} bytes')
    if size >= 1_000_000_000:
        raise ValueError('Pages artifact exceeds 1 GB')


if __name__ == '__main__':
    main()
