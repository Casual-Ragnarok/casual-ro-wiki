"""Read only matching records. No catalogue deserialization or running daemon."""
import json
import arrow_recipes
from wiki_index import connect,closing,find
from map_names import resolve
class Group:
    def __init__(self,c,kind):
        self.c,self.kind=c,kind
    def items(self):
        yield self.key,self[self.key]
    def __getitem__(self,k):
        row=self.c.execute("SELECT body FROM records WHERE src='iro' AND kind=? AND id=?",(self.kind,k)).fetchone()
        if row is None:raise KeyError(k)
        return json.loads(row[0])
def ra(c,term):
    kind,sep,key=term.partition(':')
    if not sep:kind,key='item',term
    if kind=='map':
        key=resolve(c,key)
        label=c.execute('SELECT zh FROM map_label WHERE code=?',(key,)).fetchone()
        count=c.execute("SELECT count(*) FROM npc WHERE map=? AND x>0 AND y>0 AND name NOT LIKE '#%'",(key,)).fetchone()[0]
        return dict(source='rAthena Renewal',map=key,map_zh=label[0] if label else '',npc_and_portal_count=count,spawns=[json.loads(s) for s, in c.execute("SELECT detail FROM spawns WHERE src='ra' AND map=?",(key,))])
    if kind not in ('item','monster','skill','recipe'):raise ValueError(kind)
    row=c.execute("SELECT body FROM records WHERE src='ra' AND kind=? AND id=?",(kind,key)).fetchone()
    if not row and kind=='item' and not key.isdigit():
        exact=c.execute("""SELECT body FROM records JOIN aliases USING(src,kind,id)
            WHERE src='ra' AND kind='item' AND name=? LIMIT 2""",(key.casefold(),)).fetchall()
        if len(exact)==1:row=exact[0]
    if not row and kind=='monster' and key.isdigit():
        extra=encounter(c,key)
        if extra:
            return dict(source=extra['source'],casualRO=extra,matches=[])
    if not row:
        options=find(c,'ra',kind,key)
        if len(options)!=1:return dict(source='rAthena Renewal',matches=options)
        record=options[0]
    else:record=json.loads(row[0])
    i=record['Id']
    out=dict(source='rAthena Renewal',revision=json.loads(c.execute("SELECT value FROM metadata WHERE name='rathena'").fetchone()[0])['revision'],record=record)
    if kind=='item':
        from equipment import preview
        out['use']=preview(c,record)
        info=json.loads(c.execute('SELECT body FROM item_text WHERE id=?',(i,)).fetchone()[0])
        if info['desc']:
            out['client_description']=info['desc']
            out['client_review']=info['state']
        if info.get('server'):out['server_notes']=info['server']
        if info['effect']:out['script_effect']=info['effect']
        if info['bonus']:out['fixed_bonus']=info['bonus']
    if kind=='skill':
        if i==147:
            out['crafting']=dict(guide_search=arrow_recipes.TITLE,rule=arrow_recipes.RULE,file=arrow_recipes.FILE)
        guide=c.execute('SELECT body FROM skill_routes WHERE skill=?',(record['Name'],)).fetchone()
        if guide:
            route=json.loads(guide[0])
            out['learning_route']=route
            job=route['file'].split('/')[-1].split('_')[0].title()
            slug=job+'_Skill_Quest'
            ref=c.execute("SELECT body FROM records WHERE src='wiki' AND kind='guide' AND id=?",('iro.link.'+slug,)).fetchone()
            if ref:
                r=json.loads(ref[0])
                out['iro_reference']=dict(source='iRO Wiki',page=slug,url=r['url'],revision=r['facts']['revision'])
        out['teachers']=[]
        for n,name,m,x,y,lv,file,line,op in c.execute("""
            SELECT n.id,n.name,n.map,n.x,n.y,a.value,a.file,a.line,a.op FROM actions a JOIN npc n ON n.id=a.npc
            WHERE (a.op='learn_skill' AND a.target=?) OR (a.op='skill_choice' AND a.target=?) ORDER BY n.id,a.line""",
            (record['Name'],str(i))):
            locations=[(n,name,m,x,y)]
            if not m:
                locations=c.execute("SELECT id,name,map,x,y FROM npc WHERE kind=? AND map<>''",
                                    ('duplicate('+name.split('::')[-1]+')',)).fetchall() or locations
            evidence=[dict(op=cmd,target=t,value=v,line=l) for cmd,t,v,l in c.execute("""
                SELECT op,target,value,line FROM actions WHERE npc=? AND line BETWEEN ? AND ?
                AND op IN ('delitem','level_check','checkquest') ORDER BY line""",(n,line-25,line))]
            for cid,label,field,xx,yy in locations:
                out['teachers'].append(dict(npc=cid,script_npc=n,name=label,map=field,x=xx,y=yy,level=lv,
                    file=file,line=line,menu_candidate=op=='skill_choice',nearby_evidence=evidence))
        if out['teachers']:out['warning']='附近检查和扣除记录可能跨分支，授予地点未必是任务起点。'
    if kind=='item':
        out['skill_uses']=[s for s, in c.execute('SELECT skill FROM skill_materials WHERE item=? ORDER BY skill',(i,))]
        out['reward_links']=[dict(kind=k,role=role,rows=count) for k,role,count in c.execute('''
            SELECT r.kind,l.role,count(*) FROM reward_link l JOIN reward r USING(n)
            WHERE l.item=? GROUP BY r.kind,l.role ORDER BY r.kind,l.role''',(i,))]
        for exchange_kind,field in [('barters','barters'),('arrows','arrow_crafting')]:
            for direction,suffix in [('output',''),('input','_uses')]:
                out[field+suffix]=[json.loads(body) for body, in c.execute('''
                    SELECT e.body FROM exchange_items x JOIN exchanges e USING(kind,n)
                    WHERE x.item=? AND x.direction=? AND x.kind=? ORDER BY x.n''',(i,direction,exchange_kind))]
        if out['arrow_crafting'] or out['arrow_crafting_uses']:
            out['arrow_rule']=arrow_recipes.RULE
        out['drops']=[]
        for m,name,rate,category in c.execute("""SELECT d.mob,r.title,d.rate,d.category FROM drops d JOIN records r ON r.src=d.src AND r.id=d.mob AND r.kind='monster' WHERE d.src='ra' AND d.item=?""",(i,)):
            out['drops'].append(dict(mob=m,name=name,rate=int(rate),category=category,maps=[a for a, in c.execute("SELECT DISTINCT map FROM spawns WHERE src='ra' AND mob=?",(m,))]))
        for field,column in [('recipes','item'),('used_in','ingredient')]:
            out[field]=[json.loads(v) for v, in c.execute("SELECT body FROM records WHERE src='ra' AND kind='recipe' AND id IN (SELECT recipe FROM recipes WHERE src='ra' AND "+column+"=?)",(i,))]
    if kind in ('item','monster'):
        conditional=quest_drops(c,kind,i)
        if conditional:out['quest_drops']=conditional
    if kind=='monster':
        out['spawns']=[json.loads(v) for v, in c.execute("SELECT detail FROM spawns WHERE src='ra' AND mob=?",(i,))]
        if extra:=encounter(c,i):out['casualRO']=extra
    return out

def encounter(c,key):
    row=c.execute("SELECT body FROM records WHERE src='iro' AND kind='monsters' AND id=?",(str(key),)).fetchone()
    if row:return json.loads(row[0]).get('casualRO')

def quest_drops(c,kind,key,map_name=''):
    column={'item':'item','monster':'mob'}[kind]
    output=[]
    for quest,title,item,mob,rate in c.execute(
            'SELECT quest,title,item,mob,rate FROM quest_drop WHERE '+column+'=? ORDER BY quest,mob,item',(str(key),)):
        maps=[m for m, in c.execute("SELECT DISTINCT map FROM spawns WHERE src='ra' AND mob=? ORDER BY map",(mob,))]
        if map_name and map_name not in maps:continue
        output.append(dict(requires_active_quest=quest,quest_title=title,item=item,mob=mob,rate=rate,maps=maps))
    return output

def lookup(term):
    from lookup import query
    with closing(connect()) as c:
        if term.startswith('ra:'):return ra(c,term[3:])
        term=term.removeprefix('iro:')
        prefix,sep,value=term.partition(':')
        kind={'item':'items','monster':'monsters','shop':'shops','map':'maps'}.get(prefix,'items')
        if not sep:value=term
        key=value.strip().casefold()
        if not key:raise ValueError('empty query')
        data={k:Group(c,k) for k in ['items','monsters','shops','guides']}
        if kind=='maps':
            key=resolve(c,key,'iro')
            term='map:'+key
            data['monsters']={m:data['monsters'][m] for m, in c.execute("SELECT DISTINCT mob FROM spawns WHERE src='iro' AND map=?",(key,))}
            data['shops']={k:json.loads(v) for k,v in c.execute("SELECT id,body FROM records WHERE src='iro' AND kind='shops'")}
        else:
            exact=c.execute("SELECT id FROM records WHERE src='iro' AND kind=? AND id=? COLLATE NOCASE",(kind,key)).fetchall()
            if not exact:exact=c.execute("SELECT DISTINCT id FROM aliases WHERE src='iro' AND kind=? AND name=?",(kind,key)).fetchall()
            if not exact:
                exact=c.execute("SELECT DISTINCT id FROM aliases WHERE src='iro' AND kind=? AND instr(name,?)>0",(kind,key)).fetchall()
            if len(exact)!=1:
                results=[]
                for i, in exact[:50]:
                    v=data[kind][i]
                    results.append((i,v.get('name') or v.get('display_hint'),v.get('aliases',[])))
                return dict(kind=kind,count=len(exact),candidates=results)
            i=exact[0][0]
            data[kind].key=i
        return query(data,term)
