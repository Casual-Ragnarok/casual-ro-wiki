"""Shared map identity for offline browser exports and read-only bot tools."""
import json
from wiki_index import read, closing, connect

def index_maps(c):
    titles=read('sources/zh-CN/maps.json')
    aliases=read('sources/map-aliases.json')
    c.executescript("""
    CREATE TABLE map_label(code TEXT PRIMARY KEY,zh TEXT,aliases TEXT);
    CREATE TABLE map_term(term TEXT,code TEXT,rank INTEGER,PRIMARY KEY(term,code));
    CREATE TABLE world_map(src TEXT,code TEXT,PRIMARY KEY(src,code));
    INSERT INTO world_map SELECT DISTINCT src,map FROM spawns;
    INSERT OR IGNORE INTO world_map SELECT 'ra',map FROM npc WHERE map<>'';
    INSERT OR IGNORE INTO world_map SELECT 'ra',target FROM actions
        WHERE op IN ('portal','warp') AND target NOT IN ('Random','SavePoint','');
    INSERT OR IGNORE INTO world_map SELECT 'iro',json_extract(j.value,'$[0]')
        FROM records r,json_each(r.body,'$.locations') j WHERE r.src='iro' AND r.kind='shops'
        AND json_extract(j.value,'$[0]')<>'';
    """)
    for code, in c.execute('SELECT DISTINCT code FROM world_map ORDER BY code'):
        zh=titles.get(code,'')
        alt=aliases.get(code,[])
        c.execute('INSERT INTO map_label VALUES(?,?,?)',(code,zh,json.dumps(alt,ensure_ascii=False)))
        for rank,term in [(0,code),(1,zh),*((2,a) for a in alt)]:
            if term:c.execute('INSERT OR IGNORE INTO map_term VALUES(?,?,?)',(term.casefold(),code,rank))

def resolve(c,value,source='ra'):
    term=value.strip().casefold().removesuffix('.rsw')
    if not term:return value
    rows=c.execute("""SELECT t.rank,t.code FROM map_term t JOIN world_map m ON t.code=m.code
        WHERE t.term=? AND m.src=? ORDER BY t.rank,t.code LIMIT 2""",(term,source)).fetchall()
    if len(rows)>1 and rows[0][0]==rows[1][0]:
        raise ValueError('地图名对应多张地图，请用地图代码区分，例如 '+rows[0][1]+'、'+rows[1][1])
    return rows[0][1] if rows else term

def map_code(value):
    if not value:return value
    with closing(connect()) as c:return resolve(c,value)

