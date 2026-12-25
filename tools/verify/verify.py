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
