"""Resumable, local-only iRO text reference. Never interpret markup as executable HTML."""
import hashlib
import re
import sys
import time
from urllib.parse import urlparse
from wiki import ROOT, read
from sync_iro import BeautifulSoup, requests, save, clean

OUT = ROOT/'database/iro-text'
EXTRA = 'Rebirth_Walkthrough Snowysnow_Quest Rebirth Super_Novice_Expansion_Quest Airship_Ticket_Quest How_the_Airship_Works_Quest Eden_Group Eden_Group_Leveling_Quests'.split()


def extract(html, url):
    source_url=url
    doc = BeautifulSoup(html, 'html.parser')
    notice = doc.select_one('#footer-info-copyright')
    if not notice or 'GNU Free Documentation License 1.3 or later' not in notice.get_text():
        raise ValueError('review license')
    rev = re.search(r'"wgRevisionId":([1-9]\d*)', html)
    body = doc.select_one('#mw-content-text .mw-parser-output')
    if not rev or not body:
        raise ValueError('missing revision/content')
    for tag in body.select('.navbox,.mw-editsection,.naviCopied,script,style,.toc,.mw-cite-backlink'):
        tag.decompose()
    for br in body.select('br'):
        br.replace_with(' / ')
    for img in body.select('img'):
        img.replace_with(' '+img.get('alt','')+' ' if img.get('alt') and not img.find_parent('a') else '')
    blocks = []
    # Walk in document order. Split only at block boundaries, keeping nested lists and tables.
    def walk(node, kind='p'):
        buf = []
        def flush():
            value = clean(''.join(buf))
            if value:
                blocks.append([kind, value])
            buf.clear()
        for t in node.children:
            if t.name is None:
                if type(t).__name__ == 'NavigableString':
                    buf.append(str(t))
            elif t.name == 'tr':
                flush()
                cells = [clean(c.get_text(' ', strip=True)) for c in t.find_all(['td','th'], recursive=False)]
                if any(cells):
                    blocks.append(['tr',' | '.join(cells)])
            elif t.name in ('h1','h2','h3','h4','h5','h6','li','p','dl','dt','dd','pre','blockquote','figcaption','ol','ul','table','section','div','figure','tbody','thead','tfoot'):
                flush()
                walk(t, t.name)
            else:
                buf.append(t.get_text())
        flush()
    walk(body)
    # MediaWiki redirects can land on a category with an empty article body.
    members=doc.select('#mw-pages .mw-category-group li a[href^="/wiki/"]')
    if not blocks and members:
        if doc.select_one('#mw-pages a[href*="pagefrom="]'):
            raise ValueError('paginated category requires review')
        blocks=[['li',clean(a.get_text())] for a in members]
        url=doc.select_one('link[rel="canonical"]')['href']
    if not blocks:
        raise ValueError('empty')
    return dict(url=source_url, revision=int(rev[1]), history=url+'?action=history',
                license='GFDL-1.3-or-later', author='iRO Wiki contributors', blocks=blocks)


def sync(limit):
    session = requests.Session()
    session.headers['User-Agent'] = 'CasualROWikiReference/1.0 (private offline search)'
    bot = session.get('https://irowiki.org/robots.txt', timeout=15)
    bot.raise_for_status()
    if 'search=yes' not in bot.text:
        raise RuntimeError('Review indexing rules')
    from urllib.robotparser import RobotFileParser
    robots = RobotFileParser()
    robots.parse(bot.text.splitlines())
    rows = [r for r in read('data/catalog.json') if r['source']=='iRO Wiki']
    def priority(r):
        page = r['id'][9:]
        if page in EXTRA:
            return (0 if EXTRA.index(page)<2 else 2, EXTRA.index(page))
        return (1 if 'Job_Change' in page else 3 if 'Skill_Quest' in page else 4 if 'Quest' in page else 5, page)
    last = count = failures = 0
    for row in sorted(rows,key=priority):
        if (ROOT/'.pause-sync').exists() or count >= limit:
            break
        url = row['url']
        u = urlparse(url)
        if u.netloc!='irowiki.org' or u.scheme!='https' or not u.path.startswith('/wiki/') or not robots.can_fetch('CasualROWikiReference',url):
            continue
        path = OUT/(hashlib.sha256(url.encode()).hexdigest()[:24]+'.json')
        if path.exists() and '--refresh' not in sys.argv:
            continue
        time.sleep(max(0,1.2-(time.monotonic()-last)))
        last = time.monotonic()
        count += 1
        try:
            res = session.get(url,timeout=15,allow_redirects=False)
            if res.status_code in (403,429,503):
                print('paused',url,res.status_code,flush=True)
                break
            if res.status_code!=200:
                raise ValueError(res.status_code)
            html=res.content.decode('utf8')
            article = extract(html,url)
            if not row.get('facts'):
                from sync_iro import parse,OUT as FACTS
                save(FACTS/path.name,parse(html,url))
            save(path,article)
            print(count,url,article['revision'],len(article['blocks']),flush=True)
            failures = 0
        except (requests.RequestException,ValueError) as e:
            failures += 1
            print('skip',url,str(e)[:80],flush=True)
            if failures>=3:
                break


if __name__ == '__main__':
    sync(int(sys.argv[1]) if len(sys.argv)>1 else 44)
