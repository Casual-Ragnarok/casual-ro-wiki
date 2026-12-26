"""Translate a bounded subset of pinned Renewal equip scripts into non-executable facts."""
import re, json, sys, subprocess
from collections import Counter
from pathlib import Path
import yaml
from item_descriptions import RA, REV, database, BONUSES

STATS={**BONUSES,'ballstats':'AllStats','bdelayrate':'skillDelay%','bvariablecastrate':'variableCast%',
       'bfixedcastrate':'fixedCast%','bfixedcast':'fixedCastMs','bflee2':'perfectDodge',
       'blongatkrate':'rangedDamage%','bshortatkrate':'meleeDamage%','bcritatkrate':'critDamage%',
       'blongatkdef':'rangedResist%','bhealpower':'healing%','bhealpower2':'receivedHealing%',
       'busesprate':'spCost%','bperfecthitaddrate':'perfectHit%','bhprecovrate':'hpRegen%',
       'bsprecovrate':'spRegen%','bres':'RES','bmres':'MRES','bcrate':'C.RATE'}
PAIR={'baddrace':'physicalVsRace','bsubrace':'resistRace','bmagicaddrace':'magicVsRace',
      'baddele':'physicalVsElement','bmagicaddele':'magicVsElement','bsubele':'resistElement',
      'bmagicatkele':'spellElement','baddclass':'physicalVsClass','bmagicaddclass':'magicVsClass',
      'baddsize':'physicalVsSize','bmagicaddsize':'magicVsSize','bskillatk':'skillDamage'}
def parse(script,combo=False):
    # Only unconditional effects and literal refine comparisons. Reject the
    # entire expression on functions, else, loops, reassignment or unsupported terms.
    s=re.sub(r'//[^\n]*','',script)
    if not s.strip():return []
    tokens=re.findall(r'[^{};]+;?|[{}]|;',s)
    if ''.join(tokens)!=s:return None
    tokens=[x.strip() for x in tokens if x.strip()]
    result=[];ref=False;gate=None;parents=[]
    while tokens:
        t=tokens.pop(0)
        if t=='}':
            if not parents:return None
            gate=parents.pop();continue
        if re.fullmatch(r'\.@r\s*=\s*getrefine\(\);',t):
            if combo or ref or gate or parents:return None
            ref=True;continue
        if ('.@r' in t and not ref) or (combo and 'getrefine' in t):return None
        t=t.replace('getrefine()','.@r')
        m=re.match(r'if\s*\(\s*\.@r\s*(>=|<=|==|>|<)\s*(\d+)\s*\)\s*',t)
        m_if=m is not None
        if m_if:
            previous=gate
            gate=m[1]+m[2]
            if previous:
                if not previous.startswith('>') or not gate.startswith('>'):return None
                gate='>='+str(max(int(x.lstrip('>='))+int('=' not in x) for x in (previous,gate)))
            t=t[m.end():].strip()
            if not t:
                if not tokens or tokens.pop(0)!='{':return None
                parents.append(previous);continue
        if not t.endswith(';'):return None
        args=re.fullmatch(r'bonus(2?)\s+(\w+)(.*);',t,re.S)
        if not args:return None
        name=args[2].lower()
        rest=[v.strip() for v in args[3].strip().split(',')]
        if rest[0]:return None
        if name=='bnocastcancel' and len(rest)==1:
            stat='uninterruptibleCast';value='1'
        elif args[1]=='2' and name in PAIR and len(rest)==3 and re.fullmatch(r'"?[\w]+"?',rest[1]):
            stat=PAIR[name]+':'+rest[1].strip('"')+'%';value=rest[2]
        elif name in STATS and len(rest)==2 and not args[1]:
            stat=STATS[name];value=rest[1]
        else:return None
        effect={'stat':stat}
        value=re.sub(r'\s+','',value)
        if re.fullmatch(r'[+-]?\d+',value):effect['amount']=int(value)
        elif m:=re.fullmatch(r'(?:(-?\d+)\*)?\(\.?@r/([1-9]\d*)\)',value):
            effect.update(amount=int(m[1] or 1),per=int(m[2]))
        elif m:=re.fullmatch(r'(-?)\(?\.@r(?:/([1-9]\d*))?\)?(?:\*(-?\d+))?',value):
            effect.update(amount=int(m[3] or 1)*(-1 if m[1] else 1),per=int(m[2] or 1))
        elif m:=re.fullmatch(r'(-?\d+)\*\.@r',value):
            effect.update(amount=int(m[1]),per=1)
        else:return None
        if gate:effect['refine']=gate
        result.append(effect)
        if m_if:gate=previous
    return None if gate or parents else result

def run(repo):
    rows=database(repo)
    ids={row['AegisName']:i for i,row in rows.items()}
    data=subprocess.check_output(['git','-C',repo,'show',REV+':db/re/item_combos.yml'])
    combos=yaml.load(data,Loader=yaml.CSafeLoader)['Body']
    out={'revision':REV,'items':{},'sets':[]}
    for i,row in rows.items():
        if row.get('Type','').lower() not in ('weapon','armor','shadowgear','card','ammo'):continue
        rules=parse(row.get('Script',''))
        if row.get('EquipScript') or row.get('UnEquipScript'):rules=None
        out['items'][i]=rules
    for n,entry in enumerate(combos,1):
        rules=parse(entry.get('Script',''),True)
        for j,group in enumerate(entry['Combos'],1):
            out['sets'].append([f'{n}.{j}',[ids[k] for k in group['Combo']],rules])
    for group,rows in [('equipment',out['items'].values()),('combos',[s[2] for s in out['sets']])]:
        print(group,Counter('manual' if r is None else 'empty' if not r else 'refine' if any('per' in x or 'refine' in x for x in r) else 'fixed' for r in rows))
    (RA/'equipment_rules.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n','utf8',newline='\n')
if __name__=='__main__':run(Path(sys.argv[1]))
