"""Local community PDF supplements. Job IDs attach documents, never change region rules."""
from html import escape
import re
from wiki_index import ROOT, read, pack

# Keys are filenames without the numbering or the old heading. Values are existing guide IDs.
CODES = {
    '剑士':1,'魔法师':2,'弓箭手':3,'服侍':4,'商人':5,'盗贼':6,'超级初心者':23,'神枪手':24,'忍者':25,'跆拳道':4046,
    '骑士':7,'十字军':14,'巫师':9,'贤者':16,'猎人':11,'诗人':19,'舞娘':20,'祭司':8,'牧师':8,'武道家':15,
    '铁匠':10,'炼金术士':18,'炼金术师':18,'刺客':12,'流氓':17,'悟灵士':4049,'拳圣':4047,
    '卢恩骑士':4054,'符文骑士':4054,'皇家禁卫队':4066,'皇家卫士':4066,'咒术士':4055,'大法师':4055,
    '妖术师':4067,'元素使':4067,'游侠':4056,'宫廷乐师':4068,'浪姬舞者':4069,'漫游舞者':4069,'大主教':4057,
    '修罗':4070,'机械工匠':4058,'机匠':4058,'基因学者':4071,'基恩学者':4071,'十字斩首者':4059,'十字切割者':4059,
    '魅影追踪者':4072,'逐影':4072,'反叛者':4215,'日影&月影':4211,'星帝':'Star_Emperor','猎灵士':'Soul_Reaper',
    '突破初心者':'Super_Novice_Expansion_Quest',
    '卢恩龙爵':4252,'帝国圣卫军':4258,'禁咒魔导士':4255,'元素支配者':4261,'风鹰狩猎者':4257,
    '天籁颂者':4263,'乐之舞灵':4264,'枢机主教':4256,'圣裁者':4262,'机械神匠':4253,'生命缔造者':4259,
    '十字影武':4254,'深渊追迹者':4260,'天帝':'Sky_Emperor','灵导士':'Soul_Ascetic','魂灵师':'Spirit_Handler',
    '夜巡者':'Night_Watch','顶级初心者':'Hyper_Novice','神鬼狼&不知火':'Shinkiro',
    '六系职业-进阶一转':'High_First_Class','六系职业-进阶二转':'Transcendent'
}


def render(doc):
    path=ROOT/'data/job-reading'/(doc['sha256'][:16]+'.html')
    path.parent.mkdir(exist_ok=True)
    title=escape(doc['filename'].split('/')[-1][:-4])
    out=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
         '<title>'+title+'</title><style>body{max-width:88em;margin:auto;background:#fcf8fa;color:#33293a;font:17px/1.7 system-ui;padding:1rem}section{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:1rem;border-top:1px solid #dacdd4;padding:1rem 0}img{width:100%;height:auto}p{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#913354}nav a{margin-right:1rem}@media(max-width:750px){section{display:block}}</style>',
         '<h1>'+title+'</h1><p>ro-docs · 社区资料，仅供本地参考。左侧为简体提取文本，表格、图中文字与原始署名见对应页图。点击图片可放大。</p>',
         '<nav>'+''.join(f'<a href="#p{p["page"]}">第{p["page"]}页</a>' for p in doc['pages'])+'</nav>']
    for p in doc['pages']:
        n=p['page']
        img='../../'+p['image']
        out.append(f'<section id="p{n}"><div><b>第 {n} 页</b><p>'+escape(p['text'] or '本页请看原图。')+
                   f'</p></div><a href="{img}"><img loading="lazy" alt="第 {n} 页" src="{img}"></a></section>')
    path.write_text('\n'.join(out)+'\n</html>\n',encoding='utf8',newline='\n')
    return path.relative_to(ROOT).as_posix()


def attach(c,rows):
    c.execute('CREATE TABLE job_docs(key TEXT PRIMARY KEY,title TEXT,terms TEXT,parts TEXT)')
    by_id={r['id']:r for r in rows}
    for slug,w in read('content/community/job-routes.json').items():
        row=by_id['iro.link.'+slug]
        row['walkthroughs']=[dict(w,source='ro-docs · 社区流程')]
    notes=read('sources/job-page-notes.json')
    for row in rows:
        row.pop('documents',None)
    for d in read('database/job-pdfs.json'):
        key=d['sha256'][:16]
        if key in notes:
            for p,caption in zip(d['pages'],notes[key],strict=True):
                if caption:
                    if p['text'].strip():
                        raise ValueError(f"Caption would replace text in {key} page {p['page']}")
                    p['text']='图注　'+caption
        name=d['name']
        code='Rebirth_Walkthrough' if name.startswith('转生任务') else CODES[name]
        rid='kr.job.'+str(code) if isinstance(code,int) else 'iro.link.'+code
        row=by_id[rid]
        label=d['filename'].split('/')[-1][:-4]
        title=name.split('-')[-1] if name.startswith('六系') else name
        if title in ('进阶一转','进阶二转','星帝','猎灵士','突破初心者'):
            for alias in (title,title+'转职'):
                if alias not in row['aliases']:row['aliases'].append(alias)
        parts=[]

        for p in d['pages']:
            text=re.sub(r'\(?https?://[^\s)]+\)?','',p['text']).strip()
            for start in range(0,len(text),220):
                parts.append(dict(page=p['page'],text=text[start:start+220],image=p['image']))
        if not parts:raise ValueError(label)
        meta=dict(key=key,title=label,pages=len(d['pages']),path=render(d))
        row.setdefault('documents',[]).append(meta)
        if row.get('iroRoute'):
            other=by_id[row['iroRoute']]
            for alias in (name+'转职',):
                if alias not in other['aliases']:other['aliases'].append(alias)
        if name=='神鬼狼&不知火':by_id['iro.link.Shiranui']['documents']=[meta]
        terms=[title,title+'转职',label,row['title'],*row['aliases']]
        if name=='神鬼狼&不知火':terms.extend(['蜃气楼','不知火'])
        c.execute('INSERT INTO job_docs VALUES(?,?,?,?)',(key,label,' '.join(terms).casefold(),pack(parts)))


def order(row):
    # Keep content from different servers in the same tier without conflating their requirements.
    slug=row['id'].removeprefix('iro.link.')
    key=row['id'].removeprefix('kr.job.')
    if key.isdigit():
        code=int(key)
        tier=1 if code<=6 or code in (23,24,25,4046) else 2 if code<=20 or code in (4047,4049) else 5 if 4252<=code<=4264 else 4
        return tier,0,code
    if slug in ('Rebirth_Walkthrough','Rebirth','High_First_Class','High_Novice','Transcendent'):
        return 3,0,('Rebirth_Walkthrough','Rebirth','High_Novice','High_First_Class','Transcendent').index(slug)
    if slug in ('Super_Novice_Expansion_Quest','Soul_Reaper','Star_Emperor'):return 4,2,0
    if slug in ('Hyper_Novice','Night_Watch','Shinkiro','Shiranui','Sky_Emperor','Soul_Ascetic','Spirit_Handler'):return 5,1,0
    if row.get('jobTier'):return row['jobTier'],1,0
    if slug.endswith('_Job_Change_Guide'):
        job=slug.removesuffix('_Job_Change_Guide')
        if job in 'Swordman Mage Archer Acolyte Merchant Thief Super_Novice'.split():return 1,1,0
        if job in 'Knight Crusader Priest Monk Wizard Sage Blacksmith Alchemist Assassin Rogue Hunter Bard Dancer Soul_Linker TaeKwon_Master'.split():return 2,1,0
        return 4,1,0
    return 6, ['摘要','结构数据','目录索引','外链'].index(row['mode']),0
