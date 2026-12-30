"""Derived local search index. All input files remain independent of SQLite."""
import json,sqlite3,sys,os
from pathlib import Path
from contextlib import closing
ROOT=Path(__file__).resolve().parents[2]
DB=ROOT/'data/wiki.db'
RA=ROOT/'database/rathena'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf8'))
def pack(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def source(name):
    path=RA/(name+'.yml')
    parsed=[]
    with path.open(encoding='utf8') as f:
        for line in f:
            if not line.strip() or line.lstrip().startswith('#'):continue
            try:parsed.append(json.loads(line.removeprefix('- ')))
            except json.JSONDecodeError:break
        else:
            yield from parsed
            return
    import yaml
    yield from yaml.safe_load(path.read_text(encoding='utf8'))
def connect():
    if not DB.exists():raise RuntimeError('请先执行 python wiki.py build')
    return sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
def populate(c,guides=None):
    c.executescript("""
    CREATE TABLE records(src TEXT,kind TEXT,id TEXT,title TEXT,body TEXT,PRIMARY KEY(src,kind,id));
    CREATE TABLE aliases(src TEXT,kind TEXT,id TEXT,name TEXT);
    CREATE INDEX by_name ON aliases(src,kind,name);
    CREATE VIRTUAL TABLE search_idx USING fts5(terms,tokenize='trigram');
    CREATE TABLE drops(src TEXT,item TEXT,mob TEXT,rate TEXT,category TEXT);
    CREATE INDEX by_item ON drops(src,item,category);
    CREATE INDEX by_mob ON drops(src,mob);
    CREATE TABLE spawns(src TEXT,map TEXT,mob TEXT,detail TEXT);
    CREATE INDEX by_map ON spawns(src,map);
    CREATE INDEX by_species ON spawns(src,mob);
    CREATE TABLE recipes(src TEXT,item TEXT,ingredient TEXT,amount INTEGER,recipe TEXT);
    CREATE INDEX products ON recipes(src,item);
    CREATE INDEX materials ON recipes(src,ingredient);
    CREATE TABLE stock(shop TEXT,item TEXT,prices TEXT);
    CREATE INDEX by_stock ON stock(item);
    CREATE TABLE quests(guide TEXT,item TEXT,role TEXT,detail TEXT);
    CREATE INDEX by_quest_item ON quests(item,role);
    CREATE TABLE images(guide TEXT,position INTEGER,url TEXT,path TEXT,PRIMARY KEY(guide,position));
    CREATE TABLE metadata(name TEXT PRIMARY KEY,value TEXT);
    """)
    def add(src,kind,key,title,aliases,r,terms=''):
        names={str(s).casefold() for s in [title,*aliases] if s}
        rid=c.execute('INSERT INTO records VALUES(?,?,?,?,?)',(src,kind,key,title,pack(r))).lastrowid
        c.executemany('INSERT INTO aliases VALUES(?,?,?,?)',[(src,kind,key,n) for n in names])
        c.execute('INSERT INTO search_idx(rowid,terms) VALUES(?,?)',(rid,' '.join([str(key),*sorted(names),terms]).casefold()))
    data=read('data/acquisition.json')
    for kind,group in data.items():
        for key,r in group.items():
            add('iro',kind,key,r.get('name') or r.get('title') or r.get('display_hint') or key,
                r.get('aliases',[])+r.get('formerWikiIds',[]),r)
            if kind=='items':
                for typ in ('drops','special','drop_hints'):
                    for m,rate,*_ in r.get(typ,[]):c.execute('INSERT INTO drops VALUES(?,?,?,?,?)',('iro',key,m,rate,typ))
                for g in ('required','rewards'):
                    for gid,*detail in r.get(g,[]):c.execute('INSERT INTO quests VALUES(?,?,?,?)',(gid,key,g,pack(detail)))
                if 'recipe' in r:
                    t=r['recipe']
                    pairs=list(t['ingredients'].items())
                    if t.get('manual'):pairs.append((t['manual'],0))
                    for i,n in pairs:c.execute('INSERT INTO recipes VALUES(?,?,?,?,?)',(t['source'],key,i,n,t['id']))
                for shop,*prices in r.get('shops',[]):c.execute('INSERT INTO stock VALUES(?,?,?)',(shop,key,pack(prices)))
            if kind=='monsters':
                for loc in r['maps']:c.execute('INSERT INTO spawns VALUES(?,?,?,?)',('iro',loc[0],key,pack(loc)))
    c.execute('INSERT INTO metadata VALUES(?,?)',('rathena',pack(read(RA/'source.json'))))
    names=read('sources/item-zh.json')
    import arrow_recipes
    arrows=arrow_recipes.load()
    arrow_names={str(item['Id']):item['NameZh'] for row in arrows for item in [row,*row['Make']]}
    from localize import regional_name
    ids={}
    mobs={}
    skill_costs={}
    for table,kind in [('item_db_etc','item'),('item_db_equip','item'),('item_db_usable','item'),('mob_db','monster'),('skill_db','skill')]:
        for row in source(table):
            key=str(row['Id']);title=row.get('Description') or row.get('Name') or key
            aliases=[row.get('AegisName'),row.get('Name')]
            zh=regional_name('rAthena',{'monster':'mobs','item':'items','skill':'skills'}[kind],key,title)
            if zh:aliases.append(zh)
            if kind=='item':
                ids[row['AegisName']]=key
                aliases+=names.get(key,[])
                if key in arrow_names:aliases.append(arrow_names[key])
            if kind=='monster':
                mobs[row['AegisName']]=key
                for col in ['Drops','MvpDrops']:
                    for d in row.get(col,[]):
                        c.execute('INSERT INTO drops VALUES(?,?,?,?,?)',('ra',ids[d['Item']],key,str(d.get('Rate',0)),col))
            if kind=='skill':
                # Per-cast reagents live outside produce_db. A zero cost here can
                # refer to a material already handled by the recipe itself.
                costs=[dict(cost,Id=int(ids[cost['Item']])) for cost in row.get('Requires',{}).get('ItemCost',[])
                       if cost['Amount']>0 and cost['Item'] in ids]
                if costs:skill_costs[row['Id']]=costs
            add('ra',kind,key,title,aliases,row)
    c.execute('CREATE TABLE quest_drop(quest INTEGER, title TEXT, item TEXT, mob TEXT, rate INTEGER)')
    for q in source('quest_db'):
        for drop in q.get('Drops',[]):
            c.execute('INSERT INTO quest_drop VALUES(?,?,?,?,?)',
                      (q['Id'],q['Title'],ids[drop['Item']],mobs[drop['Mob']],drop['Rate']))
    c.execute('CREATE INDEX by_quest_drop_item ON quest_drop(item)')
    c.execute('CREATE INDEX by_quest_drop_mob ON quest_drop(mob)')
    for row in source('spawns'):
        c.execute('INSERT INTO spawns VALUES(?,?,?,?)',('ra',row['Map'],row['Monster'],pack(row)))
    for row in source('recipes'):
        if row['Skill'] in skill_costs:row['SkillItemCost']=skill_costs[row['Skill']]
        add('ra','recipe',row['Id'],str(row['Item']),[],row)
        for material,n in row['Inputs']:
            if material:c.execute('INSERT INTO recipes VALUES(?,?,?,?,?)',('ra',row['Item'],material,n,row['Id']))
    from equipment import index_rules
    index_rules(c)
    from npc_tools import index_npcs
    index_npcs(c)
    from map_names import index_maps
    index_maps(c)
    from skill_routes import index_routes
    index_routes(c)
    from second_routes import index_second
    index_second(c)
    from walkthroughs import add_walkthroughs
    if guides is None:guides=read('data/catalog.json')
    add_walkthroughs(c,guides)
    from iro_reading import attach
    attach(c,guides)
    import job_pages
    job_pages.attach(c,guides)
    by_id={r['id']:r for r in guides}
    for r in guides:
        if 'relatedRoute' in r:
            linked=by_id[r['relatedRoute']]['walkthroughs']
            if r.get('iroCoverage') in ('related','redirect'):
                linked=[w for w in linked if w['title']==r['relatedTitle']]
            r=dict(r,walkthroughs=linked+r.get('walkthroughs',[]))
        facts=r.get('facts',{})
        terms=pack({k:v for k,v in r.items() if k not in ('facts','images','url')})+pack({k:v for k,v in facts.items() if k not in ('images','relations')})
        terms+=' '+' '.join(f'{kind}:{num}' for kind,items in facts.get('entities',{}).items() for num in items)
        aliases=r['aliases']+[r['title'].removesuffix('转职')]
        # A page slug is an exact lookup even when another walkthrough mentions it.
        if r['id'].startswith('iro.link.'):
            aliases.append(r['id'].removeprefix('iro.link.'))
        for route in r.get('walkthroughs',[]):
            if route['source'].startswith('本服流程'):
                aliases.extend(['本服'+route['title'],route['file'],*route.get('relatedFiles',[])])
        if 'reading' in r:
            for variant in c.execute('SELECT blocks,zh FROM iro_reading WHERE id=?',(r['id'],)).fetchone():
                terms+=' '+' '.join(json.loads(variant))
        add('wiki','guide',r['id'],r['title'],aliases,r,terms)
        for n,img in enumerate(r.get('images',facts.get('images',[])),1):
            c.execute('INSERT INTO images VALUES(?,?,?,?)',(r['id'],n,img['src'],img.get('local')))
    from growth import index_growth
    index_growth(c)
    c.executescript("""
    CREATE TABLE reward(n INTEGER PRIMARY KEY,kind TEXT,key TEXT COLLATE NOCASE,body TEXT);
    CREATE INDEX reward_key ON reward(kind,key);
    CREATE TABLE reward_link(item INTEGER,role TEXT,n INTEGER,PRIMARY KEY(item,role,n));
    """)
    for n,r in enumerate(source('rewards')):
        c.execute('INSERT INTO reward VALUES(?,?,?,?)',(n,r['kind'],r['key'],pack(r)))
        c.executemany('INSERT INTO reward_link VALUES(?,?,?)',
                      [(i,role,n) for role,ids in r['links'].items() for i in ids])
    from item_details import index_items
    index_items(c)
    openers={}
    prefixes={}
    candidates={}
    duplicates={}
    for cid,kind,name,m,x,y in c.execute("SELECT id,kind,name,map,x,y FROM npc WHERE kind LIKE 'duplicate(%)' AND map<>'' ORDER BY id"):
        duplicates.setdefault(kind[10:-1],[]).append(dict(npc=cid,name=name,map=m,x=x,y=y))
    for op,shop,cid,name,m,x,y,file,line in c.execute("""
        SELECT DISTINCT a.op,a.target,n.id,n.name,n.map,n.x,n.y,a.file,a.line
        FROM actions a JOIN npc n ON a.npc=n.id
        WHERE a.op IN ('callshop','openshop','shop_prefix','shop_candidate') ORDER BY n.id,a.line"""):
        dest={"shop_prefix":prefixes,"shop_candidate":candidates}.get(op,openers)
        dest.setdefault(shop,[]).append(dict(npc=cid,name=name,map=m,x=x,y=y,file=file,line=line))
    c.execute("CREATE TABLE exchanges(kind TEXT, n INTEGER, body TEXT, PRIMARY KEY(kind,n))")
    c.execute("CREATE TABLE exchange_items(item INTEGER, direction TEXT, kind TEXT, n INTEGER)")
    for kind in ('barters','arrows'):
        for n,row in enumerate(arrows if kind=='arrows' else source(kind)):
            if kind=='barters':
                shop=row['Shop']['Name']
                row['Openers']=[]
                for entry in openers.get(shop,[]):
                    clones=duplicates.get(entry['name'],[])
                    row['Openers'].extend([dict(entry,**d,template=entry['npc']) for d in clones])
                    if entry['map'] or not clones:row['Openers'].append(entry)
                row['ConditionalOpeners']=[dict(npc,prefix=prefix) for prefix,refs in prefixes.items()
                                           if shop.startswith(prefix) for npc in refs]+[dict(ref,via='variable') for ref in candidates.get(shop,[])]
            c.execute("INSERT INTO exchanges VALUES(?,?,?)",(kind,n,pack(row)))
            inputs,outputs=([row],row['Make']) if kind=='arrows' else (row['RequiredItems'],[row])
            for direction,items in [('input',inputs),('output',outputs)]:
                c.executemany("INSERT INTO exchange_items VALUES(?,?,?,?)",
                              [(i,direction,kind,n) for i in sorted({x['Id'] for x in items})])
    c.execute("CREATE INDEX exchange_lookup ON exchange_items(item,direction,kind,n)")
    c.execute("INSERT INTO search_idx(search_idx) VALUES('optimize')")
    c.commit()
    if c.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('integrity check')
def build(guides=None):
    from dlc_tools import SOURCE,build_catalog
    if SOURCE.exists():build_catalog()
    DB.parent.mkdir(exist_ok=True)
    temp=DB.with_suffix('.building')
    temp.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(temp)) as c:
            populate(c,guides)
            print('SQLite',c.execute('select count(*) from records').fetchone()[0],'records')
        os.replace(temp,DB)
    finally:temp.unlink(missing_ok=True)
def find(c,src,kind,query,limit=50,*,guides=False,reading=False,server_only=False):
    if guides and limit==1 and not reading and not server_only:
        # A unique exact title wins independently of FTS rank, also when resuming a guide.
        exact=c.execute('SELECT r.body FROM aliases a JOIN records r USING(src,kind,id) '
                        'WHERE a.src=? AND a.kind=? AND a.name=? LIMIT 2',
                        (src,kind,query.casefold())).fetchall()
        if len(exact)==1:return [json.loads(exact[0][0])]
    words=query.casefold().split()
    sql='SELECT r.body FROM records r JOIN search_idx f ON f.rowid=r.rowid WHERE r.src=? AND r.kind=?'
    args=[src,kind]
    for word in words:
        if len(word)>=3:
            sql+=' AND f.terms MATCH ?';args.append('"'+word.replace('"','""')+'"')
        else:
            sql+=' AND instr(f.terms,?)>0';args.append(word)
    if server_only:
        sql+=" AND EXISTS (SELECT 1 FROM json_each(r.body,'$.walkthroughs') w WHERE json_extract(w.value,'$.source') LIKE '本服流程%')"
    if reading:sql+=" AND json_type(r.body,'$.reading') IS NOT NULL"
    sql+=' ORDER BY r.rowid NOT IN (SELECT z.rowid FROM aliases a JOIN records z USING(src,kind,id) WHERE a.src=? AND a.kind=? AND a.name=?),'
    if guides:sql+="json_type(r.body,'$.walkthroughs') IS NULL, json_type(r.body,'$.walkthroughs') IS NULL AND json_type(r.body,'$.reading') IS NULL,"
    if guides and not reading and not query.casefold().startswith(('国际服','iro ')):
        # Among exact title matches prefer verified server steps to another region's route.
        sql+="CASE WHEN json_extract(r.body,'$.walkthroughs[0].source') LIKE '本服流程%' THEN 0 WHEN json_extract(r.body,'$.walkthroughs[0].source') LIKE 'ro-docs%' THEN 1 ELSE 2 END,"
    sql+='r.rowid LIMIT ?'
    return [json.loads(b) for b, in c.execute(sql,(*args,src,kind,query.casefold(),limit))]
if __name__=='__main__':build()
