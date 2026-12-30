"""Show only structured Renewal facts when the client has no reliable tooltip."""
from collections import defaultdict
import json
from wiki_index import read,source

SLOTS={'Head_Top':'头饰上段','Head_Mid':'头饰中段','Head_Low':'头饰下段','Garment':'披肩',
       'Shoes':'鞋子','Armor':'铠甲','Left_Hand':'盾牌','Right_Hand':'武器','Both_Hand':'双手武器',
       'Both_Accessory':'饰品','Right_Accessory':'右饰品','Left_Accessory':'左饰品'}
STATS={'AllStats':'六项基本属性各','ASPD%':'攻击速度','skillDelay%':'技能后延迟','variableCast%':'可变咏唱时间',
       'fixedCast%':'固定咏唱时间','fixedCastMs':'固定咏唱时间','perfectDodge':'完全回避',
       'rangedDamage%':'远距离物理伤害','meleeDamage%':'近距离物理伤害','critDamage%':'暴击伤害',
       'rangedResist%':'远距离物理伤害抗性','healing%':'治疗技能恢复量','receivedHealing%':'受到的治疗量',
       'spCost%':'技能 SP 消耗','perfectHit%':'必中几率','hpRegen%':'自然 HP 恢复','spRegen%':'自然 SP 恢复'}
TARGETS={'RC_Angel':'天使族','RC_Brute':'动物族','RC_DemiHuman':'人形族','RC_Demon':'恶魔族',
         'RC_Dragon':'龙族','RC_Fish':'鱼贝族','RC_Formless':'无形族','RC_Insect':'昆虫族','RC_Plant':'植物族',
         'RC_Undead':'不死族','RC_Player_Doram':'喵族玩家','RC_Player_Human':'人类玩家','RC_All':'所有种族',
         'Size_All':'所有体型','Size_Medium':'中型','Size_Small':'小型','Size_Large':'大型',
         'Class_All':'所有类别','Class_Boss':'首领级'}
TARGETS.update({'Ele_'+k:v+'属性' for k,v in dict(All='全',Fire='火',Water='水',Earth='地',Wind='风',
               Holy='圣',Dark='暗',Poison='毒',Ghost='念',Neutral='无',Undead='不死').items()})

def slot(key):
    for prefix,name in [('Costume_','时装'),('Shadow_','影子')]:
        if key.startswith(prefix):return name+SLOTS[key[len(prefix):]]
    return SLOTS[key]

def bonus(rule,skills):
    stat=rule['stat']
    label=STATS.get(stat,stat.rstrip('%'))
    if ':' in stat:
        kind,key=stat[:-1].split(':')
        if kind=='skillDamage':label='「'+skills.get(key,key)+'」伤害'
        elif kind=='spellElement':label=TARGETS[key]+'魔法伤害'
        elif kind=='resistElement':label=TARGETS[key]+'伤害抗性'
        elif kind=='resistRace':label='对'+TARGETS[key]+'的伤害抗性'
        else:
            damage='物理' if kind.startswith('physicalVs') else '魔法'
            label='对'+TARGETS[key]+'目标的'+damage+'伤害'
    prefix=''
    if 'refine' in rule:prefix='精炼值 '+rule['refine']+' 时，'
    if 'per' in rule:prefix+=f"每精炼 {rule['per']} 级，"
    if stat=='uninterruptibleCast':return prefix+'咏唱不会因受击而中断。'
    unit='%' if stat.endswith('%') else ' 毫秒' if stat=='fixedCastMs' else ''
    return f"{prefix}{label} {rule['amount']:+d}{unit}"

def note_builder(c):
    labels=read('sources/zh-CN/items.json')
    names=read('sources/zh-CN/skills.json')
    skills={r['Name']:names.get(str(r['Id']),r['Name']) for r in source('skill_db')}
    sets=defaultdict(list)
    for members, in c.execute('SELECT members FROM set_effect ORDER BY key'):
        ids=json.loads(members)
        for i in ids:sets[i].append(ids)
    uses=defaultdict(lambda:defaultdict(set))
    for item,role,body in c.execute("""SELECT item,role,body FROM reward_link JOIN reward USING(n)
            WHERE role IN ('box','material','tool','base') AND kind IN ('group_db','packages','reform')"""):
        row=json.loads(body)
        target='reward' if role=='box' else 'result'
        uses[item][role].update(row['links'].get(target,[]))
    def name(i):
        return (labels.get(str(i),'')+' #'+str(i)).strip()
    def notes(item,rules):
        key=item['Id']
        result=[]
        slots=[slot(s) for s,on in item.get('Locations',{}).items() if on]
        if slots:
            verb='可镶嵌于' if item['Type']=='Card' else '装备部位为'
            result.append(verb+'、'.join(slots)+'。')
        if rules:
            result.extend(bonus(r,skills) for r in rules)
        elif rules is None and item['Type'] in ('Armor','Weapon','Card','ShadowGear'):
            result.append('装备脚本含未解析的效果，不能据此判断完整加成。')
        if sets[key]:
            others=[name(i) for i in sets[key][0] if i!=key]
            if others:result.append(f'参与 {len(sets[key])} 组套装，其中一组还需要'+'、'.join(others)+'。')
        for role,targets in uses[key].items():
            if not targets:continue
            kind={'box':'奖励池收录','material':'可作为改造材料，相关成品有','tool':'可改造出的装备有','base':'可改造为'}[role]
            result.append(kind+'、'.join(name(i) for i in sorted(targets)[:4])+
                          (f'等 {len(targets)} 种道具。' if len(targets)>4 else '。'))
        return result
    return notes
