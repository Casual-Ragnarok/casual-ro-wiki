"""Inspect the rendered Chinese reading view, including individual table cells."""
from html import unescape
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/build'))
from iro_zh import ARTIFACT, HAN, TECHNICAL

CELL = re.compile(r'<(td|p|h[1-6]|figcaption)(?: rowspan="\d+")?>(.*?)</\1>', re.S)
ORIGINAL = re.compile(r'<small>.*?</small>', re.S)
TAG = re.compile(r'<[^>]*>')
CODE = re.compile(r'^(?:var|let|const) \w+ = ')


def verify(rows):
    failures = []
    pages = cells = 0
    for row in rows:
        if 'reading' not in row:
            continue
        pages += 1
        page = (ROOT / row['reading']['path']).read_text('utf8')
        assert HAN.search(page.split('</title>', 1)[0]), row['id']
        assert '<option value="chinese">' in page and '<option value="english">' in page
        body = ORIGINAL.sub('', page.split('</header>', 1)[1])
        translated = 0
        for match in CELL.finditer(body):
            cells += 1
            text = unescape(TAG.sub('', match[2])).strip()
            if HAN.search(text):
                translated += 1
            elif not CODE.match(text):
                words = re.findall('[A-Za-z]+', TECHNICAL.sub(' ', text))
                if len([w for w in words if len(w) > 1]) >= 4 or len(''.join(words)) >= 20:
                    failures.append((row['id'], text[:100]))
            if ARTIFACT.search(text):
                failures.append((row['id'], text[:100]))
        assert translated, row['id']
    print(f'iRO Chinese view: {pages} pages, {cells} rendered cells, {len(failures)} warnings')
    assert not failures, failures[:12]


if __name__ == '__main__':
    verify(json.loads((ROOT / 'data/catalog.json').read_text('utf8')))
