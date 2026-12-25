"""Index static evidence from the upstream Renewal import chain without running scripts."""
from import_ra import REV,ROOT
import json,io,re,subprocess,sys,tarfile
from collections import Counter
LEX=re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/',re.S)
def clean(text):
    return LEX.sub(lambda m:m[0] if m[0].startswith('"') else '\n'*m[0].count('\n'),text)
header=re.compile(r'^([^\t ]+)\t+(script|function|shop|cashshop|itemshop|pointshop|marketshop|warp2?|duplicate\([^)]+\))\t+([^\t]+)\t+(.+)$',re.I)
commands=re.compile(r'\b(getitem2?|delitem|countitem|checkquest|isbegin_quest|setquest|completequest|erasequest|changequest|warp|getexp|callshop|openshop)\b\s*\(?\s*([^;\n)]*)',re.I)
def parse(text,file):
    npc=None
    for n,raw in enumerate(clean(text).splitlines(),1):
        line=raw.strip()
        h=header.match(line)
        if h:
            loc,kind,name,body=h.groups()
            kind=kind.lower() if not kind.startswith('duplicate') else kind
            where=loc.split(',')
            npc=dict(file=file,line=n,name=name.strip(),kind=kind,map='',x=None,y=None,events=[])
            if len(where)>=3 and all(t.isdecimal() for t in where[1:3]):
                npc.update(map=where[0],x=int(where[1]),y=int(where[2]))
            shop_vars={}
            skill_arrays={}
            yield npc
            parts=[t.strip() for t in body.split(',')]
            if kind.endswith('shop'):
                for slot in parts[1:]:
                    if re.fullmatch(r'\d+:-?\d+(?::-?\d+)?',slot):
                        i,price,*qty=slot.split(':')
                        if int(i):npc['events'].append(['stock',i,price,n,qty])
                    elif ':' in slot:npc['events'].append(['dynamic','stock',slot[:80],n,[]])
                continue
            if kind in ('warp','warp2') and len(parts)>=5:
                npc['events'].append(['portal',parts[2],','.join(parts[3:5]),n,[]])
                continue
            line=body
        if not npc or npc['kind'].endswith('shop') or npc['kind'].startswith('warp'):continue
        scrub=LEX.sub(lambda m:' '*len(m[0]),line)
        if '/quests/skills/' in file:
            arr=re.match(r'^setarray\s+(\.@\w+)\[0\],([\d, ]+);',line)
            if arr:skill_arrays[arr[1]]=arr[2].split(',')
            grant_array=re.match(r'^skill\s+(\.@\w+)\[\.\@\w+\],(\d+),(?:SKILL_PERM|0);',line)
            if grant_array:
                for sid in skill_arrays.get(grant_array[1],[]):
                    npc['events'].append(['skill_choice',sid.strip(),grant_array[2],n,[]])
            if re.match(r'^(?:else\s+)?if\s*\(',line):
                for k,op,lv in re.findall(r'\b(JobLevel|BaseLevel)\s*(>=|<=|>|<|==)\s*(\d+)',line):
                    npc['events'].append(['level_check',k,op+lv,n,[]])
            grant=re.match(r'^skill\s+"(\w+)"\s*,\s*(\d+)\s*,\s*SKILL_PERM\s*;',line,re.I)
            if grant:npc['events'].append(['learn_skill',grant[1],grant[2],n,[]])
        assignment=re.match(r'^\s*(\.@\w+\$)\s*=\s*"([\w@# .:-]+)"\s*;',line)
        if assignment:shop_vars.setdefault(assignment[1],set()).add(assignment[2])
        for match in commands.finditer(scrub):
            op=match[1].lower()
            args=line[match.start(2):match.end(2)].strip().split(',')
            a=args[0].strip()
            b=args[1].strip() if len(args)>1 else ''
            if op in ('warp','callshop','openshop'):
                arg=line[match.end(1):].lstrip(' (')
                m=re.match(r'"([\w@# .:-]+)"\s*(?=[,;)])',arg)
                if not m:
                    if op in ('callshop','openshop'):
                        prefix=re.match(r'"([\w@# .:-]+)"\s*\+',arg)
                        var=re.match(r'(\.@\w+\$)\s*[,;)]',arg)
                        if var:
                            for candidate in sorted(shop_vars.get(var[1],())):
                                npc['events'].append(['shop_candidate',candidate,'',n,[]])
                        if prefix:npc['events'].append(['shop_prefix',prefix[1],'',n,[]])
                    continue
                a=m[1]
                if op=='warp':
                    coords=re.match(r',\s*(\d+)\s*,\s*(\d+)\s*[,;)]',arg[m.end():])
                    b=','.join(coords.groups()) if coords else ''
            elif not a.isdecimal():
                npc['events'].append(['dynamic',op,'',n,[]])
                continue
            npc['events'].append([op,a,b if b.isdecimal() or op=='warp' else '',n,[]])
def main(repo):
    from pathlib import Path
    root=Path(repo)
    if (root/'src/custom/casual.hpp').is_file():
        from audit_growth import check
        check(root,(root/'_cro/local_records/development/npc_sweep.conf').is_file())
    archive=subprocess.check_output(['git','-C',repo,'archive',REV,'npc'])
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        files={p.name:tar.extractfile(p).read() for p in tar if p.isfile() and p.name.endswith(('.txt','.conf'))}
    seen=set();rows=[];missing=[];decoded=[];counts=Counter()
    def visit(path):
        if path in seen or path=='npc/scripts_custom.conf':return
        seen.add(path)
        if path not in files:missing.append(path);return
        try:text=files[path].decode('utf-8-sig')
        except UnicodeError:decoded.append(path);text=files[path].decode('utf-8-sig','backslashreplace')
        if path.endswith('.conf'):
            for child in re.findall(r'(?m)^\s*(?:npc|import):\s*([^\s]+)',clean(text)):visit(child)
        else:
            rows.extend(parse(text,path))
    visit('npc/re/scripts_main.conf')
    refs={}
    for r in rows:
        for key in (r['name'],r['name'].split('::')[-1]):refs.setdefault(key,[]).append(r)
    for r in rows:
        if r['kind'].startswith('duplicate('):
            ref=refs.get(r['kind'][10:-1],[])
            if len(ref)==1 and ref[0]['kind'].endswith('shop'):
                r['base']=ref[0]['file'];r['kind']=ref[0]['kind'];r['events']=ref[0]['events']
        counts.update(e[0] for e in r['events'])
    path=ROOT/'npc.jsonl'
    with path.open('w',encoding='utf8',newline='\n') as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    report=dict(revision=REV,entry='npc/re/scripts_main.conf',excluded=['npc/scripts_custom.conf'],visited=len(seen),missing=missing,mixed_bytes=decoded,headers=len(rows),events=counts)
    (ROOT/'npc-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(str(report)[:800])
if __name__=='__main__':main(sys.argv[1])
