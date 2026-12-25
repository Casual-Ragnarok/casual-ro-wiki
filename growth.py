"""Read-only Renewal progression evidence, pinned to the NPC and DB import revision."""
from wiki_index import source,pack,connect,closing
import json
EDEN='npc/re/quests/eden/'
# First contact for ordinary class changes. Later examiners remain in growth_jobs.
CONTACTS={
    'swordman':15,'archer':15,'acolyte':16,'thief':15,'mage':15,'merchant':15,
    'knight':45,'crusader':12,'hunter':81,'bard':30,'dancer':26,'priest':35,'monk':21,
    'assassin':50,'rogue':57,'wizard':32,'sage':198,'blacksmith':46,'alchemist':23,
    'archbishop':30,'guillotine_cross':25,'mechanic':19,'ranger':27,'rune_knight':23,'warlock':73,
    'genetic':21,'minstrel':20,'royal_guard':21,'shadow_chaser':20,'sorcerer':19,'sura':21,'wanderer':21}
CAREERS=[
 ('swordman','knight','LordKnight','rune_knight'),('swordman','crusader','Paladin','royal_guard'),
 ('archer','hunter','Sniper','ranger'),('archer','bard','Clown','minstrel'),('archer','dancer','Gypsy','wanderer'),
 ('acolyte','priest','HighPriest','archbishop'),('acolyte','monk','Champion','sura'),
 ('thief','assassin','AssassinCross','guillotine_cross'),('thief','rogue','Stalker','shadow_chaser'),
 ('mage','wizard','HighWizard','warlock'),('mage','sage','Professor','sorcerer'),
 ('merchant','blacksmith','WhiteSmith','mechanic'),('merchant','alchemist','Creator','genetic')]

def career(c,job):
    def stage(key):
        line=CONTACTS.get(key)
        row=c.execute('SELECT name,map,x,y,file,line FROM growth_jobs WHERE job=? AND (line=? OR ? IS NULL) ORDER BY line LIMIT 1',(key,line,line)).fetchone()
        if not row:raise ValueError(key)
        info=dict(job=key,contact=point(row))
        slug={'archbishop':'Arch_Bishop','genetic':'Geneticist','minstrel':'Maestro'}.get(key,key.title())+'_Job_Change_Guide'
        link=c.execute("SELECT body FROM records WHERE src='wiki' AND id=?",('iro.link.'+slug,)).fetchone()
        if link:info['iro_reference']=json.loads(link[0])['url']
        return info
    return [[stage(k) for k in branch] for branch in CAREERS if job.casefold() in [j.casefold() for j in branch]]

BOARDS=[
 (11,25,'11-25',range(11115,11125)),(26,40,'26-40',range(8266,8280)),
 (41,55,'41-55',range(12072,12089)),(55,70,'56-70',[3250,3251,3252,*range(3254,3264)]),
 (71,85,'71-85',[*range(10102,10124),5055,5056,5057]),
 (86,90,'86-90',range(4167,4181)),(91,99,'91-99',range(4181,4197)),
 (100,110,'eden_100_111',[*range(13002,13027),*range(13040,13050)]),
 (111,120,'eden_111_120',range(13067,13101)),(121,130,'eden_121_130',range(13106,13143)),
 (131,140,'eden_131_140',range(13143,13169))]
COURSES=[
 (12,19,7128,7132,604),(20,25,7133,7137,838),(26,32,7138,7141,1030),
 (33,39,7142,7146,1173),(40,49,7147,7151,1363),(50,59,7152,7155,1363),
 (60,None,7156,7159,1632),(60,69,7214,7218,2882),(70,79,7219,7222,3065),
 (80,89,7223,7228,3195),(90,99,7229,7232,3339),(100,None,7233,7237,3489)]

def index_growth(c):
    c.executescript("""
    CREATE TABLE quest_info(id INTEGER PRIMARY KEY,body TEXT);
    CREATE TABLE eden_weapons(body TEXT);
    CREATE TABLE growth_jobs(job TEXT,name TEXT,map TEXT,x INTEGER,y INTEGER,file TEXT,line INTEGER);
    """)
    mobs={r['AegisName']:r['Id'] for r in source('mob_db')}
    for r in source('quest_db'):
        for t in r.get('Targets',[]):
            if t.get('Mob') in mobs:t['mob_id']=mobs[t['Mob']]
        c.execute('INSERT INTO quest_info VALUES(?,?)',(r['Id'],pack(r)))
    for r in source('eden_weapons'):c.execute('INSERT INTO eden_weapons VALUES(?)',(pack(r),))
    for row in c.execute("""SELECT name,map,x,y,file,line FROM npc WHERE file LIKE '%/jobs/%'
        AND map<>'' AND (kind='script' OR kind LIKE 'duplicate(%') ORDER BY file,line"""):
        key=row[4].split('/')[-1].split('.')[0]
        c.execute('INSERT INTO growth_jobs VALUES(?,?,?,?,?,?,?)',(key,*row))

def point(row):
    return dict(zip(('name','map','x','y','file','line'),row))

def quest(c,q,locations=True):
    hit=c.execute('SELECT body FROM quest_info WHERE id=?',(q,)).fetchone()
    if not hit:return None
    info=json.loads(hit[0])
    if locations:
        for t in info.get('Targets',[]):
            if 'mob_id' in t:
                t['spawns']=[dict(map=m,amount=a) for m,a in c.execute("""
                    SELECT map,sum(json_extract(detail,'$.Amount')) FROM spawns
                    WHERE src='ra' AND mob=? GROUP BY map ORDER BY 2 DESC,map LIMIT 5""",(str(t['mob_id']),))]
    return info

def growth_guide(topic:str,level:int=0,job:str='',offset:int=0,limit:int=8):
    """原版成长查询。topic 用 eden 查等级任务和装备训练，weapons 查职业武器，rebirth 查首次进阶，career 查常规职业转职起点与分支，jobs 查转职相关 NPC。job 可用 Hunter、rune_knight 等英文名。静态线索需在本服复核。"""
    result=dict(source='rAthena Renewal',topic=topic)
    with closing(connect()) as c:
        result['revision']=json.loads(c.execute("SELECT value FROM metadata WHERE name='rathena'").fetchone()[0])['revision']
        def actor(file,line):
            return point(c.execute('SELECT name,map,x,y,file,line FROM npc WHERE file=? AND line=?',(file,line)).fetchone())
        def page(rows):
            start=max(0,offset)
            end=start+max(1,min(limit,20))
            result.update(total=len(rows),rows=rows[start:end],next_offset=end if end<len(rows) else None)
        if topic=='rebirth':
            result.update(requirements='普通二转，Base 至少 99，Job 至少 50，限脚本职业范围。',steps=[])
            for line,note in [(215,'进度为 0 时捐款 1,285,000 Zeny，已捐款跳过。'),(262,'阅读伊美乐之书，推进到阶段 2。'),
                              (348,'触碰伊美乐之心，前往女武神殿。'),(43,'负重和 Zeny 均清零，卸下手推车、猎鹰和坐骑，分配完技能点。确认后成为进阶初心者。')]:
                result['steps'].append(dict(at=actor('npc/jobs/valkyrie.txt',line),action=note))
            result['after']='进阶角色再次阅读书籍，可进入女武神殿寻找对应进阶二转导师。'
        elif topic=='career':
            if not job:raise ValueError('请指定职业，例如 knight')
            result['branches']=career(c,job)
            result['order']=['一转','普通二转','进阶二转','三转']
            result['notes']=['启用基础技能检查时，一转要求 NV_BASIC 达到 9 级。',
                '普通二转通常要求 Job 40。选择进阶路线时，普通二转后查 rebirth，再从进阶初心者回对应一转导师。',
                '进阶二转须匹配原职业记录。三转按各自任务判定，列表不表示进阶二转是所有三转任务的必经条件。']
        elif topic=='jobs':
            rows=c.execute("SELECT job,name,map,x,y,file,line FROM growth_jobs ORDER BY file,line")
            page([dict(job=r[0],**point(r[1:])) for r in rows if not job or job.casefold()==r[0].casefold()])
            result['warning']='按脚本列出相关 NPC，含考场和中途角色，源码排列不代表任务顺序。'
        elif topic=='weapons':
            page([r for body, in c.execute('SELECT body FROM eden_weapons') if (r:=json.loads(body)) and
                  (not job or any(v.casefold()==job.casefold() for _,v in r['any_of']))])
            result['warning']='按 Class、BaseClass 或 BaseJob 及任务进度核对，武器为候选，不是全部发放。'
        elif topic=='eden':
            if level<1:raise ValueError('请提供 Base 等级')
            def contacts(file):
                return [point(r) for r in c.execute("""SELECT name,map,x,y,file,line FROM npc
                    WHERE file=? AND map='moc_para01' AND kind='script' ORDER BY line""",(EDEN+file+'.txt',))]
            result.update(registration=contacts('eden_common')[0],boards=[],equipment=[])
            hunts=[]
            for lo,hi,file,ids in BOARDS:
                if lo<=level<=hi:
                    result['boards'].append(dict(levels=[lo,hi],contacts=contacts(file)))
                    hunts.extend(r for q in ids if (r:=quest(c,q,False)) and r.get('Targets'))
            page(hunts)
            def instructor(line):return actor(EDEN+'eden_quests.txt',line)
            for lo,hi,first,last,line in COURSES:
                if level<lo or (hi and level>hi):continue
                basic=first<7200
                result['equipment'].append(dict(levels=[lo,hi],start=instructor(23 if basic else 2462),
                    field=instructor(line),claim=instructor(1772 if basic else 3741),
                    quests=[quest(c,q) for q in range(first,last+1)]))
            result['warning']='看板仅列有讨伐目标的候选任务。装备训练按等级列出可能的起点，进度、注册、职业和交付条件以脚本为准。'
        else:raise ValueError('eden / weapons / rebirth / jobs / career')
    return result
