"""Check local guide source files and explicit map positions against the development DLC."""
from pathlib import Path
import json
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
server = Path(sys.argv[1])
dlc = server/'_cro/dlc'
points = json.loads((ROOT/'content/casualro/points.json').read_text('utf8'))
for path, digest in points['reviewed'].items():
    script = (server/path).read_text('utf-8-sig')
    if hashlib.sha256(script.encode()).hexdigest() != digest:
        raise SystemExit('请重新核对转生筹款攻略和脚本 ' + path)
rows = json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
routes = [w for row in rows for w in row.get('walkthroughs',[])
          if w['source'].startswith(('本服流程','rAthena 复兴版'))]
coordinates = re.compile(r'(?<![a-zA-Z0-9_@-])([a-z0-9_@-]{2,20})\s+(\d+)[,，](\d+)')
declarations = re.compile(r'(?m)^([a-zA-Z0-9_@-]+),(\d+),(\d+),\d+\s+[^ \t\n]+\t')
destinations = re.compile(r'["\x27]?([a-z0-9_@-]+)["\x27]?\s*,\s*(\d+)\s*,\s*(\d+)')
assigned = re.compile(r'\.@map\$\s*=\s*"([a-z0-9_@-]+)";\s*\.@x\s*=\s*(\d+);\s*\.@y\s*=\s*(\d+);')
def triples(pattern, text):
    return {(k,int(x),int(y)) for k,x,y in pattern.findall(text)}
placed, referenced = set(),set()
for folder in ('0101-zh-cn','0201-episodes/EPs/ep20','0203-maps','0204-job','0205-merchants'):
    for path in (dlc/folder/'npc').rglob('*.txt'):
        script = path.read_text(encoding='utf-8-sig')
        script = re.sub(r'/\*.*?\*/','',script,flags=re.S)
        script = re.sub(r'(?m)^\s*//.*','',script)
        placed.update(triples(declarations,script))
        referenced.update(triples(destinations,script))
        if 'warp .@map$, .@x, .@y;' in script:
            referenced.update(triples(assigned,script))

errors=[]
direct=other=0
for w in routes:
    folder='0204-job' if w['source'].endswith('0204') else '0101-zh-cn'
    for f in [w['file'],*w.get('relatedFiles',[]),w.get('instance')]:
        if f and not ((server if f.startswith('_cro/dlc/') else dlc/folder)/f).is_file():
            errors.append((w['title'],f))
    for point in sorted(triples(coordinates,' '.join([w.get('requires',''),*w['steps']]))):
        if point in placed:direct+=1
        elif point in referenced:other+=1
        else:errors.append((w['title'],point))
print(len(routes),'routes,',direct,'placements,',other,'other script references')
if errors:raise SystemExit(str(errors))
