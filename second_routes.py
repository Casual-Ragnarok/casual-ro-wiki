"""Reviewed Renewal skill branches. Line references use the pinned NPC source."""
from wiki_index import pack

def index_second(c):
    def add(skill,title,job,grant,tip,*steps,lv=None,requires=None):
        op='learn_skill'
        target=skill
        if skill.startswith('SA_ELEMENT'):
            op='skill_choice'
            target=c.execute("SELECT id FROM records WHERE src='ra' AND kind='skill' AND json_extract(body,'$.Name')=?",(skill,)).fetchone()[0]
        file,=c.execute("SELECT file FROM actions WHERE op=? AND target=? AND line=?",(op,target,grant)).fetchone()
        route=[]
        materials=set()
        def locate(line):
            row=c.execute("SELECT name,map,x,y FROM npc WHERE file=? AND line=?",(file,line)).fetchone()
            if not row:raise ValueError((file,line))
            return dict(name=row[0],map=row[1],x=row[2],y=row[3],line=line)
        for line,action,*extra in steps:
            step=dict(at=locate(line),action=action)
            for value in extra:
                if isinstance(value,dict):
                    if 'alternatives' in value:value['alternatives']=[locate(x) for x in value['alternatives']]
                    step.update(value)
                else:
                    for item,amount in value:
                        name,=c.execute("SELECT title FROM records WHERE src='ra' AND kind='item' AND id=?",(str(item),)).fetchone()
                        step.setdefault('consume',[]).append(dict(item=item,amount=amount,name=name))
                        materials.add(item)
            route.append(step)
        data=dict(title=title,base_job=job,job_level=lv,file=file,grant_line=grant,start=route[0]['at'],
                  steps=route,tip=tip,requires=requires or [])
        c.execute('INSERT INTO skill_routes VALUES(?,?)',(skill,pack(data)))
        c.executemany('INSERT INTO skill_materials VALUES(?,?)',[(i,skill) for i in sorted(materials)])

    add('KN_CHARGEATK','冲锋攻击','骑士',115,'按顺序见习。上游脚本没有 Job 40 检查。',
        (16,'与骑士交谈。'),(311,'走近触发训练。'),(343,'听取指导。'),(376,'交谈。'),(414,'交谈。'),(448,'交谈。'),
        (16,'回来交谈，再选第一项交礼物，然后再次交谈。',[(530,5),(748,3)]))
    add('PR_REDEMPTIO','救赎','牧师',313,'Job 等级加复活术等级之和不超过 30、31 至 40、超过 40 时，成功率依次为 20%、30%、40%。',
        (17,'听完说明后再次交谈，选第一项请求传授。'),
        (17,'成功扣全部，失败只扣各 1 个，补齐再试。',[(523,30),(717,20)],{'failure_consumes':[[523,1],[717,1]]}),requires=['ALL_RESURRECTION'])
    add('WZ_SIGHTBLASTER','火狩冲击','巫师',298,'先听完击退技巧的说明。',(17,'询问猫，选择愿意学习。'),(356,'选第二项询问击退。'),(17,'报告后再交四种矿石。',[(991,10),(993,10),(990,10),(992,10)]))
    add('HT_PHANTASMIC','幻箭','猎人',215,'先接任务再交材料。',(27,'选第一项接受指导，再次对话交付。',[(724,5),(7115,5),(537,30)]),lv=40)
    add('CR_SHRINK','退缩','十字军',522,'救援成功率 40%。失败进入阶段 9，回教堂找牧师恢复阶段 7，不重复交全部材料。',
        (16,'接受救援。'),(280,'先问伤情，再给药。',[(501,1)]),(16,'汇报伤情。'),
        (581,'了解配方、交材料，再谈话领取救援指示。',[(938,20),(619,1),(909,5),(514,1),(1003,1),(7053,3),(713,3)]),(280,'尝试救援。'))
    add('MO_KITRANSLATION','移气功','武僧',150,'检查的是当前负重等于零。',(214,'听取修行要求。'),(16,'与见习武僧交谈，清空负重后再谈。',{'weight':0}))
    add('MO_BALKYOUNG','寸劲','武僧',255,'先完成移气功，再备料。',(214,'交谈开启下一阶段，交付后再交谈。',[(905,20),(711,3)]),requires=['MO_KITRANSLATION'])
    add('AS_VENOMKNIFE','毒刃','刺客',237,'先学毒刃才能推进音速强化。',(17,'选择第二项毒刃，再确认学习。'))
    add('AS_SONICACCEL','音速强化','刺客',541,'按任务随机指定的地点调查，每次成功率 1/3，失败可能中陷阱。只需一个地点。',
        (289,'申请强化，记下任务阶段。'),(803,'阶段 2 选第一项伸手入棺，阶段 3 挖石像，阶段 4 捡取闪光物。',{'alternatives':[886,955],'stages':[2,3,4],'find_one':[726,723,720]}),
        (289,'带找到的宝石回来，完成对话。'),requires=['AS_VENOMKNIFE','AS_SONICBLOW'])
    add('BS_UNFAIRLYTRICK','不公平交易','铁匠',417,'分三次交付，每次交付后继续与 Akkie 交谈。',
        (16,'接受教学并支付 500 Zeny。',[(999,1),(1003,5),(971,1),(613,1)],{'zeny':500}),
        (16,'补交材料。',[(999,1),(1003,3)]),(16,'最后交付并继续交谈。',[(613,1)]),lv=30)
    add('BS_GREED','贪婪','铁匠',634,'上游检查剩余负重小于 5000 内部单位，等于 5000 仍不通过。',(471,'接任务后调整负重，再次交谈。',{'remaining_weight_lt':5000}))
    add('AM_BIOETHICS','生命伦理','炼金术士',1208,'生物伦理与朱诺的药剂任务各用一套进度。答案区分大小写。',
        (1152,'反复交谈到 bioeth 为 4。'),(1745,'了解基础知识。'),(1859,'学习胚胎知识。'),(1971,'了解复活方法。'),
        (1152,'依次输入三个答案。',{'answers':['Vaporize','Embryo','Homunculus Resurrection']}),(2063,'拜访 Koring。'),(1152,'回去交谈直到授予技能。'))
    add('RG_CLOSECONFINE','紧密约束','流氓',496,'训练十次中需成功拦截至少六次，方向随机。失败重新排队。',
        (544,'询问家族。'),(134,'说明没有恶意并愿意帮忙，同意请求。'),(544,'找 Louis。'),(699,'找 Thor。'),(891,'找 Jay。'),(134,'汇报。'),
        (699,'接受训练传送。'),(1341,'进入候场室。'),(1156,'拦截 Kienna。'),(699,'汇报训练结果。'),(134,'返回家族。'),(51,'拦截袭击者。'),(134,'完成教学。'))
    add('BA_PANGVOICE','惊声尖叫','诗人',492,'先达到 Job 40 再交饮料。酒保在 morocc_in 166,76，售价 1000 Zeny。捉鸡需要至少 2000 内部单位的剩余负重。',
        (30,'交饮料。',[(12112,1)]),(382,'前往酒馆接受委托。'),(907,'在五个地点寻找移动的鸡，每次有 1/3 概率取得蛋，取得五次。',{'alternatives':[940,966,992,1018]}),
        (382,'阶段 7 交五颗蛋。数量不够可能收走现有蛋并进入阶段 8，改交 7277 一个。',[(574,5)],{'fallback_stage':8,'fallback_item':7277}),lv=40)
    add('DC_WINKCHARM','诱惑之眼','舞娘',320,'分阶段对话，完成普隆德拉教学后返回克魔岛。',
        (18,'接受教学，交付后再对话。',[(747,1)]),(403,'交谈至阶段 5，交材料后继续到传送。',[(970,1),(512,1),(513,3),(538,5),(736,1)]),
        (18,'继续交谈直至掌握技能。'),lv=40)
    add('SA_CREATECON','制作属性转换器','贤者',319,'先找 Mischna 学制作，再选择一种属性转换。',(17,'听取要求，再交材料。',[(904,10),(947,7),(1013,12),(946,10),(7433,4)]))
    for element,label,req,item in [('FIRE','火',280,990),('GROUND','地',283,993),('WIND','风',282,992),('WATER','水',281,991)]:
        add('SA_ELEMENT'+element,label+'属性转换','贤者',455,'四种属性只能选一种。先学习对应属性附加技能。',
            (17,'选择'+label+'属性，核对选择后交材料。',[(item,20),(1089,1),(1088,1)]),requires=['SA_CREATECON',req])
