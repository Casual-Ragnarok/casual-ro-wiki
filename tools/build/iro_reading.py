"""Local iRO reading copies and independent, revision-pinned Chinese walkthroughs."""
from pathlib import Path
from html import escape
from urllib.parse import quote
from acquisition import read_atlas
from iro_terms import TERMS,normalize
import iro_routes
import iro_proofread
import iro_zh
import arrow_recipes
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
SRC = 'content/community/iro'
LICENSE = SRC+'/GFDL-1.3.txt'


def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf8'))


def render(row, article, path, zh):
    path.parent.mkdir(parents=True, exist_ok=True)
    e = escape
    from localize import guide
    title = e(guide(row)[0])
    episode = row['id']=='iro.link.Episode'
    arrows = row['id']==arrow_recipes.PAGE
    if arrows:title='制作箭 · 配方与技能'
    credit='国际服对照资料由 iRO Wiki 社区编写' if arrows else '原文由 iRO Wiki 社区编写'
    out = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>'+title+' · iRO Wiki</title>',
           '<style>body{background:#fbf8fa;color:#322d39;font:17px/1.7 system-ui;max-width:54em;margin:2rem auto;padding:0 1rem;overflow-wrap:anywhere}a{color:#95365a}header{border-bottom:1px solid #dbccd3}table{border-collapse:collapse;font-size:.92em}td{border:1px solid #dbccd3;padding:.4em}section{overflow:auto}img{max-width:100%;vertical-align:middle;margin:.4em}p{margin:.6em 0}</style>',
           '<header><a href="../../guides.html?id='+e(quote(row['id'],safe="()/':"))+'">返回攻略</a><h1><span class="zh">'+title+'</span><small>'+e(row['title'])+'</small></h1>',
           '<p>'+credit+' · <a href="'+e(article['url'])+'">原文</a> · 修订号 '+str(article['revision'])+
           ' · <a href="'+e(article['history'])+'">修订历史与作者</a> · 除另有说明外，遵循 <a href="../../'+LICENSE+'">GFDL 1.3 或更高版本</a>。</p>',
           '<p>随缘仙境离线版调整了排版。交互功能和图片署名请参阅原文。</p></header>']
    if zh:
        options=('本服配方','国际服中英对照','iRO English') if arrows else ('简体中文','中英对照','English')
        note='本服按 rAthena 配方计算。国际服原表产量可能不同。' if arrows else '国际服资料 · 译文含机器翻译，游戏选项请对照原文。'
        if episode:
            out.append('<a href="../../episodes.html">← 返回完整章节时间线</a>'
                       '<style>td{min-width:3em}table{width:100%}tr:first-child{font-weight:bold;background:#f5e7ed}'
                       'section:last-of-type table{min-width:38em}</style>')
            note='国际服跳过券仅供参考，本服开放情况以游戏内为准。'
        out.append(f"""<nav><select aria-label="阅读语言" onchange="document.body.className=this.value">
<option value="chinese">{options[0]}</option><option value="both">{options[1]}</option><option value="english">{options[2]}</option></select>
<span>{note}</span></nav>
"""+"""<style>nav{position:sticky;top:0;background:#fbf8fa;padding:.65em 0;display:flex;align-items:center;gap:1em;font-size:.88em}select{font:inherit;padding:.45em;color:#913354;border:1px solid #d9b9c7;border-radius:.55em;background:white}small{display:block;font-weight:400;color:#736977}body:not(.english):not(.both) small,.english .zh{display:none}.english small{color:inherit;font:inherit}h1{line-height:1.35}td{vertical-align:top}.zh{white-space:pre-line}section{max-width:100%}</style>""")
    if arrows:
        # Keep the bilingual archive intact. Only the server table is visible by default.
        out.extend(['<style>body:not(.both):not(.english) .iro-arrows,.both .ra-arrows,.english .ra-arrows{display:none}.ra-arrows h3{scroll-margin-top:6em}</style>',
                    arrow_recipes.render(),'<article class="iro-arrows"><h2>iRO Wiki · 国际服社区资料</h2>'])
    def pair(en,cn):
        if not cn or cn==en:
            return e(en)
        return '<span class="zh" lang="zh-CN">'+e(cn)+'</span><small>'+e(en)+'</small>'
    images = [i for i in row.get('facts',{}).get('images',[]) if i.get('local') or i.get('itemIcon')]
    inline = {i['src'].rsplit('/',1)[-1]:i for i in images if i.get('inline') and i.get('local')}
    placed = set()
    table = False
    for i,(kind, text) in enumerate(article['blocks']):
        cn=zh[i] if zh else ''
        if text=='/':continue
        if kind=='tr':
            if not table:
                out.append('<section><table>')
                table=True
            cells=text.split(' | ')
            translated=cn.split(' | ')
            if len(cells)!=len(translated):translated=['']*len(cells)
            # The archived text omits cells spanned from the preceding EP and ticket rows.
            spans = {}
            if episode and article['revision']==86574:
                if i in (4,7): spans={0:3}
                if i in (10,12,14): spans={0:2}
                if i==33: spans={0:2,2:2,4:2}
            out.append('<tr>' + ''.join(
                (f'<td rowspan="{spans[j]}">' if j in spans else '<td>')+pair(en,z)+'</td>'
                for j,(en,z) in enumerate(zip(cells,translated)))+'</tr>')
            continue
        if table:
            out.append('</table></section>')
            table=False
        tag = kind if re.fullmatch('h[1-6]',kind) else 'p'
        # Keep the archive unmodified. Place restored screenshots by their original markers.
        figures=[]
        for marker,img in inline.items():
            if marker in text and marker not in placed:
                text=text.replace(marker,'').strip()
                cn=cn.replace(marker,'').strip()
                placed.add(marker)
                url='../../'+e(img['local'])
                caption=pair(img['caption'],img['captionZh'])
                figures.append('<figure style="margin:1em 0"><a href="'+url+'"><img loading="lazy" style="margin:0" src="'+url+'" alt="'+e(img['caption'])+'"></a><figcaption>'+caption+'</figcaption></figure>')
        if text:
            label=pair(text,cn)
            if row['id']=='iro.link.Performance_Skills' and kind=='li' and text!='Performance Skills':
                target=quote('iro.link.'+text.replace(' ','_'),safe="()'")
                label='<a href="../../guides.html?id='+e(target)+'">'+label+'</a>'
            out.append('<'+tag+'>'+('• ' if kind=='li' else '')+label+'</'+tag+'>')
        out.extend(figures)
    if table:
        out.append('</table></section>')
    images = [i for i in images if i['src'].rsplit('/',1)[-1] not in placed]
    if images:
        out.append('<h2>'+pair('Illustrations','配图')+'</h2>')
        for i in images:
            if i.get('diagram'):out.append('<p>'+e(i['diagram'])+'</p>')
            if i.get('itemIcon'):
                slot=read_atlas()[i['itemIcon']]
                out.append(f'<span role="img" aria-label="#{int(i["itemIcon"])}" style="display:inline-block;width:24px;height:24px;background:url(../../assets/wiki/item{slot//100}.webp) {slot%10*100/9}% {slot//10%10*100/9}% / 1000% 1000%"></span>')
                continue
            out.append('<img loading="lazy" src="../../'+e(i['local'])+'" alt="'+e(i.get('alt',''))+'" title="'+e(i.get('section',''))+'">')
    if arrows:out.append('</article>')
    out.append('</html>')
    path.write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')


def attach(c, rows):
    routes = load(SRC+'/zh-CN/walkthroughs.json')
    names = load('sources/zh-CN/items.json')
    reviewed=load(SRC+'/zh-CN/reviewed.json')
    edition=load(SRC+'/zh-CN/reading.json')
    # Only confirmed redirects share a route. Recheck the entire article on every import.
    redirects={'Airship_Raid':'Airship_Assault', "King's_Heel":'Charleston_Crisis',
               'Room_of_Consciousness_Instance':'Room_of_Consciousness',
               'Continental_Guard_Quest_(Resurrection_of_Satan_Morroc)':'Continental_Guard_Quest'}
    by_id={r['id']:r for r in rows}
    from localize import prepare
    prepare(rows)
    index=load(SRC+'/zh-CN/route-index.json')
    iro_routes.prepare(index,load(SRC+'/zh-CN/supplement.json'),routes,by_id)
    def original_text(slug):
        url=by_id['iro.link.'+slug]['url']
        return load('database/iro-text/'+hashlib.sha256(url.encode()).hexdigest()[:24]+'.json')
    # These entries share the Classes article, but have separate titles and routes.
    classes=original_text('Rebirth_Walkthrough')
    for alias in ('Classes','High_Novice','High_First_Class','Transcendent'):
        other=original_text(alias)
        if alias in reviewed or other['revision']!=classes['revision'] or other['blocks']!=classes['blocks']:
            raise ValueError('Recheck shared class article '+alias)
        reviewed[alias]=reviewed['Rebirth_Walkthrough']
    for alias,original in redirects.items():
        if alias in routes or alias in reviewed or original not in routes:
            raise ValueError('Check iRO redirect '+alias)
        alias_row=by_id['iro.link.'+alias]
        left,right=original_text(alias),original_text(original)
        if left['revision']!=right['revision'] or left['blocks']!=right['blocks']:
            raise ValueError('Recheck changed iRO redirect '+alias)
        if original in reviewed:
            reviewed[alias]=reviewed[original]
        alias_row.update(relatedRoute='iro.link.'+original,relatedTitle='国际服'+routes[original]['title'])
    def expand(text):
        return re.sub(r'(?<![0-9A-Za-z_])@(\d+)(?![0-9A-Za-z_])',lambda m:names[m[1]]+' #'+m[1],text)
    labels=load('sources/zh-CN/instances.json') | load('sources/zh-CN/jobs.json')
    c.execute('CREATE TABLE iro_reading(id TEXT PRIMARY KEY, revision INTEGER, blocks TEXT,zh TEXT)')
    terms={r['title']:r['zhTitle'] for r in rows if r.get('zhTitle') and r['category']=='技能资料'} | TERMS
    mobs=load('sources/zh-CN/mobs.json')
    dictionaries={'item':names,'mob':mobs,'monster':mobs,'skill':load('sources/zh-CN/skills.json')}
    fallback={}
    normalized=0
    done=set()
    for r in rows:
        if r['source']!='iRO Wiki':
            continue
        name=r['title'].lower().removesuffix(' job change guide')
        alias=labels.get(name)
        if alias:
            alias+='转职' if r['category']=='转职' else ''
            if alias not in r['aliases']:r['aliases'].append(alias)
        if r['id']=='iro.link.Airship_Crash' and '飞空艇坠落地' not in r['aliases']:r['aliases'].append('飞空艇坠落地')
        key=hashlib.sha256(r['url'].encode()).hexdigest()[:24]
        src = ROOT/'database/iro-text'/(key+'.json')
        if not src.is_file():
            continue
        a=load(src)
        if r['mode']=='外链':r['mode']='结构数据'
        if a['url']!=r['url'] or a['license']!='GFDL-1.3-or-later' or not a['blocks'] or not (ROOT/LICENSE).is_file():
            raise ValueError(src)
        ref='data/iro-reading/'+key+'.html'
        zhpath=ROOT/'database/iro-zh'/src.name
        zh=[]
        edited=0
        if zhpath.exists():
            z=load(zhpath)
            if z['revision']!=a['revision'] or len(z['blocks'])!=len(a['blocks']):
                raise ValueError('Stale translation '+str(zhpath))
            for (_,en),cn in zip(a['blocks'],z['blocks']):
                reject=not re.search('[一-龥]',cn) or re.search(r'中文[（(]简体|<unk>|[\ue000-\uf8ff]|(\S)\1{7}',cn)
                new_en,new_cn=normalize(a['blocks'][len(zh)][0],en,en if reject else cn,terms)
                edited+=int(new_cn!=cn)
                a['blocks'][len(zh)][1]=new_en
                zh.append(new_cn)
        slug=r['id'].removeprefix('iro.link.')
        changes=reviewed.pop(slug,None)
        if changes:
            if changes['revision']!=a['revision'] or not zh:
                raise ValueError('Review translated blocks '+slug)
            for block_index,text in changes['blocks'].items():
                i=int(block_index)
                if not 0<=i<len(zh) or not text.strip() or a['blocks'][i][1].count(' | ')!=text.count(' | '):
                    raise ValueError('Invalid correction '+slug+' '+block_index)
                zh[i]=expand(text)
        # Revision-pinned human edits take precedence over machine checks.
        manual=changes['blocks'] if changes else {}
        entities=iro_proofread.entities(r,dictionaries)
        issues={}
        for i,((kind,en),cn) in enumerate(zip(a['blocks'],zh,strict=True)):
            if str(i) in manual:continue
            zh[i],reasons=iro_proofread.check(en,cn,entities,terms)
            for reason in sorted(reasons):
                issues.setdefault(reason,[]).append(i)
        polished=iro_zh.apply(a,zh,manual,edition.pop(slug,None))
        # Only unresolved source fallbacks belong in the final coverage report.
        for reason,indices in list(issues.items()):
            remaining=[i for i in indices if any(en==cn and iro_zh.HAN.search(cn) is None
                       and re.search('[a-zA-Z]{2,}',iro_zh.TECHNICAL.sub('',en))
                       for en,cn in zip(a['blocks'][i][1].split(' | '),zh[i].split(' | '),strict=True))]
            if remaining:issues[reason]=remaining
            else:del issues[reason]
        if issues:
            fallback[slug]=dict(revision=a['revision'],blocks=issues)
        def chunks(lines):
            result=[]
            for text in lines:
                if text=='/':continue
                while len(text)>225:
                    cut=max(text.rfind(t,90,225) for t in (' ','。','，','|'))
                    cut=cut+1 if cut>=0 else 225
                    result.append(text[:cut])
                    text=text[cut:].lstrip()
                if text:result.append(text)
            return result
        blocks=chunks(text for kind,text in a['blocks'])
        translated=chunks(zh)
        c.execute('INSERT INTO iro_reading VALUES(?,?,?,?)',(r['id'],a['revision'],json.dumps(blocks,ensure_ascii=False),json.dumps(translated,ensure_ascii=False)))
        r['reading']=dict(path=ref,revision=a['revision'],blocks=len(blocks),zhBlocks=len(translated))
        r['reading']['checkedBlocks']=len(zh)-len(manual)
        r['reading']['polishedCells']=polished
        r['reading']['translatedCells']=sum(bool(iro_zh.HAN.search(cell)) for line in zh for cell in line.split(' | '))
        if issues:r['reading']['fallbackBlocks']=len({i for group in issues.values() for i in group})
        normalized+=edited
        if edited:r['reading']['normalizedBlocks']=edited
        if len(blocks)<=3:r['reading']['brief']=True
        if changes:
            r['reading']['reviewedBlocks']=len(manual)
            if all(text=='/' or str(i) in manual for i,(_,text) in enumerate(a['blocks'])):
                r['reading']['fullyReviewed']=True
        if r.get('iroCoverage') in ('guide','event'):
            routes[slug]=iro_routes.extract(index[slug],a)
        if slug not in routes:
            render(r,a,ROOT/ref,zh)
            continue
        w=routes[slug]
        if w['revision']!=a['revision']:
            raise ValueError('Review updated iRO page '+slug)
        title=w['title']
        route=dict(title='国际服'+title,source=w.get('source',iro_routes.COMMUNITY),file=src.relative_to(ROOT).as_posix(),
                   revision=a['revision'],requires=expand(w['requires']),steps=[expand(s) for s in w['steps']])
        if 'summarySteps' in w:
            route['summarySteps']=w['summarySteps']
        if 'community' in w:
            if w['community'].startswith('https://ragnaplace.com/en/ro/international/'):
                credit='iRO 社区数据库 · RagnaPlace'
            elif w['community'].startswith('https://www.youtube.com/watch?v='):
                credit='iRO 社区玩家记录 · 历史参考'
            else:raise ValueError('Review community URL '+slug)
            route.update(source=credit,community=w['community'],file=SRC+'/zh-CN/supplement.json')
        if 'targets' in w:
            for mob,url in w['targets'].items():
                if not mob.isdigit() or not re.fullmatch(r'https://ragnaplace\.com/[a-z]{2}/ro/international/mob/'+mob+'/[a-z-]+',url):
                    raise ValueError('Review target URL '+slug)
            route.update(source='iRO 社区数据库 · RagnaPlace 与历史玩家记录',targets=w['targets'])
        if w.get('evidence'):
            links={}
            for path in w['evidence']:
                if not re.fullmatch(r'(?:npc/\d+|quest/\d+|map/[a-z0-9_]+)',path):
                    raise ValueError('Unexpected database path '+path)
                links[path]='https://www.divine-pride.net/database/'+path
            route.update(evidence=links,source=route['source']+'、Divine Pride（iRO）')
        if 'official' in w:
            if not w['official'].startswith('https://renewal.playragnarok.com/news/'):
                raise ValueError('Review official URL '+slug)
            route.update(source=iro_routes.OFFICIAL,official=w['official'],file=SRC+'/zh-CN/supplement.json')
        if 'origin' in w:
            original=original_text(w['origin'])
            if original['revision']!=w['originRevision']:raise ValueError('Review origin '+slug)
            key=hashlib.sha256(original['url'].encode()).hexdigest()[:24]
            route.update(origin='iro.link.'+w['origin'],file='database/iro-text/'+key+'.json',revision=original['revision'])
        if r.get('iroUnavailable'):
            route['requires']='国际服原页标注未开放，仅供查阅。'+route['requires']
        r.setdefault('walkthroughs',[])[:]=[x for x in r.get('walkthroughs',[]) if not x['source'].startswith(('iRO Wiki','iRO 官方','iRO 社区'))]+[route]
        aliases=[title,route['title'],'iRO '+title]
        if 'iroCoverage' in r:aliases.extend(['国际服'+r['title'],'iRO '+r['title']])
        if r['id']==arrow_recipes.PAGE:aliases.extend([arrow_recipes.TITLE,'制箭配方','制作箭 · 配方与技能'])
        for alias in aliases:
            if alias not in r['aliases']:
                r['aliases'].append(alias)
        render(r,a,ROOT/ref,zh)
        done.add(slug)
    iro_routes.relate(index,by_id,original_text)
    (ROOT/'sources/iro-proofread.json').write_text(json.dumps(fallback,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    for row in rows:
        if row['id'].startswith('kr.job.') and not row.get('walkthroughs'):
            name=row['aliases'][0].replace(' ','_').replace('Rebellion','Rebel')+'_Job_Change_Guide'
            if name in routes:
                row['iroRoute']='iro.link.'+name
    for slug,meta in load('sources/iro-careers.json').items():
        if 'related' not in meta:continue
        entry=by_id['iro.link.'+slug]
        for rid in filter(None,(meta['related'],meta.get('also'))):
            base=by_id[rid]
            base['iroRoute']=entry['id']
            for w in base.get('walkthroughs',[]):
                for alias in (w['title'],'国际服'+w['title']):
                    if alias not in entry['aliases']:entry['aliases'].append(alias)
    print('iRO normalized blocks',normalized)
    if reviewed:raise ValueError('Missing reviewed pages '+repr(sorted(reviewed)))
    if edition:raise ValueError('Missing translated pages '+repr(sorted(edition)))
    if done!=set(routes):
        raise ValueError('Missing offline text '+repr(set(routes)-done))
