"""Extract factual Renewal tables from a pinned upstream Git object, never local overrides."""
import io,tarfile,subprocess,sys,re,json
from pathlib import Path
import yaml
REV='1c3305835acb7387463b9e1395c2b58082bc8a1b'
ROOT=Path(__file__).resolve().parent/'content'/'rathena'
def write(kind,rows):
    # YAML block sequence with one flow mapping per record, ordered by numeric ID.
    path=ROOT/(kind+'.yml')
    with path.open('w',encoding='utf8',newline='\n') as f:
        for r in rows:
            f.write('- '+json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n')
    print(kind,len(rows),flush=True)
def main(repo):
    ROOT.mkdir(parents=True,exist_ok=True)
    files=['item_db_etc','item_db_equip','item_db_usable','mob_db','skill_db','quest_db']
    args=['git','-C',repo,'archive',REV,'npc/re/mobs','db/re/produce_db.txt']+['db/re/'+n+'.yml' for n in files]
    data={}
    with tarfile.open(fileobj=io.BytesIO(subprocess.check_output(args))) as archive:
        for f in archive:
            if f.isfile():data[f.name]=archive.extractfile(f).read().decode('utf-8-sig',errors='strict')
    for name in files:
        body=yaml.load(data['db/re/'+name+'.yml'],Loader=yaml.CSafeLoader)['Body']
        out=[]
        for row in body:
            # No executable item scripts.
            for key in ('Script','EquipScript','UnEquipScript'):row.pop(key,None)
            out.append(row)
        write(name,sorted(out,key=lambda v:v['Id']))
    recipes=[]
    for line in data['db/re/produce_db.txt'].splitlines():
        line=line.split('//',1)[0].strip().rstrip(',')
        if not line:continue
        idx,item,tier,skill,lv,*pairs=map(int,line.split(','))
        assert len(pairs)%2==0
        if item:recipes.append(dict(Id=idx,Item=item,Tier=tier,Skill=skill,Level=lv,Inputs=list(zip(pairs[::2],pairs[1::2]))))
    write('recipes',recipes)
    spawns=[]
    for path,text in sorted(data.items()):
        if not path.startswith('npc/re/mobs/') or not path.endswith('.txt'):continue
        for n,line in enumerate(text.splitlines(),1):
            parts=line.split('//',1)[0].strip().split('\t')
            if len(parts)<4 or parts[1] not in ('monster','boss_monster'):continue
            loc=parts[0].split(',')
            args=parts[3].split(',')
            if len(args)<2 or not all(x.strip().isdigit() for x in args[:2]):continue
            spawns.append(dict(Map=loc[0],Location=loc[1:],Monster=int(args[0]),Amount=int(args[1]),Delay=args[2:4],File=path,Line=n))
    write('spawns',spawns)
    (ROOT/'source.json').write_text(json.dumps(dict(source='https://github.com/rathena/rathena',revision=REV,mode='Renewal',files=sorted(data)),indent=2),encoding='utf8')
if __name__=='__main__':main(sys.argv[1])
