"""Download public iRO Wiki reference facts only, sequentially and resumably."""
import sys,re,time,json,hashlib
from datetime import datetime,timezone
from urllib.parse import urlparse,urljoin
from wiki import ROOT,read
sys.path.insert(0,str(ROOT/'.deps'))
from bs4 import BeautifulSoup
import requests
from instance_pages import INSTANCES
OUT=ROOT/'database/pages'
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    tmp.replace(path)
def clean(s):
    return ' '.join(s.replace('Paste Ingame','').split())
def parse(html,url):
    rev=re.search(r'"wgRevisionId":(\d+)',html)
    doc=BeautifulSoup(html,'html.parser')
    body=doc.select_one('#mw-content-text .mw-parser-output')
    if not body or not rev or not int(rev[1]):raise ValueError('missing revision/content')
    for n in body.select('.navbox,.mw-editsection,.naviCopied,script,style'):n.decompose()
    images=[];section=''
    for el in body.select('h2,h3,h4,img'):
        if el.name!='img':
            section=clean(el.get_text(' ',strip=True))[:120]
            continue
        src=el.get('src','')
        if not src or src.startswith('data:'):continue
        src=urljoin(url,src)
        parent=el.find_parent('a',href=True)
        target=urljoin(url,parent['href']) if parent else ''
        fig=el.find_parent('figure')
        cap=fig.find('figcaption') if fig else None
        img=dict(src=src,alt=el.get('alt',''),section=section,caption=clean(cap.get_text(' ',strip=True)) if cap else '',link=target,variants=el.get('srcset',''))
        if src.startswith('https://irowiki.org/w/images/thumb/'):
            img['original']=src.replace('/images/thumb/','/images/').rsplit('/',1)[0]
        images.append(img)
    relations=[]
    fields=[]
    for idx,table in enumerate(body.select('table.infobox'),1):
        group=''; values=[]
        for tr in table.select('tr'):
            h=tr.select_one('th.skill-info-subheader')
            if h:group=clean(h.get_text(' ',strip=True))
            cells=tr.find_all(['td','th'],recursive=False)
            if len(cells)!=2:continue
            key,value=[clean(c.get_text(' ',strip=True)) for c in cells]
            if group in ('Requirements','Rewards') and key.startswith('Item'):
                items={}
                for link in cells[1].select('a[href]'):
                    hit=re.search(r'//db\.irowiki\.org/db/item-info/(\d+)',link['href'])
                    if hit:items[hit[1]]=clean(link.get_text(' ',strip=True))
                if items:relations.append(dict(table=idx,group=group,key=key.rstrip(':'),items=items,condition=value))
            if 0<len(key)<65 and 0<len(value)<=400 and value.lower() not in ('none','n/a','-'):
                values.append([group,key.rstrip(':'),value])
        if values:fields.append(values)
    coords=[]
    for n in body.select('[data-map][data-x][data-y]'):
        if not re.fullmatch('[a-zA-Z0-9_@-]+',n['data-map']) or not n['data-x'].isdigit() or not n['data-y'].isdigit():continue
        pos=[n['data-map'],int(n['data-x']),int(n['data-y'])]
        if pos not in coords:coords.append(pos)
    entities={}
    for a in body.select('a[href]'):
        m=re.search(r'//db\.irowiki\.org/db/(item|monster|mob|skill)-info/(\d+)',a['href'])
        name=clean(a.get_text(' ',strip=True))
        if m and 0<len(name)<85:entities.setdefault(m[1],{}).setdefault(m[2],name)
    sections=[]
    for h in body.select('h2,h3,h4'):
        title=clean(h.get_text(' ',strip=True))
        if title and title not in ('References','External Links','See Also'):
            sections.append(dict(title=title[:120],anchor=h.get('id','')))
    grids=[]
    grid_titles=[]
    if url.split('/')[-1] in ('Base_EXP_Chart','Element','Job_EXP_Chart','Experience'):
        for table in body.select('table'):
            if table.select_one('table'):continue
            rows=[[clean(td.get_text(' ',strip=True))[:90] for td in tr.find_all(['th','td'],recursive=False)] for tr in table.select('tr')]
            if len(rows)>2 and any(re.search(r'\d',v) for row in rows for v in row):
                h=table.find_previous(['h2','h3','h4'])
                caption=table.find('caption')
                title=clean(caption.get_text(' ',strip=True)) if caption else (clean(h.get_text(' ',strip=True)) if h else '')
                if title.casefold() in ('changelog','update history'):continue
                grids.append(rows)
                grid_titles.append(title or rows[0][0])
    topics=[]
    for a in body.select('a[href^="/wiki/"]'):
        page=a['href'][6:].split('#')[0]
        if page and ':' not in page and page not in topics:topics.append(page)
    steps=[]
    if url.split('/')[-1] in INSTANCES or re.search('Skill_Quest|Job_Change|Rebirth|Reborn|Eden_Group|Leveling|Transcend',url):
        for li in body.select('ol > li,ul > li,p'):
            talk=clean(li.get_text(' ',strip=True)).startswith('Talk to ')
            if li.name=='li' and li.parent.name=='ul' and not talk:continue
            heading_node=li.find_previous(['h2','h3','h4'])
            quest_paragraph=(url.split('/')[-1] in INSTANCES and heading_node and
                (heading_node.get('id')=='Quest' or heading_node.find(id='Quest')) and not li.find_parent(['li','table']) and bool(li.get_text(strip=True)))
            if li.name=='p' and not talk and not quest_paragraph and (li.find_parent('li') or not re.match(r'^\d+[.)]',li.get_text(' ',strip=True))):continue
            section=li.find_previous(['h2','h3','h4'])
            heading=clean(section.get_text(' ',strip=True)) if section else ''
            markers=[[x['data-map'],x['data-x'],x['data-y']] for x in li.select('[data-map][data-x][data-y]') if (x.find_parent(['li','p']) is li or (li.name=='li' and x.find_parent('li') is li))]
            refs=[urljoin(url,x['href']) for x in li.select('a[href]') if (x.find_parent(['li','p']) is li or (li.name=='li' and x.find_parent('li') is li)) and x['href'].startswith('/wiki/')]
            pictures=[urljoin(url,x['src']) for x in li.select('img[src]') if (x.find_parent(['li','p']) is li or (li.name=='li' and x.find_parent('li') is li)) and not x['src'].startswith('data:')]
            steps.append(dict(section=heading,order=len(steps)+1,coordinates=markers,links=refs,images=pictures))
    return dict(sections=sections,grids=grids,grid_titles=grid_titles,topics=topics,**({'step_index':steps} if steps else {}),images=images,relations=relations,url=url,revision=int(rev[1]),fetched=datetime.now(timezone.utc).isoformat(timespec='seconds'),fields=fields,coordinates=coords,entities=entities)
def sync(limit,refresh,skills=False):
    s=requests.Session()
    s.headers['User-Agent']='CasualROWikiReference/1.0 (private offline search)'
    robot=s.get('https://irowiki.org/robots.txt',timeout=15)
    robot.raise_for_status()
    rules=[];active=False
    for line in robot.text.splitlines():
        key,_,value=line.partition(':');value=value.strip()
        if key.lower()=='user-agent':active=value.lower() in ('*','casualrowikireference')
        if active and key.lower()=='disallow' and value:rules.append(value)
    if 'search=yes' not in robot.text:raise RuntimeError('Review current indexing rules')
    links=[r for r in read('data/catalog.json') if r['id'].startswith('iro.link.')]
    if '--growth' in sys.argv:links=[r for r in links if re.search('Job_Change|Rebirth|Reborn|Eden_Group|Leveling|Transcend',r['url'])]
    if '--gaps' in sys.argv:links=[r for r in links if 'facts' not in r or r['url'].endswith(('/Experience','/Job_EXP_Chart'))]
    if '--tables' in sys.argv:links=[r for r in links if r['url'].split('/')[-1] in ('Base_EXP_Chart','Element','Job_EXP_Chart','Experience')]
    if '--instances' in sys.argv:links=[r for r in links if r['url'].split('/')[-1] in INSTANCES]
    if '--missing-steps' in sys.argv:
        done={read(p)['url'] for p in OUT.glob('*.json') if read(p).get('step_index')}
        links=[r for r in links if r['url'] not in done]
    if skills:links=[r for r in links if "Skill_Quest" in r["url"]]
    links.sort(key=lambda r:('Job_Change' not in r['url'],'Skill_Quest' not in r['url'],'Quest' not in r['url'],'Instances' not in r['refs']))
    attempted=failed=0
    last=0
    for row in links:
        if (ROOT/'.pause-sync').exists():break
        url=row['url'];u=urlparse(url)
        if u.netloc!='irowiki.org' or u.scheme!='https' or not u.path.startswith('/wiki/') or any(u.path.startswith(p) for p in rules):continue
        path=OUT/(hashlib.sha256(url.encode()).hexdigest()[:24]+'.json')
        if path.exists() and not refresh and "images" in read(path):continue
        if attempted>=limit:break
        attempted+=1
        time.sleep(max(0,1.1-(time.monotonic()-last)))
        last=time.monotonic()
        try:
            res=s.get(url,timeout=15,allow_redirects=False)
            if res.status_code in (403,429,503):
                print('paused',url,res.status_code,flush=True);break
            if res.status_code in (301,302,404,410):
                print('unavailable',res.status_code,url,flush=True)
                failed=0
                continue
            if res.status_code!=200:raise ValueError(res.status_code)
            facts=parse(res.content.decode('utf8'),url)
            if path.exists():
                previous=read(path)
                if previous.get('images') and previous['images']!=facts['images']:
                    old=ROOT/'sources/image-history'/path.stem
                    digest=hashlib.sha256(json.dumps(previous['images']).encode()).hexdigest()[:16]
                    save(old/(str(previous['revision'])+'-'+digest+'.json'),{k:previous[k] for k in ('revision','url','fetched','images')})
            save(path,facts)
            failed=0
            if attempted==1 or attempted%25==0:print(attempted,url,flush=True)
        except (requests.RequestException,ValueError) as e:
            failed+=1;print('skip',url,str(e)[:90],flush=True)
            if failed>=3:break
if __name__=='__main__':
    sync(int(sys.argv[1]) if len(sys.argv)>1 else 800,'--refresh' in sys.argv,'--skills' in sys.argv)
