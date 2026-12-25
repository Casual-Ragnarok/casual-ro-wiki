"""Integrity checks for links and original image files. Requires Pillow."""
from pathlib import Path
from PIL import Image
from wiki import read,ROOT
from lookup import query
d=read('acquisition.json')
assert '0' not in d['items']
for key,m in d['monsters'].items():
    for i,name,rate,section in m.get('special',[]):
        assert [key,rate,section] in d['items'][i]['special'] and section!='Drops'

    for i,_,rate in m['drops']:
        v=d['items'][i]
        assert [key,rate] in v.get('drops',[])+v.get('drop_hints',[]),(key,i)
for key,v in d['items'].items():
    for m,r in v.get('drops',[]):
        assert d['monsters'][m]['maps'] and 0<float(r.rstrip('%'))<=100,(key,m,r)
    for shop,*prices in v.get('shops',[]):
        assert any(i==key and cost==prices for i,n,*cost in d['shops'][shop]['stock'])
    for group in ['rewards','required']:
        for guide,idx,field,value in v.get(group,[]):
            assert guide in d['guides'] and idx>0 and value
    if 'recipe' in v:
        t=v['recipe']
        assert t.get('manual') not in t['ingredients']
        for i,count in t['ingredients'].items():
            assert count>0 and key in d['items'][i]['used_in']
assert query(d,'强酸瓶')['recipe']['ingredients']=={'7134':1,'713':1,'929':1}
assert any(v['id']=='1032' for v in query(d,'map:moc_pryd05')['monsters'])
assert any(v['id']=='1032' and v['rate']=='90.00%' for v in query(d,'不死心脏')['drops'])
assert query(d,'圣水')['recipe']['ingredients']=={'713':1}
assert query(d,'shop:alde_tool')['locations'][0][0]=='aldebaran'
seen={}
for row in read('catalog.json'):
    for img in row.get('images',row.get('facts',{}).get('images',[])):
        assert img['src']
        if 'local' not in img:continue
        path=img['local']
        assert (ROOT/path).resolve().is_relative_to(ROOT/'media')
        if path.startswith('media/iro/'):
            import hashlib
            assert Path(path).stem==hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        if path in seen:
            assert seen[path]==img.get('local_source',img['src']) or path.startswith(('media/manual/','media/iro/')) or (path.startswith('media/diagrams/') and img.get('diagram'))
            continue
        seen[path]=img.get('local_source',img['src'])
        with Image.open(ROOT/path) as picture:picture.verify()
        with Image.open(ROOT/path) as picture:picture.load()
    if row['source']=='韩服官方':
        manifest=read('sources/kro-images.json').get(row['id'].split('.')[-1],[])
        assert [img['src'] for img in row['images']]==[i['src'] for i in manifest if i.get('src')]
        for img in row['images']:
            if 'local' in img:assert img['local'].split('/')[2]==row['id'].split('.')[-1]
print('Verified',len(seen),'local images and all item, monster, quest, shop and recipe references')
