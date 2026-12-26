import wiki
rows=wiki.read('data/catalog.json')
assert len(rows)==len(set(r['id'] for r in rows))
assert sum(r['category']=='四转' and 'start' in r for r in rows)==13
for q,t in [('强酸瓶','盐酸瓶'),('prt_cas 181 10','帝国圣卫军转职'),('十字军','十字军转职'),('Holy Water','圣水')]:
    assert wiki.search(q)[0]['title']==t,q
assert '盐酸瓶' in {r['title'] for r in wiki.search('不死心脏')}
assert all(r['inputs']['药钵']==1 for r in rows if r['category']=='配药')
assert all('steps' not in r for r in rows if r['mode']=='外链')
print('Catalogue checks passed')

assert {'毒药瓶','红色纤细药水'} <= {r['title'] for r in wiki.search('仙人掌刺')}
assert 'Crusader Job Change Guide' in {r['title'] for r in wiki.search('item:523')}
assert any(r['title']=='Acolyte Skill Quest' and r['category']=='任务技能' for r in rows)
assert any(r['title'].startswith('4th Anniversary Quest') and 'facts' in r for r in rows)
assert not any('%2F' in r['url'] for r in rows)
assert all(r['facts']['revision']>0 for r in rows if 'facts' in r)
print('Reference data checks passed')

# The offline page and Bot must use the same, complete sequence without the source website.
from npc_tools import guide_search
import json
walks=[w for r in rows for w in r.get('walkthroughs',[])]
assert len(walks)==wiki.read('sources/coverage.json')['walkthroughs']['routes']
for w in walks:
    assert w['source'] and w['file'] and w['requires'] and w['steps']
    assert all(isinstance(s,str) and s.strip() for s in w['steps'])
    label=w.get('skill',w['title'])
    result=[]
    while True:
        page=guide_search(label,limit=1,step=len(result)+1)[0]
        assert 'walkthrough' in page,(label,page['id'])
        walk=page['walkthrough']
        assert walk['stepStart']==len(result)+1 and 0<len(walk['steps'])<=3
        assert walk['total']==len(w['steps']) and walk['title']==w['title'],label
        assert len(json.dumps(page,ensure_ascii=False,separators=(',',':')))<=1200,label
        result.extend(walk['steps'])
        if not walk.get('nextStep'):break
        assert walk['nextStep']==len(result)+1
    assert result==w['steps'],label
assert guide_search('npc/re/jobs/fourth_job_quests.txt gef_fild08 54,101',1)[0]['walkthrough']['title']=='龙骑士转职'
assert '候场' in guide_search('npc/jobs/2-1/assassin.txt in_moc_16 21,165',1,4)[0]['walkthrough']['steps'][0]
assert not guide_search('npc/jobs/2-1/hunter_missing.txt',1)
assert guide_search('Bard Job Change Guide',1)[0]['walkthrough']['total']==12
assert guide_search('npc/jobs/2-1/hunter.txt',1,6)[0]['walkthrough']['steps'][0].find('#1007')>=0
assert '雷赐' in guide_search('npc/quests/counteragent_mixture.txt',1,5)[0]['walkthrough']['steps'][0]
assert '红豹乔' in guide_search('影狼转职',1,5)[0]['walkthrough']['steps'][0]
assert guide_search('魂灵师转职',1)[0]['walkthrough']['total']==8
bard=next(r for r in rows if r['id']=='kr.job.19')
assert len(bard['images'])==16 and all(i.get('local') and '原文图' not in i['alt'] for i in bard['images'])
print(len(walks),'offline walkthroughs match MCP pages')
