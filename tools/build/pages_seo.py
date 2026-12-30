"""Crawlable reading pages derived only from the staged public wiki records."""
from collections import defaultdict
from html import escape
import json
import re
from urllib.parse import quote

BASE = 'https://casual-ragnarok.github.io/casual-ro-wiki/'
ENTRIES = {
    'index.html': ('随缘仙境 RO 百科 · 道具、魔物、地图与转职攻略', 'Casual RO · Encyclopedia',
                   '查询仙境传说 RO 道具掉落、魔物分布、NPC 坐标和职业技能，按来源查阅转职、副本及随缘仙境本服攻略。'),
    'guides.html': ('RO 攻略书 · 转职、任务技能与副本 | 随缘仙境', 'Casual RO · Guides',
                    '按职业、地图、材料或坐标检索仙境传说攻略。分步流程标明本服、韩服官方参考和国际服社区资料的来源。'),
    'lookup.html': ('RO 道具获取途径 · 掉落、制作与商店 | 随缘仙境', 'Item sources · Casual RO',
                    '输入物品名称或编号，查看国际服社区数据库中的魔物掉率、刷新地图、商店及配方，核对每项资料的来源。'),
}


def metadata(path, title, description, kind='website', en=''):
    url = BASE + path
    title, description = escape(title), escape(' '.join(description.split())[:155])
    return f"""<title data-en="{escape(en)}">{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="随缘仙境百科">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">"""


def entry_metadata(name, html):
    title, en, description = ENTRIES[name]
    head = metadata('' if name == 'index.html' else name, title, description, en=en)
    if name == 'index.html':
        html = html.replace('冒险者资料馆　/　离线版', '冒险者资料馆　/　Casual RO')
        website = {'@context': 'https://schema.org', '@type': 'WebSite',
                   'name': '随缘仙境百科', 'alternateName': 'Casual RO Wiki', 'url': BASE}
        head += '<script type="application/ld+json">' + json.dumps(website, ensure_ascii=False) + '</script>'
    html = re.sub('<title>.*?</title>', lambda m: head, html, count=1)
    links = ('<footer style="padding:1em 0;font-size:14px"><a href="guides/">分步攻略目录</a>　'
             '<a href="guides/points.html">转生筹款与 P 点兑换</a></footer>')
    if name == 'lookup.html':
        return html.replace('</main>', '</main>' + links, 1)
    before, after = html.rsplit('</main>', 1)
    return before + links + '</main>' + after


STYLE = """
body{background:#faf7f6;color:#422e40;font:16px/1.85 system-ui,"Microsoft YaHei",sans-serif;
max-width:48rem;margin:auto;padding:1.5rem 5%;overflow-wrap:anywhere}
a{color:#9d365f;text-underline-offset:3px}nav,footer,small{font-size:14px;color:#765365}
h1,h2{line-height:1.4;color:#613650}h1{font-size:1.85rem;margin-bottom:.4rem}h2{font-size:1.3rem}
section{background:white;border:1px solid #eee2e5;padding:0 5%;margin:1rem 0;border-radius:16px}
li{margin:.6rem 0}li::marker{color:#a23760;font-weight:bold}ol,ul{padding-left:1.5rem}
"""


def publish_guides(rows, local_guides, write):
    paths = ['', 'guides.html', 'lookup.html', 'guides/', 'eggs.html', 'episodes.html']
    groups = defaultdict(list)
    groups['EP 章节'].append('<li><a href="../episodes.html">章节时间线 · EP00 至 CH02</a></li>')
    seen = set()

    def page(file, name, title, summary, body):
        path = 'guides/' + file if file else 'guides/'
        head = metadata(path, title + ' | 随缘仙境 RO 百科', summary, 'article' if file else 'website')
        nav = '<a href="../">百科首页</a>　/　<a href="../guides.html">攻略搜索</a>'
        if file:
            nav += '　/　<a href="./">分步攻略目录</a>'
        write('guides/' + (file or 'index.html'), f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head}<style>{STYLE}</style></head><body><nav>{nav}</nav>
<main><h1>{escape(name)}</h1>{body}</main></body></html>""")

    def article(file, category, name, source, summary, body):
        if file.lower() in seen:
            raise ValueError('Duplicate guide path: ' + file)
        seen.add(file.lower())
        paths.append('guides/' + file)
        groups[category].append(f'<li><a href="{file}">{escape(name)}</a> <small>{escape(source)}</small></li>')
        page(file, name, name + ' · ' + source, summary, body)

    for _, _, name, code, _, fields, link, _ in local_guides:
        if link=='eggs.html':
            groups['随缘仙境'].append(f'<li><a href="../eggs.html">{escape(name)}</a> <small>本服宠物库</small></li>')
        if code=='0215':
            sections = []
            shortcuts = []
            for i,step in enumerate(fields['步骤'],1):
                heading,_,text = step.split('. ',1)[-1].partition('\n')
                label = heading.split(' · ')[0]
                if label in ('北桥渔夫','晶灵工作服务员','北桥鱼饵概率') or label.endswith('区'):
                    shortcuts.append(f'<a href="#step-{i}">{escape(label)}</a>')
                lines = escape(text).replace('\n','<br>')
                sections.append(f'<section id="step-{i}"><h2>{escape(heading)}</h2><p>{lines}</p></section>')
            body = (f'<small>随缘仙境 · {escape(fields["来源"])}</small>'
                    f'<p>{escape(fields["条件"])}</p><p>{escape(fields["奖励"])}</p>'
                    + '<nav aria-label="钓鱼攻略章节">' + '　'.join(shortcuts) + '</nav>'
                    + ''.join(sections) + ''.join('<p>'+escape(tip)+'</p>' for tip in fields['提示']))
            article('fishing.html','随缘仙境',name,'本服脚本配置',fields['奖励'],body)
        if code != '0206':
            continue
        steps = ''.join('<li>' + escape(step.split('. ', 1)[-1]).replace('\n', '<br>') + '</li>'
                        for step in fields['步骤'])
        body = (f'<small>随缘仙境 · {escape(fields["来源"])}</small><p>{escape(fields["条件"])}</p>'
                f'<section><h2>转生还差多少钱</h2><p>{escape(fields["奖励"])}</p><ol>{steps}</ol></section>'
                + ''.join('<p>' + escape(tip) + '</p>' for tip in fields['提示'])
                + '<a href="iro.link.rebirth_walkthrough.html">伊美乐之书转生流程</a>　'
                + '<a href="../index.html?group=local&amp;q=赚钱">查看其他赚钱方法</a>')
        article('points.html', '随缘仙境', name, '本服脚本配置', fields['奖励'], body)

    for row in rows:
        routes = row.get('walkthroughs')
        if not routes:
            continue
        file = re.sub('[^a-z0-9._-]+', '-', row['id'].lower()) + '.html'
        source = ' / '.join(dict.fromkeys(w['source'] for w in routes))
        body = [f'<small>{escape(row["category"])} · {escape(row["en"])}</small>']
        if row['id'] == 'iro.link.Rebirth_Walkthrough':
            body.append('<p><a href="points.html">本服转生缺钱？查看赏金任务与 P 点兑换</a></p>')
        if row.get('iroUnavailable'):
            body.append('<p>iRO Wiki 标记该任务在国际服未开放。请按下方来源区分各服流程。</p>')
        for w in routes:
            credit=''
            if w.get('community'):
                label='历史玩家视频' if w.get('targets') else '社区来源'
                credit=f'<a href="{escape(w["community"])}">{label}</a>'
            if w.get('official'):credit=f'<a href="{escape(w["official"])}">查看官方公告</a>'
            if w.get('origin'):credit+=f'<a href="../guides.html?id={quote(w["origin"])}">查看流程出处</a>'
            if w.get('targets'):
                credit+='　讨伐依据 '+' '.join(
                    f'<a href="{escape(url)}">#{mob}</a>' for mob,url in w['targets'].items())
            if w.get('summarySteps'):
                credit=f'<a href="../{row["reading"]["path"]}">中英原文、作者与 GFDL 许可</a>'
            count=w.get('summarySteps',len(w['steps']))
            steps=''.join('<li>'+escape(s)+'</li>' for s in w['steps'][:count])
            if w.get('summarySteps'):
                original=''.join('<li>'+escape(s)+'</li>' for s in w['steps'][count:])
                credit=f'<details><summary>英文原文分段</summary><ol start="{count+1}">{original}</ol></details>'+credit
            body.append(f'<section><h2>{escape(w["title"])}</h2><b>{escape(w["source"])}</b>'
                        f'<p>{escape(w["requires"])}</p><ol>{steps}</ol>{credit}</section>')
        link = '../guides.html?id=' + quote(row['id'], safe='')
        body.append(f'<footer><a href="{link}">查看完整条目与配图</a>　'
                    f'参考资料　<a href="{escape(row["url"])}">{escape(row["source"])}</a></footer>')
        summary = source + '。' + routes[0]['requires'] + ' ' + routes[0]['steps'][0]
        name = row['zh'] if row['zh'] != row['en'] else routes[0]['title']
        article(file, row['category'], name, source, summary, ''.join(body))

    body = ''.join(f'<section><h2>{escape(category)}</h2><ul>{"".join(links)}</ul></section>'
                   for category, links in groups.items())
    page('', '分步攻略目录', 'RO 分步攻略目录', '按职业、任务和副本浏览分步攻略，每篇分别标注流程来源。', body)
    urls = ''.join(f'<url><loc>{BASE}{path}</loc></url>\n' for path in paths)
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
