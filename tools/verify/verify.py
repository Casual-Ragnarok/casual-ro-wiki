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

assert not any(r['id'] in ('iro.link.Guide','iro.link.Talk') for r in rows)
for k in ('2018_Talk_Like_a_Pirate_Day:_The_Gilded_Galapagos','2019_Talk_Like_a_Pirate_Day:_The_Gilded_Galapagos','Guide:Beginner_Tips'):
    assert next(r for r in rows if r['id']=='iro.link.'+k)['reading']['zhBlocks']>3
skill_pages={r['id'][9:]:r for r in rows if r['id'].startswith('iro.link.')}
dictionary=wiki.read('sources/zh-CN/skills.json')
for key,skill in wiki.read('sources/zh-CN/iro-skill-ids.json').items():
    assert skill_pages[key]['zhTitle']==dictionary[str(skill)],key
for key,title in wiki.read('sources/zh-CN/iro-guides.json').items():
    assert skill_pages[key]['zhTitle']==title,key
# The offline page and Bot must use the same, complete sequence without the source website.
from npc_tools import guide_search
import json
arrow_page=(wiki.ROOT/skill_pages['Arrow_Crafting']['reading']['path']).read_text(encoding='utf8')
server_table,international_table=arrow_page.split('<article class="iro-arrows">')
assert '<option value="chinese">本服配方</option>' in server_table
assert '<td>返魂符 #609</td><td>诅咒箭矢 #1761 ×40</td>' in server_table
assert '<td>卡仑之牙 #7036</td><td>水灵箭矢 #1754 ×300</td>' in server_table
assert 'Amulet' in international_table and '返魂符' in international_table
assert guide_search('制作箭',1)[0]['id']=='iro.link.Archer_Skill_Quest'
assert guide_search('正文 返魂符',1)[0]['walkthrough']['steps']==['返魂符 #609 ×1 → 诅咒箭矢 #1761 ×40']
assert guide_search('诅咒箭矢配方',1)[0]['walkthrough']['steps'][0].endswith('#1761 ×40')
assert 'iRO Wiki' in guide_search('原文 Arrow_Crafting',1)[0]['walkthrough']['source']
assert 'iRO Wiki' in guide_search('正文 国际服Arrow_Crafting',1)[0]['walkthrough']['source']
performance=next(r for r in rows if r['id']=='iro.link.Performance_Skills')
assert performance['reading']['blocks']==23 and performance['reading']['zhBlocks']==23
assert (wiki.ROOT/performance['reading']['path']).read_text(encoding='utf8').count('href="../../guides.html?id=iro.link.')==23
assert not wiki.read('sources/coverage.json')['walkthroughs']['missing_job_guides']
for name,code in [('浪姬舞者',4069),('符文骑士',4054),('咒术士',4055),('魅影追踪者',4072)]:
    assert guide_search(name+'转职',1)[0]['id']=='kr.job.'+str(code)
assert '想离开星辰之房' in guide_search('npc/jobs/2-1e/StarGladiator.txt job_star 161,33',1,7)[0]['walkthrough']['steps'][0]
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
assert '熔矿炉' in guide_search('npc/merchants/refine.txt',1,2)[0]['walkthrough']['steps'][0]
assert '雷赐' in guide_search('npc/quests/counteragent_mixture.txt',1,6)[0]['walkthrough']['steps'][0]
assert '红豹乔' in guide_search('影狼转职',1,5)[0]['walkthrough']['steps'][0]
assert guide_search('魂灵师转职',1)[0]['walkthrough']['total']==8
assert '#6008' in guide_search('本服新手岛最初的战斗',1,3)[0]['walkthrough']['steps'][0]
assert '#12324 × 10' in guide_search('本服依斯鲁得导览人员的礼物',1,3)[0]['walkthrough']['steps'][0]
bard=next(r for r in rows if r['id']=='kr.job.19')
assert len(bard['images'])==16 and all(i.get('local') and '原文图' not in i['alt'] for i in bard['images'])
assert '第三个区域' in guide_search('国际服兽人的记忆',1,4)[0]['walkthrough']['steps'][0]
assert 'dewata 235,56' in guide_search('国际服德瓦他传说',1,7)[0]['walkthrough']['steps'][0]
for entry in rows:
    if entry['id'] in ("iro.link.Orc's_Memory","iro.link.PvP","iro.link.War_of_Emperium_Training_Edition"):
        assert all(i.get('itemIcon')!='512' for i in entry.get('facts',{}).get('images',[]))
for alias,title in [('Airship Raid','国际服飞艇袭击'),("King's Heel",'国际服查尔斯顿危机'),
                    ('Room of Consciousness Instance','国际服意识之房')]:
    assert guide_search(alias,1)[0]['walkthrough']['title']==title,alias
    alias_row=next(r for r in rows if r['id']=='iro.link.'+alias.replace(' ','_'))
    assert alias_row['reading']['reviewedBlocks']>0 and not alias_row.get('walkthroughs')
# An international walkthrough and local script can share the same article.
thai=guide_search('本服哎哟泰雅神庙准入',1)[0]['walkthrough']
assert '#7213' in thai['requires'] and '#1059' not in thai['requires']
assert '#1059' in guide_search('国际服哎哟泰雅神庙准入',1)[0]['walkthrough']['requires']
assert '87,16' in guide_search('npc/quests/quests_ayothaya.txt ayo_dun01 87,16',1,5)[0]['walkthrough']['steps'][0]
assert "Mother the door won't open!" in guide_search('本服巴西利斯地下水道准入',1,3)[0]['walkthrough']['steps'][0]
assert '30 秒' in guide_search('本服埃克拉珠入境',1)[0]['walkthrough']['steps'][1]
assert '逐位输入' in guide_search('npc/quests/quests_lighthalzen.txt lhz_cube 237,183',1,9)[0]['walkthrough']['steps'][0]
assert 'Laboratory Permit' in guide_search('本服生体研究所准入',1,13)[0]['walkthrough']['steps'][0]
assert '311,302' in guide_search('国际服生体研究所准入',1,15)[0]['walkthrough']['steps'][0]
# The same EP13.1 file houses several quests. Resolve each NPC by coordinates.
for file,point,title in [
    ('re/','prt_cas 207,165','人类前往异界'),('','mid_camp 267,258','适应新环境的方法'),
    ('','man_fild01 92,230','对待新事物的姿态'),('','mid_camp 75,135','三国联合调查团的矛盾'),
    ('','mid_campin 94,118','大陆的报告书')]:
    label=f'npc/{file}quests/quests_13_1.txt {point}'
    assert guide_search(label,1)[0]['walkthrough']['title']==title,label
assert '#6032 × 5' in guide_search('本服对待新事物的姿态',1)[0]['walkthrough']['requires']
assert '#6032 × 20' in guide_search('国际服对待新事物的姿态',1)[0]['walkthrough']['requires']
assert '30 分钟' in guide_search('本服大陆的报告书',1,5)[0]['walkthrough']['steps'][0]
assert '15 分钟' in guide_search('国际服大陆的报告书',1,4)[0]['walkthrough']['steps'][0]
print(len(walks),'offline walkthroughs match MCP pages')
from npc_tools import iro_instance
for row in rows:
    kind=row.get('iroCoverage')
    if kind in ('related','redirect'):
        match=guide_search(row['id'][9:],1)[0]['walkthrough']
        assert match['title']==row['relatedTitle'] and match['origin']==row['relatedRoute'],row['id']
    if kind in ('missing','reference'):
        assert row['iroNote'] and not row.get('walkthroughs'),row['id']
        if kind=='reference':
            assert row['iroNote']!='资料或索引页，按原文查阅，不作为任务流程。',row['id']
    if kind in ('guide','event'):
        w=row['walkthroughs'][0]
        assert w['source']=='iRO Wiki · 中文要点与英文原文分段'
        assert 1<w['summarySteps']<len(w['steps'])
        assert guide_search(w['title'],1)[0]['walkthrough']['summarySteps']==w['summarySteps']
        if row.get('iroUnavailable'):assert '未开放' in row['walkthroughs'][0]['requires']
flight=iro_instance('Airship_Crash')
assert 'casualro_reference' in flight and 'id=358' in flight['international_guide']['official']
assert 'dali02 137/86' in guide_search(flight['international_guide']['keywords'],1)[0]['walkthrough']['steps'][0]
assert '沙比塔' in guide_search('本服沙比塔',1)[0]['walkthrough']['title']
assert 'RagnaPlace' in guide_search('国际服沙比塔所在位置',1)[0]['walkthrough']['source']
for label in ('WoE_Coin_Daily_Quests','本服公会币日常','本服攻城公会纪念币','本服7541','本服7542'):
    daily=guide_search(label,1)[0]['walkthrough']
    assert '本服流程' in daily['source'] and '04:00' in daily['requires'],label
    assert 'te_prt_gld 112,150' in daily['steps'][0] and '#6615' in daily['steps'][2]
    assert not daily.get('partial') and all(f'#{mob}' in daily['steps'][1] for mob in range(2415,2421))
woe=guide_search('国际服WoE 公会币日常',1)[0]['walkthrough']
assert '未核实' in woe['requires'] and 'GLm0f_7vMEY' in woe['community']
assert 'te_prt_gld 112,150' in woe['steps'][0] and woe['partial']
assert all('quest/'+key in woe['evidence'] for key in ('7541','7542','7559','7560'))
targets=next(w['targets'] for w in skill_pages['WoE_Coin_Daily_Quests']['walkthroughs'] if 'targets' in w)
for mob in range(2415,2421):
    assert f'/international/mob/{mob}/' in targets[str(mob)]
    assert f'#{mob}' in woe['steps'][1+(mob-2415)//3]
assert '7541' in woe['steps'][1] and '7542' in woe['steps'][2]
assert all('各 30 只' in step for step in woe['steps'][1:])
assert '玩家记录' in woe['source'] and woe['origin']=='iro.link.War_of_Emperium_Training_Edition'
assert 'RagnaPlace' in guide_search('国际服Cavitar Quest',1)[0]['walkthrough']['source']

from pathlib import Path
root=Path(wiki.ROOT)
docs=wiki.read('database/job-pdfs.json')
linked={d['key']:d for r in rows for d in r.get('documents',[])}
assert {d['sha256'][:16] for d in docs}==set(linked)
for doc in docs:
    ref=linked[doc['sha256'][:16]]
    assert ref['pages']==len(doc['pages'])
    html=(root/ref['path']).read_text(encoding='utf8')
    for p in doc['pages']:
        assert (root/p['image']).is_file() and f'src="../../{p["image"]}"' in html,p
assert all(r.get('documents') for r in rows if r['id'].startswith('kr.job.'))
readings=[r['reading'] for r in rows if 'reading' in r]
assert len(readings)==wiki.read('sources/coverage.json')['iro_text']['pages']
assert all((root/m['path']).is_file() and m['blocks'] and m['zhBlocks'] for m in readings)
from verify_iro_zh import verify as verify_chinese_view
verify_chinese_view(rows)
from iro_proofread import check
from iro_terms import normalize, TERMS
assert check('Price | 15 Zeny','价格 | 15 美元',{},TERMS)==('价格 | 15 Zeny',{'wording'})
assert check('20% | 3','2% | 3',{},TERMS)==('20% | 3',{'number'})
assert check('(payon 33/12)','斐扬 (payon 12/33)',{},TERMS)[1]=={'coordinate'}
assert check('1 Potion','1 药水 #123',{},TERMS)[1]=={'entity'}
assert check('1 Potion','1 药水 #123',{'123':[('Potion','药水')]},TERMS)[1]==set()
formula='Damage (ATK) = [Base Damage × (BaseLv ÷ 100)]%'
assert normalize('p',formula,'损坏',TERMS)[1]=='伤害 (ATK) = [Base Damage × (BaseLv ÷ 100)]%'
audit=wiki.read('sources/iro-proofread.json')
coverage=wiki.read('sources/coverage.json')['iro_text']
assert coverage['reviewed_pages']==sum(bool(m.get('reviewedBlocks')) for m in readings)
assert coverage['fully_reviewed_pages']==sum(bool(m.get('fullyReviewed')) for m in readings)
assert coverage['fully_reviewed_pages']<=coverage['reviewed_pages']<=len(readings)
for key in ('Rebirth','Rebirth_Walkthrough','High_Novice','High_First_Class','Transcendent','Classes'):
    assert skill_pages[key]['reading'].get('fullyReviewed'),key
rebirth=(root/skill_pages['Rebirth']['reading']['path']).read_text('utf8')
assert '1,285,000 Zeny' in rebirth and '#6586' in rebirth and '免除捐款' in rebirth
assert len(audit)==coverage['fallback_pages']
assert coverage['fallback_blocks']==sum(len({i for ids in a['blocks'].values() for i in ids}) for a in audit.values())
assert coverage['zh_summaries']==sum('summarySteps' in w for w in walks)
assert all(m['checkedBlocks']+m.get('reviewedBlocks',0)>0 for m in readings)
assert '彩带' in guide_search('国际服2026 复活节寻蛋',1)[0]['walkthrough']['steps'][1]
assert skill_pages['USRC']['iroCoverage']=='reference'
print(len(docs),'PDFs and',len(readings),'bilingual pages linked')
assert not guide_search('本服国际服龙骑士转职',1)
assert '20 秒' in str(guide_search('本服装死任务',1)[0]['walkthrough']['steps'])
assert not guide_search('本服手推车终结技',1)
assert '20 秒' in next(t for t in guide_search('npc/re/jobs/novice/academy.txt izlude 140,260',1)[0]['walkthrough']['steps'] if 'izlude 140,260' in t and '20 秒' in t)
from job_pages import order
jobs=[r for r in rows if r['category']=='转职' or r['id'].startswith('kr.job.')]
assert jobs[0]['id']=='kr.job.1'
assert all(order(a)[0]<=order(b)[0] for a,b in zip(jobs,jobs[1:]))
assert all(r.get('walkthroughs') for r in rows if r.get('jobTier'))
assert all(i.get('local') for r in rows if r.get('jobTier') for i in r['facts']['images'])
print('Regional separation, job order and illustrations verified')
