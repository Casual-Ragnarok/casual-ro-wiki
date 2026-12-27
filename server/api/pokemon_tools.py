"""Read-only DLC 0307 content. Positions describe scripts, not a live spawn feed."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT/'data/pokemon.js'
DB = ROOT/'data/dlc.sqlite'
SOURCE = 'CasualRO DLC 0307 脚本配置，非在线状态。annual 为每年活动首日（月-日），按服务器本地日期从当天零点起连续开放 durationDays 个自然日，eventMap 为活动地点。栖息地按地图等级，stats 为数据库基准。'


def index_pokemon(c):
    raw = CATALOG.read_text('utf8').strip()
    if not raw.startswith('globalThis.wikiPokemon=') or not raw.endswith(';'):
        raise ValueError('请重新导入宝可梦世界')
    data = json.loads(raw.split('=',1)[1][:-1])
    c.execute('create table pokemon(group_id text,id text,name text,terms text,body text,primary key(group_id,id))')
    c.execute('create table poke_links(group_id text,id text,relation text,target text,key text,note text)')
    for group,rows in data.items():
        for key,record in rows.items():
            links = record.pop('links')
            text = ' '.join([key]+[str(v) for k,v in record.items() if k not in ('stats','properties')])
            for rel,target,ref,note in links:
                if ref not in data[target]:
                    raise ValueError((group,key,rel,ref))
                if target=='maps':
                    text += ' '+ref+' '+data[target][ref]['name']
                c.execute('insert into poke_links values (?,?,?,?,?,?)',(group,key,rel,target,ref,note))
            c.execute('insert into pokemon values (?,?,?,?,?)',
                      (group,key,record['name'],text.casefold(),json.dumps(record,ensure_ascii=False)))
    c.execute('create index poke_by_origin on poke_links(group_id,id)')
    c.execute('create index poke_by_dest on poke_links(target,key)')


def pokemon_search(query:str='',group:str='all',map_name:str='',limit:int=3,offset:int=0,
                   relation:str='',link_offset:int=0):
    """宝可梦世界按名称、编号查 mobs 形态、items 道具、npcs 服务、maps 地图或 base 通用掉落。map_name 填次元地图代码。relations 列出可查关系，relation 可指定栖息地、进化为、购买地点、掉落等。world=0 为原世界入口，1 为次元。"""
    if group not in ('all','items','mobs','npcs','maps','base') or len(query)>80 or len(map_name)>40 or len(relation)>24:
        raise ValueError('无效的宝可梦查询')
    where,args = ['1'],[]
    if group!='all':
        where.append('p.group_id=?')
        args.append(group)
    term = query.casefold().strip().lstrip('#')
    for word in term.split():
        where.append('p.id=?' if word.isdigit() else 'instr(p.terms,?)>0')
        args.append(word)
    if map_name:
        where.append("""((p.group_id='maps' and p.id=?) or exists
            (select 1 from poke_links l where l.group_id=p.group_id and l.id=p.id
             and target='maps' and key=? and relation in ('栖息地','所在地图','活动地点')))""")
        args.extend([map_name,map_name])
    sql = ' from pokemon p where '+' and '.join(where)
    size,start,cursor = min(6,max(1,limit)),max(0,offset),max(0,link_offset)
    rows = []
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as c:
        total = c.execute('select count(*)'+sql,args).fetchone()[0]
        order = ' order by p.id=? desc,p.name=? desc,cast(p.id as integer),p.id limit ? offset ?'
        for kind,key,body in c.execute('select group_id,id,body'+sql+order,args+[term,query,size,start]):
            r = dict(group=kind,id=key,**json.loads(body))
            if kind=='mobs':
                r['world']=1
            counts = dict(c.execute('select relation,count(*) from poke_links where group_id=? and id=? group by relation',(kind,key)))
            r['relations'] = counts
            length = counts.get(relation,0) if relation else sum(counts.values())
            links = c.execute("""select l.relation,l.target,l.key,t.name,l.note
                from poke_links l join pokemon t on t.group_id=l.target and t.id=l.key
                where l.group_id=? and l.id=? and (?='' or l.relation=?) order by l.rowid limit 10 offset ?""",
                (kind,key,relation,relation,cursor))
            r['links'] = [dict(relation=rel,group=g,id=i,name=name,note=note) for rel,g,i,name,note in links]
            if length>cursor+10:
                r['next_link_offset'] = cursor+10
            rows.append(r)
    return dict(source=SOURCE,total=total,rows=rows,next_offset=start+size if start+size<total else None)

