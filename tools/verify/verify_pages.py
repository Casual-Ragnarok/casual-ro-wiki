"""Check the public artifact after tools/build/pages.py, without network access."""
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / '_site'


def embedded(path, variable):
    html = path.read_text('utf8')
    marker = f'const {variable}='
    return json.JSONDecoder().raw_decode(html, html.index(marker) + len(marker))[0]


def read(name):
    return json.loads((SITE / name).read_text('utf8'))


assert (SITE / 'content/community/iro/GFDL-1.3.txt').is_file()
for entry in ('index.html', 'guides.html'):
    html = (SITE / entry).read_text('utf8')
    assert '<script src=' not in html and len(html.encode()) < 400_000, entry

portal = embedded(SITE / 'index.html', 'catalogue')
for group, files in portal['files'].items():
    lines = [line for file in files for line in (SITE / 'data/portal' / file).read_text('utf8').split('\n')
             if line.startswith('register(')]
    original = embedded(ROOT / 'index.html', 'catalogue')['files'][group]
    assert lines == [(ROOT / 'data/portal' / file).read_text('utf8').rstrip() for file in original], group
for file in portal['art'].values():
    assert (SITE / 'data/portal' / file).is_file()

guides = embedded(SITE / 'guides.html', 'rows')
rows = guides['first'].copy()
for i, file in enumerate(guides['files']):
    batch = read(file)
    assert all(guides['byId'][row['id']] == i for row in batch)
    rows.extend(batch)
assert [r['id'] for r in rows] == [r['id'] for r in embedded(ROOT / 'guides.html', 'rows')]
for row in rows:
    gallery = row.get('images') or row.get('facts', {}).get('images')
    if gallery:
        images = read(gallery['file'])
        assert len(images) == gallery['length']
        assert all((SITE / img['local']).is_file() for img in images if img.get('local'))

urls = [node.text for node in ElementTree.parse(SITE / 'sitemap.xml').iterfind('.//{*}loc')]
assert len(set(urls)) == len(urls) == guides['routes'] + 6
base = urls[0]
assert base+'eggs.html' in urls
assert (SITE/'eggs.html').read_bytes()==(ROOT/'eggs.html').read_bytes()
assert 'href="../eggs.html"' in (SITE/'guides/index.html').read_text('utf8')
for url in urls:
    assert url.startswith(base)
    path = url[len(base):] + ('index.html' if url.endswith('/') else '')
    html = (SITE / path).read_text('utf8')
    assert f'<link rel="canonical" href="{url}">' in html and '<meta name="description"' in html
    if path.startswith('guides/'):
        assert '<h1>' in html and '<li>' in html
        for link in re.findall(r'<a href="([^"]+)"', html):
            target = urljoin(url, link)
            if target.startswith(base):
                assert (SITE / urlsplit(target[len(base):]).path).exists(), (path, link)
print(len(urls), 'sitemap URLs and', len(rows), 'guide records verified')
