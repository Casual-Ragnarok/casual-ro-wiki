"""Static item relationships in upstream Renewal. Never execute item scripts."""
import re,subprocess,sys,yaml
from import_ra import REV,write
from wiki_index import source

def extract(repo):
    names={r['AegisName'].lower():r['Id'] for t in ('etc','equip','usable') for r in source('item_db_'+t)}
    def read(name):
        path='db/re/item_'+name+'.yml'
        data=subprocess.check_output(['git','-C',repo,'show',REV+':'+path])
        return yaml.load(data,Loader=yaml.CSafeLoader)['Body']
    def ident(s):
        return names[s.lower()]
    pools={}
    for row in read('db_usable'):
        for group in re.findall(r'^\s*getgroupitem\s*\(?\s*IG_(\w+)\s*\)?\s*;',row.get('Script',''),re.M|re.I):
            pools.setdefault(group.lower(),set()).add(row['Id'])
    rows=[]
    def add(kind,key,body,**refs):
        rows.append(dict(kind=kind,key=key,data=body,links={k:sorted(set(v)) for k,v in refs.items()}))
    for r in read('reform'):
        for base in r['BaseItems']:
            add('reform',r['Item'],base,tool=[ident(r['Item'])],base=[ident(base['BaseItem'])],
                result=[ident(base['ResultItem'])],material=[ident(x['Material']) for x in base.get('Materials',[])])
    for r in read('packages'):
        for group in r['Groups']:
            add('packages',r['Item'],group,box=[ident(r['Item'])],reward=[ident(x['Item']) for x in group['Items']])
    for r in read('group_db'):
        boxes=pools.get(r['Group'].lower())
        if not boxes:continue
        for g in r['SubGroups']:
            for entry in g['List']:
                add('group_db',r['Group'],dict({k:v for k,v in g.items() if k!='List'},entry=entry),
                    box=boxes,reward=[ident(entry['Item'])])
    for r in read('enchant'):
        for slot in r['Slots']:
            data={k:v for k,v in r.items() if k!='Slots'}
            data['position']={k:v for k,v in slot.items() if k not in ('Enchants','PerfectEnchants','Upgrades')}
            add('enchant',r['Id'],data,target=[ident(k) for k,v in r['TargetItems'].items() if v],
                material=[ident(x['Material']) for grp in (slot,r.get('Reset',{})) for x in grp.get('Materials',[])],
                )
            for mode in ('Enchants','PerfectEnchants','Upgrades'):
                for group in slot.get(mode,[]):
                    entries=group['Items'] if mode=='Enchants' else [group]
                    for start in range(0,len(entries),20):
                        batch=entries[start:start+20]
                        add('enchant_results',r['Id'],dict(slot=slot['Slot'],mode=mode,grade=group.get('Enchantgrade'),entries=batch),
                            target=[ident(k) for k,v in r['TargetItems'].items() if v],
                            material=[ident(m['Material']) for x in batch for m in x.get('Materials',[])],
                            option=[ident(x[k]) for x in batch for k in ('Item','Enchant','Upgrade') if k in x])
    for r in read('randomopt_group'):
        if not r.get('Slots') and not r.get('Random'):add('randomopt_group',r['Group'],r)
        for k in ('Slots','Random'):
            for part in r.get(k,[]):
                add('randomopt_group',r['Group'],dict(Id=r['Id'],MaxRandom=r.get('MaxRandom'),section=k,part=part))
    for r in read('randomopt_db'):
        add('randomopt_db',r['Option'],dict(Id=r['Id'],Option=r['Option']))
    write('rewards',rows)

if __name__=='__main__':extract(sys.argv[1])
