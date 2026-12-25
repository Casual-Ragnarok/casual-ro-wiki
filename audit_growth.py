"""Inspect only configured static NPC declarations. Never copy server data into upstream facts."""
from pathlib import Path
from collections import defaultdict
import re,sys
from import_npc import clean,header

def locations(root,sweep=False):
    active={}
    seen=set()
    enabled=set(re.findall(r'^#define\s+CASUALRO_DLC_(\d{4})\s+true\b',(root/'src/custom/casual.hpp').read_text('utf8'),re.M))
    def load(f):
        if f in seen:return
        seen.add(f)
        for raw in (root/f).read_text('utf-8-sig').splitlines():
            m=re.match(r'\s*//\s*(import|npc)-dlc:\s*(\d{4})\s*,\s*(\S+)',raw)
            if m:
                if m[2] not in enabled:continue
                op,path=m[1],m[3]
            else:
                off=re.search(r'//\s*dlc-off:\s*(\d{4})',raw)
                if off and off[1] in enabled:continue
                m=re.match(r'\s*(npc|delnpc|import):\s*(\S+)',raw.split('//')[0])
                if not m:continue
                op,path=m.groups()
            if op=='delnpc':
                if path=='all':active.clear()
                else:active.pop(path,None)
            elif op=='import' or path.endswith('.conf'):load(path)
            else:active[path]=1
    load('npc/re/scripts_main.conf')
    if sweep:load('_cro/local_records/development/npc_sweep.conf')
    cells=defaultdict(list)
    for f in active:
        for n,line in enumerate(clean((root/f).read_text('utf-8-sig',errors='strict')).splitlines(),1):
            h=header.match(line.strip())
            if not h:continue
            loc,kind,name,body=h.groups()
            parts=loc.split(',')
            if len(parts)<3 or not all(x.isdecimal() for x in parts[1:3]):continue
            cells[(parts[0],int(parts[1]),int(parts[2]))].append((name,body.split(',')[0],kind,f,n))
    return cells


def check(root,sweep=False):
    import json
    approved=json.loads(Path(__file__).with_name('growth_overlaps.json').read_text('utf8'))
    conflicts=[]
    for point,rows in locations(root,sweep).items():
        if len(rows)<2 or not any(re.search(r'/jobs/|/quests/(skills|eden)/',r[3]) for r in rows):continue
        key=','.join(map(str,point))
        if approved.get(key,{}).get('actors')!=signatures(rows):
            conflicts.append((key,signatures(rows)))
    if conflicts:raise ValueError(('待核对同坐标 NPC，暂不更新索引',conflicts))
    print('Growth NPC overlap check passed')

def signatures(rows):
    return sorted([name,body,kind,f] for name,body,kind,f,n in rows)

if __name__=='__main__':check(Path(sys.argv[1]),'--sweep' in sys.argv)
