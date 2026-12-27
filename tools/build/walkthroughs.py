"""Render verified task data, retaining a separate provenance for each route."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JOBS = dict(zip("AC AL MG SM MC TF KN PR WZ HT CR MO AS BS AM RG BA DC SA".split(),
                "Archer Acolyte Mage Swordman Merchant Thief Knight Priest Wizard Hunter Crusader Monk Assassin Blacksmith Alchemist Rogue Bard Dancer Sage".split()))


def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf8"))


def add_walkthroughs(c, rows):
    by_id = {r['id']:r for r in rows}
    routes = load('content/casualro/job-walkthroughs.json')
    for code, route in routes.items():
        route.setdefault('requires','普通初心者，默认 Job 10、基本技能 9 级。')
        route['source'] = '本服流程 · CasualRO 0101'
        row=by_id['kr.job.'+code if code.isdecimal() else code]
        row['walkthroughs'] = [route]
        for alias in route.get('aliases',[]):
            if alias not in row['aliases']:row['aliases'].append(alias)
        if route['title']!=row['title'] and route['title'] not in row['aliases']:
            row['aliases'].append(route['title'])
    services_by_page=load('content/casualro/career-services.json')
    for slug,route in load('content/casualro/entrance-walkthroughs.json').items():
        services_by_page.setdefault(slug,[]).append(route)
    for group in ('enchant','npc'):
        for slug,route in load(f'content/casualro/{group}-walkthroughs.json').items():
            services_by_page.setdefault(slug,[]).append(route)
    for slug, services in load('content/casualro/episode-walkthroughs.json').items():
        services_by_page.setdefault(slug,[]).extend(services)
    for slug, services in services_by_page.items():
        row=by_id['iro.link.'+slug]
        for service in services:
            service.setdefault('source','本服流程 · CasualRO 0101')
            row.setdefault('walkthroughs',[]).append(service)
            for name in [service['title'],*service['aliases']]:
                if name not in row['aliases']:row['aliases'].append(name)
    # Keep source tables intact and point both regional pages at a single local route.
    for code,name in enumerate(('Swordman','Mage','Archer','Acolyte','Merchant','Thief'),1):
        by_id['iro.link.'+name+'_Job_Change_Guide']['relatedRoute']='kr.job.'+str(code)
    for code,name in {11:'Hunter',12:'Assassin',14:'Crusader',16:'Sage',18:'Alchemist',19:'Bard',4047:'TaeKwon_Master'}.items():
        by_id['iro.link.'+name+'_Job_Change_Guide']['relatedRoute']='kr.job.'+str(code)
    for code, name in {
        23:'Super_Novice',7:'Knight',8:'Priest',9:'Wizard',10:'Blacksmith',15:'Monk',17:'Rogue',
        20:'Dancer',4049:'Soul_Linker',4054:'Rune_Knight',4055:'Warlock',4056:'Ranger',4057:'Arch_Bishop',
        4058:'Mechanic',4059:'Guillotine_Cross',4066:'Royal_Guard',4067:'Sorcerer',4068:'Maestro',
        4069:'Wanderer',4070:'Sura',4071:'Geneticist',4072:'Shadow_Chaser',4215:'Rebel'
    }.items():
        by_id['iro.link.'+name+'_Job_Change_Guide']['relatedRoute']='kr.job.'+str(code)
    by_id['iro.link.Rebirth']['relatedRoute']='iro.link.Rebirth_Walkthrough'
    for row in rows:
        if 'relatedRoute' in row:
            route=by_id[row['relatedRoute']]['walkthroughs'][0]
            row['relatedTitle']=route['title']

    for rid, route in load('content/casualro/fourth-job-walkthroughs.json').items():
        row = by_id[rid]
        row['walkthroughs'] = [route]
        row['routeCategory'] = '四转'
        for alias in (route['alias'],route['alias']+'转职'):
            if alias not in row['aliases'] and alias!=row['title']:
                row['aliases'].append(alias)

    names = load('sources/zh-CN/items.json')
    def item(i):
        return names.get(str(i),'道具')+' #'+str(i)
    def materials(cost):
        return '、'.join(item(m['item'])+' × '+str(m['amount']) for m in cost)
    def place(p):
        name=p['name'].split('#')[0]
        if name=='¡¡':name='闪光物'
        return f"{name}（{p['map']} {p['x']},{p['y']}）"
    def render(s):
        parts = [place(s['at']),s.get('action','与 NPC 交谈。')]
        if s.get('alternatives'):
            parts.append('其他候选地点有'+'、'.join(map(place,s['alternatives']))+'。')
        if s.get('find_one'):
            parts.append('按指定地点取得其中一种物品，分别为'+'、'.join(map(item,s['find_one']))+'。')
        if s.get('consume'):
            parts.append('所需材料为'+materials(s['consume'])+'。')
        if s.get('random_one_of'):
            parts.append('以 NPC 随机指定的一组为准。'+' '.join(f"第{i}组为{materials(g['consume'])}。" for i,g in enumerate(s['random_one_of'],1)))
        if s.get('zeny'):
            parts.append(f"准备 {s['zeny']} Zeny。")
        if s.get('receive'):
            parts.append('取得'+item(s['receive'])+'。')
        if s.get('answers'):
            parts.append('依次回答 '+' → '.join(s['answers'])+'。')
        return ' '.join(parts)
    teachers=load('content/casualro/skill-teachers.json')
    teachers.update(load('content/casualro/second-skill-teachers.json'))
    for skill, body in c.execute('SELECT * FROM skill_routes ORDER BY rowid'):
        r = json.loads(body)
        row = by_id['iro.link.'+JOBS[skill.split('_')[0]]+'_Skill_Quest']
        req = [r.get('base_class') or r['base_job']]
        if r.get('job_level'):req.append('Job '+str(r['job_level'])+' 起')
        if r.get('job_level_exempt'):req.append(str(r['job_level_exempt'])+'免职业等级要求')
        if r.get('requires'):req.append('前置技能 '+'、'.join(map(str,r['requires'])))
        walk = dict(title=r['title'],skill=skill,source='rAthena 复兴版 · 任务技能',file=r['file'],
                    requires='，'.join(req)+'。'+r['tip'],steps=[render(s) for s in r['steps']])
        local=teachers.pop(skill,None)
        if local:
            if 'places' in local:
                aliases=list(local.get('aliases',[]))
                places=dict(local['places'])
                changes=dict(local.get('actions',{}))
                extra=dict(local.get('alternatives',{}))
                visited=set()
                for i,step in enumerate(r['steps']):
                    if str(i) in changes:
                        step['action']=changes.pop(str(i))
                    for at in [step['at'],*step.get('alternatives',[])]:
                        key=f"{at['map']},{at['x']},{at['y']}"
                        spot=places.get(key)
                        if not spot or spot['name']!=at['name']:
                            raise ValueError('Recheck local teacher for '+skill+' at '+key)
                        visited.add(key)
                        at['name']=spot['teacher']
                        if at['name'] not in aliases:aliases.append(at['name'])
                    if str(i) in extra:
                        step.setdefault('alternatives',[]).extend(extra.pop(str(i)))
                if changes or extra or visited!=set(places):
                    raise ValueError('Recheck local steps for '+skill)
            else:
                if any(local[k]!=r['start'][k] for k in ('map','x','y')):
                    raise ValueError('Recheck teacher location for '+skill)
                aliases=[local['teacher']]
                for step in r['steps']:
                    at=step['at']
                    if at==r['start']:
                        at['name']=local['teacher']
                    elif at['name'].split('#')[0]=='Bag Seller':
                        at['name']=local['bagSeller']
                        aliases.append(at['name'])
                    else:
                        raise ValueError('Recheck local step for '+skill)
            walk.update(source='本服流程 · CasualRO 0101 任务技能',aliases=aliases+[skill],
                        requires='，'.join(req)+'。'+local['tip'],steps=[render(s) for s in r['steps']])
            files=[r['file'],*local.get('relatedFiles',[])]
            walk['relatedFiles']=files[1:]+['_cro/dlc/0101-zh-cn/'+f for f in files]
            for alias in aliases:
                if alias not in row['aliases']:row['aliases'].append(alias)
        if not any(x.get('skill')==skill for x in row.setdefault('walkthroughs',[])):
            row['walkthroughs'].append(walk)
        for alias in [r['title'],skill]:
            if alias not in row['aliases']:row['aliases'].append(alias)
    if teachers:raise ValueError('Missing skill routes: '+repr(sorted(teachers)))
