"""Local, network-free catalogue builder."""
from pathlib import Path
from urllib.parse import quote, urlparse
import json,sys,hashlib,acquisition,wiki_index
ROOT=Path(__file__).resolve().parents[2]
SOURCES={
 'official/kro':('韩服官方','kRO','ro.gnjoy.com'),
 'community/ro321':('RO321','地区待核','ro.ro321.com'),
 'community/iro':('iRO Wiki','iRO','irowiki.org')}
def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def entries(folder):
    for path in sorted((ROOT/'content'/folder).glob('*.json')):
        yield from read(path)
    for path in sorted((ROOT/'content'/folder).glob('*.md')):
        _,header,body=path.read_text(encoding='utf8').split('---\n',2)
        meta=json.loads(header)
        title,requires,*steps=[line.strip() for line in body.splitlines() if line.strip()]
        if not title.startswith('# ') or not requires.startswith('条件　') or not all(line.startswith('- ') for line in steps):
            raise ValueError(path)
        yield dict(meta,title=title[2:],requires=requires[3:],steps=[line[2:] for line in steps])
def expanded_articles(links):
    """Only expose a new article after both language files have the same revision."""
    from urllib.parse import unquote
    new=read('sources/iro-expanded.json')
    extra,aliases,seen={},{},{}
    def text(url):
        name=hashlib.sha256(url.encode()).hexdigest()[:24]+'.json'
        return ROOT/'database/iro-text'/name
    for slug in links:
        path=text('https://irowiki.org/wiki/'+quote(slug,safe="()/'"))
        if path.exists():
            seen.setdefault(read(path)['revision'],(slug,path))
    for slug,meta in new.items():
        if slug in links:raise ValueError('Duplicate source '+slug)
        url=meta['url']
        if not url.startswith('https://irowiki.org/wiki/') or unquote(url.split('/wiki/',1)[1])!=slug:
            raise ValueError('Check expanded link '+slug)
        path=text(url)
        a=read(path)
        if a['url']!=url or meta['revision']!=a['revision']:raise ValueError(slug)
        match=seen.get(a['revision'])
        if match and a['blocks']==read(match[1])['blocks']:
            aliases.setdefault(match[0],[]).append(slug)
            continue
        if not (ROOT/'database/iro-zh'/path.name).exists():continue
        seen[a['revision']]=(slug,path)
        extra[slug]=meta
    return extra,aliases

def records():
    names={}
    photos=read('sources/kro-images.json')
    for folder,(source,region,host) in SOURCES.items():
        for r in entries(folder):
            u=urlparse(r['url'])
            if u.scheme!='https' or u.netloc!=host or not r['steps'] or not r['requires']:
                raise ValueError(r['id'])
            if 'corroboration' in r and not r['corroboration'].startswith('https://irowiki.org/wiki/'):
                raise ValueError(r['id'])
            if any(type(v)!=int or v<=0 for v in r.get('inputs',{}).values()):
                raise ValueError(r['id'])
            if source=='韩服官方':
                names[r['aliases'][0].lower()]=r['title'][:-2]
                job=r['id'].split('.')[-1]
                r['images']=[]
                for entry in photos.get(job,[]):
                    if not entry.get('src'):continue
                    url=entry['src']
                    if not url.startswith('https://imgc1.gnjoy.com/games/ro1/'):raise ValueError(url)
                    path='assets/kro/'+job+'/'+url.rsplit('/',1)[1]
                    pic=dict(src=url,alt=r['title']+' · 原文图 '+str(entry['order']))
                    if r.get('captions'):
                        pic['alt']=r['captions'][int(entry['order'])-1]
                    if entry.get('note'):pic['caption']=pic['alt']+' · '+entry['note']
                    if (ROOT/path).is_file():pic['local']=path
                    r['images'].append(pic)
            yield dict(r,source=source,region=region,mode='摘要',checked=r['checked'])
    names.update({'taekwon master':'拳圣','taekwon kid':'跆拳少年','swordman':'剑士','high priest':'神官','scholar':'智者','high wizard':'超魔导师','sniper':'神射手','assassin cross':'十字刺客','lord knight':'骑士领主','novice':'初心者','summoner':'召唤师 杜兰族','rebirth':'转生','super novice':'超级初心者','eden group':'伊甸园','kagerou':'影狼','oboro':'胧'})
    careers=read('sources/iro-careers.json')
    redirects={x['redirect'] for x in careers.values() if 'redirect' in x}
    links=read('sources/iro-links.json')
    extra,alias_keys=expanded_articles({k:v for k,v in links.items() if k not in redirects})
    labels=read('sources/zh-CN/iro-guides.json')
    links.update({k:v['refs'] for k,v in extra.items()})
    skill_ids={}
    skill_codes={}
    regional_skills=read('sources/zh-CN/iro-skill-ids.json')
    skill_names=read('sources/zh-CN/skills.json')
    for skill in wiki_index.source('skill_db'):
        skill_codes[skill['Name']]=str(skill['Id'])
        name=skill.get('Description','').casefold()
        if name:skill_ids.setdefault(name,[]).append(str(skill['Id']))
    for slug,refs in sorted(links.items()):
        if not slug or slug.startswith(('/', '.')) or (':' in slug and slug not in extra) or '..' in slug: raise ValueError(slug)
        if slug in redirects:continue
        meta=careers.get(slug,{})
        title=slug.replace('_',' ')
        tags=[zh for en,zh in names.items() if title.lower()==en or title.lower().startswith(en+' ')]
        if 'Job_Change' in slug: cat='转职'
        elif slug=='Eden_Group_Equipments_Quests':cat='任务相关'
        elif meta:cat='职业相关' if slug in ('Kafra','Training_Grounds','Weight_Limit','Madogear','Arrows') else '任务技能'
        elif 'Skill_Quest' in slug or 'Quest_Skills' in refs: cat='任务技能'
        elif 'Instances' in refs: cat='副本相关'
        elif 'Daily_Quest' in refs: cat='日常相关'
        elif 'Access_Quests' in refs: cat='准入相关'
        elif 'Classes' in refs: cat='职业相关'
        elif 'Category:Instances' in refs: cat='副本相关'
        elif any(x.endswith('Skills') for x in refs):cat='任务技能'
        elif any('Quest' in x for x in refs):cat='任务相关'
        elif 'Quests' in refs or 'Quest_Table' in refs: cat='任务相关'
        else: cat='资料导航'
        url='https://irowiki.org/wiki/'+quote(slug,safe="()/'")
        if slug in extra:url=extra[slug]['url']
        path=ROOT/'database/pages'/(hashlib.sha256(url.encode()).hexdigest()[:24]+'.json')
        facts={}
        if path.exists():
            raw=read(path)
            if raw.get('url')!=url or not isinstance(raw['revision'],int):raise ValueError(path)
            # The pet table links the *level* to the monster ID. Use the row
            # caption in this revision, preserving the raw page and link text.
            if slug=='Cute_Pet_System' and raw['revision']==86902:
                for mob,caption in {'1879':'Eclipse','3731':'Skeleton Transfer Station',
                                    '3971':'Roost of Skelion','20574':'Mutated White Knight Egg'}.items():
                    raw['entities']['monster'][mob]=caption
            # Revision 59478 links both Mixture and Empty Bottle to 974. Preserve the raw source.
            if slug=='The_Tome_of_the_Dark_Lord' and raw['revision']==59478:
                items=raw['entities']['item']
                items.update({'974':'Mixture','713':'Empty Bottle'})
                for rel in raw.get('relations',[]):
                    if 'Empty Bottle' in rel['condition'] and 'Mixture' in rel['condition']:
                        rel['items'].update({'974':'Mixture','713':'Empty Bottle'})
            acquisition.media(raw)
            raw.pop('url')
            if raw.get('grids') or raw.get('sections') or raw.get('topics') or raw.get('images') or raw['fields'] or raw['coordinates'] or raw['entities']:
                for group in raw['fields']:
                    for section,label,value in group:
                        if not isinstance(value,str) or not value.strip():raise ValueError(path)
                for mapname,x,y in raw['coordinates']:
                    if not mapname or not isinstance(x,int) or not isinstance(y,int):raise ValueError(path)
                facts['facts']=raw
        if slug in extra and any(key=='Type' and 'Skill' in val
                                 for group in facts.get('facts',{}).get('fields',[]) for _,key,val in group):
            cat='技能资料'
            choices=[title]
            text=read(ROOT/'database/iro-text'/path.name)
            for _,line in text['blocks'][:32]:
                if line.casefold().startswith(title.casefold()+' (alt: '):
                    choices.append(line[len(title)+7:].split(')',1)[0].strip())
            for choice in choices:
                matches=skill_ids.get(choice.casefold(),[])
                if len(matches)==1 and matches[0] in skill_names:
                    tags.insert(0,skill_names[matches[0]])
                    facts['zhTitle']=skill_names[matches[0]]
                    break
        if slug in regional_skills:
            name=skill_names[str(regional_skills[slug])]
            facts['zhTitle']=name
            cat='技能资料'
            if name not in tags:tags.insert(0,name)
        if slug.startswith('NPC_') and skill_codes.get(slug) in skill_names:
            cat='技能资料'
            facts['zhTitle']='魔物技能 · '+skill_names[skill_codes[slug]]
            tags.extend([facts['zhTitle'],slug])
        if slug in ('Potion_Creation','Resistance_Potions'):cat='技能制作'
        elif slug=='Guide:Beginner_Tips':cat='新手指南'
        elif slug in extra and cat!='技能资料':
            if '_Event' in slug or '_Festival' in slug or 'Talk_Like_a_Pirate_Day' in slug or slug=='2022_Royal_Hunt':
                cat='活动相关'
            elif cat=='资料导航' and ('Quest' in slug or any('Quests' in ref for ref in refs)):cat='任务相关'
        if slug in ('Daily_Login','Poring_War','USRC','WoE_Point_System','Overseas_Care_Package','Kachua'):
            cat='活动相关'
        if slug=='Catalyst_Items':cat='技能制作'
        if slug in ('Dye_Ingredients','Tame_Ingredients','Cute_Pet_Equipment','Juice_Ingredients',
                    'Juice_Quest','Counteragent_and_Mixture_Quest'):cat='NPC 制作'
        if slug in ('Rock_Ridge_Culvert','Jawaii','Dewata','Bifrost','Ash_Vacuum'):cat='准入相关'
        if slug in ('Undying','The_Tome_of_the_Dark_Lord','Geffen_Bard_Quest'):cat='任务相关'
        if slug in ('Nightmare_Glast_Heim','Byalan_Island'):cat='准入相关'
        if slug=='Izlude_Arena':cat='活动相关'
        if slug.endswith('_Enchants') or slug in (
            'Hidden_Enchant','Norman_Enchanter',"Jekyll_the_Genie_of_Keys'_Enchantments",
            'Nightmare_Biolabs_Headgear_Quests',
        ):
            cat='装备附魔'
        if slug in labels:
            facts['zhTitle']=labels[slug]
            tags.insert(0,labels[slug])
        if slug in alias_keys:
            facts['alternatePages']=alias_keys[slug]
            for key in alias_keys[slug]:tags.extend([key.replace('_',' '),'iro.link.'+key])
        if meta:
            tags=list(dict.fromkeys([meta['name'], '国际服'+meta['name'],*tags]))
            facts['careerTitle']=meta['name']
            if 'tier' in meta:facts['jobTier']=meta['tier']
            if 'redirect' in meta:
                other=meta['redirect']
                alt='https://irowiki.org/wiki/'+other
                target=read('database/iro-text/'+hashlib.sha256(alt.encode()).hexdigest()[:24]+'.json')
                if target['revision']!=raw['revision']:raise ValueError('Recheck iRO redirect '+other)
                tags.extend([other.replace('_',' '),'iro.link.'+other])
                facts['redirectFrom']=alt
        yield dict(id='iro.link.'+slug,title=title,aliases=tags,category=cat,source='iRO Wiki',region='iRO',
                   mode=('结构数据' if any(raw.get(k) for k in ('images','fields','coordinates','entities','grids','step_index')) else '目录索引') if facts else '外链',refs=refs,url=url,indexed=extra[slug]['indexed'] if slug in extra else '2026-12-26' if meta else '2026-12-25',**facts)
def write_catalog(path, text):
    # Replace the completed file so concurrent readers never see a truncated catalogue.
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=path.parent, prefix=path.name+'.', delete=False) as tmp:
        pending=Path(tmp.name)
    try:
        pending.write_text(text,encoding='utf-8',newline='\n')
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)

def build():
    rows=list(records())
    encounters=read('content/casualro/monster-encounters.json')
    acquisition.correct_monsters(rows,encounters)
    # Only the original iRO page is affected. Local NPC routes keep their own status.
    for row in rows:
        if not row['id'].startswith('iro.link.'):continue
        key=hashlib.sha256(row['url'].encode()).hexdigest()[:24]
        src=ROOT/'database/iro-text'/(key+'.json')
        if not src.exists():continue
        blocks=read(src)['blocks']
        if blocks and blocks[0][0]=='div' and blocks[0][1].startswith('This quest or event is currently not implemented.'):
            row['iroUnavailable']=True

    ids=set()
    for r in rows:
        if not r['title'] or not r['id'] or r['id'] in ids: raise ValueError(r)
        ids.add(r['id'])
    from job_pages import order
    rows.sort(key=order)
    from collections import Counter
    report={'counts':dict(Counter(r['mode'] for r in rows)),
            'tables':sum(len(r['facts']['fields']) for r in rows if 'facts' in r),
            'coordinates':sum(len(r['facts']['coordinates']) for r in rows if 'facts' in r),
            'entity_counts':{},'unavailable':[], 'no_supported_fields':[]}
    for kind in sorted({k for r in rows for k in r.get('facts',{}).get('entities',{})}):
        report['entity_counts'][kind]=len({k for r in rows for k in r.get('facts',{}).get('entities',{}).get(kind,{})})
    for r in rows:
        if r['mode']=='外链':
            if (ROOT/'database/iro-text'/(hashlib.sha256(r['url'].encode()).hexdigest()[:24]+'.json')).exists():continue
            name=hashlib.sha256(r['url'].encode()).hexdigest()[:24]+'.json'
            report['no_supported_fields' if (ROOT/'database/pages'/name).exists() else 'unavailable'].append(r['url'])
    recipes=acquisition.build(rows,report,encounters)
    wiki_index.build(rows)
    report['counts']=dict(Counter(r['mode'] for r in rows))
    report['iro_unavailable']=sorted(r['id'] for r in rows if r.get('iroUnavailable'))
    articles=[r for r in rows if 'reading' in r]
    merged=sum(len(r.get('alternatePages',[])) for r in articles)+sum('redirectFrom' in r for r in articles)
    report['iro_text']={
        'links':sum(r['source']=='iRO Wiki' for r in rows)+merged,
        'redirects_merged':merged,
        'image_only':[r['id'] for r in rows if r['source']=='iRO Wiki' and not r.get('reading') and r.get('facts',{}).get('images')],
        'pages':len(articles),
        'blocks':sum(r['reading']['blocks'] for r in articles),
        'normalized_blocks':sum(r['reading'].get('normalizedBlocks',0) for r in articles),
        'translated_cells':sum(r['reading']['translatedCells'] for r in articles),
        'polished_cells':sum(r['reading']['polishedCells'] for r in articles),
        'polished_pages':sum(bool(r['reading']['polishedCells']) for r in articles),
        'checked_blocks':sum(r['reading']['checkedBlocks'] for r in articles),
        'fallback_pages':sum('fallbackBlocks' in r['reading'] for r in articles),
        'fallback_blocks':sum(r['reading'].get('fallbackBlocks',0) for r in articles),
        'reviewed_pages':sum('reviewedBlocks' in r['reading'] for r in articles),
        'fully_reviewed_pages':sum(bool(r['reading'].get('fullyReviewed')) for r in articles),
        'reviewed_blocks':sum(r['reading'].get('reviewedBlocks',0) for r in articles),
        'unique_revisions':len({r['reading']['revision'] for r in articles}),
        'bilingual':sum(bool(r['reading'].get('zhBlocks')) for r in articles),
        'short_references':[r['id'] for r in articles if r['reading'].get('brief')],
        'supplement':dict(Counter(r['iroCoverage'] for r in rows if 'iroCoverage' in r)),
        'evidence_gaps':{r['id']:r['iroNote'] for r in rows if r.get('iroCoverage')=='missing'},
        'partial_routes':[r['id'] for r in rows if r.get('iroCoverage')=='partial'],
        'reference_only':[r['id'] for r in rows if r.get('iroCoverage')=='reference'],
        'zh_summaries':sum(bool(w.get('summarySteps')) for r in articles for w in r.get('walkthroughs',[])),
        'zh_routes':sum(w['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区')) and r.get('iroCoverage') not in ('guide','event','partial') for r in rows for w in r.get('walkthroughs',[]))
    }
    docs={doc['key']:doc for r in rows for doc in r.get('documents',[])}
    report['job_documents']={'files':len(docs),'pages':sum(doc['pages'] for doc in docs.values())}
    walks=[w for r in rows for w in r.get('walkthroughs',[])]
    report['walkthroughs']={'pages':sum(bool(r.get('walkthroughs')) for r in rows),
                            'routes':len(walks),'steps':sum(len(w['steps']) for w in walks),
                            'by_source':dict(Counter(w['source'] for w in walks)),
                            'missing_job_guides':[r['id'] for r in rows if r['id'].startswith('kr.job.') and not r.get('walkthroughs')]}
    missing=[r for r in rows if not r.get('walkthroughs') and not r.get('relatedRoute') and
             r['category'] in ('一转','二转','三转','四转','转职','扩展职业','副本相关','任务相关','日常相关','准入相关','任务技能','活动相关')]
    report['walkthroughs']['without_route_by_category']=dict(Counter(r['category'] for r in missing))
    missing=[r for r in missing if r.get('iroCoverage')!='reference']
    # Incomplete iRO evidence remains in iro_text.partial_routes even if a server route is available.
    missing.extend(r for r in rows if r.get('iroCoverage')=='partial'
                   and not any(w['source'].startswith('本服流程') for w in r.get('walkthroughs',[])))
    report['walkthroughs']['pending_by_category']=dict(Counter(r['category'] for r in missing))
    (ROOT/'sources/coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    raw=json.dumps(rows,ensure_ascii=False,indent=2)+'\n'
    write_catalog(ROOT/'data/catalog.json',raw)
    template=(ROOT/'web/template.html').read_text(encoding='utf-8')
    from localize import guide_rows
    import episode_timeline
    inline=json.dumps(episode_timeline.merge_guides(guide_rows(rows,recipes)),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    write_catalog(ROOT/'guides.html',template.replace('/*RECORDS*/',inline))
    print(len(rows),'records,',sum(r['mode']=='摘要' for r in rows),'summaries,',sum(r['mode']=='结构数据' for r in rows),'structured',sum(r['mode']=='目录索引' for r in rows),'outlines')
    import portal
    portal.build()
def search(query):
    with wiki_index.closing(wiki_index.connect()) as c:
        return wiki_index.find(c,'wiki','guide',query,-1)
if __name__=='__main__':
    if sys.argv[1:]==['build']: build()
    elif len(sys.argv)>2 and sys.argv[1]=='search':
        print(json.dumps(search(' '.join(sys.argv[2:])),ensure_ascii=False,indent=2))
    else: raise SystemExit('python wiki.py build | python wiki.py search 关键词')
