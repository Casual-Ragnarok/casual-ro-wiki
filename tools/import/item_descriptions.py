"""Reconcile plain-text item pools from the active iis.lua list with pinned Renewal facts."""
import argparse, collections, json, re, subprocess
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[2]
RA=ROOT/'database/rathena'
REV=json.loads((RA/'source.json').read_text('utf8'))['revision']
def pools(client):
    config=(client/'System/_/iis.lua').read_text('gbk')
    if not re.search(r'local\s+onefirst\s*=\s*true',config):
        raise ValueError('Check pool priority in iis.lua')
    listing=config.split('local ITEMINFO_FILES',1)[1].split('}',1)[0]
    for name in re.findall(r'^\s*"(System\._\.iis\.[\w.]+)"',listing,re.M):
        yield client/(name.replace('.','/')+'.lua')

def database(repo):
    rows={}
    for kind in ['usable','etc','equip']:
        path=f'db/re/item_db_{kind}.yml'
        data=subprocess.check_output(['git','-C',str(repo),'show',REV+':'+path])
        if data.replace(b'\r\n',b'\n')!=(repo/path).read_bytes().replace(b'\r\n',b'\n'):
            raise ValueError('Local database diverged from Wiki revision: '+path)
        for row in yaml.load(data,Loader=yaml.CSafeLoader)['Body']:
            rows[row['Id']]=row
    return rows

COLOR=re.compile(r'\^[0-9a-fA-F]{6}')
def plain(s):
    return COLOR.sub('',s).strip()
def tidy(s):
    s=re.sub(r'<INFO>.*?</INFO>|</?[^<>]+>', '',plain(s))
    return '' if re.fullmatch(r'[\s_─—=\-]*',s) else s.strip()

STATES={'POISON':'中毒','SILENCE':'沉默','BLIND':'黑暗','CONFUSION':'混乱','HALLUCINATION':'幻觉',
        'CURSE':'诅咒','BLEEDING':'出血','FREEZE':'冰冻','STONE':'石化','STUN':'眩晕','SLEEP':'睡眠'}
def effect(row):
    script=re.sub(r'\s+','',row.get('Script',''))
    if not script:return ''
    if row['Id']==678 and script.endswith('sc_startSC_DPOISON,60000,0;sc_startSC_ASPDPOTION3,60000,9;}elsepercentheal-100,-100;') and script.startswith('if((eaclass()&EAJ_ASSASSIN_CROSS)==EAJ_ASSASSIN_CROSS||(eaclass()&EAJ_THIRDMASK)==EAJ_GUILLOTINE_CROSS){'):
        return '十字刺客及其后续职业使用后会陷入剧毒状态并提升攻击速度，持续60秒。其他职业使用会损失100% HP和SP。'
    effects=[];ends=[]
    number=r'(\d+|rand\(\d+,\d+\))'
    for command in script.rstrip(';').split(';'):
        m=re.fullmatch('(itemheal|percentheal)'+number+','+number,command)
        if m:
            for unit,value in zip(['HP','SP'],m.groups()[1:]):
                if value=='0':continue
                v=value.replace('rand(','').replace(')','').replace(',','～')
                effects.append(('恢复'+unit+'上限的'+v+'%') if m[1]=='percentheal' else '基础恢复'+v+'点'+unit)
        elif (m:=re.fullmatch('sc_endSC_(\\w+)',command)) and m[1].upper() in STATES:ends.append(STATES[m[1].upper()])
        elif m:=re.fullmatch(r'sc_startSC_EXPBOOST,(\d+),(\d+)',command):
            effects.append(f'{int(m[1])/60000:g}分钟内经验获取量增加{m[2]}%')
        else:return ''
    if ends:effects.append('解除'+'、'.join(ends)+'状态')
    return '，'.join(effects)+'。' if effects else ''

# Only replace a numeric token in an unambiguous base-stat field, never a bonus or condition.
STAT={'重量':'Weight','攻击':'Attack','攻击力':'Attack','防御':'Defense','防御力':'Defense','武器等级':'WeaponLevel','防具等级':'ArmorLevel','要求等级':'EquipLevelMin','装备等级':'EquipLevelMin'}
META=re.compile(r'(?<!\S)('+'|'.join(STAT)+r')\s*[:：]\s*(\d+(?:\.\d+)?|无)(?=\s|$)')
RESTRICTIONS={'NoTrade':'交易','NoDrop':'丢弃','NoSell':'卖给NPC','NoCart':'放入手推车','NoStorage':'存入个人仓库','NoGuildStorage':'存入公会仓库','NoMail':'邮寄','NoAuction':'拍卖'}
RESTRICT=re.compile(r'^(?:该|此)?(?:物品|道具)?(?:无法|不可|不能|禁止)(?:和|与)?(?:其[它他])?(?:账[号户]|帐号)?交易(?:的物品)?[。！!]?$')
def correct(line,row,changes):
    s=plain(line)
    trade=row.get('Trade') or {}
    if RESTRICT.fullmatch(s) and not trade.get('NoTrade'):
        changes.add('trade')
        return '道具本身不限制玩家交易。'
    if s in ('该物品不可存仓、不可交易。','该物品不可交易、丢弃、存仓库。') and not (trade.get('NoTrade') and trade.get('NoStorage') and ('丢弃' not in s or trade.get('NoDrop'))):
        changes.add('trade')
        return '道具限制：不可'+'、'.join(v for k,v in RESTRICTIONS.items() if trade.get(k))+'。' if any(trade.get(k) for k in RESTRICTIONS) else '道具本身不限制交易和存仓。'
    if not s.startswith(('系列','类型','重量','要求等级','装备等级','武器等级','防具等级','攻击','防御','位置')):return line
    # Map visible digits to their original positions, preserving color codes.
    if not META.search(s):return line
    colors={j for m in COLOR.finditer(line) for j in range(*m.span())}
    offsets=[i for i in range(len(line)) if i not in colors]
    for m in reversed(list(META.finditer(COLOR.sub('',line)))):
        k=STAT[m[1]]
        if k not in row and k!='Weight':continue
        if k!='Weight' and row.get('Type') not in ('Armor','Weapon','Ammo','ShadowGear','Shadowgear'):continue
        if k in ('Attack','Defense') and not s.startswith(('系列','类型','攻击','防御')):continue
        actual=row.get(k,0)/(10 if k=='Weight' else 1)
        if m[2]=='无' and (k!='EquipLevelMin' or actual<=1):continue
        if m[2]!='无' and float(m[2])==actual:continue
        start,end=offsets[m.start(2)],offsets[m.end(2)-1]+1
        if line[start:end]!=m[2]:continue
        line=line[:start]+f'{actual:g}'+line[end:]
        changes.add(k)
    return line

BONUSES={
    'bstr':'STR','bagi':'AGI','bvit':'VIT','bint':'INT','bdex':'DEX','bluk':'LUK',
    'bhit':'HIT','bflee':'FLEE','bcritical':'CRI','bmaxhp':'MaxHP','bmaxsp':'MaxSP',
    'bmatk':'MATK','bbaseatk':'ATK','bdef':'DEF','bmdef':'MDEF','baspd':'ASPD',
    'bpatk':'P.ATK','bsmatk':'S.MATK','bpow':'POW','bcon':'CON','bsta':'STA',
    'bwis':'WIS','bspl':'SPL','bcrt':'CRT','bmaxhprate':'MaxHP%','bmaxsprate':'MaxSP%',
    'bmatkrate':'MATK%','batkrate':'ATK%','baspdrate':'ASPD%',
}
def fixed_bonus(row):
    if row.get('EquipScript') or row.get('UnEquipScript'):return {}
    bonus={}
    for line in (row.get('Script') or '').rstrip().rstrip(';').split(';'):
        m=re.fullmatch(r'\s*bonus\s+(b\w+)\s*,\s*([-+]?\d+)\s*',line)
        if not m or m[1].lower() not in BONUSES:return {}
        stat=BONUSES[m[1].lower()].upper()
        if stat in bonus:return {}
        bonus[stat]=int(m[2])
    return bonus

def correct_bonus(lines,bonus,changes):
    # Do not infer missing stats or rewrite bonuses from set effects or refine thresholds.
    if not bonus or any(re.search('搭配|套装|每|精炼|组合|同时|一起|共鸣|装备时|附魔时|若|以上|以下|几率|机率|概率|时，|时,|时：',plain(v)) for v in lines):return
    for j,line in enumerate(lines):
        text=plain(line)
        tokens=re.split(r'[,，。;；]',text.rstrip('.,，。;；'))
        stats=[re.fullmatch(r'\s*([a-zA-Z.]+)\s*([+-])\s*(\d+)\s*(%?)\s*',v) for v in tokens]
        if not all(stats):continue
        keys=[m[1].upper()+m[4] for m in stats]
        if not all(k in bonus for k in keys) or len(set(keys))!=len(keys):continue
        if any(bonus[k]!=int(m[2]+m[3]) for k,m in zip(keys,stats)):
            lines[j]='^000088'+'，'.join(m[1]+f'{bonus[k]:+d}'+m[4] for k,m in zip(keys,stats))+'^000000'
            changes.add('fixedBonus')

ENTRY=re.compile(r'^[ \t]*\[(\d+)\]\s*=\s*\{',re.M)
DESC=re.compile(r'\bidentifiedDescriptionName\s*=\s*\{((?:[^"{}]|"(?:\\.|[^"\\])*")*)\}')
QUOTED=re.compile(r'"((?:\\.|[^"\\])*)"')
def read_pool(f,seen):
    raw=f.read_bytes()
    text=raw.decode('gbk')
    assert text.encode('gbk')==raw
    entries=list(ENTRY.finditer(text))
    records={}
    for n,m in enumerate(entries):
        end=entries[n+1].start() if n+1<len(entries) else len(text)
        key=int(m[1]); block=text[m.start():end]
        desc=DESC.search(block)
        if desc:
            records[key]=(m.start()+desc.start(1),desc[1],block)
    for key,(offset,body,block) in records.items():
        if key in seen:continue
        seen.add(key)
        yield key,offset,body,block

def direct_use(row,rows,labels):
    """Describe complete, unconditional consumable scripts without evaluating them."""
    if row['Type'] not in ('Usable','Healing','Cash','DelayConsume','Delayconsume'):
        return ''
    script=re.sub(r'/\*.*?\*/','',row.get('Script',''),flags=re.S).strip()
    if not script:return ''
    if fx:=effect(dict(row,Script=script)):return fx
    if script=='item_reform();':return '使用后打开装备改造界面。'
    if re.fullmatch(r'getgroupitem\(IG_\w+\);',script):
        return '使用后按本服道具组配置发放奖励。'
    awards=[]
    for cmd in script.rstrip(';').split(';'):
        m=re.fullmatch(r'(getitem|getitembound|rentitem)\s+(\d+),\s*(\d+)(,\s*Bound_Account)?',cmd.strip())
        if not m or (m[1]=='getitembound')!=bool(m[4]):return ''
        key=int(m[2])
        if key not in rows:return ''
        text=f"{labels.get(str(key)) or rows[key]['Name']} #{key}"
        if m[1]=='rentitem':
            seconds=int(m[3])
            duration=f'{seconds//3600} 小时' if seconds%3600==0 else f'{seconds} 秒'
            text+=f'（租用 {duration}）'
        else:
            text+=' ×'+m[3]+('（账号绑定）' if m[4] else '')
        awards.append(text)
    return '使用后获得'+'、'.join(awards)+'。'

def process(client,rows,apply,wiki_only=False):
    seen=set();summary=collections.Counter();out={};edits=[];review=[];pending={}
    conflicts=[];complex_ids=[]
    labels=json.loads((ROOT/'sources/zh-CN/items.json').read_text('utf8'))
    for f in pools(client):
        if not f.exists():
            print('Missing',f.name);continue
        text=f.read_bytes().decode('gbk')
        updates=[]
        for key,offset,body,block in read_pool(f,seen):
            if key not in rows:continue
            row=rows[key]; string=list(QUOTED.finditer(body))
            name=re.search(r'\bidentifiedDisplayName\s*=\s*"([^"]*)"',block)
            label=name[1] if name else ''
            if f.name.lower()!='iteminfo.lua' and (not label or label.casefold() not in
                    (labels.get(str(key),'').casefold(),row['Name'].casefold())):
                conflicts.append([key,label,row['Name'],f.name])
                continue
            fx=effect(row)
            changed=set()
            bonus=fixed_bonus(row)
            if not (bonus or fx) and any(row.get(k) for k in ('Script','EquipScript','UnEquipScript')):
                complex_ids.append(key)
            lines=[m[1] for m in string]
            descriptive=[j for j,line in enumerate(lines) if tidy(line) and not plain(line).startswith(('重量','系列','类型','要求等级','装备等级','装备:','装备：'))]
            if fx:summary['parsed']+=1
            # Explicitly reviewed split or ambiguous descriptions.
            checked={510:0,569:1,571:1,11503:0,11522:1,11523:1,11524:1,11556:1,11566:2,
                     11610:3,11621:1,11622:1,11623:1,11624:1,11630:7,11632:2,11701:1,
                     12292:1,12293:1,12411:1,12439:1,12754:1,14533:2,23321:4,100351:3,
                     102908:5,102910:3,102925:4,1100015:1,103656:4}
            if fx and key in checked and not any(fx in plain(v) for v in lines):
                j=checked[key]
                prefix={510:'拥有特殊香味、能让人精神饱满的珍贵药草。',571:plain(lines[j])+' ',11503:'将白色药草捣碎制成的体力恢复剂。'}.get(key,'')
                lines[j]=prefix+'^000088'+fx+'^000000'
                for n in {11701:[2],12439:[2],11630:[4,8]}.get(key,[]):lines[n]='^ffffff_^000000'
                changed.add('effect')
            elif fx and not any(fx in plain(v) for v in lines) and row['Type'] in ('Healing','Usable','DelayConsume','Cash') and descriptive and len(descriptive)<=4:
                targets=[j for j in descriptive if re.search('恢复|回复|治疗|解除|经验值|喝这个药水|解毒|异常状态|补充|回復|生命值|效力|诅咒',plain(lines[j]),re.I)]
                if targets and not any(re.search('不可|禁止|交易|限用|限定|专属|持续时间|绑定|CD|冷却|兑换|存仓|租赁|限制',plain(lines[j])) for j in targets):
                    if len(targets)==1 and fx not in plain(lines[targets[0]]):
                        j=targets[0]
                        orig=plain(lines[j])
                        # Keep the introductory phrase for recognizable single-effect descriptions.
                        prefix=re.split(r'[,，。]',orig,maxsplit=1)[0]
                        keep=prefix!=orig and not re.search(r'恢复|治疗|解除|经验值|HP|SP|秒|分钟|使用|回复|增加|异常|状态|^可',prefix,re.I)
                        # Retain flavour text before the effect clause, even with multiple commas.
                        phrases=re.split(r'(?<=[,，。])',orig)
                        lead=[]
                        for phrase in phrases[:-1]:
                            if re.search(r'HP|SP|恢复\d|恢复[少大]|点的|可恢复|经验值|施放|解除|治疗[ 毒]|秒|分钟|回复|中和|状态',phrase,re.I): break
                            lead.append(phrase)
                        if lead:prefix=''.join(lead).strip(' ,，。');keep=bool(prefix)
                        if key in (501,502,503,504,505):keep=True
                        if '^000088' in lines[j] and re.search('剂|药水',plain(lines[j].split('^000088')[0])):
                            candidate=plain(lines[j].split('^000088')[0]).strip(' ,，。!')
                            if candidate and not re.search('HP|SP|分钟|秒|可恢复|可回复',candidate):
                                prefix=candidate;keep=True
                        if key==678:prefix='瓶身带有骷髅图案的危险毒药';keep=True
                        if '分钟内经验' in fx:keep=False
                        if not re.search(r'等级|任务|职业|以下|以上|同时|机率|概率|限时|特殊|<|>|活动|持有|除了|无法|搭配|如果',orig) or key==678:
                            lines[j]=(prefix+'。' if keep else '')+'^000088'+fx+'^000000'
                            changed.add('effect')
            if key==12312 and fx and lines[2]=='只能存储。':lines[2]='^ffffff_^000000';changed.add('trade')
            if fx and not any(fx in plain(v) for v in lines) and descriptive:
                j=descriptive[-1]
                if not any(re.search(r'(恢复|回复|治疗|解除|提升|增加|HP|SP|经验值)',plain(lines[k]),re.I) for k in descriptive):
                    lines[j]+=' ^000088'+fx+'^000000'
                    changed.add('effect')
            if key==583 and lines==[''] and fx:
                lines[0]='^000088'+fx+'^000000'
                changed.add('effect')
            if key==12411 and fx and fx in lines[0] and fx in lines[1]:
                lines[0]='摘录了高效战斗技巧的经验值倍增书。'
                changed.add('effect')
            if key==14533 and fx and fx in lines[2] and fx in lines[3]:
                lines[3]='^ff0000同类经验值倍增效果不会叠加。^000000'
                changed.add('effect')
            if key==506 and fx and '暗黑与' in plain(lines[1]):
                lines[0]='将绿色药草捣碎制成的药剂。'
                lines[1]='^000088'+fx+'^000000'
                changed.add('effect')
            if key==11589 and fx and '冰冻状态' in lines[2]:
                lines[0]='加入红豆、鲜奶和年糕的刨冰，清凉爽口。'
                lines[2]='^ffffff_^000000'
                changed.add('effect')
            # Verified against Renewal item_db_equip.yml and item_combos.yml.
            corrected={
                5366:{'AllStats +1.':'六项基本属性各 +5。'},
                5553:{'MDEF +3.':'MDEF +4。'},
                22234:{'当精炼 +7 时:':'长靴精炼达到 +9 时，额外获得以下加成：'},
                2527:{'当和龙牙剑、天龙短剑、加野矛一起装备时, 对龙族+5%的伤害。':'与龙牙剑、天龙短剑、加野矛任一件搭配时，对龙族的物理伤害 +5%。再装备卢恩龙爵头盔时，额外增加 25%。'},
                5126:{'把摩菲斯的套装全部装备时, 增加 INT+5,MDEF+11,MSP20%':'同时装备摩菲斯披肩、戒指、臂环及头巾时，INT +5、MDEF +11、MaxSP +20%。',
                      '使用魔法时不会中间停止, 魔法使用延迟时间+25%':'咏唱不会被打断，变动咏唱时间增加 25%。'},
            }
            for j,line in enumerate(lines):
                visible=plain(line)
                if row.get('Type') in ('Weapon','Armor') and row.get('Refineable') and re.fullmatch(r'(不可|无法)精[练炼][。.]?',visible):
                    lines[j]='可精炼。'
                    changed.add('refine')
                if visible in corrected.get(key,{}):
                    lines[j]=corrected[key][visible]
                    changed.add('equip')
            correct_bonus(lines,bonus,changed)
            script=row.get('Script') or ''
            extra=[]
            vip=re.search(r'(?m)^if\s*\(vip_status\(VIP_STATUS_ACTIVE\)\)\s*\{([^{}]+)\}',script)
            if vip and string and not any(re.search('VIP|会员|网吧|网咖|高级玩家',s,re.I) for s in lines):
                clause=re.sub(r'\s+', '', vip[1])
                msg={'bonusbBaseAtk,10;bonusbMatk,10;':'ATK +10、MATK +10',
                     'bonusbAllStats,1;':'六项基本属性各 +1',
                     'bonus2bExpAddRace,RC_All,10;':'击杀魔物获得的经验值 +10%',
                     'bonusbFlee,20;':'FLEE +20',
                     'bonus2bDropAddRace,RC_All,10;':'魔物掉宝率 +10%'}.get(clause)
                if msg:
                    extra.append('^8A4675VIP 生效时额外获得：'+msg+'。^000000')
                    pos=offset+string[0].start()
                    updates.append((pos,pos,json.dumps(extra[0],ensure_ascii=False)+', '))
                    edits.append([key,label,'',extra[0]])
                    changed.add('vip')
            for j,m in enumerate(string):
                lines[j]=correct(lines[j],row,changed)
                if lines[j]!=m[1]:
                    updates.append((offset+m.start(1),offset+m.end(1),lines[j]))
                    # Only mirror a shared, already-visible consumable description.
                    if row.get('Type') in ('Healing','Usable','Etc','Cash','DelayConsume'):
                        u=re.search(r'\bunidentifiedDescriptionName\s*=\s*\{([^{}]*)\}',block)
                        before=DESC.search(block)
                        if u and before and u[1]==body:
                            pos=offset+u.start(1)-before.start(1)
                            updates.append((pos+m.start(1),pos+m.end(1),lines[j]))
                    edits.append([key,label,m[1],lines[j]])
            visible=[m[1] for m in string] if wiki_only else extra+lines
            desc=[tidy(v) for v in visible if tidy(v)]
            if changed:summary.update(changed);summary['changedItems']+=1
            if fx and not any(fx in v for v in desc):review.append([key,label,fx])
            out[str(key)]={'description':desc,'effect':fx}
            if bonus:out[str(key)]['bonus']=bonus
        if updates:
            buf=[];last=0
            for a,b,v in sorted(updates):
                assert last<=a and (a==b or '"' not in v)
                buf.extend([text[last:a],v]);last=b
            buf.append(text[last:])
            result=''.join(buf)
            assert ENTRY.findall(result)==ENTRY.findall(text) and text==f.read_bytes().decode('gbk')
            pending[f]=result.encode('gbk')
    print('simple stat records',sum('bonus' in d for d in out.values()))
    print(len(seen),'client',len(out),'matched',len(set(rows)-seen),'missing',len(edits),'edits',len(review),'review',summary)
    print([(f.name,len(v)) for f,v in pending.items()])
    logs=ROOT/'.deps';logs.mkdir(exist_ok=True)
    for name,records in [('changes',edits),('review',review)]:
        (logs/f'item-{name}.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),'utf8')
    print('conflicts',len(conflicts),'complex',len(complex_ids))
    if apply or wiki_only:
        for key in set(rows)-seen:
            row=rows[key]
            if fx:=effect(row):out[str(key)]={'description':[],'effect':fx}
            elif stats:=fixed_bonus(row):out[str(key)]={'description':[],'bonus':stats}
        for key,row in rows.items():
            current=out.get(str(key))
            if current and any(current.values()):continue
            if fx:=direct_use(row,rows,labels):
                out[str(key)]={'description':[],'effect':fx}
        report={'revision':REV,'poolFilesMissing':[x.name for x in pools(client) if not x.exists()],
                'missingClientIds':sorted(set(rows)-seen),'checkIdentity':conflicts,'checkEffects':review,'manualScriptIds':sorted(complex_ids)}
        (ROOT/'sources/item-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n','utf8',newline='\n')
        if apply:
            for f,data in pending.items():
                subprocess.run([str(client/'bin/lua/luac.exe'),'-p','-'],input=data,check=True)
            for f,data in pending.items():f.write_bytes(data)
        (ROOT/'sources/item-descriptions.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n','utf8',newline='\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('server',type=Path)
    parser.add_argument('client',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--apply',action='store_true')
    mode.add_argument('--wiki-only',action='store_true',help='Refresh Wiki sources without changing client files')
    args=parser.parse_args()
    process(args.client,database(args.server),args.apply,args.wiki_only)
