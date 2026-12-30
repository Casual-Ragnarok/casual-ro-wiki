"""Verify Wiki item details. Optional client path runs its trusted iis.lua without the game."""
import sys,json,re,subprocess
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools/import'))
sys.path.insert(0,str(root/'tools/build'))
from item_descriptions import tidy
from item_details import display_lines
from collections import Counter

pages={}
for f in (root/'data/item-details').glob('*.js'):
    page=json.loads(f.read_text('utf8').split(',',1)[1].rsplit(');',1)[0])
    for key,data in page.items():
        assert int(key)//500==int(f.stem) and key not in pages
        pages[key]=data
remaining=set(pages)
snapshot={}
for f in (root/'database/rathena').glob('item_db_*.yml'):
    for row in f.read_text('utf8').splitlines():
        item=json.loads(row[2:])
        key=str(item['Id'])
        snapshot[key]=item
        remaining.remove(key)
        assert set(pages[key]['trade'])=={k for k,v in (item.get('Trade') or {}).items() if k!='Override' and v}
assert not remaining
assert '45～65' in pages['501']['effect'] and not pages['501']['trade']
assert pages['2518']['bonus']['MDEF']==3
assert 'NoTrade' in pages['1728']['trade']
assert any('VIP' in s for s in pages['1728']['desc'])
assert pages['400711']['state']=='conflict' and not pages['400711']['desc']
assert '技能后延迟 -5%' in pages['25934']['server']
assert '每精炼 2 级，近距离物理伤害 +3%' in pages['27421']['server']
assert '奖励池' in pages['100002']['server'][0]
assert '改造' in pages['100591']['effect']
assert '10 要求等级' in ' '.join(pages['450133']['desc'])
assert 'MaxHP +300' not in pages['15220']['server']
assert not any(d['desc'] for d in pages.values() if d['state']=='conflict')
print(len(pages),'item records',Counter(x['state'] for x in pages.values()))
if len(sys.argv)>1:
    client=Path(sys.argv[1]).resolve()
    lua=b"""dofile("System/_/iis.lua")
function add_item(id,t,e)
 assert(not e)
 print("@row",id,table.concat(t.identifiedDescriptionName,string.char(31)),string.char(30))
 return true
end
assert(main())"""
    raw=subprocess.check_output([client/'bin/lua/lua.exe','-'],cwd=client,input=lua).decode('gbk')
    errors=re.findall(r'Error loading ([^:]+):',raw)
    if errors:print('Unavailable modules',errors)
    assert set(errors)<={'System._.iis.EPs.itemInfo_vod'}
    actual={k:[tidy(t) for t in v.split(chr(31)) if tidy(t)] for k,v in re.findall(r'@row\t(\d+)\t(.*?)\t\x1e',raw,re.S)}
    for k,d in pages.items():
        if d['desc']:assert d['desc']==display_lines(actual[k],snapshot[k]),k
    print(len(actual),'loaded IDs;',sum(bool(d['desc']) for d in pages.values()),'client descriptions verified')
