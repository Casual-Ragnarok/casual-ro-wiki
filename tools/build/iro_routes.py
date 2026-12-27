"""Build navigable excerpts from pinned community articles. Never infer a quest from a link."""
import re

EXCERPT = 'iRO Wiki · 中文要点与英文原文分段'
OFFICIAL = 'iRO 官方公告'
COMMUNITY = 'iRO Wiki · 国际服社区资料'
REFERENCE = '资料或索引页，按原文查阅，不作为任务流程。'

LABELS = {
    'Base Level': 'Base', 'Job Level': 'Job', 'Job Class': '职业', 'Party': '组队',
    'Item(s) (Consumed)': '消耗', 'Item(s) (Not Consumed)': '携带',
    'Hunting': '讨伐', 'Quest Prerequisite(s)': '前置', 'Zeny': 'Zeny',
    'Skill(s)': '技能', 'Item(s)': '道具', 'Quest Reward(s)': '任务奖励',
}

def clean(text):
    text = re.sub(r'\b(\d+)\.png\b',r'#\1',text)
    text = re.sub(r'(?<!\S)[\w@-]+\.(?:png|gif|jpg)\b','',text,flags=re.I)
    return ' '.join(text.strip(' /').split())


def split(text):
    while len(text)>190:
        cut=max(text.rfind(sep,65,190) for sep in ('。','！','？','. ',' / ','，',' '))
        end=cut+1 if cut>=0 else 190
        yield text[:end].strip()
        text=text[end:].strip()
    if text:yield text


def extract(spec, article):
    blocks=article['blocks']
    lo,hi=spec.get('blocks',(0,None))
    if hi is None:hi=len(blocks)
    if not 0<=lo<hi<=len(blocks):raise ValueError(article['url'])
    steps=[]
    requirements=[]
    heading=''
    table=None
    notices=[]
    if spec.get('archive'):notices.append('历史资料，开放情况以当期公告为准。')
    if any('not implemented' in s for k,s in blocks[1:] if k=='div'):
        notices.append('原页部分内容标为未开放。')
    # Preserve the order of the original quest boxes, even in multi-quest articles.
    # Before a cropped section, retain only its initial condition box.
    intro=True
    for i,(kind,en) in enumerate(blocks[:hi]):
        if kind=='tr':
            if en=='Rewards':intro=False
            if en in ('Requirements','Rewards'):
                table=en
                continue
            label,_,value=en.partition(': | ')
            if table and value and label in LABELS:
                if value in ('N/A','None','-','??'):continue
                text=LABELS[label]+' '+clean(value)
                if table=='Requirements':
                    if intro and len('，'.join(requirements+[text]))<98:
                        requirements.append(text)
                        continue
                    text='条件 · '+text
                else:
                    if i<lo or label not in ('Item(s)','Quest Reward(s)'):continue
                    text='奖励 · '+text
            elif i>=lo and spec.get('tables') and ' | ' in en and not value:
                text=clean(en).strip(' |')
            else:continue
        else:
            table=None
            if kind=='div':
                if 'not implemented' in en and i>0:
                    text='此部分原页标注未开放。'
                elif 'cooldown' in en:
                    text=en.replace('This quest or instance can be repeated. ','')
                    m=re.fullmatch(r'This quest or instance has a[n]? (.+?) cooldown period\.',text,re.I)
                    if m:text='冷却 '+m[1]
                    if intro and len(text)<34 and len('，'.join(requirements+[text]))<98:
                        requirements.append(text)
                        continue
                else:continue
            elif i<lo:continue
            elif kind.startswith('h'):
                if en.lower() in ('external links','external references','references','see also','changelog'):break
                heading=clean(en)
                continue
            elif kind in ('li','p','dd','dt','pre','ul'):
                if re.match(r'^/?\s*https?://',en):continue
                text=clean(en)
                if text and kind in ('li','dd'):intro=False
            else:continue
        if not text:continue
        if heading:
            text='【'+heading+'】'+text
            heading=''
        if steps and len(text)<55 and len(steps[-1])+len(text)<148 and not text.startswith('【'):
            steps[-1]+='　'+text
        else:steps.extend(split(text))
    if not steps:raise ValueError('Empty excerpt '+article['url'])
    summary=list(spec['summary'])
    if not summary or any(not re.search('[一-龥]',s) or len(s)>190 for s in summary):
        raise ValueError('Invalid Chinese summary '+article['url'])
    # An article may describe multiple branches. These points are references, not a route.
    points=dict.fromkeys(f'{name.lower()} {x},{y}' for name,x,y in
                         re.findall(r'\(([a-zA-Z0-9_@]+) (\d{1,3})/(\d{1,3})\)',' '.join(steps)))
    points=[p for p in points if not any(p in s for s in summary)]
    if points:
        summary.append('原文坐标摘录（可能含分支）　'+'　'.join(points[:5]))
    return dict(title=spec['title'],revision=spec['revision'],source=EXCERPT,
                requires=''.join(notices)+('，'.join(requirements) or '按原文章节查阅，分支及表格请对照中英正文。'),
                summarySteps=len(summary),steps=summary+steps)


def prepare(index, manual, routes, by_id):
    if routes.keys() & manual.keys() or (routes.keys() | manual.keys()) & index.keys():
        raise ValueError('Overlapping iRO coverage')
    routes.update(manual)
    for slug,spec in index.items():
        row=by_id['iro.link.'+slug]
        kind=spec['kind']
        row['iroCoverage']=kind
        if kind in ('missing','reference'):
            row['iroNote']=spec.get('note',REFERENCE)
            if spec.get('title') and spec['title'] not in row['aliases']:
                row['aliases'].append(spec['title'])
        elif kind=='skill':
            teacher=routes[spec['target']]
            steps=teacher['steps']
            if 'step' in spec:
                steps=[steps[spec['step']-1]]
            routes[slug]=dict(title=spec['title'],revision=spec['revision'],steps=steps,
                              requires=teacher['requires'],origin=spec['target'],originRevision=teacher['revision'])
        elif kind not in ('related','redirect','guide','event'):raise ValueError(slug)
    for slug,spec in manual.items():
        row=by_id['iro.link.'+slug]
        row['iroCoverage']='official' if 'official' in spec else 'manual'
        if spec.get('partial'):row['iroCoverage']='partial'


def relate(index,by_id,read_article):
    for slug,spec in index.items():
        row=by_id['iro.link.'+slug]
        if row.get('reading',row.get('facts',{})).get('revision')!=spec['revision']:
            raise ValueError('Review changed iRO page '+slug)
        if spec['kind'] not in ('redirect','related'):continue
        target=spec['target']
        other=by_id['iro.link.'+target]
        if spec['kind']=='redirect':
            a,b=read_article(slug),read_article(target)
            if a['revision']!=b['revision'] or a['blocks']!=b['blocks']:
                raise ValueError('Changed redirect '+slug)
        route=next(w for w in other['walkthroughs'] if w['source'].startswith(('iRO Wiki','iRO 官方')))
        if spec['kind']=='redirect':
            row['iroNote']='此入口与下方攻略共用同一修订版正文，年份和活动名称以正文为准。'
        else:
            row['iroNote']='下方为相关任务，区域介绍和其他入口请查阅原文。'
        row.update(relatedRoute=other['id'],relatedTitle=route['title'])
