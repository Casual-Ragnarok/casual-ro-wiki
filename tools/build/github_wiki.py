"""Publish Markdown from the two public browser catalogues. No server or MCP index required."""
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit
import episode_timeline
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[2]
SITE = 'https://wiki.casualro.top/'
WIKI = 'https://github.com/Casual-Ragnarok/casual-ro-wiki/wiki/'
MARK = '<!-- casual-ro-wiki:generated -->'
FEATURES = '随缘仙境特色'
FIRST_GROUPS = (FEATURES, '一转', '二转', '三转', '四转', '扩展职业')
BATCH = 80


def text(value):
    # Keep dialogue, item IDs, wiki syntax and formulae literal in Markdown.
    raw = escape(' '.join(str(value).split()), quote=False)
    return re.sub(r'([\\*_\x60\[\]|~#])', r'\\\1', raw).replace('@', '&#64;')


def link(label, url):
    if urlsplit(url).scheme not in ('https', 'http'):
        raise ValueError(url)
    return f'[{text(label)}](<{url}>)'


def wiki(name, label=None):
    return link(label or name, WIKI + quote(name, safe=''))


def read_public():
    raw = (ROOT/'guides.html').read_text('utf8').split('const rows=', 1)[1]
    rows, _ = json.JSONDecoder().raw_decode(raw)
    features = []
    for file in sorted((ROOT/'data/portal').glob('local-*.js')):
        match = re.fullmatch(r'register\("local",(\d+),(.+)\);', file.read_text('utf8').strip())
        if not match or int(match[1]) != len(features):
            raise ValueError(file)
        features.extend(json.loads(match[2]))
    if not rows or not features or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Incomplete public catalogues')
    return rows, features


def steps(lines):
    result = []
    for i, line in enumerate(lines, 1):
        line = line.removeprefix(f'{i}. ')
        result.append(f'{i}. '+ '  \n   '.join(text(p) for p in line.splitlines() if p.strip()))
    return '\n'.join(result)


def guide_url(key):
    return SITE+'guides.html?id='+quote(key, safe='')


def article(r, names):
    routes = r.get('walkthroughs', [])
    out = [link('完整条目与配图', guide_url(r['id']))+' · '+text(r['en'])]
    if r.get('iroCoverage')=='reference':
        out.extend(['**国际服社区资料** · iRO Wiki',text(r['iroNote'])])
        sections=[text(s['title']) for s in r.get('facts',{}).get('sections',[])[:12]]
        if sections:
            out.extend(['## 原文目录节选',' · '.join(sections)])
    if r.get('iroUnavailable'):
        out.append('> iRO Wiki 标注国际服未开放。以下国际服记录仅供查阅。')
    if r.get('review'):
        out.append('> '+text(r['review']))
    for c in r.get('facts',{}).get('monsterCorrections',[]):
        target=link(c['name']+' #'+c['id'],SITE+'lookup.html#monsters='+c['id'])
        out.append('本服对照 · '+target+' · '+text(c['note'])+'（iRO Wiki 原链接 #'+c['sourceId']+'）')
    if r['id']=='iro.link.Rebirth_Walkthrough':
        out.append('转生缺钱时先看 '+wiki(names['points'], '赚钱攻略 · 挣 P 点与兑换 Zeny')+'。')
    for w in sorted(routes, key=lambda w: not w['source'].startswith('本服流程')):
        out.extend(['## '+text(w['title']), '**'+text(w['source'])+'**'])
        if r.get('iroCoverage')=='partial' and w.get('community'):
            out.append('> 国际服资料尚不完整。请按所在服务器核对。')
        out.append(text(w['requires']))
        n = w.get('summarySteps', len(w['steps']))
        out.append(steps(w['steps'][:n]))
        if n < len(w['steps']):
            out.extend(['<details><summary>展开英文原文分段</summary>',
                        steps(w['steps'][n:]), '</details>'])
        refs = []
        if w.get('official'):
            refs.append(link('官方公告', w['official']))
        if w.get('community'):
            refs.append(link('历史玩家视频' if w.get('targets') else '社区来源', w['community']))
        if w.get('origin'):
            refs.append(link('流程出处', guide_url(w['origin'])))
        refs.extend(link('魔物 #'+k, url) for k, url in w.get('targets', {}).items())
        refs.extend(link('Divine Pride · '+k, url) for k, url in w.get('evidence', {}).items())
        if refs:
            out.append(' · '.join(refs))
    if r.get('steps'):
        out.append('## '+text(r['source']+' · '+r['region']))
        out.append(text(r.get('requiresZh') or r.get('requires','')))
        if r.get('inputLabels'):
            out.append('单次材料　'+'、'.join(f'{text(zh)} #{num} ×{count}'
                                            for num,count,zh,en in r['inputLabels']))
        out.append(steps(r['steps']))
    refs = [link(r['source'], r['url'])]
    if r.get('reading'):
        refs.append(link('中英对照、修订历史与 GFDL 许可', SITE+r['reading']['path']))
    for key in ('relatedRoute','iroRoute'):
        if r.get(key) in names:
            refs.append(wiki(names[r[key]], '关联攻略'))
    out.append(' · '.join(refs))
    return out


def feature(row):
    _, _, name, _, _, fields, href, _ = row
    out = ['**随缘仙境本服** · '+text(fields['来源'])]
    if href == 'eggs.html':
        out.append(link('打开精灵蛋图鉴', SITE+href))
    for label, value in fields.items():
        if not value or label=='来源':
            continue
        if label=='步骤':
            out.extend(['## 操作步骤', steps(value)])
        elif isinstance(value, list):
            out.extend(['## '+text(label), '\n'.join('- '+text(x) for x in value)])
        else:
            out.append('**'+text(label)+'**　'+text(value))
    out.append(link('查看本服条目', SITE+'index.html?group=local&q='+quote(name)))
    return out


def generate():
    rows, features = read_public()
    names, pages = {}, {}
    groups = defaultdict(list)
    used = set()

    def reserve(key, title):
        name = re.sub(r'[^a-zA-Z0-9\u3400-\u9fff]+','-', title).strip('-')
        if not name or name.casefold() in used:
            name += '-'+re.sub('[^a-zA-Z0-9]+','-',key).strip('-')
        if not name or name.casefold() in used or len(name.encode())>215:
            raise ValueError((title,key))
        used.add(name.casefold())
        names[key] = name

    def add(name, lines):
        if name in pages:
            raise ValueError(name)
        pages[name] = '\n\n'.join([MARK, *filter(None,lines)])+'\n'

    def category(group):
        return '目录-'+group.replace(' ', '-')

    def nav(group):
        return wiki('Home','百科首页')+'　/　'+wiki(category(group),group)

    for i,row in enumerate(features):
        key = 'points' if row[3]=='0206' else 'feature-'+str(i)
        if row[6] == 'eggs.html':
            key = 'eggs'
        reserve(key, row[2])
        groups[FEATURES].append((wiki(names[key],row[2]), text(row[5]['来源'])))
        add(names[key], [nav(FEATURES), *feature(row)])
    for chapter in episode_timeline.chronology()['chapters']:
        code = chapter['code']
        title = code+' · '+chapter['title']
        reserve(code, title)
        groups['EP 章节'].append((wiki(names[code],title), chapter['events'][0]['date']))
        timeline = []
        for event in chapter['events']:
            refs = ' · '.join(link(label,url) for label,url in event['sources'])
            timeline.append('- '+text(event['date']+' · '+event['label']+' · '+event['era'])+' · '+refs)
        related = ' · '.join(link(label,guide_url(key)) for label,key in chapter['guides'])
        add(names[code], [nav('EP 章节'), text(chapter['story']), '## 韩服更新时间',
                          '\n'.join(timeline), text(chapter.get('note','')),
                          '## '+text(chapter['focus']), text(chapter['local']),
                          '本服收录 · '+text(chapter['package'])+'，开放情况以本服公告为准。',
                          related,link('查看完整时间线',SITE+'episodes.html#'+code)])
    episode = next(r['episode'] for r in rows if r['id']==episode_timeline.OVERVIEW)
    titles = {}
    for r in rows:
        routes = r.get('walkthroughs', [])
        server = next((w for w in routes if w['source'].startswith('本服流程')), None)
        title = r['zh']
        if routes and (title==r['en'] or r.get('iroCoverage')=='partial'):
            title = (server or routes[0])['title'].removeprefix('国际服')
        titles[r['id']] = title
        if routes or r.get('steps') or r.get('iroCoverage')=='reference':
            reserve(r['id'], title)
    for r in rows:
        key, group = r['id'], r['category']
        if key == episode_timeline.OVERVIEW:
            continue
        title = titles[key]
        if key in names:
            add(names[key], [nav(group), *article(r, names)])
            target = wiki(names[key],title)
        else:
            related = r.get('relatedRoute') or r.get('iroRoute')
            target = link(title, guide_url(key))
            if related in names:
                target += ' · '+wiki(names[related], '关联攻略')
            if r.get('reading'):
                target += ' · '+link('中英对照', SITE+r['reading']['path'])
        labels = []
        for w in r.get('walkthroughs', []):
            labels.append(w['source'].split(' · ')[0])
        label = ' / '.join(dict.fromkeys(labels)) or r['source']
        if r.get('iroUnavailable'):
            label += '（国际服未开放）'
        if r.get('iroCoverage')=='partial':
            label += '（国际服待核实）'
        groups[group].append((target, text(label)))

    ordered_groups = [g for g in FIRST_GROUPS if g in groups]
    ordered_groups.extend(g for g in groups if g not in FIRST_GROUPS)
    directory = []
    for group in ordered_groups:
        entries = groups[group]
        base = category(group)
        directory.append('| '+wiki(base,group)+' | '+str(len(entries))+' |')
        parts = [entries[i:i+BATCH] for i in range(0,len(entries),BATCH)]
        indexes = [base]+[base+'-'+str(n) for n in range(2,len(parts)+1)]
        for n,part in enumerate(parts):
            pagination = ' · '.join(str(j+1) if n==j else wiki(name,str(j+1))
                                    for j,name in enumerate(indexes)) if len(parts)>1 else ''
            label = '韩服首发日期' if group=='EP 章节' else '来源'
            table = ['| 条目 | '+label+' |','| --- | --- |']
            table.extend('| '+target+' | '+label+' |' for target,label in part)
            intro = ''
            if group=='EP 章节':
                src = 'https://raw.githubusercontent.com/Casual-Ragnarok/casual-ro-wiki/main/'+episode['banner']
                intro = (f'![EPISODE: RAGNAROK]({src})\n\n'+link('完整时间线', SITE+'episodes.html')
                         +' · '+link('iRO 章节总览与跳过券', SITE+episode['reading'])
                         +' · '+link('横幅出处 · iRO Wiki', episode['credit']))
            add(indexes[n], [wiki('Home','百科首页')+f'　/　{text(group)} · 共 {len(entries)} 条',
                             intro, pagination, '\n'.join(table), pagination])
    start = [wiki(names['points'],'赚钱与转生筹款'),wiki(names['iro.link.Rebirth_Walkthrough'],'转生流程'),
             wiki(names['iro.link.WoE_Coin_Daily_Quests'],'公会币日常'),wiki(names['eggs'],'精灵蛋图鉴')]
    tools = [link('在线百科', SITE),link('攻略搜索', SITE+'guides.html'),
             link('道具获取途径',SITE+'lookup.html'),link('世界地图',SITE+'index.html?group=maps')]
    add('Home', ['# 随缘仙境 · 冒险者百科','　·　'.join(tools),'## 常用攻略','　·　'.join(start),
                 '本服玩家请优先看「本服流程」。国际服社区资料、官方资料和开发服脚本分别标注来源。',
                 '## 分类查阅', '分步攻略和配方可在 Wiki 阅览。技能资料、原文和地图链接会打开在线百科。',
                 '\n'.join(['| 分类 | 条目数 |','| --- | ---: |',*directory])])
    add('_Sidebar', ['**'+wiki('Home','随缘仙境百科')+'**',
                     '\n'.join('- '+wiki(category(g),g) for g in ordered_groups),
                     '---','\n'.join('- '+x for x in tools)])
    add('_Footer', ['随缘仙境 · '+wiki('Home','攻略目录')+' · '+link('在线查询',SITE)+
                    ' · '+link('反馈与纠错','https://github.com/Casual-Ragnarok/casual-ro-wiki/issues')])
    if len(pages)!=len(names)+sum((len(v)+BATCH-1)//BATCH for v in groups.values())+3:
        raise ValueError('Page count mismatch')
    encoded = {quote(name,safe="") for name in pages}
    for name,body in pages.items():
        for target in re.findall(re.escape(WIKI)+r'([^>]+)>',body):
            if target not in encoded:
                raise ValueError((name,target))
    print(len(rows),'entries,',sum(len(r.get('walkthroughs',[])) for r in rows),
          'walkthroughs,',len(features),'features,',len(pages),'Markdown files')
    return pages


def sync(dest):
    pages = generate()
    dest.mkdir(parents=True,exist_ok=True)
    existing = {}
    for path in dest.iterdir():
        if path.is_symlink():
            raise ValueError('Unexpected link '+path.name)
        if path.suffix.lower() == '.md' and path.is_file():
            existing[path.stem] = path.read_text('utf8')
    for name in pages.keys() & existing.keys():
        if not existing[name].startswith(MARK):
            raise ValueError('Refusing to overwrite a hand-written page: '+name)
    for name, content in pages.items():
        if existing.get(name)!=content:
            (dest/(name+'.md')).write_text(content,encoding='utf8',newline='\n')
    for name in existing.keys()-pages.keys():
        if existing[name].startswith(MARK):
            (dest/(name+'.md')).unlink()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path,help='Dedicated GitHub Wiki checkout or preview directory')
    args=parser.parse_args()
    sync(args.output)
