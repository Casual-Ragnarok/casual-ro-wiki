"""Refresh display labels from the client patch. Never load Lua as code."""
from pathlib import Path
import json
import re
import sys
from wiki_index import ROOT, connect, closing

client=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parents[1]/'github/casual-ro-client-patch'
def text(rel):
    return (client/rel).read_text('gbk')

def clean(label):
    return ' '.join(label.split())

lua=text('System/_/mis/base/mapInfo.lua')
base=dict(re.findall(r'\["([^"]+)\.rsw"\]\s*=\s*\{\s*displayName\s*=\s*"([^"]+)"',lua))
table=dict(re.findall(r'(?m)^([^\s#/]+)\.rsw#([^#\n]+)#',text('data/mapnametable.txt')))
nav=dict(re.findall(r'\{\s*"([^"]+)",\s*"([^"]+)"',text('data/luafiles514/lua files/navigation/navi_map_krpri.lub')))
assert '普隆德拉' in base['prontera'] and '斐扬' in table['payon'] and '吉芬' in nav['geffen']
# Exact town labels and variants. Keep the longer client labels searchable.
short={
 'prontera':'普隆德拉','prt_in':'普隆德拉室内','prt_cas':'普隆德拉城堡','geffen':'吉芬',
 'payon':'斐扬','pay_arche':'斐扬弓箭手村','izlude':'依斯鲁得','morocc':'梦罗克',
 'moc_ruins':'梦罗克遗迹','alberta':'艾尔贝塔','alberta_in':'艾尔贝塔室内','aldebaran':'艾尔帕兰',
 'yuno':'朱诺','lighthalzen':'里希塔乐镇','comodo':'克魔岛','amatsu':'天津町',
 'gonryun':'昆仑','louyang':'龙之城','niflheim':'尼芙菲姆','umbala':'汶巴拉',
 'veins':'伯仁斯','rachel':'拉赫','einbroch':'艾音布罗克','einbech':'艾音贝赫',
 'hugel':'毁葛','brasilis':'巴西利斯','eclage':'埃克拉珠','manuk':'玛努克',
 'glast_01':'克雷斯特汉姆古城',
 # The client world sheet starts Geffen Dungeon at F1 (gef_dun00).
 **{f'gef_dun0{i}':f'吉芬地下密穴 {i+1}层' for i in range(4)},
 **{f'abyss_0{i}':f'毁葛深渊湖水 地下洞穴{i}层' for i in range(1,4)},
 # 0101 garden_of_time, for_dun, arena, TrainingZone123, WaterGarden and iRO locations.
 't_garden':'时间花园','for_dun01':'生命殿堂 1 层','for_dun02':'生命殿堂 2 层',
 'force_4-1':'限时激斗模式 4','force_5-1':'限时激斗模式 5','auction_03':'卡普拉邮件附属站',
 '1@ghg':'水上花园','teg_dun02':'公会地下城','pvp_2vs2':'PvP 活动竞技场','pvp_room':'PvP 等候室',
 **{f'tra_fild0{i}':f'训练场 {i}' for i in range(1,4)},
 **{f'iz_dun0{i}t':f'海底洞穴（Overlook）{i+1} 层' for i in range(5)}
}
other={'prontera':['普隆德拉城','首都','普隆德拉主城'],'geffen':['魔法之都'],'payon':['斐扬城'],
       'izlude':['伊斯鲁得','依斯鲁得岛','剑士岛'],'morocc':['摩洛克'],'prt_fild08':['普隆德拉南门','首都南门'],
       'amatsu':['樱花城'],'louyang':['洛阳'],'yuno':['Juno'],'glast_01':['古城','Glast Heim'],
       'moc_pryd04':['金字塔四层','金字塔4层','金4'],'manuk':['马努克']}
with closing(connect()) as c:
    codes={m for m, in c.execute("SELECT map FROM npc WHERE map<>'' UNION SELECT map FROM spawns UNION SELECT target FROM actions WHERE op IN ('portal','warp') AND target NOT IN ('Random','SavePoint','')")}
    codes.update(loc[0] for b, in c.execute("SELECT body FROM records WHERE src='iro' AND kind='shops'") for loc in json.loads(b).get('locations',[]) if loc[0])
    english={m:label for m,label in c.execute("SELECT map,json_extract(detail,'$[1]') FROM spawns WHERE src='iro' ORDER BY map,mob") if label and '...' not in label}

labels={}
variants={}
for code in sorted(codes):
    raw=[clean(d.get(code,'')) for d in (base,table,nav)]
    name=short.get(code) or next((s for s in raw if re.search('[一-龥]',s)),'')
    if not name:raise ValueError('Review missing map label '+code)
    if match:=re.fullmatch(r'(\w+)_fild(\d+)([a-z]?)',code):
        area,num,letter=match.groups()
        if area=='prt':name='普隆德拉原野'
        if not re.search(r'\d',name):name+=' '+num+letter.upper()
    if re.fullmatch('izlude_[abcd]',code):name='依斯鲁得 '+code[-1].upper()
    if match:=re.fullmatch('lhz_dun0([1-4])',code):name='生体研究所 '+match[1]+' 层'
    labels[code]=name
    terms=set(other.get(code,[])+raw+[english.get(code,''),name])
    terms.update(re.sub(r'[\s-]+','',v) for v in tuple(terms) if re.search('[一-龥]',v))
    variants[code]=sorted(terms-{'',code,name})
for path,data in [('zh-CN/maps.json',labels),('map-aliases.json',variants)]:
    (ROOT/'sources'/path).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n','utf8',newline='\n')
print(len(labels),'verified map codes')
