"""Controlled vocabulary for complete labels, values and common skill sentences."""
import re

TERMS = dict(line.split('=',1) for line in """Active Skill=主动技能
Passive Skill=被动技能
Offensive Skill=攻击技能
Supportive Skill=辅助技能
Type=类型
Level=等级
Levels=技能等级
SP Cost=SP 消耗
HP Cost=HP 消耗
AP Cost=AP 消耗
AP Recovery=AP 恢复
Fixed Cast Time=固定咏唱时间
Variable Cast Time=可变咏唱时间
Cast Time=咏唱时间
Cast Delay=技能后延迟
Cooldown=冷却时间
Duration=持续时间
Target=目标
Self=自身
Enemy=敌人
Ground=地面
Range=射程
Area of Effect=作用范围
Property=属性
Element=属性
Status=状态
Status Icon=状态图标
Weapon=武器
Armor=铠甲
Mount=坐骑
Catalyst=消耗品
Headgear=头饰
Instrument or Whip=乐器或鞭子
Weapon Level=武器等级
Base Level=基础等级
Job Level=职业等级
Job Class=职业
Base Experience=基础经验
Job Experience=职业经验
Job Exp=职业经验
Base Exp=基础经验
Prerequisites=前置条件
Required For=后续技能
Requirements=条件
Item(s) (Consumed)=消耗道具
Item(s) (Not Consumed)=所需道具（不消耗）
Quest Reward(s)=任务奖励
Quest Prerequisite(s)=前置任务
Item(s)=道具
Hunting=讨伐目标
Rewards=奖励
Effect=效果
Enhanced by=强化途径
Overview=概述
Changelog=更新记录
Notes=备注
External=外部链接
Eden Group HQ=伊甸园总部
This quest or instance can be repeated.=此任务或副本可重复进行。
This quest or event is currently not implemented. / If it becomes available again, this notice will be removed.=此任务或活动在国际服暂未开放。重新开放后，原站将移除此提示。
This article or section needs to be updated.=本节资料有待更新。""".splitlines())
VALUES={'Small':'小型','Medium':'中型','Large':'大型','Neutral':'无属性','Holy':'圣属性','Poison':'毒属性',
        'Fire':'火属性','Wind':'风属性','Earth':'地属性','Water':'水属性','Ghost':'念属性','Shadow':'暗属性'}

def cell(en,cn,terms,table):
    key=en.strip().rstrip(':').rstrip()
    if not key:return ''
    if key in terms:return terms[key]
    if table and key in VALUES:return VALUES[key]
    if table and re.fullmatch(r'[\d., +×*/%()~\-]+',key):return key
    m=re.fullmatch(r'(\d+(?:\.\d+)?(?:~\d+(?:\.\d+)?)?) (seconds?|minutes?|hours?|cells?)',key)
    if m:return m[1]+' '+{'second':'秒','minute':'分钟','hour':'小时','cell':'格'}[m[2].rstrip('s')]
    m=re.fullmatch(r'(\d+)(?:, selectable| \(selectable\))',key,re.I)
    if m:return m[1]+'（等级可选）'
    m=re.fullmatch(r'(Increases|Decreases) damage by (\d+(?:\.\d+)?)%[.]',key)
    if m:return '伤害'+('提高' if m[1]=='Increases' else '降低')+m[2]+'%。'
    if table and 'Skill Level' in key and re.fullmatch(r'[\d .()+×*/%~\-]+',key.replace('Skill Level','1')):
        return key.replace('Skill Level','技能等级')
    return cn

def normalize(kind,en,cn,terms):
    if 'data-map="?"' in en and 'Expression error:' in en:
        return 'Board coordinates unknown','任务看板坐标未公布。'
    if en=='When equipped with id.png name [slot]':
        return 'Equipment unspecified','原站未填写装备名称及槽位。'
    en=re.sub(r'\(VIP (\d+)/0\) VIP\.png',r'(VIP \1,000)',en)
    if re.fullmatch(r'(Base|Job) Experience: \| [\d,]+ \(VIP [\d,]+\)',en):
        cn=en.replace('Base Experience:', '基础经验').replace('Job Experience:', '职业经验')
    for old,new in [('999999999.png +14 or more Abydos Morning Star','590093.png +14 or more Abydos Morning Star'),
                    ('database.png Grace Catnip Robe','450107.png Grace Catnip Robe')]:
        if old in en:
            en=en.replace(old,new)
            cn=en.replace('590093.png +14 or more','精炼 +14 以上 #590093').replace('450107.png','#450107')
    left,right=en.split(' | '),cn.split(' | ')
    if len(left)!=len(right):right=left
    return en,' | '.join(cell(k,v,terms,kind=='tr') for k,v in zip(left,right))
