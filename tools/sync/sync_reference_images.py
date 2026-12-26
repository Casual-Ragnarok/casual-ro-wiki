"""Cache only inline images already referenced by the selected local guides."""
import sys
from urllib.parse import unquote
from sync_iro import INSTANCES,ROOT,OUT,read,save,requests,urlparse,hashlib,time,re
from PIL import Image
from io import BytesIO
from urllib.robotparser import RobotFileParser
import acquisition

def run():
    s=requests.Session()
    ua='CasualROWikiReference'
    s.headers['User-Agent']=ua+'/1.0 (private offline reference)'
    rules={}
    for host in ('irowiki.org','db.irowiki.org'):
        r=s.get('https://'+host+'/robots.txt',timeout=12)
        r.raise_for_status()
        if 'search=yes' not in r.text:raise RuntimeError(host)
        rules[host]=RobotFileParser()
        rules[host].parse(r.text.splitlines())
    # The static host currently returns a placeholder PNG even for robots.txt.
    host='static.divine-pride.net'
    r=s.get('https://'+host+'/robots.txt',timeout=10)
    r.raise_for_status()
    placeholder=r.content
    rules[host]=RobotFileParser()
    rules[host].parse([] if placeholder.startswith(b'\x89PNG') else r.text.splitlines())
    dest=ROOT/'assets/iro'
    dest.mkdir(parents=True,exist_ok=True)
    manifest=ROOT/'sources/iro-local.json'
    saved=read(manifest) if manifest.exists() else {}
    queue={}
    extra=read('content/community/iro/zh-CN/walkthroughs.json')
    if '--career' in sys.argv:
        from sync_career_links import PARENTS
        extra={k for k,refs in read('sources/iro-links.json').items() if set(refs).intersection(PARENTS)}
        extra.update(read('sources/iro-careers.json'))
    fieldwork='--dungeons' in sys.argv
    if fieldwork:
        extra={r['id'][9:] for r in read('data/catalog.json') if r['category'] in ('准入相关','副本相关')}
    for p in sorted(OUT.glob('*.json')):
        row=read(p)
        if unquote(row['url'].split('/')[-1]) not in extra and (fieldwork or '--routes' in sys.argv or '--career' in sys.argv or row['url'].split('/')[-1] not in INSTANCES and not re.search('Skill_Quest|Job_Change|Rebirth|Reborn|Eden_Group|Leveling|Transcend',row['url'])):continue
        acquisition.media(row)
        for i in row.get('images',[]):
            if i.get('local'):continue
            if fieldwork:
                if i.get('itemIcon'):continue
                priority=0 if any(t in row['url'] for t in ['Entrance','Bios','Wandering','Orc','Heart_Hunter','Mora','Guardian','Thanatos','Culvert','Kamidal','Malangdo','Dimensional_Travel','New_World','Eclage','Port_Malaya']) else 1
            else:priority=0 if 'Skill_Quest' in row['url'] else 1
            queue.setdefault(i['src'],(priority,i))
    print('pending',len(queue),flush=True)
    last=0
    for ix,(src,(_,img)) in enumerate(sorted(queue.items(),key=lambda x:x[1][0])):
        if (ROOT/'.pause-iro-images').exists():break
        urls=[img.get('original',src),src]
        # Keep failed community URLs and identify same-ID illustrations explicitly.
        match=re.fullmatch(r'https://db[.]irowiki[.]org/image/(monster|card)/([0-9]+)[.]png',src)
        if match:
            folder='mobs/png' if match[1]=='monster' else 'items/collection'
            urls.append(f'https://{host}/images/{folder}/{match[2]}.png')
        for u in dict.fromkeys(urls):
            a=urlparse(u)
            if a.netloc==host and not re.fullmatch(r'/images/(items/(item|collection)|mobs/png)/[0-9]+[.]png',a.path):continue
            if a.scheme!='https' or a.netloc not in rules or (a.netloc!=host and not a.path.startswith(('/images/db/','/w/images/','/image/'))) or not rules[a.netloc].can_fetch(ua,u):continue
            try:
                time.sleep(max(0,0.65-(time.monotonic()-last)))
                last=time.monotonic()
                res=s.get(u,timeout=8,allow_redirects=False)
                if res.status_code in (403,429):print('paused',res.status_code,flush=True);return
                res.raise_for_status()
                data=res.content
                if data==placeholder:continue
                with Image.open(BytesIO(data)) as pic:
                    ext={'JPEG':'jpg','PNG':'png','GIF':'gif','WEBP':'webp'}[pic.format]
                    pic.verify()
                name=hashlib.sha256(data).hexdigest()+'.'+ext
                path=dest/name
                if not path.exists():path.write_bytes(data)
                saved[src]=dict(local='assets/iro/'+name,local_source=u)
                if match and a.netloc==host:saved[src]['diagram']='原图失效，按相同编号采用 Divine Pride 配图。'
                save(manifest,saved)
                break
            except (KeyError,OSError,ValueError,requests.RequestException) as e:
                print('skip',u,str(e)[:55],flush=True)
        if ix%20==0:print('processed',ix+1,'saved',len(saved),flush=True)
    print('saved',len(saved),flush=True)

if __name__=='__main__':run()
