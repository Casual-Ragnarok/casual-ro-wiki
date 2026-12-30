"""Generate small, independently loaded item detail pages from the Renewal snapshot."""
from collections import defaultdict
import json
import re
from item_notes import note_builder
from wiki_index import ROOT, pack, read

def display_lines(lines,item):
    # Some tooltips combine raw Weight (tenths) and level on a single line.
    weight=item.get('Weight',0)/10
    def normalize(m):
        return m[1]+f'{weight:g}' if weight and float(m[2])==weight*10 else m[0]
    return [re.sub(r'^((?:道具)?重量\s*[:：]\s*)(\d+(?:\.\d+)?)(?=\s|$)',normalize,s) for s in lines]

def index_items(c):
    descriptions=read('sources/item-descriptions.json')
    review=read('sources/item-review.json')
    uncertain={str(r[0]) for r in review['checkIdentity']}
    manual=set(review['manualScriptIds'])
    assert review['revision']==read('database/rathena/source.json')['revision']
    notes=note_builder(c)
    c.execute('CREATE TABLE item_text(id INTEGER PRIMARY KEY,body TEXT)')
    for key,body,rules in c.execute("""SELECT id,body,rules FROM records LEFT JOIN gear_effect ON gear_effect.item=records.id
                                      WHERE src='ra' AND kind='item' ORDER BY id"""):
        item=json.loads(body)
        text=descriptions.get(key,{})
        details={
            'bonus':text.get('bonus',{}),'desc':display_lines(text.get('description',[]),item),'effect':text.get('effect',''),
            'state':'conflict' if key in uncertain else 'missing' if not text else 'manual' if int(key) in manual else 'matched',
            'trade':[k for k,v in (item.get('Trade') or {}).items() if v and k!='Override'],
            'use':[k for k,v in (item.get('Flags') or {}).items() if v and k in ('NoConsume','BuyingStore')],
            'slots':item.get('Slots',0),'refine':bool(item.get('Refineable')),
            'max':item.get('EquipLevelMax',0),'cooldown':(item.get('Delay') or {}).get('Duration',0)
        }
        if not any(not re.fullmatch(r'(?:道具)?重量\s*[:：]\s*[\d.]+',s) for s in details['desc']):
            extra=notes(item,json.loads(rules) if rules and not details['bonus'] else [])
            if extra:details['server']=extra
        c.execute("INSERT INTO item_text VALUES (?,?)",(key,pack(details)))

def export_items(c):
    chunks=defaultdict(dict)
    for key,body in c.execute("SELECT CAST(id AS TEXT),body FROM item_text ORDER BY 1"):
        chunks[int(key)//500][key]=json.loads(body)
    target=ROOT/'data/item-details'
    target.mkdir(exist_ok=True)
    for n,entries in chunks.items():
        (target/f'{n}.js').write_text('wikiItems.register('+str(n)+','+pack(entries)+');\n','utf8',newline='\n')
    for f in target.glob('*.js'):
        if f.stem.isdigit() and int(f.stem) not in chunks:f.unlink()

def item_fields(d,fields):
    fields['类型']=d.get('Type','Etc')
    fields.pop('重量（十分之一）',None)
    fields['重量']=d.get('Weight',0)/10
    buy=d.get('Buy',d.get('Sell',0)*2)
    sell=d.get('Sell',buy//2)
    if buy*75<sell*124:sell=1
    fields['买价']=buy
    if not (d.get('Trade') or {}).get('NoSell'):fields['卖价']=sell
    else:fields.pop('卖价',None)
    return fields
