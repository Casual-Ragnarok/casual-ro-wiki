from pathlib import Path
import zipfile,xml.etree.ElementTree as E
from wiki_index import ROOT, source, connect, closing, pack
from collections import defaultdict, Counter
import re, sys, json
server=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT.parent/'casualro-server'
root=server/'_cro/dlc/0101-zh-cn'
def rows(z,sheet,ss):
 for _,r in E.iterparse(z.open(sheet)):
  if not r.tag.endswith('}row'):continue
  d={}
  for c in r:
   t=c.findtext('{*}v')
   if c.get('t')=='s' and t:t=ss[int(t)]
   if c.get('t')=='inlineStr':t=''.join(c.itertext())
   if t:d[c.get('r').rstrip('0123456789')]=t.strip()
  yield d
  r.clear()
def strings(z):
 return [''.join(v.itertext()) for v in E.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []

def chinese(s):
 return bool(re.search('[一-龥]',s)) and not any(x in s for x in ['�','未翻译','未知物品','????'])
def norm(s):
 return re.sub(r'[\W_]+','',s.split('::')[0].split('#')[0]).casefold()
def visible(s):
 return s.replace('＃','#').split('#')[0].strip()
def table(p,key):
 result={}
 for line in p.read_text('utf-8-sig').splitlines():
  if line.startswith('  - Id: '): id_=line.split()[2]
  elif line.startswith('    '+key+': '):
   v=line.split(': ',1)[1].strip()
   if v.startswith('"'):
    try:v=json.JSONDecoder().raw_decode(v)[0]
    except ValueError:continue
   else:v=v.split(' #')[0].strip("'")
   result[id_]=v
 return result
def excel(prefix):
 path=sorted((root/'doc').glob(prefix+'*.xlsx'))[-1]
 with zipfile.ZipFile(path) as z:
  yield from rows(z,'xl/worksheets/sheet1.xml',strings(z))
mobs={r['A']:r for r in excel('mob') if 'A' in r}
npc=defaultdict(lambda:defaultdict(set))
for r in excel('NPC'):
 if r.get('B') not in ('cRO','iRO') or not r.get('C'):continue
 loc=(r.get('F'),r.get('D'),r.get('E'))
 npc[loc][r['B']].add(visible(r['C']))
data=defaultdict(dict)
counts=Counter()
for group,tables,col,base in [('items',['item_db_equip','item_db_etc','item_db_usable'],'Name','AegisName'),('mobs',['mob_db'],'JapaneseName','AegisName'),('skills',['skill_db'],'Description','Name'),('quests',['quest_db'],'Title','Title')]:
 for t in tables:
  zh=table(root/'db/re'/(t+'.yml'),col)
  original=table(server/'db/re'/(t+'.yml'),base)
  for row in source(t):
   id_=str(row['Id'])
   v=''
   if group=='mobs':
    r=mobs.get(id_,{})
    if r.get('B')==row.get(base):
     v=next((r[k] for k in ('D','F') if chinese(r.get(k,''))),'')
   origin='Excel'
   if not v and original.get(id_) and norm(original[id_])==norm(row.get(base,'')):
    v=zh.get(id_,'')
    origin='db'
   if chinese(v):
    data[group][id_]=v
    counts[group,origin]+=1
def key(name,m,x,y):
 return f'{m},{x},{y},{name}'
with closing(connect()) as c:
 for (file,) in c.execute("select distinct file from npc where map!='' order by file"):
  path=root/file
  local=defaultdict(set)
  if path.is_file() and path.resolve().is_relative_to(root.resolve()):
   for line in path.read_text('utf-8-sig').splitlines():
    parts=line.split('\t')
    if len(parts)<3:continue
    location=parts[0].split(',')
    if len(location)!=4:continue
    display,_,internal=parts[2].partition('::')
    if chinese(visible(display)):
     local[tuple(location[:3])].add((visible(display),internal))
  for name,m,x,y in c.execute("select name,map,x,y from npc where file=? and map!='' and x>0 and y>0 and name not like '#%'",(file,)):
   loc=m,str(x),str(y)
   e=npc[loc];v='';origin='Excel'
   if len(e['cRO'])==1 and len(e['iRO'])==1 and norm(name)==norm(next(iter(e['iRO']))):
    v=next(iter(e['cRO']))
   if not chinese(v):
    origin='npc'
    choices={n for n,k in local[loc] if (k and k==name.split('::')[-1]) or (not k and '::' not in name and len(local[loc])==1 and '#' not in name)}
    if len(choices)==1:v=choices.pop()
   if chinese(v):
    data['npcs'][key(name,m,x,y)]=v
    counts['npcs',origin]+=1
instance=server/'db/re/instance_db.yml'
table_names=table(instance,'Name')
for key,v in table(instance,'DisplayName').items():
 if chinese(v):data['instances'][table_names[key].replace('_',' ').casefold()]=v
# Use the optional bilingual job workbook first. Conflicting gender labels
# are not collapsed, and fall back to the server's matching message id.
jobs=defaultdict(set)
if len(sys.argv)>2:
 with zipfile.ZipFile(sys.argv[2]) as z:
  for r in rows(z,'xl/worksheets/sheet1.xml',strings(z)):
   if not r.get('A','').isdigit():continue
   en,zh=[re.sub(r'\s*\[[^]]+\]#?$','',r.get(col,'')).strip('# ') for col in ('B','C')]
   if en.isascii() and chinese(zh):jobs[en.casefold()].add(zh)
def messages(base):
 return dict(re.findall(r'(?m)^(\d+):\s*([^\r\n]+)',(base/'conf/msg_conf/map_msg.conf').read_text('utf-8-sig')))
zh=messages(root)
for k,name in messages(server).items():
 if not (550<=int(k)<=654 or 680<=int(k)<=699 or 800<=int(k)<=819):continue
 key=name.strip().casefold()
 if not re.fullmatch('[a-z ]+',key):continue
 if len(jobs[key])==1:data['jobs'][key]=next(iter(jobs[key]))
 elif chinese(zh.get(k,'')):data['jobs'][key]=zh[k].strip()
out=ROOT/'sources/zh-CN'
out.mkdir(exist_ok=True)
for kind,values in data.items():
 (out/(kind+'.json')).write_text(json.dumps(values,ensure_ascii=False,indent=1,sort_keys=True)+'\n','utf8',newline='\n')
print(counts)
