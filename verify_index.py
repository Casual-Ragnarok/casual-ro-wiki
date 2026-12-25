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
    assert c.execute("select count(*) from records where src='wiki'").fetchone()[0]==len(read('catalog.json'))
    assert find(c,'wiki','guide','十字军')[0]['title']=='十字军转职'
    assert find(c,'wiki','guide','强酸瓶')[0]['title']=='盐酸瓶'
    assert not c.execute("select distinct mob from spawns where src='ra' except select id from records where src='ra' and kind='monster'").fetchall()
d=read('acquisition.json')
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
