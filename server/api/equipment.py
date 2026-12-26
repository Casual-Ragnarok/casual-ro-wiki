"""Read-only equip facts, with effects separate from client text and set membership."""
import json
import operator
import re
from contextlib import closing
from wiki_index import RA, read, pack, connect

def index_rules(c):
    rules=read(RA/'equipment_rules.json')
    if rules['revision']!=read(RA/'source.json')['revision']:
        raise ValueError('Reimport equipment rules for the pinned revision')
    c.executescript("""
        CREATE TABLE gear_effect(item INTEGER PRIMARY KEY, rules TEXT);
        CREATE TABLE set_effect(key TEXT PRIMARY KEY, members TEXT, rules TEXT);
        CREATE TABLE set_member(item INTEGER, key TEXT, PRIMARY KEY(item,key));
    """)
    c.executemany('INSERT INTO gear_effect VALUES (?,?)',((int(i),pack(v)) for i,v in rules['items'].items()))
    for key,ids,effects in rules['sets']:
        c.execute('INSERT INTO set_effect VALUES (?,?,?)',(key,pack(ids),pack(effects)))
        c.executemany('INSERT INTO set_member VALUES (?,?)',((i,key) for i in set(ids)))

def preview(c,item):
    i=item['Id']
    data=c.execute('SELECT rules FROM gear_effect WHERE item=?',(i,)).fetchone()
    result={'blocked':[k for k,v in (item.get('Trade') or {}).items() if v and k.startswith('No')]}
    if data:
        rules=json.loads(data[0])
        result['script']='unresolved' if rules is None else 'conditional' if any('per' in v or 'refine' in v for v in rules) else 'static' if rules else 'none'
        result['sets']=c.execute('SELECT count(*) FROM set_member WHERE item=?',(i,)).fetchone()[0]
    return result

def active(effect,level):
    if 'refine' not in effect:return True
    test,minimum=re.fullmatch(r'(>=|<=|==|>|<)(\d+)',effect['refine']).groups()
    return {'>=':operator.ge,'<=':operator.le,'==':operator.eq,'>':operator.gt,'<':operator.lt}[test](level,int(minimum))

def lookup_equipment(query,view,refine,offset):
    m=re.fullmatch(r'ra:item:([1-9]\d{0,8})',query)
    if not m or view not in ('gear','sets') or not -1<=refine<=30 or offset<0:
        raise ValueError('Expected ra:item:ID, gear or sets, and a valid refine/offset')
    i=int(m[1])
    with closing(connect()) as c:
        raw=c.execute("SELECT body FROM records WHERE src='ra' AND kind='item' AND id=?",(str(i),)).fetchone()
        if not raw:raise ValueError('Unknown item')
        item=json.loads(raw[0])
        out=dict(source='rAthena Renewal',item=i,**preview(c,item))
        if view=='sets':
            out['groups']=[]
            for key,ids,rules in c.execute("""SELECT key,members,rules FROM set_member JOIN set_effect USING(key)
                WHERE item=? ORDER BY key LIMIT 3 OFFSET ?""",(i,offset)):
                vals=json.loads(rules)
                out['groups'].append(dict(key=key,requires=json.loads(ids),bonuses=vals,status='unresolved' if vals is None else 'parsed'))
            if out.get('sets',0)>offset+3:out['nextOffset']=offset+3
            return out
        fields='Type SubType Jobs Classes Gender Locations EquipLevelMin EquipLevelMax Slots Refineable Gradable WeaponLevel ArmorLevel Attack MagicAttack Defense Range Weight'
        out['base']={k:item[k] for k in fields.split() if k in item}
        if 'script' not in out:return out
        rules=json.loads(c.execute('SELECT rules FROM gear_effect WHERE item=?',(i,)).fetchone()[0])
        if rules is None:return out
        if refine>=0:
            if refine and not item.get('Refineable') and item.get('Type')!='Card':
                out['warning']='not_refinable'
                return out
            out['hostRefine' if item.get('Type')=='Card' else 'refine']=refine
            out['activeBonuses']=[dict(stat=v['stat'],amount=v['amount']*(refine//v['per'] if 'per' in v else 1))
                                  for v in rules if active(v,refine) and refine>=v.get('per',0)]
        else:
            out['rules']=rules[offset:offset+8]
            if offset+8<len(rules):out['nextOffset']=offset+8
        return out
