"""Build the standalone egg gallery from public 0307 data, without loading it on the home page."""
import json
from pathlib import Path

from pages_seo import metadata


def render(root):
    def read(name):
        raw = (root / 'data' / name).read_text('utf8')
        return json.loads(raw.split('=', 1)[1].strip().removesuffix(';'))

    eggs = read('pokemon_eggs.js')
    data = read('pokemon.js')
    icons = read('pokemon_art.js')
    rows = []
    for item, (mob, dex, form) in eggs.items():
        record = data['mobs'][mob]
        if (record['dex'] != dex or icons[item] != int(item) or
                ['孵化', 'mobs', mob, ''] not in data['items'][item]['links']):
            raise ValueError('Invalid egg reference ' + item)
        rows.append([dex, record['name'], int(mob), int(item), form])
    # Prefer the original artwork even when another variant has a smaller item ID.
    rows.sort(key=lambda r: (r[0], not r[4].endswith('_normal'), r[2]))
    count = len({r[0] for r in rows})
    head = metadata('eggs.html', '宝可梦世界 · 精灵蛋图鉴 | 随缘仙境 RO 百科',
                    f'查询随缘仙境宝可梦世界的 {count} 种宝可梦、{len(rows)} 颗精灵蛋。按名称、全国编号、魔物或道具编号查看外观和孵化对象。')
    template = Path(__file__).resolve().parents[2] / 'web/eggs.html'
    records = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return (template.read_text('utf8').replace('<!--META-->', head)
            .replace('<!--COUNT-->', f'{count} 种 · {count} 颗蛋').replace('/*EGGS*/', records))
