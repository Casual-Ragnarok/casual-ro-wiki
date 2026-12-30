"""Export the read-only search catalogue for browsers without a local server."""
from collections import defaultdict
from urllib.parse import quote
from wiki_index import ROOT, connect, closing, pack, read, source
from casual_instances import GUIDES
import json
from item_details import export_items, item_fields
from localize import NAMES, guide, export, prepare, regional_name, reference_name

GROUPS = {
    'jobs': ['职业相关', '转职', '一转', '二转', '三转', '四转', '扩展职业'],
    'skills': ['任务技能','技能资料'], 'instances': ['副本相关'], 'recipes': ['配药', '技能制作', '装备附魔', 'NPC 制作'],
}


def build():
    rows = []
    def add(group, src, title, key='', hint='', details=None, href='', english=None, *, reference=False):
        zh=title
        if key and not reference:
            zh = regional_name(src,group,key,english or title) or NAMES.get(group,{}).get(str(key),title)
        rows.append([group, src, zh, str(key), hint, details or {}, href, english or title])

    import episode_timeline
    rows.extend(episode_timeline.portal_rows())
    guides=read('data/catalog.json')
    prepare(guides)
    by_id={r['id']:r for r in guides}
    for chapter in episode_timeline.chronology()['chapters']:
        for _,key in chapter['guides']:
            if key not in by_id:
                raise ValueError('Unknown chapter guide '+key)
    for r in guides:
        group = next((k for k, cats in GROUPS.items() if r['category'] in cats), 'quests')
        title = r['title']
        if r['category']=='活动相关' or ('event' in title.lower() and r['id']!='iro.link.Cool_Event'):
            group = 'events'
        elif r['id'] in ('iro.link.Episode','iro.link.Episode_Ragnarok'):
            group = 'episodes'
        elif any(x in title.lower() for x in ('novice training', 'eden group', 'beginner', 'newbie')):
            group = 'start'
        routes = r.get('walkthroughs') or by_id.get(r.get('relatedRoute') or r.get('iroRoute'),r).get('walkthroughs',[])
        if r.get('iroCoverage') in ('related','redirect'):
            routes=[w for w in routes if w['title']==r['relatedTitle']]
        steps = [text for w in routes for text in [w['source']+' · '+w['title'],w['requires'],*(f'{n}. {s}' for n,s in enumerate(w['steps'],1))]]
        if r.get('iroCoverage') in ('guide','event','related','redirect') and routes:
            # Keep the home search lightweight. The linked guide contains every section.
            steps=[routes[0]['title'],routes[0]['requires'],'打开攻略查看完整步骤。']
        if group=='episodes':
            steps=['国际服社区资料，章节次序与韩服首发年表分开记录。',
                   '打开攻略查看国际服章节关系图。' if r['id'].endswith('_Ragnarok') else
                   '打开攻略查询国际服的章节推进与跳过券说明。道具和适用条件请以对应服务器为准。']
        add(group, r['region'] if r['region'] in ('kRO','iRO') else r['source'], guide(r)[0], '',
            ' · '.join([r['category'],'离线流程' if routes else r['mode'],*r['aliases']]),
            {'来源':routes[0]['source'] if routes else r['source'], '步骤':steps or r.get('steps'), '起点':None if routes else r.get('start'),
             **({'资料说明':r['iroNote']} if r.get('iroCoverage')=='reference' else {})},
            'guides.html?id='+quote(r['id'],safe=''),guide(r)[1])
    from dlc_tools import feature_guides
    for r in feature_guides():
        status = {'configured':'脚本配置，开放情况以游戏内为准','formal':'正式入口','sweep':'走访测试','off':'未加载'}
        steps = []
        for n,s in enumerate(r['steps'],1):
            world = {0:'原世界 · ',1:'宝可梦世界 · '}.get(s.get('world'),'')
            if 'map' not in s:
                steps.append(f"{n}. {s['display']}\n{s['goal']}")
                continue
            steps.append(f"{n}. {world}{s['display']} · {s['map']} ({s['x']}, {s['y']})\n{s['goal']}")
        fields={'来源':'DLC '+r['dlc']+' · '+status.get(r['status'],r['status'])}
        english={'0307':'Pokémon World','0308':'Hidden World Quest','0208':'Artifact Awakening'}.get(r['dlc'])
        if r.get('href')=='eggs.html':
            fields.update(收录=r['coverage'],读图=r['requirements'])
            english='Pokémon World · Egg Gallery'
        else:
            fields.update(条件=r['requirements'],奖励=r['reward'])
        fields.update(步骤=steps,提示=r.get('training'))
        add('local','CasualRO',r['title'],r['dlc'],' · '.join(r['aliases']),fields,r.get('href',''),english)
    for slug, r in GUIDES.items():
        name = {'Airship_Crash':'飞空艇坠落地','Tomb_of_Remorse':'悔恨之墓',
                'Infinity_Space':'无限空间','Sanctuary_Purification':'圣域净化',
                'EDDA_Fall_of_Glast_Heim':'克雷斯特汉姆的陨落'}[slug]
        add('instances','CasualRO',name,'',r.get('npc','')+' · '+slug.replace('_',' '),
            {'来源':r['source'],'入口':r.get('entry'),'步骤':r['steps'],'脚本':r['script']},english=slug.replace('_',' '))
    names = {**read('sources/item-zh.json'),**{k:[v] for k,v in NAMES['items'].items()}}
    world = defaultdict(list)
    shop_maps = defaultdict(list)
    links = defaultdict(lambda: defaultdict(list))
    for key,mob in read('content/casualro/monster-encounters.json')['monsters'].items():
        for spawn in mob.get('spawns',[]):
            kind='本服地图刷新' if spawn['kind']=='map' else '本服脚本召唤'
            links['monster',key][kind].append(spawn['area'])
        if mob.get('note'):links['monster',key]['本服说明']=mob['note']
    with closing(connect()) as c:
        export_items(c)
        for src, m, mob, detail in c.execute('SELECT src,map,mob,detail FROM spawns ORDER BY src,map,mob'):
            world[src,m].append(mob)
            if src == 'ra':
                links['monster',mob]['栖息地图'].append([m, json.loads(detail)['Amount']])
        for item, mob, rate, category in c.execute("SELECT item,mob,rate,category FROM drops WHERE src='ra' ORDER BY item,mob"):
            label = ('MVP ' if category == 'MvpDrops' else '') + f'{int(rate)/100:g}%'
            links['item',item]['掉落魔物'].append([mob,label])
            links['monster',mob]['掉落道具'].append([item,label])
        for item,mob,rate,q in c.execute("SELECT item,mob,rate,quest FROM quest_drop ORDER BY quest,mob,item"):
            label=f'#{q} · {rate/100:g}%'
            links['item',item]['任务限定魔物'].append([mob,label])
            links['monster',mob]['任务限定掉落'].append([item,label])
        en_items = {i:[title] for i,title in c.execute("SELECT id,title FROM records WHERE src='ra' AND kind='item'")}
        for src, k, id_, title, body in c.execute("SELECT src,kind,id,title,body FROM records WHERE kind NOT IN ('guide','guides') ORDER BY src,kind,id"):
            d = json.loads(body)
            if src == 'iro':
                aliases = d.get('aliases') or []
                if k=='shops':
                    for loc in d.get('locations',[]):
                        shop_maps[loc[0]].append(id_)
                if d.get('references'):
                    detail={'资料类型':'国际服攻略引用','出处':[ref['title'] for ref in d['references']]}
                    if local:=d.get('casualRO'):
                        detail.update({k:v for k,v in links['monster',id_].items() if k.startswith('本服')})
                        if local.get('database'):
                            detail['本服模组']=f"{local['code']} · Lv. {local['level']} · HP {local['hp']:,}"
                        if any(ref.get('sourceId') for ref in d['references']):
                            detail['资料类型']='国际服攻略 · 按本服编号对照'
                    if stats:=d.get('communityStats'):
                        detail['Divine Pride · iRO']=f"{stats['name']} · Lv. {stats['level']} · HP {stats['hp']:,}"
                    add('mobs','iRO',reference_name(id_,d) or title,id_,' · '.join([title,*aliases]),
                        detail,
                        'lookup.html#monsters='+id_,title,reference=True)
                    continue
                add({'items':'items','monsters':'mobs','shops':'shops'}[k], 'iRO',
                    (aliases or [title])[0], id_, ' · '.join(dict.fromkeys([title,*aliases])),
                    {'地图':[v[0] for v in d.get('maps',[])], '等级':d.get('level')},
                    'lookup.html#'+k+'='+id_,title)
                continue
            if k == 'recipe':
                add('recipes','rAthena',item_name(d['Item'],names),id_, '制作配方',
                    {'材料':[item_name(i,names)+' × '+str(n) for i,n in d['Inputs']],
                     '技能编号':d.get('Skill'),'等级':d.get('Level'),
                     'ingredients':[item_name(i,en_items)+' × '+str(n) for i,n in d['Inputs']]},
                    english=item_name(d['Item'],en_items))
                continue
            fields={'类型':'Type','买价':'Buy','卖价':'Sell','重量（十分之一）':'Weight',
                    '等级':'Level','生命值':'Hp','基础经验':'BaseExp','职业经验':'JobExp',
                    '最高等级':'MaxLevel','装备等级':'EquipLevelMin','攻击':'Attack','防御':'Defense'}
            aliases = names.get(id_,[]) if k=='item' else []
            hint = ' · '.join(dict.fromkeys(x for x in [title,d.get('AegisName'),d.get('Name'),*aliases] if x))
            detail={label:d[key] for label,key in fields.items() if key in d} | links[k,id_]
            if k=='item':item_fields(d,detail)
            add({'item':'items','monster':'mobs','skill':'skills'}[k],'rAthena',
                (aliases or [title])[0],id_,hint,detail,english=title)
        for name,m,x,y,file,line,kind,zh in c.execute("SELECT name,map,x,y,file,line,kind,name_zh FROM npc WHERE map!='' AND x>0 AND y>0 AND name NOT LIKE '#%' ORDER BY map,name,x,y"):
            typ = '传送点' if kind in ('warp','warp2') else '复制节点' if kind.startswith('duplicate(') else '脚本节点'
            add('npcs','rAthena',zh or name,'',f'{m}  {x}  {y} · {typ}',{'地图':m,'坐标':[x,y],'类型':typ,'脚本':f'{file}  L{line}'},english=name)
        counts=dict(c.execute("""SELECT map,count(*) FROM npc WHERE map!='' AND x>0 AND y>0
            AND name NOT LIKE '#%' GROUP BY map"""))
        for src,m,aliases in c.execute("""SELECT w.src,w.code,l.aliases FROM world_map w
                JOIN map_label l ON w.code=l.code ORDER BY w.src DESC,w.code"""):
            ids=list(dict.fromkeys(world[src,m]))
            shops=list(dict.fromkeys(shop_maps[m])) if src=='iro' else []
            details={'mapAliases':json.loads(aliases),'魔物编号':ids}
            if shops:details['商店编号']=shops
            if src=='ra' and counts.get(m):details['NPC 与传送点']=counts[m]
            add('maps','iRO' if src=='iro' else 'rAthena',m,m,'',details,
                'lookup.html?map='+quote(m) if src=='iro' and ids else '')
    for q in source('quest_db'):
        add('quests','rAthena',q.get('Title') or str(q['Id']),q['Id'],'任务记录',
            {'时限':q.get('TimeLimit'),'目标':q.get('Targets')})
    tpl = (ROOT/'web/home.html').read_text('utf8')
    (ROOT/'index.html').write_text(tpl.replace('/*PORTAL*/',export(rows)),encoding='utf8',newline='\n')
    import egg_guide
    (ROOT/'eggs.html').write_text(egg_guide.render(ROOT),encoding='utf8',newline='\n')
    (ROOT/'episodes.html').write_text(episode_timeline.render(),encoding='utf8',newline='\n')
    print(len(rows),'portal records')


def item_name(key,names):
    return (names.get(str(key)) or ['道具'])[0]+' #'+str(key)
