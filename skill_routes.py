"""Reviewed paths for the pinned Renewal scripts. Bind only to indexed grant sites."""
import json
from wiki_index import pack

# skill, Chinese label, normal job threshold, check line, grant line(s), dialogue
ROUTES=[
('AC_MAKINGARROW','制作箭',30,37,[54],'向 Roberto 交付材料。'),
('AC_CHARGEARROW','冲锋箭',35,156,[227],'向 Jason 选择第二项，请他传授技能。'),
('AL_HOLYLIGHT','神圣之光',30,71,[82],'选择第二项，询问神圣之光。'),
('MG_ENERGYCOAT','能量外套',35,96,[122],'选择第二项，询问能量外套。'),
('SM_MOVINGRECOVERY','移动时恢复 HP',35,21,[46],'点击骑士交付材料，路过触发的说明不会授予技能。'),
('SM_FATALBLOW','攻击弱点',25,153,[179],'带齐材料，选择第一项确认学习。'),
('SM_AUTOBERSERK','狂暴状态',10,316,[345],'向 Juan 申请学习。'),
('MC_LOUD','大声呐喊',15,65,[82],'向 Necko 选择第一项确认学习。'),
('MC_CHANGECART','改装手推车',30,204,[226],'向 Charlron 选择第一项确认学习。'),
('MC_CARTREVOLUTION','手推车攻击',35,351,[379,451,524],'选择第一项申请学习。每次随机抽一套，三套不用累加。缺材料时可能另扣一杯香蕉汁。'),
('MC_CARTDECORATE','手推车装饰',None,37,[82],'首次学习选第二项并确认。已有学习记录时可选遗忘后恢复，恢复不扣材料。'),
('TF_BACKSLIDING','后退回避',35,155,[173],'选第二项。'),
('TF_PICKSTONE','捡石头',20,232,[265],'选第三项。'),
('TF_THROWSTONE','投掷石头',15,322,[347],'选第四项。'),
('TF_SPRINKLESAND','撒沙',25,33,[151],'选第一项。按角色进度依次交沙、制袋、交袋，不要重复备料。')]
JOBS={'AC':('弓箭手','猎人、诗人、舞娘'),'AL':('服事','牧师、武僧'),'MG':('魔法师','巫师、贤者'),
      'SM':('剑士','骑士、十字军'),'MC':('商人','铁匠、炼金术士'),'TF':('盗贼','刺客、流氓')}

def index_routes(c):
    c.execute('CREATE TABLE skill_routes(skill TEXT PRIMARY KEY,body TEXT)')
    c.execute('CREATE TABLE skill_materials(item INTEGER,skill TEXT,PRIMARY KEY(item,skill))')
    for skill,label,lv,check,lines,tip in ROUTES:
        job,exempt=JOBS[skill[:2]]
        def locate(n):
            name,m,x,y=c.execute('SELECT name,map,x,y FROM npc WHERE id=?',(n,)).fetchone()
            if not m:
                name,m,x,y,=c.execute("SELECT name,map,x,y FROM npc WHERE kind=? AND map<>''",('duplicate('+name.split('::')[-1]+')',)).fetchone()
            return dict(name=name,map=m,x=x,y=y)
        items=set()
        def cost(n,end):
            result=[]
            for i,q in c.execute("SELECT target,value FROM actions WHERE npc=? AND op='delitem' AND line BETWEEN ? AND ? ORDER BY line",(n,end-5,end)):
                title=c.execute("SELECT title FROM records WHERE src='ra' AND kind='item' AND id=?",(i,)).fetchone()[0]
                result.append(dict(item=int(i),amount=int(q),name=title))
                items.add(int(i))
            if not result:raise ValueError((skill,end))
            return result
        branches=[]
        for line in lines:
            npc,file=c.execute("SELECT npc,file FROM actions WHERE op='learn_skill' AND target=? AND line=?",(skill,line)).fetchone()
            branches.append(dict(line=line,consume=cost(npc,line)))
        teacher=locate(npc)
        guide=dict(title=label,base_class=job,job_level=lv,job_level_exempt=exempt if lv else '',
                   file=file,check_line=check,tip=tip,start=teacher,steps=[])
        if skill=='TF_SPRINKLESAND':
            seller,=c.execute("SELECT npc FROM actions WHERE file=? AND op='getitem' AND target='7042' AND line=474",(file,)).fetchone()
            guide['steps']=[dict(at=teacher,stage=0,line=62,consume=cost(npc,62)),
                            dict(at=locate(seller),stage=1,line=474,consume=cost(seller,474),receive=7042),
                            dict(at=teacher,stage=2,**branches[0])]
        elif len(branches)>1:
            guide['steps']=[dict(at=teacher,random_one_of=branches)]
        else:guide['steps']=[dict(at=teacher,**branches[0])]
        c.execute('INSERT INTO skill_routes VALUES(?,?)',(skill,pack(guide)))
        c.executemany('INSERT INTO skill_materials VALUES(?,?)',[(i,skill) for i in sorted(items)])
