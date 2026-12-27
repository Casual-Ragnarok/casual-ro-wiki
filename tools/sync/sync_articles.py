"""Expand from live iRO directory links. Publish only verified, bilingual records."""
from urllib.parse import urlsplit,unquote
from urllib.robotparser import RobotFileParser
from sync_iro import BeautifulSoup,ROOT,OUT as FACTS,save,read,parse,requests,hashlib,time,re
from sync_iro_text import extract,OUT
import argparse

BASE='https://irowiki.org/wiki/'
INDEX=ROOT/'sources/iro-expanded.json'
QUEUE=ROOT/'sources/iro-frontier.json'
ROOTS=('Quests Main_Page Quest_Table Access_Quests Daily_Quest Classes Quest_Skills Instances '
       'Category:Quests Category:Instances Category:Skills Category:Classes').split()
def article_slug(href):
    u=urlsplit(href)
    if u.netloc or u.scheme or not u.path.startswith('/wiki/') or u.query:return
    key=unquote(u.path[6:]).replace(' ','_')
    if not key or key.startswith(('.','/')) or '..' in key or re.search(r'[?#\\\x00-\x1f]',key):return
    # Colons within page titles (e.g. event subtitles) are not namespaces.
    if ':' in key and not (key.startswith('Guide:') or ':_' in key):return
    if re.match('(?i)^(talk|file|image|user|special|category|template|help|mediawiki|module|project|irowiki|iro_wiki|user_talk|template_talk|guide_talk):',key):return
    return key

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--limit',type=int,default=40)
    cli.add_argument('--categories',type=int,default=0)
    cli.add_argument('--scan',action='store_true')
    cli.add_argument('--from-pages',nargs='+',default=[],metavar='SLUG',
                     help='Collect article links from known Wiki pages, without crawling their children.')
    args=cli.parse_args()
    orig=read('sources/iro-links.json')
    extra=read(INDEX) if INDEX.exists() else {}
    todo=read(QUEUE) if QUEUE.exists() else dict(pages={},categories=[],scanned=[])
    pages=todo['pages']
    parents=list(dict.fromkeys(args.from_pages))
    for parent in parents:
        if parent not in orig and parent not in extra:
            cli.error('Unknown source page: '+parent)
    s=requests.Session()
    ua='CasualROWikiReference'
    s.headers['User-Agent']=ua+'/1.0 (private offline reference)'
    bot=s.get('https://irowiki.org/robots.txt',timeout=15)
    bot.raise_for_status()
    if 'search=yes' not in bot.text:raise RuntimeError('Review indexing rules')
    rules=RobotFileParser()
    rules.parse(bot.text.splitlines())
    last=0
    def get(url):
        nonlocal last
        if not url.startswith(BASE) or not rules.can_fetch(ua,url):raise ValueError('outside index scope')
        if (ROOT/'.pause-sync').exists():raise SystemExit('paused')
        time.sleep(max(0,1.4-(time.monotonic()-last)))
        last=time.monotonic()
        for delay in (0,8,25):
            if delay:time.sleep(delay)
            if (ROOT/'.pause-sync').exists():raise SystemExit('paused')
            last=time.monotonic()
            r=s.get(url,timeout=18,allow_redirects=False)
            if r.status_code in (403,429,503):raise SystemExit('paused '+str(r.status_code))
            if r.status_code not in (502,504,520,521,522,523,524,525):break
            print('upstream',r.status_code,url,flush=True)
        if r.status_code!=200:raise ValueError(r.status_code)
        return r.content.decode('utf8')
    def collect(doc,parent,selector,category=False):
        for tag in doc.select(selector):
            href=tag['href'].split('#')[0]
            key=article_slug(href)
            if not key:
                if category and href.startswith('/wiki/Category:') and '?' not in href:
                    sub=href[6:]
                    if sub not in todo['categories'] and sub not in ROOTS:todo['categories'].append(sub)
                continue
            if key in orig or key in extra or key in ('Talk','Guide'):continue
            info=pages.setdefault(key,dict(url=BASE+href[6:],refs=[]))
            if parent not in info['refs']:info['refs'].append(parent)
    def scan(parent):
        try:
            source=extra[parent]['url'] if parent in extra else BASE+parent
            doc=BeautifulSoup(get(source),'html.parser')
            collect(doc,parent,'#mw-content-text a[href^="/wiki/"]',True)
            if parent not in todo['scanned']:todo['scanned'].append(parent)
            print('index',parent,len(pages),flush=True)
            save(QUEUE,todo)
        except (requests.RequestException,ValueError) as err:print('skip index',parent,str(err)[:60],flush=True)
    if args.scan:
        for parent in ROOTS:scan(parent)
    for parent in parents:
        if not args.scan or parent not in ROOTS:scan(parent)
    for parent in [k for k in todo['categories'] if k not in todo['scanned']][:args.categories]:
        scan(parent)
    focus='Potion_Creation Prepare_Potion Create_Deadly_Poison Aqua_Benedicta Item_Appraisal Acid_Terror Acid_Bomb Alchemy Change_Material Resistance_Potions Pharmacy Vending Discount'.split()
    def rank(k):
        if k in focus:return focus.index(k)-len(focus)
        if 'Gilded_Galapagos' in k or k=='Guide:Beginner_Tips':return 0
        if 'Quest' in k or 'Job_Change' in k:return 1
        return 2
    failures=0
    for key in sorted(list(pages),key=rank)[:args.limit]:
        info=pages[key]
        url=info['url']
        try:
            if article_slug(url[len('https://irowiki.org'):])!=key:raise ValueError('wrong slug')
            html=get(url)
            a=extract(html,url)
            f=parse(html,url)
            if f['revision']!=a['revision']:raise ValueError('revision mismatch')
            filename=hashlib.sha256(url.encode()).hexdigest()[:24]+'.json'
            save(FACTS/filename,f)
            save(OUT/filename,a)
            extra[key]=dict(url=url,refs=info['refs'],revision=a['revision'],indexed=f['fetched'][:10])
            save(INDEX,extra)
            del pages[key]
            save(QUEUE,todo)
            print('article',key,len(a['blocks']),flush=True)
            failures=0
        except (requests.RequestException,ValueError) as err:
            print('skip',key,str(err)[:60],flush=True)
            pages[key]=pages.pop(key)
            save(QUEUE,todo)
            failures+=1
            if failures>=3:raise SystemExit('paused after three failed articles')
if __name__=='__main__':main()
