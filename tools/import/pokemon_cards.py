"""DLC 0307 card tooltips. Resolve by item ID, never by Pokédex number."""
import re
from pathlib import Path

from item_descriptions import ENTRY, QUOTED, pools, read_pool

POOL = Path('System/_/iis/EPs/iteminfo_pokemon.lua')
SLOTS = {'Right_Hand':'武器', 'Left_Hand':'盾牌', 'Armor':'铠甲', 'Shoes':'鞋子',
         'Garment':'披肩', 'Head_Top':'头饰上段', 'Both_Accessory':'饰品'}
FLAT = {'bStr':'STR','bInt':'INT','bDex':'DEX','bLuk':'LUK','bAgi':'AGI','bVit':'VIT',
        'bMdef':'MDEF','bDef':'DEF','bHit':'HIT','bFlee':'FLEE','bCritical':'CRI',
        'bRes':'RES','bAllStats':'全素质'}
RATES = {'bHPrecovRate':'自然 HP 恢复','bSPrecovRate':'自然 SP 恢复',
         'bMaxHPrate':'MaxHP','bMaxSPrate':'MaxSP','bAspdRate':'攻击速度',
         'bMatkRate':'MATK','bAtkRate':'ATK','bSpeedRate':'移动速度','bCritAtkRate':'暴击伤害',
         'bHealPower':'治疗技能恢复量','bHealPower2':'受到治疗技能恢复量',
         'bVariableCastrate':'可变咏唱时间','bUseSPrate':'技能 SP 消耗','bLongAtkRate':'远距离物理伤害'}
ELEMENTS = {'Fire':'火','Water':'水','Wind':'风','Earth':'地','Poison':'毒',
            'Dark':'暗','Ghost':'念','Neutral':'无'}
ELEMENT_BONUS = {'bSubEle':'{}属性伤害抗性','bMagicAtkEle':'{}属性魔法伤害',
                 'bAddEle':'对{}属性目标物理伤害'}


def describe(script):
    """Reject unknown instructions instead of displaying an incomplete effect."""
    effects = []
    for command in script.strip().split(';'):
        if not command.strip():
            continue
        if m := re.fullmatch(r'bonus\s+(\w+)\s*,\s*([+-]?\d+)',command.strip()):
            key, value = m.groups()
            if key in FLAT:
                effects.append(f'{FLAT[key]} {int(value):+d}')
                continue
            label = RATES[key]
        elif m := re.fullmatch(r'bonus2\s+(\w+)\s*,\s*Ele_(\w+)\s*,\s*([+-]?\d+)',command.strip()):
            key, element, value = m.groups()
            label = ELEMENT_BONUS[key].format(ELEMENTS[element])
        else:
            raise ValueError(command)
        suffix = '（同类取最高）' if key=='bSpeedRate' else ''
        effects.append(f'{label} {int(value):+d}%{suffix}')
    if not effects:
        raise ValueError('缺少卡片效果')
    return effects


def card_details(rows, client, *, active=False):
    cards = {r['Id']:r for r in rows if r['Type']=='Card'}
    if active:
        # iis.lua uses the first active pool containing an ID.
        for path in pools(client):
            if path==client/POOL:
                break
            if path.exists():
                shadowed = cards.keys() & {int(m[1]) for m in ENTRY.finditer(path.read_text('gbk'))}
                if shadowed:
                    raise ValueError((path,shadowed))
        else:
            raise ValueError('客户端未启用 '+str(POOL))
    result = {}
    for key, _, body, block in read_pool(client/POOL,set()):
        if key not in cards:
            continue
        row = cards[key]
        name = re.search(r'\bidentifiedDisplayName\s*=\s*"([^"]*)"',block)
        lines = QUOTED.findall(body)
        header = re.fullmatch(r'全国编号 #(\d+)；(.+)。',lines[0])
        number = re.fullmatch(r'POKEMON_CARD_No_(\d+)_.+',row['AegisName'])
        if not (name and name[1]==row['Name'] and header and number and header[1]==number[1]):
            raise ValueError((key,row['Name'],lines[0]))
        slot, = [SLOTS[k] for k,v in row['Locations'].items() if v]
        weight = row['Weight']/10
        effects = describe(row['Script'])
        if lines[2:-4]!=effects or lines[-2:]!=['装置：'+slot,f'重量：{weight:g}']:
            raise ValueError((key,'客户端与 RA 卡片效果或装备部位不一致',lines,effects,slot,weight))
        result[str(key)] = dict(dex=int(number[1]),theme=header[2],slot=slot,effects=effects)
    missing = set(map(str,cards))-result.keys()
    if missing:
        raise ValueError(('客户端缺少卡片说明',sorted(missing)))
    return result
