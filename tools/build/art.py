import struct,zlib,re,json,io
from pathlib import Path
from PIL import Image
files={}
def index(f):
 h=f.open('rb')
 h.seek(30);h.seek(46+struct.unpack('<I',h.read(4))[0])
 n,m=struct.unpack('<II',h.read(8))
 b=zlib.decompress(h.read(n));i=0
 while i<len(b):
  j=b.index(0,i)
  name=b[i:j].lower().replace(b'/',b'\\')
  n,_,size,flag,pos=struct.unpack_from('<IIIBI',b,j+1);i=j+18
  if name.endswith((b'.bmp',b'.spr',b'.act',b'.jpg',b'.png')) and flag==1:
   files[name]=(h,pos+46,n)
def read(k):
 h,pos,n=files[k];h.seek(pos);return zlib.decompress(h.read(n))

import sys
from collections import defaultdict
root=Path(__file__).resolve().parents[2]
out=root/'assets/wiki'
out.mkdir(exist_ok=True)
client,patch,server=map(Path,sys.argv[1:])
for archive in ['data.grf','rdata.grf']:index(client/archive)
ids=defaultdict(set)
for path in (root/'data/portal').glob('*.js'):
 rows=json.loads(path.read_text('utf8').split(',',2)[2].rsplit(');',1)[0])
 for group,src,title,key,hint,fields,*_ in rows:
  if key:ids[group].add(str(key))
  if group=='maps':ids[group].add(title)
  if group=='npcs':ids['maps'].add(fields['地图'])
ui='data\\texture\\유저인터페이스\\'.encode('cp949')
def bitmap(folder,name):
 k=ui+folder+b'\\'+name.lower()+b'.bmp'
 if k not in files:return
 im=Image.open(io.BytesIO(read(k))).convert('RGBA')
 if im:
  from PIL import ImageChops
  diff=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,(255,0,255)))
  r,g,b=diff.split()
  im.putalpha(ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda v:255 if v else 0))
  if folder!=b'map':im=im.crop(im.getbbox())
 return im
manifest=defaultdict(dict)
def sheet(group,images,size):
 page=None
 for i,(name,im) in enumerate(images):
  if i%100==0:
   page=Image.new('RGBA',(size*10,size*10))
  im.thumbnail((size-2,size-2),Image.Resampling.LANCZOS)
  page.paste(im,(i%10*size+(size-im.width)//2,i//10%10*size+(size-im.height)//2))
  manifest[group][name]=i
  if i%100==99:page.save(out/f'{group}{i//100}.webp',lossless=True,method=1)
 if page and i%100!=99:page.save(out/f'{group}{i//100}.webp',lossless=True,method=1)
def items(folder):
 seen={}
 for key in sorted(ids['items']):
  name=names.get(key)
  if not name:continue
  if name in seen:
   manifest[folder][key]=seen[name];continue
  im=bitmap(folder.encode(),name)
  if im:
   seen[name]=len(seen)
   yield key,im
sys.path.insert(0,str(root/'tools/import'))
from item_descriptions import pools,read_pool
def resources(patch):
 seen=set()
 for f in pools(patch):
  if not f.exists():continue
  for key,_,__,block in read_pool(f,seen):
   m=re.search(r'\bidentifiedResourceName\s*=\s*"([^"]+)"',block)
   if m:yield str(key),m[1].encode('gbk')
names=dict(resources(patch))
for folder,size in [('item',28),('collection',84)]:
 sheet(folder,items(folder),size)
 print(folder,len(manifest[folder]),flush=True)

def frames(k):
 b=read(k)
 if b[:2]!=b'SP' or b[3]!=2:return []
 count=struct.unpack_from('<H',b,4)[0];offset=8
 pal=b[-1024:]
 result=[]
 for idx in range(min(count,16)):
  w,h=struct.unpack_from('<HH',b,offset);offset+=4
  if not w*h or w*h>4000000:break
  if b[2]>=1:
   n=struct.unpack_from('<H',b,offset)[0];offset+=2
   raw=re.sub(b'\x00(.)',lambda m:bytes(max(1,m[1][0])),b[offset:offset+n],flags=re.S);offset+=n
  else:raw=b[offset:offset+w*h];offset+=w*h
  if len(raw)!=w*h:break
  im=Image.frombytes('P',(w,h),raw)
  im.putpalette(b''.join(pal[i:i+3] for i in range(0,1024,4)))
  im.info['transparency']=0
  result.append(im.convert('RGBA'))
 if not result:return []
 act=k[:-3]+b'act'
 if act not in files:return result[:1]
 a=read(act)
 if a[3]!=2 or a[2] not in (3,4,5):return result[:1]
 n=struct.unpack_from('<I',a,16)[0];i=20;poses=[]
 for _ in range(min(n,12)):
  layers=struct.unpack_from('<I',a,i+32)[0];i+=36
  if layers!=1:return result[:1]
  x,y,j,flip=struct.unpack_from('<iiii',a,i)
  if j<0 or j>=len(result):return result[:1]
  im=result[j]
  poses.append((x-im.width//2,y-im.height//2,im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im))
  i+={3:32,4:36,5:44}[a[2]]+4
  i+=4+16*struct.unpack_from('<I',a,i)[0]
 if not poses:return result[:1]
 left=min(x for x,y,f in poses);top=min(y for x,y,f in poses)
 w=max(x+f.width for x,y,f in poses)-left;h=max(y+f.height for x,y,f in poses)-top
 if w*h>1000000:return result[:1]
 output=[]
 for x,y,f in poses:
  im=Image.new('RGBA',(w,h));im.paste(f,(x-left,y-top))
  output.append(im)
 return output
info=patch/'data/luafiles514/lua files/datainfo'
codes={s.decode():i.decode() for s,i in re.findall(rb'JT_(\w+)\s*=\s*(\d+)',(info/'npcidentity.lub').read_bytes())}
looks={codes[s.decode()]:v.lower() for s,v in re.findall(rb'jobtbl.JT_(\w+)\]\s*=\s*"([^"]+)"',(info/'jobname.lub').read_bytes()) if s.decode() in codes}
actors={}
for r in map(json.loads,(root/'database/rathena/npc.jsonl').read_text('utf8').splitlines()):
 if not r['map'] or not r['x'] or r['name'].startswith('#') or r['kind'].startswith('warp'):continue
 actors.setdefault(r['file'],{})[(r['map'],str(r['x']),str(r['y']),r['name'])]=r
npcs={}
for path,points in actors.items():
 f=server/path
 if not f.is_file():continue
 for line in f.read_text('utf8',errors='replace').splitlines():
  parts=re.split(r'\t+',line.strip())
  if len(parts)<4:continue
  key=(*parts[0].split(',')[:3],parts[2])
  if key not in points:continue
  code=parts[3].split(',')[0].strip()
  v=code if code.isdigit() else codes.get(code)
  if v and v not in ('45','111'):npcs['|'.join(key)]=v
for group,keys in [('mobs',ids['mobs']),('npc',set(npcs.values()))]:
 for key in sorted(keys):
  if key not in looks:continue
  k=b'data\\sprite\\'+(b'npc' if group=='npc' else '몬스터'.encode('cp949'))+b'\\'+looks[key]+b'.spr'
  if k not in files:continue
  try:seq=frames(k)
  except (struct.error,ValueError,IndexError):continue
  if not seq:continue
  for im in seq:im.thumbnail((152,152),Image.Resampling.LANCZOS)
  seq[0].save(out/f'{group}{key}.webp',save_all=True,append_images=seq[1:],duration=175,loop=0,lossless=True,method=1)
  manifest[group][key]=1
 print(group,len(manifest[group]),flush=True)
manifest['actors']={k:v for k,v in npcs.items() if v in manifest['npc']}
dims={}
for folder in ['db','db/re']:
 b=(server/folder/'map_cache.dat').read_bytes();i=8
 while i<len(b):
  m,x,y,n=struct.unpack_from('<12sHHI',b,i);i+=20+n
  dims[m.split(b'\0')[0].decode('ascii','ignore')]=[x,y]
for name in sorted(ids['maps']):
 if not re.fullmatch(r'[\w@-]+',name):continue
 im=bitmap(b'map',name.lower().encode())
 if im:
  if name in dims:
   x,y=dims[name];scale=min(im.width/x,im.height/y)
   w,h=round(x*scale),round(y*scale)
   if im.width-w>2 or im.height-h>2:
    dx,dy=(im.width-w)//2,(im.height-h)//2
    box=im.getbbox()
    if box and box[0]>=dx-2 and box[1]>=dy-2 and box[2]<=dx+w+2 and box[3]<=dy+h+2:
     im=im.crop((dx,dy,dx+w,dy+h))
  im.thumbnail((300,300));im.save(out/f'map-{name}.webp',quality=85)
  manifest['maps'][name]=dims.get(name,[])
print('maps',len(manifest['maps']),'actors',len(manifest['actors']))
(out/'index.js').write_text('globalThis.wikiArt='+json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+';\n','utf8',newline='\n')
