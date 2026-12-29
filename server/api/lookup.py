"""Offline JSON queries over source-backed acquisition records."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2]
def query(data,term):
    prefix,sep,value=term.strip().partition(':')
    kind={'item':'items','monster':'monsters','shop':'shops','map':'maps'}.get(prefix,'items')
    if not sep or prefix not in ('item','monster','shop','map'):value=term
    value=value.strip().casefold()
    if not value:raise ValueError('empty query')
    if kind=='maps':
        mobs=[dict(id=k,name=r['name'],level=r['level'],url=r['url'],spawn=loc) for k,r in data['monsters'].items() for loc in r['maps'] if loc[0].casefold()==value]
        shops=[dict(id=k,name=r['name'],url=r['url'],location=loc) for k,r in data['shops'].items() for loc in r['locations'] if loc[0].casefold()==value]
        return dict(map=value,monsters=mobs,shops=shops)
    def keys(k,r):
        return [s.casefold() for s in (k,r.get('name'),r.get('display_hint'),*r.get('aliases',[]),*r.get('formerWikiIds',[])) if s]
    matches={k:v for k,v in data[kind].items() if k.casefold()==value}
    if not matches:matches={k:v for k,v in data[kind].items() if value in keys(k,v)}
    if len(matches)!=1:
        options=matches or {k:v for k,v in data[kind].items() if any(value in s for s in keys(k,v))}
        return dict(kind=kind,count=len(options),candidates=[(k,v.get('name') or v.get('display_hint'),v.get('aliases',[])) for k,v in list(options.items())[:50]])
    k,row=next(iter(matches.items()))
    if kind!='items':return dict(kind=kind,id=k,**row)
    out=dict(kind=kind,id=k,region='iRO',name=row.get('name'),aliases=row.get('aliases'),url=row.get('url'))
    for key in ['recipe','used_in','guides_for','db_quests','drop_hints','special','display_hint','unidentified','nameSource']:
        if key in row:out[key]=row[key]
    if 'recipe' in row:
        t=row['recipe']
        out['ingredient_names']={i:data['items'][i].get('name') for i in t['ingredients']}
    out['shops']=[dict(id=i,prices=prices,**{f:data['shops'][i][f] for f in ['name','locations','url']}) for i,*prices in row.get('shops',[])]
    out['drops']=[dict(id=i,rate=rate,**{f:data['monsters'][i][f] for f in ['name','level','maps','url']}) for i,rate in row.get('drops',[])]
    for key in ['required','rewards']:
        out[key]=[dict(table=n,field=field,condition=v,**data['guides'][g]) for g,n,field,v in row.get(key,[])]
    out['mention_count']=len(row.get('mentions',[]))
    return out
if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('python -X utf8 wiki.py lookup item:929 | monster:1032 | map:moc_pryd05 | shop:alde_tool')
    from indexed_lookup import lookup
    print(json.dumps(lookup(' '.join(sys.argv[1:])),ensure_ascii=False,indent=2))
