"""Controlled vocabulary for complete labels, values and common skill sentences."""
import re

TERMS = dict(line.split('=',1) for line in """None=无
Stat\\Amount=属性与数值
To assist in recovering from this ailment=有助于解除此异常状态的方法
This status ailment causes the following effects=此异常状态会产生以下效果
This page has been marked as being in need of links (Item/Monster/Map) to a Database.=本页尚需补充道具、魔物或地图的数据库链接。
Information in this article has not been verified and may not be reliable. You can help iRO Wiki by editing it .=原页提示资料未经核实，欢迎在 iRO Wiki 上补充或纠正。
Note: Equips whose image show up broken (<some-id>.png), are not released in iRO yet and should be released in upcoming patches.=原页说明，图标缺失的装备在该版本的国际服尚未推出，可能随之后的补丁开放。
ASPD Potions Usable 645.png Concentration ✔ 656.png Awakening ✔ 657.png Berserk ✔=可用攻速药水：集中药水、觉醒药水、菠色克药水。
Increases damage by 20%. Increases damage by additional 10% per 3 refine rate. At +9 or higher : increases damage by additional 20%. At +11 or higher : increases damage by additional 20%.=伤害提高 20%。精炼等级每提高 3 级，伤害额外提高 10%。精炼达到 +9 和 +11 时，分别再提高 20%。
Good source of damage and All Stats increase for VCT.=既能提升伤害，又能提高全属性，缩短可变咏唱时间。
Please check the enchant descriptions page for the descriptions on each enchant.=各项附魔的效果见附魔说明页。
When this set is assembled, the following effects are bestowed=集齐这套装备后获得以下效果
This page has the previous version of this skill before the 2020 skill updates.=本页记录 2020 年技能调整前的旧版效果。
This status ailment is caused by=以下情况会引发此异常状态
Damage formula changed.=伤害公式已调整。
Gramps=格兰普斯（Gramps）
Basement Floor X Variant=地下 X 层变体
Compounds On=可插卡部位
Applications=用途
Effects=效果
Angel=天使系
Star Emperor=拳皇
Hunt=讨伐
Grandmother=祖母
Final Boss=最终首领
Mistress=蜂后
9193.png Mistress=蜂后
Guild Master=公会会长
Zombie Kid=僵尸小子
Jiro=二郎
Yoshiro=吉郎
Firechan=Firechan
Chaihokin=Chaihokin
Brute=动物系
Insect=昆虫系
Formless=无形系
Demon=恶魔系
Demi-Human=人形系
Flee=回避
Hit=命中
Amatsu=天津町
Bijou=毕尤
Drake=海盗之王
Offensive=攻击型
Active=主动
Supportive=辅助型
Passive=被动
Description=说明
N/A=不适用
Accessory=饰品
Accessories=饰品
Yes=是
No=否
Monster=魔物
Monsters=魔物
Skill=技能
Skills=技能
Attack (Physical)=物理攻击
Race=种族
Bestowed from=赋予来源
History=历史
Equipment Sets=套装
Garment=披肩
Job Bonuses=职业加成
Name=名称
Base EXP=基础经验
Job EXP=职业经验
Card=卡片
Cards=卡片
Equip=装备
Equipment=装备
AP Generated=获得的 AP
Shoes=鞋子
Footgear=鞋子
Varies=视情况而定
Varies (See Tables)=见下表
Required Level=所需等级
Item=道具
Items=道具
Quest=任务
Quests=任务
Shield=盾牌
Magic=魔法
TBA=待公布
TBD=待定
Map=地图
Rcommended Refine=推荐精炼值
Recommended Refine=推荐精炼值
Event Notice=活动说明
Melee=近战
Ranged=远程
Amount=数量
Not needed.=无需准备
Size=体型
Job Type=职业类型
Number of Skills=技能数量
Total Skill Points=技能点总数
Total Quest Skills=任务技能总数
Changes At=转职地点
Base Damage ( ATK )=基础伤害（ATK）
Base Damage (ATK)=基础伤害（ATK）
Base Damage (MATK)=基础伤害（MATK）
Damage (ATK)=伤害（ATK）
Costume Enchants=服饰附魔
Job Base(s)=前置职业
Class Data=职业资料
Location=位置
NPCs=NPC
All=全部
Builds=流派与配点
Enhanced By=强化途径
Any=不限
Job Change Guide=转职攻略
Shadow Equipment=影子装备
Materials=材料
Ammunition=弹药
Take damage (Physical)=受到物理伤害
Max Level=最高等级
Min Level=最低等级
Minimum Level=最低等级
Maximum Level=最高等级
Party=队伍
Weight=重量
Stat=素质
Stats=素质
Chance of Effect=触发概率
Cast Time (Fix + Var)=咏唱时间（固定＋可变）
Verus Daily Quests=贝鲁兹每日任务
Prefix or Suffix=前缀或后缀
Player=玩家
Unknown=未知
HP Reg=HP 恢复
SP Reg=SP 恢复
External Links=外部链接
Knock Back=击退
Additional Reward=额外奖励
Base EXP Reward (Kills)=讨伐基础经验奖励
Job EXP Reward (Kills)=讨伐职业经验奖励
Answer=答案
Image=图片
Weapons=武器
Story=剧情
Attack=攻击
Spawn=刷新
Possible Slots=可用槽位
Costume=服饰
Etymology=名称由来
Access=进入方法
Damage=伤害
Skill Tree=技能树
Guide=指南
Equipment Enchants=装备附魔
Stun=眩晕
Area=区域
Reward=奖励
Duration (in seconds)=持续时间（秒）
NPC Coordinates=NPC 坐标
Weapon Card=武器卡片
Upon Completion=完成后
Enchants=附魔
Bow=弓
Eden Group Equipments Quests=伊甸园装备任务
Eden Group Leveling Quests=伊甸园练级任务
Success Rate=成功率
Headgear (Lower)=头饰（头下）
Headgear (Upper)=头饰（头上）
Headgear (Middle)=头饰（头中）
General Equipment Recommendations=通用装备推荐
Third Class Compatible Equipment=三转职业适用装备
One Handed Sword=单手剑
Regulars=常驻人员
Travel NPCs=交通服务
Trade NPCs=交易服务
Store NPCs=商店
Quest NPCs=任务 NPC
Useful NPCs=常用 NPC
Background NPCs=城镇居民
Guide NPCs=向导
Main Quest=主线任务
Daily quest=每日任务
Daily Quests=每日任务
See also=另见
References=参考资料
Refine Rate=精炼值
Enchants Possible=可附魔次数
Possible Enchantments=可能获得的附魔
Enchantment Rate=附魔成功率
Fail Rate=失败率
Required Item=所需道具
Coin Type=代币种类
Base Cost=基础消耗
Slot=槽位
Enchant Type=附魔类型
Enchant Description=附魔效果
Item Name=道具名称
This quest/feature is only available or customized on iRO.Players on other servers should note that some of the following information may not be applicable to their server.=本任务或功能为国际服专属或经过当地调整，其他服务器的规则可能不同。
This quest or instance can be repeated. This quest or instance's cooldown ends at 04:00 server time.=本任务或副本可重复进行，冷却于服务器时间凌晨 4 点结束。
Active Skill=主动技能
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

# Translate labels only. Keep the complete right-hand side, including the
# source's operators, grouping, variable names and rounding conventions.
FORMULAS = {
    '/ ASPD Penalty':'攻速惩罚', 'ATK':'攻击力 ATK', 'StatBonus':'属性加成',
    'Damage':'伤害', 'Damage for each hit':'每次命中伤害', 'Damage Formula':'伤害公式',
    'Normal Damage':'普通伤害', 'Damage (Line)':'直线伤害',
    'Initial Damage (MATK)':'初始伤害 (MATK)', 'Concealed Damage (ATK)':'隐匿伤害 (ATK)',
    'Chain Damage Bonus (MATK)':'连锁伤害加成 (MATK)', 'Stat Increase Bonus':'属性提升加成',
    'HP Restored':'HP 恢复量', 'HP Restored Bonus':'HP 恢复量加成', 'HP Recovery':'HP 恢复',
    'Recovery (HP/SP)':'恢复量 (HP/SP)', 'Duration of Effect':'效果持续时间',
    'Effect Duration':'效果持续时间', 'BaseDropRateMod':'基础掉落率修正',
    'Chance of Effect':'生效概率', 'ASPD Drop':'攻速降低', 'MSPD Drop':'移速降低',
    'Final DEF':'最终 DEF', 'Final MDEF':'最终 MDEF', 'DEF Boost':'DEF 加成',
    'Old: HIT Boost':'旧版 HIT 加成', 'ASPD Increase':'攻速增加', 'ASPD Boost':'攻速加成',
    'Soft DEF Increase':'素质防御增加', 'MDEF Boost':'MDEF 加成', 'New: ASPD Boost':'新版攻速加成',
    'Perfect Dodge Boost':'完全回避加成', 'SP Cost Reduction':'SP 消耗减少',
    'Max HP Boost':'最大 HP 加成', 'Max SP Boost':'最大 SP 加成',
    'Damage after Hard MDEF':'计算装备魔法防御后的伤害', 'Damage after RES':'计算 RES 后的伤害',
    'Cast Delay Reduction':'技能后延迟减少',
}
for stat in ('ATK','MATK'):
    FORMULAS[f'Damage ({stat})']=f'伤害 ({stat})'
    FORMULAS[f'Damage ({stat})%']=f'伤害 ({stat})%'
    FORMULAS[f'Formula when above Level 100: Damage ({stat})']=f'超过 100 级后的伤害 ({stat})'


def formula(text):
    label,sep,body=text.partition(' = ')
    if sep and label in FORMULAS:
        return FORMULAS[label]+sep+body
    if label in ('var LUCKY','var SPR'):
        return text
    label,sep,body=text.partition(':')
    if sep and body.lstrip().startswith(('[','(')):
        version={'New':'新版','Old':'旧版','Normal':'普通','Shadow Exceed':'Shadow Exceed 状态',
                 'Old Bow':'旧版弓','Old Instrument':'旧版乐器','Purported Success Rate':'推测成功率'}
        if label.strip() in version:
            return version[label.strip()]+' '+body.strip()


def cell(en,cn,terms,table):
    key=en.strip().rstrip(':').rstrip()
    if not key:return ''
    if re.fullmatch(r'[\w@-]+\.(?:jpe?g|gif|png)',key,re.I):return en
    if re.search(r'\bdamage\b',key,re.I) and not re.search(r'\b(break|repair|broken|destroy)\w*',key,re.I):
        cn=cn.replace('损坏','伤害').replace('损害','伤害').replace('基础损伤','基础伤害')
    if re.search(r'\bjob levels?\b',key,re.I):
        cn=cn.replace('工作级别','职业等级')
    # NPCs is the plural of a game term, not the name of an institution.
    if re.search(r'\bNPCs?\b',key):
        cn=re.sub('国家计委|全国人民代表大会|全国人大代表|全国人大','NPC',cn)
    if table and key in ('ASPD','STR','AGI','VIT','INT','DEX','LUK','POW','STA','WIS','SPL','CON','CRT','NPC','SP','HP','AP','Zeny','MDEF','ATK','DEF','HIT','FLEE','MATK'):
        return key
    if key in terms:return terms[key]
    if key in ('Def','MDef','Mdef','Atk','Matk'):return key.upper()
    if key=='Cells':return '格数'
    m=re.fullmatch(r'(\d+), fixed',key,re.I)
    if m:return m[1]+'（等级固定）'
    m=re.fullmatch(r'This quest or instance can be repeated\. This quest or instance has a (\d+) (?:hours?|hrs?) cooldown period\.',key)
    if m:return '本任务或副本可重复进行，冷却时间为 '+m[1]+' 小时。'
    m=re.fullmatch(r'For every (\d+) refine levels?( of weapon)?, increases damage by (\d+(?:\.\d+)?)%\.?',key)
    if m:return ('武器' if m[2] else '')+'精炼等级每提高 '+m[1]+' 级，伤害提高 '+m[3]+'%。'
    m=re.fullmatch(r'For every upgrade level, increases damage by an additional (\d+(?:\.\d+)?)%\.',key)
    if m:return '精炼等级每提高一级，伤害额外提高 '+m[1]+'%。'
    m=re.fullmatch(r"If (weapon is grade|refine level of weapon is|user's base level is) ([A-D]|\+?\d+) or higher, increases damage by (\d+(?:\.\d+)?)%\.?",key)
    if m:
        label={'weapon is grade':'武器评级','refine level of weapon is':'武器精炼等级',
               "user's base level is":'角色基础等级'}[m[1]]
        return label+'达到 '+m[2]+' 或以上时，伤害提高 '+m[3]+'%。'
    m=re.fullmatch(r'If grade ([A-D]) or higher, increases damage by (\d+)% for every (\d+) refine levels\.',key)
    if m:return '评级达到 '+m[1]+' 或以上时，精炼等级每提高 '+m[3]+' 级，伤害提高 '+m[2]+'%。'
    m=re.fullmatch(r'Reduces damage taken from Demi-Human race enemies by (\d+)%\.',key)
    if m:return '受到人形系敌人的伤害降低 '+m[1]+'%。'
    m=re.fullmatch(r'The total damage is inflicted in one bundle of (\d+) hits\. This only affects the divisibility of the damage, which is rounded down\.',key)
    if m:return '总伤害按 '+m[1]+' 段一次结算。分段仅影响伤害的整除取舍，余数舍去。'
    expression=formula(en)
    if expression:return expression
    if table and key in VALUES:return VALUES[key]
    if table and re.fullmatch(r'[\d., +×*/%()~\-]+',key):return key
    m=re.fullmatch(r'(\d+(?:\.\d+)?(?:~\d+(?:\.\d+)?)?) (seconds?|minutes?|hours?|cells?)',key)
    if m:return m[1]+' '+{'second':'秒','minute':'分钟','hour':'小时','cell':'格'}[m[2].rstrip('s')]
    m=re.fullmatch(r'(\d+)(?:, selectable| \(selectable\))',key,re.I)
    if m:return m[1]+'（等级可选）'
    m=re.fullmatch(r'(Increases|Decreases) damage by (\d+(?:\.\d+)?)%[.]',key)
    if m:return '伤害'+('提高' if m[1]=='Increases' else '降低')+m[2]+'%。'
    m=re.fullmatch(r'If (refine level is \+\d+|combined refine level is \d+|grade [A-D]) or higher, increases damage by (\d+(?:\.\d+)?)%\.?',key)
    if m:
        condition=m[1].replace('combined refine level is ','精炼等级合计达到 ').replace('refine level is ','精炼等级达到 ').replace('grade ','评级达到 ')
        return condition+' 或以上时，伤害提高 '+m[2]+'%。'
    m=re.fullmatch(r'For every (\d+) base levels, increases damage by (\d+(?:\.\d+)?)%\.',key)
    if m:return '基础等级每提高 '+m[1]+' 级，伤害提高 '+m[2]+'%。'
    m=re.fullmatch(r'Reduces SP cost by (\d+%?)\.',key)
    if m:return 'SP 消耗减少 '+m[1]+'。'
    m=re.fullmatch(r'([\d,]+) \((non-VIP|VIP)\)',key)
    if m:return m[1]+'（'+m[2].replace('non-', '非 ')+'）'
    m=re.fullmatch(r'(Kafra Employee|Chef Assistant|Busy Boy) \((\d+,\d+)\)',key)
    if m:return {'Kafra Employee':'卡普拉职员','Chef Assistant':'厨师助手','Busy Boy':'忙碌的男孩'}[m[1]]+' ('+m[2]+')'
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
