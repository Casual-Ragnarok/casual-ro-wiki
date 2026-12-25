"""Save supported public location diagrams as-is. Leave other image references intact."""
from sync_iro import ROOT,read,requests,hashlib,time,re
from urllib.robotparser import RobotFileParser
def local(url):
    return 'assets/maps/'+hashlib.sha256(url.encode()).hexdigest()[:32]+'.png'
def run():
    folder=ROOT/'assets/maps'
    folder.mkdir(parents=True,exist_ok=True)
    session=requests.Session()
    ua='CasualROWikiReference'
    session.headers['User-Agent']=ua+'/1.0 (private offline search)'
    r=session.get('https://db.irowiki.org/robots.txt',timeout=12)
    r.raise_for_status()
    rules=RobotFileParser()
    rules.parse(r.text.splitlines())
    if 'search=yes' not in r.text:raise RuntimeError('review rules')
    last=0;done=set()
    while True:
        pages=[read(f) for f in (ROOT/'database/pages').glob('*.json')]
        todo=sorted({img['src'] for row in pages for img in row.get('images',[])
                     if re.fullmatch(r'https://db\.irowiki\.org/image/map/[\w@./-]+\.png',img['src']) and '..' not in img['src']}-done)
        if not todo:break
        for url in todo:
            done.add(url)
            if (ROOT/'.pause-maps').exists():return
            path=ROOT/local(url)
            if path.exists() or not rules.can_fetch(ua,url):continue
            time.sleep(max(0,1.5-(time.monotonic()-last)))
            last=time.monotonic()
            try:
                r=session.get(url,timeout=15,allow_redirects=False)
                if r.status_code in (403,429,503):raise SystemExit('paused '+str(r.status_code))
                if r.status_code!=200 or not r.content.startswith(b'\x89PNG\r\n\x1a\n') or not r.content.endswith(b'IEND\xaeB\x60\x82'):
                    print('not a png',r.status_code,url,flush=True);continue
                tmp=path.with_suffix('.tmp')
                tmp.write_bytes(r.content)
                tmp.replace(path)
                if len(done)==1 or len(done)%100==0:print(len(done),url,flush=True)
            except requests.RequestException as e:print(str(e)[:100])
if __name__=='__main__':run()
