"""Static evidence only. The server never executes the indexed script text."""
from pathlib import Path
from contextlib import closing
import json,sqlite3
import arrow_recipes
from wiki_index import connect,RA,read
from map_names import map_code
def index_npcs(c):
    c.executescript("""
    CREATE TABLE npc(id INTEGER PRIMARY KEY,name TEXT,kind TEXT,map TEXT,x INTEGER,y INTEGER,file TEXT,line INTEGER,name_zh TEXT);
    CREATE INDEX npc_map ON npc(map);
    CREATE INDEX npc_name ON npc(name COLLATE NOCASE);
    CREATE TABLE actions(npc INTEGER,op TEXT,target TEXT,value TEXT,file TEXT,line INTEGER,extra TEXT);
    CREATE INDEX by_action ON actions(op,target);
    CREATE INDEX by_npc ON actions(npc);
    """)
    c.execute('CREATE TABLE optional_vendor(item INTEGER,map TEXT,offer TEXT)')
    for branch in read('content/casualro/optional-shops.json'):
        prices=branch.pop('zeny')
        for item,price in prices.items():
            if int(item)<=0 or price<=0 or not branch['map']:raise ValueError(branch)
            offer=dict(branch,source='CasualRO 0205',requires_loaded=True,currency='Zeny',unit_price=price)
            c.execute('INSERT INTO optional_vendor VALUES(?,?,?)',(int(item),branch['map'],json.dumps(offer,ensure_ascii=False)))
    from localize import npc_label
    with (RA/'npc.jsonl').open(encoding='utf8') as f:
        for line in f:
            r=json.loads(line)
            # Preserve upstream line evidence in JSONL, index one endpoint per identical trace.
            if (r['map'],r['x'],r['y'],r['name'],r['kind'])==('gl_church',185,72,'Delicate trace#07','duplicate(Delicate trace#01)'):
                continue
            r['name_zh']=npc_label(r)
            k=c.execute('INSERT INTO npc(name,kind,map,x,y,file,line,name_zh) VALUES(:name,:kind,:map,:x,:y,:file,:line,:name_zh)',r).lastrowid
            c.executemany('INSERT INTO actions VALUES(?,?,?,?,?,?,?)',[(k,op,a,b,r.get('base',r['file']),n,','.join(extra)) for op,a,b,n,extra in r['events']])
    # A getitem statement alone does not prove a sale. Only audited menu branches
    # carry prices. Line numbers refer to the English Renewal source.
    for shop in read('content/casualro/dialogue-shops.json'):
        matches=c.execute("SELECT id FROM npc WHERE name=? AND file=? AND map<>''",(shop['npc'],shop['file'])).fetchall()
        if len(matches)!=1:raise ValueError('Ambiguous dialogue shop '+shop['npc'])
        for item,price,cap,line in shop['offers']:
            if min(item,price,cap,line)<=0:raise ValueError(shop['npc'])
            c.execute('INSERT INTO actions VALUES(?,?,?,?,?,?,?)',(matches[0][0],'dialogue_sale',str(item),str(price),shop['file'],line,
                json.dumps(dict(menu=shop['menu'],maximum=cap),ensure_ascii=False)))
    # Only confirmed retail branches. Exchanges and sell-only windows are
    # not Zeny offers. The original stock records keep their source lines.
    retail={'Arrow_Archer':'购买箭矢','Ammunition_Gunslinger':'购买弹药',
            'Weapons_Ninja':'购买忍术道具','Ammunition_Mechanic':'消耗品与冷却装置'}
    offers=c.execute("""SELECT d.id,s.target,
            CASE WHEN s.value='-1' THEN json_extract(r.body,'$.Buy') ELSE CAST(s.value AS INTEGER) END,
            t.file,t.line,t.target
        FROM actions t JOIN npc caller ON caller.id=t.npc
        JOIN npc d ON d.kind='duplicate('||caller.name||')' AND d.file=caller.file AND d.map<>''
        JOIN npc base ON base.name=t.target AND base.file=caller.file AND base.kind='marketshop'
        JOIN actions s ON s.npc=base.id AND s.op='stock' AND s.extra='-1'
        JOIN records r ON r.src='ra' AND r.kind='item' AND r.id=s.target
        WHERE t.file='npc/re/merchants/Extended_Ammunition.txt' AND t.op='callshop' AND t.value='1'""").fetchall()
    for npc,item,price,file,line,shop in offers:
        if shop in retail and price and price>0:
            meta=dict(menu=retail[shop],maximum=None,shop=shop)
            c.execute('INSERT INTO actions VALUES(?,?,?,?,?,?,?)',
                      (npc,'dialogue_sale',item,str(price),file,line,json.dumps(meta,ensure_ascii=False)))
    # Keep local entrances in their own source namespace. Never infer a route
    # from a disabled script or a quest-controlled warp.
    c.execute('CREATE TABLE local_portal(name TEXT,map TEXT,zh TEXT,x INTEGER,y INTEGER,target TEXT,value TEXT,file TEXT,line INTEGER)')
    titles=read('sources/zh-CN/maps.json')
    for script in read('database/casualro-dlc.json')['scripts']:
        if script['status']!='formal' or script['dlc']!='0203':continue
        for p in script.get('portals',[]):
            src=script['source']
            c.execute('INSERT INTO local_portal VALUES(?,?,?,?,?,?,?,?,?)',
                (p['name'],p['map'],titles.get(p['map'],''),p['x'],p['y'],p['target'],p['value'],src,p['line']))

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
    """按中文译名、原名片段或地图中文名、代码查询原版 NPC。空地图表示隐藏控制器或函数，不能直接前往。"""
    map_name=map_code(map_name)
    if not name and not map_name:raise ValueError('请提供地图或名称')
    return select("""SELECT * FROM npc WHERE (?='' OR map=?) AND (instr(lower(name),lower(?))>0 OR instr(name_zh,?)>0)
        ORDER BY map='',id""",(map_name,map_name,name,name),limit,offset)
def npc_actions(npc_id:int,limit:int=20,offset:int=0):
    """查同一 NPC 的命令证据，按源文件行号排列。不同分支可能互斥，不能据此断定兑换配方、奖励或前置。"""
    return select('SELECT * FROM actions WHERE npc=? ORDER BY line,rowid',(npc_id,),limit,offset)
JOIN="""SELECT n.id,n.name,n.map,n.x,n.y,n.kind,a.op,a.target,a.value,a.extra,a.file,a.line
        FROM actions a JOIN npc n ON n.id=a.npc """
def item_sources(item_id:int,map_name:str='',limit:int=15,offset:int=0):
    """道具出售和脚本给予线索。optional_shops 是本服可选商店，须确认柜台和库存脚本都已加载。stock 的 -1 表示使用数据库价格，其他币种看 kind。shop_callers 列出可前往的柜台及其基价，包含继承菜单的分店。dialogue_sale 是核实过的对话商品，value 为 Zeny 单价，dialogue 提供 0101 菜单和每次上限，null 表示未设对话数量上限。getitem 仅代表可能获得。quest_drops 要先接对应任务，rate 为万分比。"""
    map_name=map_code(map_name)
    out=select(JOIN+"""WHERE a.op IN ('stock','dialogue_sale','getitem','getitem2') AND a.target=? AND (?='' OR n.map=?)
        ORDER BY n.map='',a.op NOT IN ('stock','dialogue_sale'),n.id,a.line""",(str(item_id),map_name,map_name),limit,offset)
    out['shop_callers']=select("""SELECT DISTINCT n.id,n.name,n.name_zh,n.map,n.x,n.y,c.target AS shop,c.file,c.line,
            caller.name AS script,s.value AS price_setting,
            CASE WHEN s.value='-1' THEN json_extract(r.body,'$.Buy') ELSE CAST(s.value AS INTEGER) END AS unit_price
        FROM actions s JOIN npc base ON base.id=s.npc JOIN actions c ON c.target=base.name
        JOIN npc caller ON caller.id=c.npc
        JOIN npc n ON (n.id=caller.id OR n.kind='duplicate('||caller.name||')')
        LEFT JOIN records r ON r.src='ra' AND r.kind='item' AND r.id=s.target
        WHERE s.op='stock' AND s.target=? AND c.op IN ('callshop','openshop')
        AND c.value<>'2' AND n.map<>'' AND (?='' OR n.map=?) ORDER BY n.id""",(str(item_id),map_name,map_name),limit,offset)
    with closing(connect()) as db:
        from indexed_lookup import quest_drops
        if offset==0:
            arrows=arrow_recipes.matching(db,item_id,'output')
            if arrows:
                out['arrow_crafting']=arrows
                out['arrow_rule']=arrow_recipes.RULE
        conditional=quest_drops(db,'item',item_id,map_name)
        if conditional:out['quest_drops']=conditional[max(0,offset):max(0,offset)+max(1,min(50,limit))]
        if offset==0:
            out['optional_shops']=[json.loads(r[0]) for r in db.execute(
                "SELECT offer FROM optional_vendor WHERE item=? AND (?='' OR map=?) ORDER BY rowid",
                (item_id,map_name,map_name))]
        for row in out['rows']:
            if row['op']=='dialogue_sale':
                row['dialogue']=dict(json.loads(row.pop('extra')),locale='CasualRO 0101',currency='Zeny')
            elif row['op']!='stock':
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
    def code(value):
        canonical=map_code(value)
        if not value or canonical!=value:return canonical
        with closing(connect()) as c:
            hits=c.execute("SELECT DISTINCT map FROM local_portal WHERE zh=?",(value,)).fetchall()
        return hits[0][0] if len(hits)==1 else canonical
    src,dst=code(map_name),code(destination)
    params=(src,dst,dst)
    out=select("SELECT * FROM ("+JOIN+"""WHERE n.map=? AND a.op IN ('portal','warp') AND (?='' OR a.target=?)
        UNION ALL SELECT NULL,name,map,x,y,'warp','portal',target,value,'[]',file,line FROM local_portal
        WHERE map=? AND (?='' OR target=?)) ORDER BY op,id,line""",params+params,limit,offset)
    for row in out['rows']:
        row['source']='CasualRO 0203' if row['id'] is None else 'rAthena Renewal'
    if any(r['id'] is None for r in out['rows']):out['source']='CasualRO 0203 · rAthena Renewal' if any(r['id'] is not None for r in out['rows']) else 'CasualRO 0203'
    return out

def recipe(item_id:int,offset:int=0):
    """按成品编号查本服 rAthena 配方。按 recipe 分组，任选一组。amount 为零只需持有。skill_item_costs 按技能编号列出每次施放的额外消耗。制作箭每行是一种方案，output_amount 为目标产量，outputs 为同时产出的所有箭矢。按材料编号查 arrow_crafting_uses。"""
    out=select("""SELECT r.recipe,r.ingredient,i.title,r.amount,json_extract(t.body,'$.Skill') skill,
        json_extract(t.body,'$.Level') skill_level,json_extract(t.body,'$.SkillItemCost') costs FROM recipes r
        JOIN records t ON t.src='ra' AND t.kind='recipe' AND t.id=r.recipe
        LEFT JOIN records i ON i.src='ra' AND i.kind='item' AND i.id=r.ingredient
        WHERE r.src='ra' AND r.item=? ORDER BY r.recipe,r.rowid""",(str(item_id),),40,offset)
    for row in out['rows']:
        if costs:=row.pop('costs'):
            out.setdefault('skill_item_costs',{})[str(row['skill'])]=json.loads(costs)
    with closing(connect()) as db:
        outputs=arrow_recipes.matching(db,item_id,'output')
        uses=arrow_recipes.matching(db,item_id,'input')
    if uses and offset<=0:
        out['arrow_crafting_uses']=uses
        out['arrow_rule']=arrow_recipes.RULE
    if outputs:
        out['arrow_rule']=arrow_recipes.RULE
        for entry in outputs[max(0,offset):max(0,offset)+40]:
            product=next(p for p in entry['Make'] if p['Id']==item_id)
            out['rows'].append(dict(recipe=f"arrow:{entry['Id']}",ingredient=str(entry['Id']),
                title=entry['NameZh'],amount=1,skill=entry['Skill'],skill_level=1,
                output_amount=product['Amount'],outputs=entry['Make'],file=entry['File']))
        if len(outputs)>max(0,offset)+40:out['next_offset']=max(0,offset)+40
    return out
def pdf_search(c,term,limit,step):
    term=term.strip().removeprefix('pdf.')
    if not term:return []
    rows=c.execute("""SELECT key,title,parts,terms FROM job_docs
        WHERE instr(terms,?) OR key=? OR EXISTS (SELECT 1 FROM json_each(parts) WHERE instr(json_extract(value,'$.text'),?))
        ORDER BY key=? DESC,title=? DESC,instr(terms,?)>0 DESC,length(parts) DESC LIMIT ?""",
        (term.casefold(),term,term,term,term,term.casefold(),max(1,min(10,limit))))
    result=[]
    for key,title,raw,terms in rows:
        chunks=json.loads(raw)
        start=max(1,step)
        # Jump to the first matching caption on a body-only search. Continuations use absolute offsets.
        if start==1 and term!=key and term.casefold() not in terms:
            start=next(i for i,p in enumerate(chunks,1) if term in p['text'])
        group=chunks[start-1:start+2]
        walk=dict(title=title,source='ro-docs · 社区图文',requires='社区版本，核对本服条件。按段续读，本页截图可查表格及细节。',
                  stepStart=start,total=len(chunks),steps=[f"第{p['page']}页 "+p['text'] for p in group],
                  pages=list(dict.fromkeys(p['image'] for p in group)))
        if start+2<len(chunks):walk['nextStep']=start+3
        result.append(dict(id='pdf.'+key,title=title,walkthrough=walk))
    return result


def guide_search(keywords:str,limit:int=5,step:int=1):
    """查攻略。walkthrough 按 step 从 1 开始，每页最多 3 步。“制作箭”查学习任务，“制作箭配方 返魂符”或“制箭 水灵箭矢”查本服 rAthena 配方。“盐酸瓶配方”等以 server_recipe 为准，按成品编号可直接调 recipe。“本服”只查本服流程。“国际服”查国际服流程或要点（summarySteps 为要点条数）。“正文 ”读中文参考，“原文 ”读 iRO 英文档案。加“图文 ”查 ro-docs 文件名、职业、关键词或文档编号。"""
    from wiki_index import find
    with closing(connect()) as c:
        keywords=keywords.strip()
        if keywords.startswith('图文 '):return pdf_search(c,keywords[3:].strip(),limit,step)
        original=keywords.startswith('原文 ')
        text_mode=original or keywords.startswith('正文 ')
        if text_mode:keywords=keywords[3:].strip()
        server_only=not text_mode and keywords.startswith('本服')
        if server_only:keywords=keywords[2:].strip()
        if not keywords:return []
        international=keywords.startswith('国际服') or keywords.casefold().startswith('iro ')
        if international:keywords=keywords.replace('Arrow_Crafting','Arrow Crafting')
        limit=min(max(limit,1),10)
        results=[]
        rows=find(c,'wiki','guide',keywords,limit,guides=True,reading=text_mode,server_only=server_only)
        if not (international or original):
            # Keep the learning quest for 制作箭. Only explicit regional requests
            # may read the community yield tables, even on a body search.
            match=arrow_recipes.guide(c,keywords,step,article=text_mode,
                related=server_only or not rows or any(r['id']==arrow_recipes.PAGE for r in rows))
            # Iron and steel can be crafted themselves and also used to make arrows.
            if server_only or keywords.endswith('配方') or keywords.startswith('配方 '):
                name=keywords.removeprefix('配方 ').removesuffix('配方').strip().casefold()
                ids=c.execute("""SELECT DISTINCT id FROM aliases
                    WHERE src='ra' AND kind='item' AND name=? LIMIT 2""",(name,)).fetchall()
                if len(ids)==1:
                    key=ids[0][0]
                    local=recipe(int(key))
                    if any('output_amount' not in row for row in local['rows']):
                        match=dict(id='ra:item:'+key,title=name+'配方',server_recipe=local)
            if match and (server_only or '配方' in keywords or '制箭' in keywords or '制作箭' in keywords
                          or keywords.casefold() in ('arrow crafting','arrow_crafting')):
                return [match]
            if text_mode or match or keywords=='制作箭':
                rows=[r for r in rows if r['id']!=arrow_recipes.PAGE]
            if match:
                results.append(match)
                rows=rows[:limit-1]
        for r in rows:
            if server_only:
                r['walkthroughs']=[w for w in r['walkthroughs'] if w['source'].startswith('本服流程')]
                continue
            has_iro=any(w['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区')) for w in r.get('walkthroughs',[]))
            if r.get('reading') and (text_mode or (international and not has_iro) or not r.get('walkthroughs') and not r.get('inputs')):
                raw,zh=c.execute('SELECT blocks,zh FROM iro_reading WHERE id=?',(r['id'],)).fetchone()
                r['_machine']=bool(not original and r['reading'].get('zhBlocks'))
                r['_blocks']=json.loads(zh if r['_machine'] else raw)
                if step==1 and text_mode and keywords.casefold() not in {s.casefold() for s in [r['title'],*r['aliases']]}:
                    r['_hit']=next((i for i,line in enumerate(r['_blocks'],1) if keywords.casefold() in line.casefold()),1)
    from instance_pages import INSTANCES
    for r in rows:
        facts=r.get('facts',{})
        out={k:r[k] for k in ('id','title','source','region','requires','steps','start','url','mode') if k in r}
        if r.get('inputs') and r.get('item_id') and not (international or original):
            out['server_recipe']=recipe(int(r['item_id']))
        out['fields']=facts.get('fields',[])[:2]
        walks=r.get('walkthroughs',[])
        script,_,point=keywords.partition(' ')
        file_query=script.startswith(('npc/','_cro/dlc/')) and script.endswith('.txt')
        if file_query:
            # A file lookup must not silently substitute a fuzzy match from another script.
            walks=[w for w in walks if script in (w['file'],*w.get('relatedFiles',[]))
                   and w['source'].startswith('本服流程')
                   and (not point or any(point in step_text for step_text in w['steps']))]
            if not walks:continue
        if file_query or server_only:
            # A shared article can hold different regional requirements and rewards.
            # Only expose the applicable choices until the player picks one.
            if not walks:continue
            matches=[w for w in walks if keywords.casefold() in
                     {s.casefold() for s in (w['title'],*w.get('aliases',[]))}]
            if matches:walks=matches
            if len(walks)>1 and r.get('careerTitle')!=keywords:
                results.append(dict(id=r['id'],title=r.get('zhTitle') or r['title'],
                                    source='本服流程',availableRoutes=[w['title'] for w in walks]))
                continue
        elif '_blocks' in r:
            meta=r['reading']
            source='iRO Wiki · '+('机译参考' if r['_machine'] else '英文原文')+' · '+str(meta['revision'])
            walks=[dict(title=r['title'],source=source,requires='原站短条目，缺少操作步骤。' if meta.get('brief') else '国际服社区参考，按段续读。机译须对照原文和本服脚本。',steps=r['_blocks'])]
            if r.get('iroNote'):walks[0]['requires']=r['iroNote']
            if r.get('iroUnavailable'):
                walks[0]['requires']='国际服原页标注未开放，仅供查阅。'+walks[0]['requires']
        if walks:
            chosen=next((w for w in walks if keywords.strip().casefold() in
                         (w['title'].casefold(),w.get('skill','').casefold(),*(s.casefold() for s in w.get('aliases',[])))),None)
            if chosen is None and international:
                chosen=next((w for w in walks if w['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区'))),None)
            if chosen is None and not international and r.get('careerTitle')==keywords:
                chosen=next((w for w in walks if w['source'].startswith('本服流程')),None)
            if chosen is None and (len(walks)==1 or r.get('relatedRoute') or sum(w['source'].startswith('本服流程') for w in walks)==1):
                chosen=walks[0]
            if chosen:
                start=max(1,r.get('_hit',step))
                total=len(chosen['steps'])
                walk=dict(title=chosen['title'],source=chosen['source'],requires=chosen['requires'],
                          stepStart=start,total=total,steps=chosen['steps'][start-1:start+2])
                if chosen.get('summarySteps'):
                    walk['format']='excerpt'
                    walk['summarySteps']=chosen['summarySteps']
                if r.get('iroCoverage')=='partial' and chosen.get('community'):
                    walk['partial']=True
                if chosen.get('community'):walk['community']=chosen['community']
                if chosen.get('evidence'):walk['evidence']=chosen['evidence']
                if chosen.get('official'):walk['official']=chosen['official']
                if chosen.get('origin'):walk['origin']=chosen['origin']
                if r.get('iroCoverage') in ('related','redirect') and not text_mode:
                    walk['origin']=r['relatedRoute']
                    walk['requires']=r['iroNote']+walk['requires']
                if start+2<total:walk['nextStep']=start+3
                if '_blocks' in r:
                    out['walkthrough']=walk
                    for k in ('fields','steps','requires','start','url','source','region','mode'):
                        out.pop(k,None)
                else:
                    if r.get('iroCoverage') and not international and not server_only and not file_query:
                        # Keep original instance coordinates and server-specific references for page lookups.
                        out=dict(id=r['id'],title=r['title'],walkthrough=walk)
                    else:
                        result=dict(id=r['id'],title=r['title'],walkthrough=walk)
                        if facts.get('monsterCorrections'):result['monsterCorrections']=facts['monsterCorrections']
                        results.append(result)
                        continue
            else:out['availableRoutes']=[w['title'] for w in walks]
        page=r['id'].removeprefix('iro.link.')
        if r.get('iroCoverage')=='reference':
            out['reference_note']=r['iroNote']
        if r['id'].startswith('iro.link.') and page in INSTANCES:
            out.update(instance_page=page,reference_coordinates=facts.get('coordinates',[])[:4],
                       reference_note='iRO 社区坐标，按页面顺序列出，需核实本服 NPC 和当前任务阶段。')
        from casual_instances import GUIDES
        if page in GUIDES:out['casualro_reference']=GUIDES[page]
        if facts.get('monsterCorrections'):out['monsterCorrections']=facts['monsterCorrections']
        results.append(out)
    return results
def item_lookup(query:str,offset:int=0,view:str="sources",refine:int=-1):
    """按编号或别名查询资料，如 ra:map:普隆德拉、ra:item:929、ra:monster:1032、ra:skill:228、item:523。ra 为上游基础表，掉率万分比。casualRO 单列本地开发服资料，spawns 中 summon 为脚本召唤、map 为地图刷新，reserved 仅为预留编号。quest_drops 只在对应任务进行中生效，不能作为普通掉落。无前缀走社区索引，制作以 server_recipe 或 recipe(成品编号) 为准，技能额外消耗单列。iro: 只查社区资料。ra:item:编号 可选 view=gear 查装备、卡片或附魔，refine 指定精炼值（卡片填宿主精炼），省略时 per 为每 N 级，refine 为生效条件。view=sets 查询完整套装编号和额外效果。unresolved 表示未知，禁止当作无加成。blocked 仅为原版道具限制，实际以本服为准。"""
    if view!='sources':
        from equipment import lookup_equipment
        return lookup_equipment(query,view,refine,offset)
    from indexed_lookup import lookup
    result=lookup(query)
    if not query.startswith(('iro:','ra:')) and result.get('kind')=='items':
        if result.get('id') and str(result['id']).isdigit():
            local=recipe(int(result['id']))
            if local['rows'] or local.get('arrow_crafting_uses'):
                result['server_recipe']=local
        elif not result.get('count'):
            # Some Chinese names only exist in the server dictionary.
            match=lookup('ra:item:'+query.removeprefix('item:'))
            if match.get('arrow_rule') or match.get('recipes'):result=match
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
    result=dict(source='iRO Wiki',url=r['url'],revision=f.get('revision'),totals=counts,
                next_offset=end if max(counts.values())>end else None,**{k:f.get(k,[])[start:end] for k in keys})
    for w in r.get('walkthroughs',[]):
        if w['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区')):
            result['international_guide']=dict(keywords=w['title'],source=w['source'],total=len(w['steps']))
            if 'official' in w:result['international_guide']['official']=w['official']
            break
    return result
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
from dlc_tools import dlc_search
from pokemon_tools import pokemon_search
TOOLS=[dlc_search,pokemon_search,iro_instance,iro_table,growth_guide,iro_skill_quest,reward_details,find_npc,npc_actions,item_sources,quest_steps,transfers,recipe,guide_search,item_lookup]
