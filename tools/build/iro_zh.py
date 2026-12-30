"""Apply aligned Simplified Chinese reading edits without modifying the iRO archive."""
import hashlib
import re

# English context matters: casting a spell, forging a weapon and casting a vote differ.
CONTEXT = [
    (r'\bdamage\w*\b', [('身体伤害','物理伤害'),('身体破坏','物理伤害'),('物质破坏','物理伤害'),
                         ('物理破坏','物理伤害'),('魔法破坏','魔法伤害'),('魔力破坏','魔法伤害'),
                         ('破坏力增加','伤害提高'),('损伤','伤害'),('损害','伤害')]),
    (r'\bcast(?:er|s|ing)?\b', [('铸造者','施法者'),('铸币者','施法者'),('铸币厂','施法者'),
                                ('铸造时间','咏唱时间'),('铸币时间','咏唱时间'),('投掷时间','咏唱时间'),
                                ('固定施法时间','固定咏唱时间'),('可变施法时间','可变咏唱时间'),
                                ('每个铸币局','每次施放'),('每个铸造','每次施放'),('每次铸造','每次施放')]),
    (r'\b(?:cast time|casting time|variable cast|fixed cast)\b', [('铸造','咏唱'),('铸币','咏唱')]),
    (r'\bpropert(?:y|ies)\b', [('财产','属性'),('性质的敌人','属性敌人')]),
    (r'\brefin\w*|\bupgrade (?:rate|level)', [('精练','精炼'),('升级等级','精炼等级'),
                    ('升级级别','精炼等级'),('升级率','精炼等级'),('精制等级','精炼等级'),('精炼率','精炼等级')]),
    (r'\bjob\b', [('工作经验','职业经验'),('工作水平','职业等级'),('工作等级','职业等级'),
                  ('工作技能','职业技能'),('工作点','职业点'),('换工作','转职'),('工作变动','转职')]),
    (r'\bequip\w*\b', [('设备','装备')]),
    (r'\bbonus(?:es)?\b', [('奖金','加成'),('奖励伤害','额外伤害')]),
    (r'\bcharacter\w*\b', [('玩家字符','玩家角色'),('初心者字符','初心者角色'),('字符等级','角色等级'),
                           ('您的字符','你的角色'),('你的字符','你的角色'),('创建字符','创建角色')]),
    (r'\b(?:merchant|job|player|class|skill|monster|base|party) level', [('级别','等级'),('基础水平','基础等级')]),
    (r'\bparty\b', [('政党','队伍'),('党派','队伍'),('党员','队员'),('派对成员','队员'),('派对','队伍')]),
    (r'\bmonsters?\b', [('怪物','魔物')]),
    (r'\bitems?\b', [('物品','道具')]),
    (r'\bteleport\w*', [('电传器','传送员'),('电传','传送'),('瞬间传送器','传送员')]),
    (r'\bguild\w*\b', [('行会','公会'),('工会','公会')]),
    (r'\bphysical\b', [('身体攻击','物理攻击'),('身体伤害','物理伤害')]),
    (r'\bmagic\w*', [('魔术攻击','魔法攻击'),('魔术伤害','魔法伤害')]),
    (r'\bcells?\b', [('个细胞','格'),('细胞范围','格范围'),('个单元格','格')]),
    (r'\bhit[s]?\b', [('点击次数','命中次数'),('击中次数','命中次数')]),
    (r'\b(?:quest|dungeon|instance)\b', [('实例副本','副本'),('实例','副本'),('任务日志窗口','任务日志')]),
]
CONTEXT = [(re.compile(pattern,re.I),terms) for pattern,terms in CONTEXT]
TECHNICAL = re.compile(r'https?://\S+|\b[\w@-]+\.(?:png|jpe?g|gif)\b|\b\w*[_@]\w+\b|'
                       r'\([a-zA-Z0-9_@-]+ \d+[/,]\s*\d+\)|(?<![a-zA-Z])(?:[A-Z]{2,}\d*|[ijkt]RO|WoE|Pv[PE]|GvG|AoE|Zeny|Lv)(?![a-zA-Z])')
HAN = re.compile('[一-龥]')
LOCATION = re.compile(r'\(([\w@-]+) (\d+)/(\d+)\)')
NAVIGATION = re.compile(r'/navi\s+([\w@-]+)[ ,]+(\d+)/\s*(\d+)')
ARTIFACT = re.compile(r'中文[（(]简体|<unk>|[\ue000-\uf8ff�⁇]')


def polish(en, cn):
    if not HAN.search(cn) or 'http' in cn or ' = ' in cn:
        return cn
    for pattern,terms in CONTEXT:
        if pattern.search(en):
            for word,replacement in terms:
                cn=cn.replace(word,replacement)
    if 'damage' in en.lower() and not re.search(r'break|destroy|broken|repair|durability',en,re.I):
        cn=cn.replace('破坏','伤害').replace('损坏','伤害')
    for word,replacement in [('Base 等级','基础等级'),('Job 等级','职业等级'),('Base 经验','基础经验'),
                             ('Job 经验','职业经验'),('忍者 //Ninja','忍者'),('英語','英语'),
                             ('点击点击','点击'),('消耗量为为','消耗量为'),('每一等级','每级'),
                             ('每一个等级','每级'),('每一个级别','每级'),('在这个时候','此时'),
                             ('进行对话','交谈'),('进行交谈','交谈'),('进行攻击','攻击')]:
        cn=cn.replace(word,replacement)
    # Map references, decimals, digit grouping, commands and literal choices stay intact.
    cn=re.sub(r'(?<=[一-龥]) *([,!?;]) *',lambda m:{',':'，','!':'！','?':'？',';':'；'}[m[1]],cn)
    cn=re.sub(r'(?<=[一-龥]) *\. *(?=[一-龥]|$)','。',cn)
    cn=re.sub(r'(?<=[一-龥]) +(?=[一-龥])','',cn)
    cn=re.sub(r' *([，。！？、；]) *',r'\1',cn)
    return cn.strip()


def signature(blocks):
    return hashlib.sha256('\n'.join(kind+'\t'+text for kind,text in blocks).encode()).hexdigest()


def apply(article, zh, manual, patch):
    """Validate the whole revision, then change only the specified cells."""
    blocks=article['blocks']
    if patch and (patch['revision']!=article['revision'] or patch['source']!=signature(blocks)):
        raise ValueError('Stale iRO Chinese edition '+article['url'])
    edits=patch['cells'].copy() if patch else {}
    changed=0
    for i,((kind,source),line) in enumerate(zip(blocks,zh,strict=True)):
        if str(i) in manual:continue
        result=[]
        for j,(en,cn) in enumerate(zip(source.split(' | '),line.split(' | '),strict=True)):
            key=f'{i}:{j}'
            if key in edits:
                text=edits.pop(key)
                # Repeated mentions can be condensed. Never invent or drop a location.
                if (set(LOCATION.findall(en))!=set(LOCATION.findall(text))
                    or NAVIGATION.findall(en)!=NAVIGATION.findall(text)
                    or ARTIFACT.search(text)):
                    raise ValueError(('Invalid iRO translation',article['url'],key))
            else:
                text=polish(en,cn)
            if ' | ' in text or (en.strip() and not text.strip() and cn.strip()):
                raise ValueError((article['url'],key,text))
            result.append(text)
            changed+=int(cn!=text)
        zh[i]=' | '.join(result)
    if edits:raise ValueError(('Unmatched translation edits',article['url'],list(edits)[:4]))
    return changed
