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
            text = ' '.join([key]+[str(v) for k,v in record.items() if k not in ('stats','properties','card')])
            if card:=record.get('card'):
                text += ' '+' '.join([record['name'].replace('[','').replace(']',''),card['slot'],
                                      card['theme'],*card['effects']])
            for rel,target,ref,note in links:
                if ref not in data[target]:
                    raise ValueError((group,key,rel,ref))
                if target=='maps':
                    text += ' '+ref+' '+data[target][ref]['name']
                c.execute('insert into poke_links values (?,?,?,?,?,?)',(group,key,rel,target,ref,note))
            c.execute('insert into pokemon values (?,?,?,?,?)',
                      (group,key,record['name'],text.casefold(),json.dumps(record,ensure_ascii=False)))
    eggs=json.loads(CATALOG.with_name('pokemon_eggs.js').read_text('utf8').split('=',1)[1].strip().removesuffix(';'))
    c.execute('create table poke_eggs(item text primary key,mob text unique,dex integer,form text,name text)')
    for item,(mob,dex,form) in eggs.items():
        c.execute('insert into poke_eggs values(?,?,?,?,?)',(item,mob,dex,form,data['mobs'][mob]['name']))
    c.execute('create index poke_by_origin on poke_links(group_id,id)')
    c.execute('create index poke_by_dest on poke_links(target,key)')


def pokemon_search(query:str='',group:str='all',map_name:str='',limit:int=3,offset:int=0,
                   relation:str='',link_offset:int=0):
    """宝可梦世界按名称、编号查 mobs 形态、items 道具、eggs 精灵蛋（名称、全国编号、魔物编号或蛋编号）、npcs 服务、maps 地图或 base 通用掉落。items 可查“皮卡丘卡片”或“卡片 移动速度”，card.slot 为镶嵌部位，card.effects 为按本服脚本核对的客户端效果。map_name 填次元地图代码。relations 列出可查关系，relation 可指定栖息地、进化为、购买地点、掉落等。world=0 为原世界入口，1 为次元。"""
    if group not in ('all','items','mobs','npcs','maps','base','eggs') or len(query)>80 or len(map_name)>40 or len(relation)>24:
        raise ValueError('无效的宝可梦查询')
    where,args = ['1'],[]
    eggs=group=='eggs'
    if eggs:
        where.append("p.group_id='items'")
    elif group!='all':
        where.append('p.group_id=?')
        args.append(group)
    term = query.casefold().strip().lstrip('#')
    for word in term.split():
        if eggs and word.isdecimal():
            where.append('(p.id=? or e.mob=? or e.dex=?)')
            args.extend((word,word,word))
        elif eggs:
            where.append('(instr(p.terms,?)>0 or instr(lower(e.name),?)>0 or instr(lower(e.form),?)>0)')
            args.extend((word,word,word))
        else:
            where.append('p.id=?' if word.isdigit() else 'instr(p.terms,?)>0')
            args.append(word)
    if map_name:
        if eggs:
            where.append("""exists(select 1 from poke_links l where l.group_id='mobs' and l.id=e.mob
                and l.target='maps' and l.key=? and l.relation in ('栖息地','活动地点'))""")
            args.append(map_name)
        else:
            where.append("""((p.group_id='maps' and p.id=?) or exists
            (select 1 from poke_links l where l.group_id=p.group_id and l.id=p.id
             and target='maps' and key=? and relation in ('栖息地','所在地图','活动地点')))""")
            args.extend([map_name,map_name])
    join=' join poke_eggs e on e.item=p.id' if eggs else ''
    sql = ' from pokemon p'+join+' where '+' and '.join(where)
    size,start,cursor = min(6,max(1,limit)),max(0,offset),max(0,link_offset)
    rows = []
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as c:
        total = c.execute('select count(*)'+sql,args).fetchone()[0]
        order = ' order by p.id=? desc,p.name=? desc,cast(p.id as integer),p.id limit ? offset ?'
        extra=',e.dex,e.mob,e.form,e.name' if eggs else ''
        if eggs:order=" order by p.id=? desc,e.name=? desc,e.dex,e.form like '%_normal' desc,cast(e.mob as integer) limit ? offset ?"
        for kind,key,body,*egg in c.execute('select p.group_id,p.id,p.body'+extra+sql+order,args+[term,query,size,start]):
            r = dict(group=kind,id=key,**json.loads(body))
            if eggs:r.update(dex=egg[0],mob=egg[1],form=egg[2],pokemon=egg[3])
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

