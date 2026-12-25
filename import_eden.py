"""Extract fixed weapon choices, preserving exact class tests and source lines."""
import re,sys,subprocess
from import_ra import REV,write
from import_npc import clean
from wiki_index import source

def extract(repo):
    file='npc/re/quests/eden/eden_quests.txt'
    text=subprocess.check_output(['git','-C',repo,'show',REV+':'+file]).decode('utf8')
    lines=clean(text).splitlines()
    items={r['Id']:r['Name'] for r in source('item_db_equip')}
    result=[]
    for state,start,end in [('para_suv01=22',1840,1879),('para_suv01=37',1910,1959),('para_2nd02=1',3910,3974)]:
        active=None
        for i in range(start,end+1):
            line=lines[i-1].strip()
            jobs=re.findall(r'(BaseClass|BaseJob|Class) == Job_(\w+)',line)
            if jobs:
                active=dict(state=state,line=i,file=file,any_of=jobs,weapons=[])
                result.append(active)
            match=re.match(r'^(?:getitem\s+)?(\d+),',line)
            if match and active:
                key=int(match[1])
                active['weapons'].append(dict(item=key,name=items[key]))
    assert all(x['weapons'] for x in result)
    write('eden_weapons',result)

if __name__=='__main__':extract(sys.argv[1])
