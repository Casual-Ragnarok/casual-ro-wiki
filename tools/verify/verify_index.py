from wiki_index import read,connect,closing,DB,find
from indexed_lookup import lookup
from lookup import query
from sqlite3 import OperationalError
with closing(connect()) as c:
    assert c.execute('pragma integrity_check').fetchone()==('ok',)
    try:c.execute('create table should_fail(x)')
    except OperationalError as e:assert 'readonly' in str(e)
    else:raise AssertionError('not read-only')
    assert c.execute('select count(*) from images').fetchone()[0]==read('sources/coverage.json')['images']['references']
    assert c.execute("select count(*) from records where src='wiki'").fetchone()[0]==len(read('data/catalog.json'))
    assert find(c,'wiki','guide','十字军')[0]['title']=='十字军转职'
    assert find(c,'wiki','guide','强酸瓶')[0]['title']=='盐酸瓶'
    assert not c.execute("select distinct mob from spawns where src='ra' except select id from records where src='ra' and kind='monster'").fetchall()
    assert not c.execute("SELECT DISTINCT code FROM world_map EXCEPT SELECT code FROM map_label WHERE zh<>''").fetchall()
from npc_tools import find_npc, transfers, item_sources
from pokemon_tools import pokemon_search
from pokemon_cards import describe
cards=[]
cursor=0
while cursor is not None:
    page=pokemon_search('卡片','items',limit=6,offset=cursor)
    cards.extend(row for row in page['rows'] if row['kind']=='卡片')
    cursor=page['next_offset']
assert len(cards)==len({row['card']['dex'] for row in cards})==708
for row in cards:
    assert row['card']['effects']==describe(row['properties']['Script']),row['name']
assert pokemon_search('皮卡丘卡片','items')['rows'][0]['card']['slot']=='鞋子'
assert pokemon_search('卡片 移动速度','items')['total']==2
assert '对风属性目标物理伤害 +12%' in pokemon_search('1530148','items')['rows'][0]['card']['effects']
assert '受到治疗技能恢复量 +8%' in pokemon_search('1531350','items')['rows'][0]['card']['effects']
assert lookup('ra:map:普隆德拉')==lookup('ra:map:Prontera.rsw')
assert lookup('ra:map:普隆德拉')['npc_and_portal_count']>100
assert lookup('map:普隆德拉')['shops']==lookup('map:prontera')['shops']
assert find_npc('卡普拉','普隆德拉')==find_npc('卡普拉','prontera')
assert item_sources(501,'普隆德拉')==item_sources(501,'prontera')
wood=item_sources(6008,'int_land')['quest_drops']
assert len(wood)==1 and wood[0]['requires_active_quest']==21008
assert wood[0]['mob']=='2401' and wood[0]['rate']==10000
assert not item_sources(6008,'prontera').get('quest_drops')
assert wood[0] in lookup('ra:item:6008')['quest_drops']
assert wood[0] in lookup('ra:monster:2401')['quest_drops']
assert all(r['mob']!='2401' for r in lookup('ra:item:6008')['drops'])
for stone in range(994,998):
    offers=item_sources(stone,'einbech')['optional_shops']
    assert [(r['x'],r['y'],r['unit_price'],r['requires_loaded']) for r in offers]==[(86,101,3000,True)]
for arrow in (1754,1755,1756):
    assert item_sources(arrow,'izlude')['optional_shops'][0]['unit_price']==1
    page=item_sources(arrow,'yuno_in01')
    assert any(r['op']=='dialogue_sale' and r['value']=='5' and r['dialogue']['menu']=='购买箭矢' for r in page['rows'])
    assert all(r['map'] for r in item_sources(arrow)['shop_callers']['rows'])
    sellers=page['shop_callers']['rows']
    assert [(s['shop'],s['x'],s['y'],s['unit_price']) for s in sellers]==[('Arrow_Archer',99,26,5)]
for row in read('database/casualro-dlc.json')['scripts']:
    if row['dlc']=='0203' and row['status']=='formal':
        for p in row.get('portals',[]):
            assert any(r['file']==row['source'] and r['line']==p['line'] and r['value']==p['value']
                       for r in transfers(p['map'],p['target'],limit=40)['rows']),p
assert transfers('普隆德拉','普隆德拉南门')==transfers('prontera','prt_fild08')
try:lookup('ra:map:吉芬旷野')
except ValueError as e:assert 'gef_fild' in str(e)
else:raise AssertionError('Ambiguous map resolved silently')
d=read('data/acquisition.json')
audit=read('sources/coverage.json')['lookup']
assert not audit['missing_monsters']
assert set(audit['monsters_without_db_record'])==set(audit['community_monsters'])|set(audit['server_monsters'])|set(audit['reference_only_monsters'])
for key in audit['monsters_without_db_record']:
    entry=lookup('monster:'+key)
    assert entry['references'] and not entry['drops'] and not entry['maps']
    if entry.get('communityStats'):
        stats=entry['communityStats']
        assert stats['region']=='iRO' and stats['hp']>0 and stats['level']>0
        assert not entry['referenceOnly']
    else:
        assert entry['referenceOnly'] and entry['level'] is None
assert lookup('monster:2040')['name']=='Tirfing R'
assert lookup('monster:2040')['references'][0]['correctedTo']=='2240'
assert lookup('monster:2040')['renewalComparison']['name']==lookup('ra:monster:2040')['record']['Name']
assert lookup('monster:神秘昆虫')['id']=='2985'
assert lookup('monster:20361')['name']=='Dolor'
from npc_tools import guide_search
corrections=read('content/casualro/monster-encounters.json')['corrections']
guides={r['id']:r for r in read('data/catalog.json')}
for old,rule in corrections.items():
    key=rule['target']
    for slug in rule['pages']:
        targets=guides['iro.link.'+slug]['facts']['entities']['monster']
        assert old not in targets and key in targets,(slug,old)
    if old not in ('2040','20361'):
        assert lookup('monster:'+old)==query(d,'monster:'+key),old
assert {x['id'] for x in guide_search('Terra_Gloria',1)[0]['monsterCorrections']}=={'3626','3628'}
for key in audit['server_monsters']:
    mob=lookup('monster:'+key)['casualRO']
    assert mob['spawns'] and not mob['liveVerified']
    assert mob==lookup('ra:monster:'+key)['casualRO']
assert {s['kind'] for s in lookup('monster:20521')['casualRO']['spawns']}=={'map'}
assert {s['kind'] for s in lookup('monster:20536')['casualRO']['spawns']}=={'summon'}
assert audit['reference_only_monsters']==['3453','3731','3971','21382']
for key in audit['reference_only_monsters']:
    assert lookup('monster:'+key)['casualRO']['reserved']
assert lookup('item:3')['unidentified']
assert '传送至' in find_npc('back_bgroomb01a','bat_room')['rows'][0]['name_zh']
for i,v in d['items'].items():
    if 'recipe' in v:
        assert lookup('item:'+i)==query(d,'item:'+i),i
for term in ['不死心脏','强酸瓶','monster:1032','map:moc_pryd05','shop:alde_tool']:
    assert lookup(term)==query(d,term),term
assert any(x['id']=='1032' and x['rate']=='90.00%' for x in lookup('item:929')['drops'])
assert any(x['mob']=='1032' and x['rate']==4500 for x in lookup('ra:item:不死心脏')['drops'])
assert any(x['Monster']==1032 for x in lookup('ra:map:moc_pryd05')['spawns'])
assert lookup('ra:skill:228')['record']['Id']==228
assert [7129,0] in lookup('ra:item:7136')['recipes'][0]['Inputs']
from npc_tools import recipe,item_lookup
from wiki_index import source
from collections import defaultdict
normal=defaultdict(list)
for r in source('recipes'):
    normal[r['Item']].extend((str(r['Id']),str(i),qty,r['Skill'],r['Level']) for i,qty in r['Inputs'])
for key,expected in normal.items():
    found=recipe(key)
    assert sorted(expected)==sorted((v['recipe'],v['ingredient'],v['amount'],v['skill'],v['skill_level'])
                                    for v in found['rows']),key
    if any(row[3]==228 for row in expected):
        assert found['skill_item_costs']=={'228':[dict(Item='Medicine_Bowl',Id=7134,Amount=1)]}
assert item_lookup('强酸瓶')['server_recipe']==recipe(7136)
assert 'server_recipe' not in item_lookup('iro:item:7136')
assert guide_search('强酸瓶',1)[0]['server_recipe']==recipe(7136)
assert guide_search('本服盐酸瓶配方',1)[0]['server_recipe']==recipe(7136)
assert guide_search('钢铁配方',1)[0]['server_recipe']==recipe(999)
assert len(guide_search('制箭 钢铁'))==1
assert '钢铁 #999 ×1' in guide_search('制箭 钢铁',1)[0]['walkthrough']['steps'][0]
def yields(row):
    return {p['Id']:p['Amount'] for p in row['Make']}
outputs=defaultdict(dict)
for row in source('arrows'):
    key=row['Id']
    for entry in [recipe(key),item_lookup('ra:item:'+str(key))]:
        only,=entry['arrow_crafting_uses']
        assert yields(only)==yields(row),key
    for target,qty in yields(row).items():outputs[target][key]=qty
for target,expected in outputs.items():
    options=recipe(target)['rows']
    assert {int(r['ingredient']):r['output_amount'] for r in options}==expected,target
    assert all(r['amount']==1 and r['skill']==147 and r['skill_level']==1 for r in options)
    for entry in [lookup('ra:item:'+str(target)),item_sources(target)]:
        assert {r['Id']:yields(r)[target] for r in entry['arrow_crafting']}==expected,target
assert outputs[1756][715]==30 and outputs[1768][715]==1
assert outputs[1770][7753]==10 and 7753 not in outputs[1764]
assert item_lookup('ra:item:箭矢')['record']['Id']==1750
assert item_lookup('ra:skill:147')['crafting']['guide_search']=='制作箭配方'
assert recipe(1750,2)['rows']==recipe(1750)['rows'][2:]
print(len(normal),'products and',len(outputs),'arrow types verified through recipe lookup')
print('Read-only index, guide search, recipe links and source separation passed',DB.stat().st_size)

def verify_routes():
    from npc_tools import item_lookup,iro_skill_quest
    from wiki_index import connect,closing
    with closing(connect()) as db:
        skills=[r[0] for r in db.execute('SELECT skill FROM skill_routes')]
    assert len(skills)==35
    berserk=item_lookup('ra:skill:SM_AUTOBERSERK')['learning_route']
    assert (berserk['job_level'],berserk['check_line'])==(30,324)
    for skill in skills:
        result=item_lookup('ra:skill:'+skill)
        route=result['learning_route']
        assert route['steps'] and route['start']['map'] and result['teachers'],skill
        if 'grant_line' in route:
            assert any(t['file']==route['file'] and t['line']==route['grant_line'] for t in result['teachers']),skill
        ref=result['iro_reference']
        page=iro_skill_quest(ref['page'])
        assert page['revision']==ref['revision'] and page['totals']['step_index'],skill
    print('35 Renewal routes and iRO page links passed')

if __name__=='__main__':verify_routes()

def verify_growth():
    from growth import growth_guide, CAREERS, BOARDS, COURSES
    from npc_tools import quest_steps
    for branch in CAREERS:
        r=growth_guide('career',job=branch[-1])
        assert [x['job'] for x in r['branches'][0]]==list(branch)
        assert all(x['contact']['map'] for x in r['branches'][0])
    for lo,hi,file,ids in BOARDS:
        for level in (lo,hi):
            result=growth_guide('eden',level)
            assert any(b['levels']==[lo,hi] and b['contacts'] for b in result['boards'])
            assert result['total'] and all(q['Targets'] for q in result['rows'])
    for lo,hi,first,last,line in COURSES:
        courses=growth_guide('eden',lo)['equipment']
        assert any(x['field']['line']==line and all(x['quests']) for x in courses)
    assert len(growth_guide('eden',55)['boards'])==2
    assert growth_guide('eden',111)['boards'][0]['levels']==[111,120]
    assert quest_steps(7129)['quest']['Targets'][0]['spawns'][0]['map']=='moc_fild11'
    print('Career contacts, Eden boundaries and quest spawns passed')

if __name__=='__main__':verify_growth()

with closing(connect()) as c:
    assert c.execute("SELECT count(*) FROM npc WHERE map='gl_church' AND x=185 AND y=72").fetchone()[0]==1
