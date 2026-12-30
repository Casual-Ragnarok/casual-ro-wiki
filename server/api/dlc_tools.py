"""Local development snapshot. Independent of the official/community guide index."""
from contextlib import closing
from pathlib import Path
import sqlite3,json,os
from pokemon_tools import index_pokemon
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'database/casualro-dlc.json'
DB=ROOT/'data/dlc.sqlite'

def feature_guides():
    configured = []
    for name in ('pokemon', 'pokemon-eggs', 'points', 'gear-achievements', 'fishing'):
        guide = json.loads((ROOT/f'content/casualro/{name}.json').read_text('utf8'))
        guide.pop('reviewed', None)
        if name=='pokemon-eggs':
            eggs=json.loads((ROOT/'data/pokemon_eggs.js').read_text('utf8').split('=',1)[1].strip().removesuffix(';'))
            guide['coverage']=f"{len({dex for _,dex,_ in eggs.values()})} 种宝可梦，共 {len(eggs):,} 颗精灵蛋。"
        configured.append(guide)
    return configured + json.loads(SOURCE.read_text('utf8'))['guides']


def build_catalog():
    data=json.loads(SOURCE.read_text(encoding='utf8'))
    import episode_timeline
    data['guides']=feature_guides()
    data['guides'].extend(episode_timeline.guides())
    DB.parent.mkdir(exist_ok=True)
    temp=DB.with_suffix('.sqlite.building')
    temp.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(temp)) as c:
            c.execute('create table metadata(snapshot text)')
            c.execute('insert into metadata values (?)',(data['snapshot'],))
            c.execute('create table dlc(view text,dlc text, status text, terms text, body text)')
            for view in ('packages','scripts','guides','modules'):
                for r in data[view]:
                    body=json.dumps(r,ensure_ascii=False,separators=(',',':'))
                    words=' '.join(str(v) for k,v in r.items() if k not in ('sha256','status'))
                    c.execute('insert into dlc values (?,?,?,?,?)',(view,r['dlc'],r.get('status'),words.casefold(),body))
            c.execute('create index by_dlc on dlc(view,dlc,status)')
            index_pokemon(c)
            c.commit()
        os.replace(temp,DB)
    finally:
        temp.unlink(missing_ok=True)

def dlc_search(query:str='',view:str='packages',status:str='all',map_name:str='',offset:int=0,limit:int=8):
    """查询本服开发服启动快照。packages 列各包和覆盖率，modules 查独立子编号，scripts 查脚本、NPC、地图或未加载原因，guides 查已校对步骤。status 可用 all、loaded、formal、sweep、off、configured（仅脚本配置）。宝可梦详情查 pokemon_search。仅为加载证据，不能证明已通关。"""
    if view not in ('packages','scripts','guides','modules') or status not in ('all','loaded','formal','sweep','off','configured'):
        raise ValueError('无效的视图或加载状态')
    if len(query)>120 or len(map_name)>40:raise ValueError('查询过长')
    if map_name and view in ('packages','modules'):raise ValueError('按地图查询请用 scripts 或 guides')
    if not DB.exists():raise RuntimeError('请先执行 wiki.py build')
    args=[view]
    where='view=?'
    for w in query.casefold().split():
        key='dlc=?' if len(w)==4 and w.isdigit() else 'instr(terms,?)>0'
        where+=' and '+key
        args.append(w)
    if status=='loaded':where+=" and status in ('formal','sweep','mixed')"
    elif status!='all':
        if view in ('packages','modules') and status in ('formal','sweep'):
            where+=" and json_extract(body,'$."+status+"')>0"
        else:
            where+=' and status=?'
            args.append(status)
    if map_name:
        path='$.steps' if view=='guides' else '$.npcs'
        where+=" and exists(select 1 from json_each(body,?) where json_extract(value,'$.map')=?)"
        args.extend([path,map_name])
    start=max(0,offset)
    size=min(40 if view=='packages' else 10,max(1,limit))
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as c:
        snapshot=c.execute('select snapshot from metadata').fetchone()[0]
        total=c.execute('select count(*) from dlc where '+where,args).fetchone()[0]
        order='rowid'
        rank=[]
        if view=='guides' and query.strip():
            # Apply relevance before pagination so an incidental mention cannot
            # hide the requested guide from a caller asking for one result.
            c.create_function('fold',1,lambda value:(value or '').casefold())
            order="""case
                when fold(json_extract(body,'$.title'))=? then 0
                when exists(select 1 from json_each(body,'$.aliases') a where fold(a.value)=?) then 1
                when instr(fold(json_extract(body,'$.title')),?)>0 then 2
                else 3 end, rowid"""
            rank=[query.strip().casefold()]*3
        rows=[json.loads(x[0]) for x in c.execute('select body from dlc where '+where+' order by '+order+' limit ? offset ?',args+rank+[size,start])]
    if view=='scripts':
        for r in rows:
            npcs=r.pop('npcs',[])
            if map_name:npcs=[n for n in npcs if n['map']==map_name]
            npcs.sort(key=lambda n:query.casefold() not in str(n).casefold())
            r.update(npcs=npcs[:8],npc_count=len(npcs))
    return dict(source='CasualRO 开发服加载快照，configured 仅代表脚本配置' if view=='guides' else 'CasualRO 开发服加载快照',snapshot=snapshot,total=total,rows=rows,next_offset=start+size if start+size<total else None)
