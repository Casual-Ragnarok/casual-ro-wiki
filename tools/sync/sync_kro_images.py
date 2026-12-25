"""Preserve linked Korean job guide images byte for byte in source order."""
from sync_iro import ROOT,read,time,requests,re
def run():
    session=requests.Session()
    session.headers['User-Agent']='CasualROWikiReference/1.0 (private offline search)'
    pages=read('sources/kro-images.json')
    last=0
    for job,images in pages.items():
        if not job.isdecimal():raise ValueError(job)
        for img in images:
            if (ROOT/'.pause-kro').exists():return
            src=img.get('src','')
            if not src:continue
            if not re.fullmatch(r'https://imgc1\.gnjoy\.com/games/ro1/[\w/.-]+\.(?:jpg|gif|png)',src,re.I) or '..' in src:
                raise ValueError(src)
            dest=ROOT/'assets/kro'/job/src.rsplit('/',1)[1]
            if dest.is_file():continue
            time.sleep(max(0,1.1-(time.monotonic()-last)))
            last=time.monotonic()
            try:
                resp=session.get(src,timeout=18,allow_redirects=False)
                if resp.status_code in (429,403,503):raise SystemExit('paused '+str(resp.status_code))
                if resp.status_code!=200 or not resp.content.startswith((b'\xff\xd8\xff',b'\x89PNG\r\n\x1a\n',b'GIF8')):
                    print('missing',resp.status_code,src,flush=True);continue
                dest.parent.mkdir(parents=True,exist_ok=True)
                tmp=dest.with_suffix('.tmp')
                tmp.write_bytes(resp.content)
                tmp.replace(dest)
            except requests.RequestException as exc:print(str(exc)[:90])
if __name__=='__main__':run()
