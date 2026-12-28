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
