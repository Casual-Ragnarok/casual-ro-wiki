"""One public chapter chronology shared by the portal, GitHub Wiki and Bot."""
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/'content/casualro/episodes.json'


OVERVIEW = 'iro.link.Episode'
BANNER = 'iro.link.Episode_Ragnarok'


def reference(by_id):
    image, = by_id[BANNER]['facts']['images']
    return dict(banner=image['local'], credit=image['link'], reading=by_id[OVERVIEW]['reading']['path'])


def merge_guides(rows):
    # Keep the two source IDs in the MCP catalogue, but publish one reading entry.
    by_id = {r['id']:r for r in rows}
    overview = by_id[OVERVIEW]
    overview['episode'] = reference(by_id)
    overview['category'] = 'EP 章节'
    overview['aliases'] = list(dict.fromkeys([*overview['aliases'], '仙境传说章节图',
                                              by_id[BANNER]['zh'], by_id[BANNER]['title']]))
    return [r for r in rows if r['id'] != BANNER]


def chronology():
    return json.loads(DATA.read_text('utf8'))


def dates(row):
    for event in row['events']:
        sources = '、'.join(label for label, _ in event['sources'])
        yield f"{event['date']} · {event['label']} · {event['era']}（{sources}）"


def aliases(row):
    code = row['code']
    short = code[:2] + str(int(code[2:]))
    names = [code, short, row['en'], '章节时间线', '韩服年表', 'DLC 0201']
    for event in row['events']:
        names.append(event['label'])
        if event['label'][0].isdigit():
            names.append('EP'+event['label'].split()[0])
    return list(dict.fromkeys(names))


def guides():
    for row in chronology()['chapters']:
        code = row['code']
        yield dict(dlc='0201', status='configured', title=code+' · '+row['title'],
                   aliases=aliases(row), href='episodes.html#'+code,
                   source='CasualRO 章节年表 · 韩服日期按各条标注，本服内容按脚本配置，开放情况以游戏内为准。',
                   steps=[dict(display='韩服时间线',goal='\n'.join(dates(row))+'\n'+row.get('note','')),
                          dict(display='章节内容',goal=row['story']),
                          dict(display=row['focus'],goal=row['local'])])


def portal_rows():
    for row in chronology()['chapters']:
        code = row['code']
        details = {'韩服时间线':list(dates(row))}
        if row.get('note'):
            details['日期说明'] = row['note']
        details.update(章节内容=row['story'], 本服指引=row['local'],
                       来源='CasualRO 章节年表 · 日期按韩服记录，实际开放以本服公告为准。')
        yield ['episodes','CasualRO',code+' · '+row['title'],code,
               ' · '.join(aliases(row)),details,'episodes.html#'+code,code+' · '+row['en']]


def render(ref=None):
    from pages_seo import metadata
    if ref is None:
        ref = reference({r['id']:r for r in json.loads((ROOT/'data/catalog.json').read_text('utf8'))})
    data = chronology()
    releases = sum(len(r['events']) for r in data['chapters'])
    parts, nav = [], []
    for row in data['chapters']:
        code = row['code']
        title = escape(row['title'])
        nav.append(f'<a href="#{code}" title="{title}">{code}</a>')
        times = []
        for event in row['events']:
            if code=='EP13' and event['era']=='复兴后':
                renewal = data['renewal']
                times.append(f'<li class="renewal"><time>{renewal["date"]}</time>'
                             f'<strong>韩服复兴更新</strong><a href="{escape(renewal["url"])}">韩服公告</a></li>')
            refs = ' · '.join(f'<a href="{escape(url)}">{escape(label)}</a>' for label,url in event['sources'])
            times.append(f'<li><time>{escape(event["date"])}</time><strong>{escape(event["label"])}</strong>'
                         f'<span>{escape(event["era"])} · {refs}</span></li>')
        note = f'<p class="note">{escape(row["note"])}</p>' if code=='EP07' else ''
        links = ''.join(f'<a href="guides.html?id={quote(key,safe="")}">{escape(label)}</a>'
                        for label,key in row['guides'])
        more = f'<div class="links"><b>关联攻略</b>{links}</div>' if links else ''
        parts.append(f"""<article id="{code}">
<div class="stamp"><a href="#{code}">{code}</a><time>{row['events'][0]['date'][:4]}</time></div>
<div class="story"><h2>{title}</h2><p>{escape(row['story'])}</p>
<ul>{''.join(times)}</ul>{note}
<h3>{escape(row['focus'])}</h3><p>{escape(row['local'])}</p>
{more}<footer>本服收录 · {escape(row['package'])}<a href="#top">回到年表 ↑</a></footer></div>
</article>""")
    template = (ROOT/'web/episodes.html').read_text('utf8')
    for key, value in ref.items():
        template = template.replace('<!--'+key.upper()+'-->', escape(value))
    head = metadata('episodes.html','EP 章节时间线 · 随缘仙境百科',
                    '从公测到世界树之歌，按韩服更新顺序查阅 EP00 至 EP21、CH01 和 CH02 的故事、本服任务入口和关联攻略。')
    return (template.replace('<!--META-->',head).replace('<!--NAV-->',''.join(nav))
            .replace('<!--COUNT-->',f'{len(parts)} 章 · {releases} 次分期记录')
            .replace('<!--STORIES-->','\n'.join(parts)))
