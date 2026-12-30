"""One Renewal recipe per input. Each cast produces every listed output."""
from collections import defaultdict
from html import escape
import json
from wiki_index import read, source

PAGE = 'iro.link.Arrow_Crafting'
FILE = 'db/create_arrow_db.yml'
TITLE = '制作箭配方'
SOURCE = '本服流程 · rAthena Renewal · ' + FILE
RULE = '制作箭（技能 #147）每次消耗一种材料 1 件，同时获得该行全部箭矢。不同材料是独立配方，不用凑齐。超重时无法使用。'


def load():
    names = read('sources/zh-CN/items.json')
    rows = list(source('arrows'))
    seen = set()
    for row in rows:
        if row['File'] != FILE or row['Skill'] != 147 or row['Id'] in seen or not row['Make']:
            raise ValueError(('Invalid arrow recipe', row))
        seen.add(row['Id'])
        outputs = set()
        for item in [row, *row['Make']]:
            item['NameZh'] = names[str(item['Id'])]
        for output in row['Make']:
            if output['Id'] in outputs or output['Amount'] <= 0:
                raise ValueError(('Invalid arrow output', row))
            outputs.add(output['Id'])
    return rows


def label(item):
    return f"{item['NameZh']} #{item['Id']}"


def products(row):
    return '、'.join(f"{label(p)} ×{p['Amount']}" for p in row['Make'])


def render():
    rows = load()
    reverse = defaultdict(list)
    parts = ['<article class="ra-arrows"><h2>本服制作箭配方</h2>',
             '<p>来源为 rAthena Renewal 的 <code>'+FILE+'</code>。'+RULE+'</p>',
             '<p><a href="#by-product">按箭矢查材料</a> · <a href="#by-material">按材料查产出</a></p>']
    for row in rows:
        for output in row['Make']:
            reverse[label(output)].append(f"{label(row)}（{output['Amount']} 支）")
    for anchor, heading, columns, pairs in [
        ('by-product', '按箭矢查材料', ('目标箭矢','任选一种材料（每件产量）'),
         [(name,'、'.join(inputs)) for name,inputs in reverse.items()]),
        ('by-material', '按材料查产出', ('消耗材料 ×1','同时产出'),
         [(label(row),products(row)) for row in rows]),
    ]:
        parts.append(f'<h3 id="{anchor}">{heading}</h3><section><table><tr><th>{columns[0]}</th><th>{columns[1]}</th></tr>')
        parts.extend(f'<tr><td>{escape(a)}</td><td>{escape(b)}</td></tr>' for a,b in pairs)
        parts.append('</table></section>')
    parts.append('</article>')
    return '\n'.join(parts)


def matching(db, item, direction):
    return [json.loads(row[0]) for row in db.execute("""
        SELECT e.body FROM exchange_items x JOIN exchanges e USING(kind,n)
        WHERE x.kind='arrows' AND x.item=? AND x.direction=? ORDER BY x.n
    """, (item,direction))]


def guide(db, term, step, *, article, related):
    """Resolve precise requests without replacing the skill learning quest."""
    query = term.strip().casefold().removeprefix('本服').strip()
    explicit = False
    for phrase in ('制作箭 · 配方与技能','制作箭配方','箭矢制作','制作箭矢','制箭配方','箭矢配方','制作箭','制箭','arrow crafting','arrow_crafting'):
        if query.startswith(phrase):
            if query == '制作箭' and not article:
                return None
            query = query[len(phrase):].strip(' ：:')
            explicit = True
            break
        if not phrase.endswith('配方') and query.endswith(phrase):
            query = query[:-len(phrase)].strip()
            explicit = True
            break
    if query.endswith('配方'):
        query = query[:-2].strip()
        if query:explicit = True
    if not explicit and not related and not query.endswith('箭矢'):
        return None
    if query:
        hits = db.execute("""
            SELECT DISTINCT e.n,e.body FROM exchanges e JOIN exchange_items x USING(kind,n)
            WHERE e.kind='arrows' AND (x.item=? OR x.item IN
                (SELECT id FROM aliases WHERE src='ra' AND kind='item' AND name=?))
            ORDER BY e.n""", (query.removeprefix('#'),query)).fetchall()
        if not hits:
            return None
    elif explicit:
        hits = db.execute("SELECT n,body FROM exchanges WHERE kind='arrows' ORDER BY n").fetchall()
    else:
        return None
    start = max(1, step)
    total = len(hits)
    steps = []
    for _,body in hits[start-1:start+2]:
        row = json.loads(body)
        steps.append(f"{label(row)} ×1 → {products(row)}")
    walk = dict(title=TITLE, source=SOURCE, requires=RULE, stepStart=start, total=total, steps=steps)
    if start+2 < total:
        walk['nextStep'] = start+3
    return dict(id=PAGE, title=TITLE, walkthrough=walk)
