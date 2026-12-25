"""Read public database facts for listed items, their vendors and guide monsters."""
from sync_iro import ROOT,read,save,time,datetime,timezone,BeautifulSoup,requests,re
from urllib.robotparser import RobotFileParser
BASE='https://db.irowiki.org/'
AGENT='CasualROWikiReference'
def txt(el):
    return ' '.join(el.get_text(' ',strip=True).split())
def links(el,kind):
    return el.find_all('a',href=re.compile('^/db/'+kind+r'-info/[\w@.-]+/$'))
def ident(a):
    return a['href'].split('/')[-2]
def parse(doc,kind,key):
    if "wasn't found in our database" in txt(doc):raise ValueError('not in database')
    name=txt(doc.select('table')[2 if kind=='item' else 1])
    if not name or len(name)>110:raise ValueError('unexpected title')
    if kind=='monster':
        drops=[];special=[]
        for a in doc.select('td.dropItem a[href^="/db/item-info/"]'):
            value=txt(a.parent.find_next_sibling('td',class_='dropRate'))
            section=txt(a.find_previous(class_='smTitle'))
            if ident(a)=='0':continue
            if section=='Drops':drops.append([ident(a),txt(a),value])
            else:special.append([ident(a),txt(a),value,section])
        maps=[]
        for cell in doc.select('td.mapInfo'):
            a=links(cell,'map')[0]
            maps.append([ident(a),txt(a),*[txt(i) for i in cell.select('td.mapSpawns')]])
        match=re.search(r'\bLevel (\d+)\b',txt(doc))
        return dict(name=name,level=int(match[1]) if match else None,drops=drops,maps=maps,special=special)
    if kind=='shop':
        stock=[]
        for a in links(doc,'item'):
            prices=[txt(c) for c in a.parent.find_next_siblings('td')]
            if prices and ' Z' in prices[0]:stock.append([ident(a),txt(a),*prices])
        if not stock:raise ValueError('no stock')
        return dict(name=name,stock=stock,locations=[[ident(a),txt(a.parent)] for a in links(doc,'map')])
    quests=[];group=''
    for tr in doc.select('table.bgLtTable tr'):
        h=tr.select_one('td.bgSmTitle')
        if h:group=txt(h)
        for a in tr.select('td a[href*="irowiki.org/wiki/"]'):
            if group in ('Requirement','Reward') and a.parent.name=='td':
                amount=a.parent.find_next_sibling('td')
                if amount:quests.append([group,txt(a),txt(amount),a['href']])
    return dict(name=name,shops=[ident(a) for a in links(doc,'shop')],monsters=[ident(a) for a in links(doc,'monster')],quests=quests)
def run(recheck=False):
    session=requests.Session()
    session.headers['User-Agent']=AGENT+'/1.0 (private offline search)'
    resp=session.get(BASE+'robots.txt',timeout=12)
    resp.raise_for_status()
    robots=RobotFileParser()
    robots.parse(resp.text.splitlines())
    if 'search=yes' not in resp.text:raise RuntimeError('review rules')
    last=0;count=0
    def fetch(kind,key):
        nonlocal last,count
        if (ROOT/'.pause-db').exists():raise SystemExit
        if not re.fullmatch(r'[\w@-]+',key):raise ValueError(key)
        path=ROOT/'database/iro'/kind/(key+'.json')
        if path.exists() and not recheck:return read(path)
        url=BASE+'db/'+kind+'-info/'+key+'/'
        if not robots.can_fetch(AGENT,url):raise RuntimeError('disallowed')
        time.sleep(max(0,1.1-(time.monotonic()-last)))
        last=time.monotonic()
        try:
            r=session.get(url,timeout=16,allow_redirects=False)
            if r.status_code in (403,429,503):raise SystemExit('paused '+str(r.status_code))
            if r.status_code!=200:raise ValueError(r.status_code)
            row=parse(BeautifulSoup(r.content,'html.parser'),kind,key)
            row.update(url=url,fetched=datetime.now(timezone.utc).isoformat(timespec='seconds'))
            save(path,row)
            count+=1
            if count==1 or count%50==0:print(count,kind,key,row['name'],flush=True)
            return row
        except (ValueError,AttributeError,IndexError,requests.RequestException) as e:
            print('skip',url,str(e)[:90],flush=True)
            return {}
    if recheck:
        for key in read('sources/recheck-monsters.json'):
            path=ROOT/'database/iro/monster'/(key+'.json')
            if path.exists() and 'special' not in read(path):fetch('monster',key)
        return
    seed=read('sources/db-seeds.json')
    monsters={};shops={}
    for key in dict.fromkeys(seed):
        item=fetch('item',key)
        for shop in item.get('shops',[]):shops[shop]=1
        for mob in item.get('monsters',[]):monsters[mob]=1
        if key in ('929','952'):
            for mob in item.get('monsters',[]):fetch('monster',mob)
        if key=='713':fetch('shop','alde_tool')
    for shop in shops:fetch('shop',shop)
    for row in read('data/catalog.json'):
        for mob in row.get('facts',{}).get('entities',{}).get('monster',{}):monsters[mob]=1
    for mob in monsters:fetch('monster',mob)
if __name__=='__main__':
    import sys
    run('--recheck' in sys.argv)
