"""Static evidence only. The server never executes the indexed script text."""
from pathlib import Path
from contextlib import closing
import json,sqlite3
from wiki_index import connect,RA
def index_npcs(c):
    c.executescript("""
    CREATE TABLE npc(id INTEGER PRIMARY KEY,name TEXT,kind TEXT,map TEXT,x INTEGER,y INTEGER,file TEXT,line INTEGER);
    CREATE INDEX npc_map ON npc(map);
    CREATE INDEX npc_name ON npc(name COLLATE NOCASE);
    CREATE TABLE actions(npc INTEGER,op TEXT,target TEXT,value TEXT,file TEXT,line INTEGER,extra TEXT);
    CREATE INDEX by_action ON actions(op,target);
    CREATE INDEX by_npc ON actions(npc);
    """)
    with (RA/'npc.jsonl').open(encoding='utf8') as f:
        for line in f:
            r=json.loads(line)
            # Preserve upstream line evidence in JSONL, index one endpoint per identical trace.
            if (r['map'],r['x'],r['y'],r['name'],r['kind'])==('gl_church',185,72,'Delicate trace#07','duplicate(Delicate trace#01)'):
                continue
            k=c.execute('INSERT INTO npc(name,kind,map,x,y,file,line) VALUES(:name,:kind,:map,:x,:y,:file,:line)',r).lastrowid
            c.executemany('INSERT INTO actions VALUES(?,?,?,?,?,?,?)',[(k,op,a,b,r.get('base',r['file']),n,','.join(extra)) for op,a,b,n,extra in r['events']])
def select(sql,args,limit,offset):
    with closing(connect()) as c:
        c.row_factory=sqlite3.Row
        size=min(max(limit,1),40)
        data=[dict(r) for r in c.execute(sql+' LIMIT ? OFFSET ?',(*args,size+1,max(0,offset)))]
        for row in data:
            if (row.get('map'),row.get('name'))==('job_gun','Ammunition Merchant#over_bullet_26'):
                row['server_source_override']={'x':218,'y':138,'source':'CasualRO 0101 脚本，运行位置待确认'}
        return dict(source='rAthena Renewal · static',rows=data[:size],next_offset=offset+size if len(data)>size else None)
def find_npc(name:str='',map_name:str='',limit:int=12,offset:int=0):
    """按名称片段或地图查询原版 NPC。空地图表示隐藏控制器或函数，不能直接前往。"""
    if not name and not map_name:raise ValueError('请提供地图或名称')
    return select("""SELECT * FROM npc WHERE (?='' OR map=?) AND instr(lower(name),lower(?))>0
        ORDER BY map='',id""",(map_name,map_name,name),limit,offset)
def npc_actions(npc_id:int,limit:int=20,offset:int=0):
    """查同一 NPC 的命令证据，按源文件行号排列。不同分支可能互斥，不能据此断定兑换配方、奖励或前置。"""
    return select('SELECT * FROM actions WHERE npc=? ORDER BY line,rowid',(npc_id,),limit,offset)
JOIN="""SELECT n.id,n.name,n.map,n.x,n.y,n.kind,a.op,a.target,a.value,a.extra,a.file,a.line
        FROM actions a JOIN npc n ON n.id=a.npc """
def item_sources(item_id:int,map_name:str='',limit:int=15,offset:int=0):
    """道具出售和脚本给予线索。stock 的 -1 表示使用数据库价格，其他币种看 kind。getitem 仅代表可能获得。"""
    out=select(JOIN+"""WHERE a.op IN ('stock','getitem','getitem2') AND a.target=? AND (?='' OR n.map=?)
        ORDER BY n.map='',a.op!='stock',n.id,a.line""",(str(item_id),map_name,map_name),limit,offset)
    out['shop_callers']=select("""SELECT DISTINCT n.id,n.name,n.map,n.x,n.y,c.target AS shop,c.file,c.line
        FROM actions s JOIN npc base ON base.id=s.npc JOIN actions c ON c.target=base.name
        JOIN npc n ON n.id=c.npc WHERE s.op='stock' AND s.target=? AND c.op IN ('callshop','openshop')
        AND (?='' OR n.map=?) ORDER BY n.id""",(str(item_id),map_name,map_name),limit,offset)
    with closing(connect()) as db:
        for row in out['rows']:
            if row['op']!='stock':
                row['same_npc_checks']=[list(v) for v in db.execute("""SELECT DISTINCT op,target,value,line FROM actions
                WHERE npc=? AND op IN ('delitem','countitem','checkquest','isbegin_quest') ORDER BY abs(line-?) LIMIT 6""",(row['id'],row['line']))]
    out['warning']='空地图不可直接前往。同行为脚本的检查项可能来自不同分支，仅供核对，不能当成配方或必得奖励。' 
    return out
def quest_steps(quest_id:int,limit:int=15,offset:int=0):
    """任务编号对应的检查、接取、切换和完成命令。仅按源码排列，不推断任务顺序。"""
    result=select(JOIN+"""WHERE (a.op IN ('setquest','checkquest','isbegin_quest','completequest','erasequest','changequest') AND a.target=?)
        OR (a.op='changequest' AND a.value=?) ORDER BY a.file,a.line""",(str(quest_id),str(quest_id)),limit,offset)
    with closing(connect()) as c:
        result['quest']=quest(c,quest_id)
    return result
def transfers(map_name:str,destination:str='',limit:int=20,offset:int=0):
    """查地图传送点和脚本传送线索。portal 是传送点，warp 受脚本条件限制，value 为目的坐标。"""
    return select(JOIN+"""WHERE n.map=? AND a.op IN ('portal','warp') AND (?='' OR a.target=?)
        ORDER BY a.op,n.id,a.line""",(map_name,destination,destination),limit,offset)
def recipe(item_id:int,offset:int=0):
    """查询原版制作配方及技能。amount 为零时只需持有，不消耗。技能额外消耗可能另计。"""
    return select("""SELECT r.recipe,r.ingredient,i.title,r.amount,json_extract(t.body,'$.Skill') skill,
        json_extract(t.body,'$.Level') skill_level FROM recipes r
        JOIN records t ON t.src='ra' AND t.kind='recipe' AND t.id=r.recipe
        LEFT JOIN records i ON i.src='ra' AND i.kind='item' AND i.id=r.ingredient
        WHERE r.src='ra' AND r.item=? ORDER BY r.recipe,r.rowid""",(str(item_id),),40,offset)
def guide_search(keywords:str,limit:int=5,step:int=1):
    """查攻略。walkthrough 为可离线查询的独立流程，step 从 1 开始，每页最多 3 步。按技能名或转职名精确查询。国际服和韩服规则可能不同。"""
    from wiki_index import find
    with closing(connect()) as c:
        rows=find(c,'wiki','guide',keywords,min(max(limit,1),10))
    from instance_pages import INSTANCES
    results=[]
    for r in rows:
        facts=r.get('facts',{})
        out={k:r[k] for k in ('id','title','source','region','requires','steps','start','url','mode') if k in r}
        out['fields']=facts.get('fields',[])[:2]
        walks=r.get('walkthroughs',[])
        script,_,point=keywords.partition(' ')
        if script.startswith('npc/') and script.endswith('.txt'):
            # A file lookup must not silently substitute a fuzzy match from another script.
            walks=[w for w in walks if script in (w['file'],*w.get('relatedFiles',[]))
                   and w['source'].startswith('本服流程')
                   and (not point or any(point in step_text for step_text in w['steps']))]
            if not walks:continue
        if walks:
            chosen=next((w for w in walks if keywords.strip().casefold() in
                         (w['title'].casefold(),w.get('skill','').casefold())),None)
            if chosen is None and len(walks)==1:chosen=walks[0]
            if chosen:
                start=max(1,step)
                total=len(chosen['steps'])
                walk=dict(title=chosen['title'],source=chosen['source'],requires=chosen['requires'],
                          stepStart=start,total=total,steps=chosen['steps'][start-1:start+2])
                if start+2<total:walk['nextStep']=start+3
                results.append(dict(id=r['id'],title=r['title'],walkthrough=walk))
                continue
            out['availableRoutes']=[w['title'] for w in walks]
        page=r['id'].removeprefix('iro.link.')
        if r['id'].startswith('iro.link.') and page in INSTANCES:
            out.update(instance_page=page,reference_coordinates=facts.get('coordinates',[])[:4],
                       reference_note='iRO 社区坐标，按页面顺序列出，需核实本服 NPC 和当前任务阶段。')
        from casual_instances import GUIDES
        if page in GUIDES:out['casualro_reference']=GUIDES[page]
        results.append(out)
    return results
def item_lookup(query:str,offset:int=0,view:str="sources",refine:int=-1):
    """按编号或别名查询资料，如 ra:item:929、ra:monster:1032、ra:skill:228、item:523。ra 为上游基础表，掉率万分比。无前缀走国际服社区索引。ra:item:编号 可选 view=gear 查装备、卡片或附魔，refine 指定精炼值（卡片填宿主精炼），省略时 per 为每 N 级，refine 为生效条件。view=sets 查询完整套装编号和额外效果。unresolved 表示未知，禁止当作无加成。blocked 仅为原版道具限制，实际以本服为准。"""
    if view!='sources':
        from equipment import lookup_equipment
        return lookup_equipment(query,view,refine,offset)
    from indexed_lookup import lookup
    result=lookup(query)
    start=max(0,offset)
    result['totals']={k:len(v) for k,v in result.items() if isinstance(v,list)}
    return {k:(v[start:start+10] if isinstance(v,list) else v) for k,v in result.items()}
def reward_details(kind:str,item_id:int=0,key:str='',role:str='',offset:int=0,limit:int=5):
    """查 reform 改造、packages 自选、group_db 随机奖池、enchant 条件、enchant_results 结果、randomopt_group 属性组、randomopt_db 属性编号。按物品 item_id 或原表 key 查询。role 可选 box、reward、base、result、tool、target、material、option。Rate 和 Chance 保留原值。"""
    if not (item_id or key) or (role and not item_id):raise ValueError('请提供物品编号或表内标识，按用途筛选时必须提供物品编号')
    sql='SELECT DISTINCT r.n,r.body FROM reward r '
    params=[kind]
    if item_id:sql+='JOIN reward_link l USING(n) '
    sql+='WHERE r.kind=?'
    if item_id:
        sql+=' AND l.item=?'
        params.append(item_id)
    if key:
        sql+=' AND r.key=?'
        params.append(key)
    if role:
        sql+=' AND l.role=?'
        params.append(role)
    out=select(sql+' ORDER BY r.n',params,min(limit,8),offset)
    out['rows']=[json.loads(x['body']) for x in out['rows']]
    return out
def iro_skill_quest(page:str,offset:int=0,limit:int=5):
    """按 iro_reference.page 查 iRO Wiki 职业页，例如 Knight_Skill_Quest。按页列出社区条件、步骤索引及配图链接。序号是页面顺序，不能作为任务阶段。"""
    if not page.endswith('_Skill_Quest'):raise ValueError('需要技能任务页名')
    return _iro_steps(page,offset,limit)

def iro_instance(page:str,offset:int=0,limit:int=5):
    """按 iRO 副本页名查询步骤索引、坐标和图片，例如 Faceworm_Nest。页序不代表本服任务阶段。"""
    from instance_pages import INSTANCES
    if page not in INSTANCES:raise ValueError('未收录该副本')
    from casual_instances import GUIDES
    result=_iro_steps(page,offset,limit)
    if page in GUIDES:result['casualro_reference']=GUIDES[page]
    return result

def _iro_steps(page,offset,limit):
    with closing(connect()) as c:
        row=c.execute("SELECT body FROM records WHERE src='wiki' AND kind='guide' AND id=?",('iro.link.'+page,)).fetchone()
    if not row:raise ValueError('未收录该页')
    r=json.loads(row[0])
    f=r.get('facts',{})
    start=max(0,offset)
    end=start+min(10,max(1,limit))
    keys=['fields','step_index','images','coordinates']
    counts={k:len(f.get(k,[])) for k in keys}
    return dict(source='iRO Wiki',url=r['url'],revision=f.get('revision'),totals=counts,
                next_offset=end if max(counts.values())>end else None,**{k:f.get(k,[])[start:end] for k in keys})
from growth import growth_guide,quest
def iro_table(page:str,table:int=0,row:str='',offset:int=0,limit:int=10):
    """查 iRO 社区表。page 可用 Base_EXP_Chart、Job_EXP_Chart、Experience、Element。table 为 0 列目录，从 1 选表；row 精确匹配首列，如等级或攻击属性。"""
    with closing(connect()) as c:
        hit=c.execute("SELECT body FROM records WHERE src='wiki' AND kind='guide' AND id=?",('iro.link.'+page,)).fetchone()
    if not hit:raise ValueError('页面未收录')
    guide=json.loads(hit[0])
    f=guide.get('facts',{})
    out=dict(source='iRO Wiki',url=guide['url'],revision=f.get('revision'))
    grids=f.get('grids',[])
    names=f.get('grid_titles',[])
    if table==0:
        return dict(out,tables=[dict(table=i+1,title=name,count=len(grids[i])-1) for i,name in enumerate(names)])
    if not 1<=table<=len(names):raise ValueError('请先查表目录')
    header,*rows=grids[table-1]
    if row:rows=[r for r in rows if r and r[0].casefold()==row.strip().casefold()]
    start=max(0,offset)
    end=start+min(40,max(1,limit))
    return dict(out,title=names[table-1],header=header,rows=rows[start:end],next_offset=end if end<len(rows) else None)
TOOLS=[iro_instance,iro_table,growth_guide,iro_skill_quest,reward_details,find_npc,npc_actions,item_sources,quest_steps,transfers,recipe,guide_search,item_lookup]
