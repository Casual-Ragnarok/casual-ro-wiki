const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const root=__dirname+'/../../'
class Element {
  children=[];value='';textContent='';style={}
  append(el){this.children.push(el)}
  replaceChildren(){this.children=[]}
}
async function test(lang){
  const dom={},loaded=new Set(),events={}
  const document={documentElement:{},addEventListener(name,cb){events[name]=cb},
    getElementById:id=>dom[id]??=new Element(),createElement:()=>new Element(),
    head:{append(el){
      assert(/^data\/portal\/[a-z]+-\d+\.js$/.test(el.src))
      assert(!loaded.has(el.src))
      loaded.add(el.src)
      const code=fs.readFileSync(root+el.src,'utf8')
      assert(Buffer.byteLength(code)<600000)
      run(code);el.onload()
    }}}
  const ctx=vm.createContext({document,URL,URLSearchParams,location:{href:'file:///index.html?lang='+lang,search:'?lang='+lang},clearTimeout,setTimeout})
  const run=code=>vm.runInContext(code,ctx)
  const html=fs.readFileSync(root+'index.html','utf8')
  assert(Buffer.byteLength(html)<30000)
  run(fs.readFileSync(root+'web/lang.js','utf8'))
  run(html.split('<script>')[1].split('</script>')[0])
  await run(fs.readFileSync(root+'web/home.js','utf8'))
  assert.equal(loaded.size,0)
  assert.equal(document.documentElement.lang,lang)
  assert.equal(run("locale.t('道具数据库')"),lang==='en'?'Items':'道具数据库')
  document.querySelectorAll=()=>[]
  document.title='Casual RO'
  events.DOMContentLoaded()
  assert.equal(dom.language.value,lang)
  const target=lang==='en'?'zh-CN':'en'
  dom.language.value=target
  dom.q.value='圣水'
  ctx.location.hash=''
  ctx.location.replace=url=>{
    assert.equal(url.searchParams.get('lang'),target)
    assert.equal(url.searchParams.get('q'),'圣水')
  }
  dom.language.onchange()
  assert.equal(dom.stats.children.length,4)
  assert.equal(dom.directories.children.length,2)
  assert.equal(dom.browse.hidden,true)
  assert.equal(dom.stats.children[0].href,'?group=items')
  assert.equal(run('Object.values(catalogue.totals).reduce((a,b)=>a+b)'),run('catalogue.total'))
  await run('buttons.jobs.onclick()')
  assert.equal(dom.overview.hidden,true)
  assert.equal(loaded.size,1)
  for(const key of run('Object.keys(groups)')){
    await run('buttons.'+key+'.onclick()')
    assert(run('matches.length')>0,key)
  }
  for(const [term,src] of [['圣水','iRO'],['飞空艇坠落地','CasualRO'],['帝国圣卫军','kRO'],['929','rAthena'],['木乃伊犬','iRO'],['Verit','rAthena']]){
    await run('reset()');dom.q.value=term;dom.src.value=src;await run('render()')
    assert(run('matches.length && matches.every(r=>r[1]===src.value)'),term)
  }
  assert.equal(dom.list.children[0].children[0].textContent,lang==='en'?'Verit':'毕莱特')
  assert(run("byKey.get('rAthena/mobs/1001')[5].栖息地图.some(x=>x[0]==='moc_fild11')"))
  assert(run("byKey.get('rAthena/items/990')[5].掉落魔物.some(x=>x[0]==='1001')"))
  await run('buttons.maps.onclick()')
  assert.equal(run('matches.length'),run('new Set(records.map(r=>r[3])).size'))
  assert(run("records.every(r=>/[一-龥]/.test(r[2]) && r[3])"))
  for(const [term,code] of [['普隆德拉','prontera'],['Prontera','prontera'],['普隆德拉南门','prt_fild08'],['金4','moc_pryd04'],['斐扬','payon']]){
    dom.q.value=term;await run('render()')
    assert.equal(run('matches[0][3]'),code,term)
    assert.equal(run('matches.filter(r=>r[3]==='+JSON.stringify(code)+').length'),1)
  }
  dom.q.value='普隆德拉';await run('render()')
  assert.equal(run('titles(matches[0])'),lang==='en'?'prontera':'普隆德拉')
  assert(run("matches[0][5]['NPC 与传送点']>100"))
  dom.src.value='iRO';await run('render()')
  assert(run("matches[0][3]==='prontera' && matches[0][5].商店编号.length>0"))
  await run('buttons.npcs.onclick()')
  dom.q.value='普隆德拉 卡普拉';await run('render()')
  assert(run("matches.some(r=>r[5].地图==='prontera'&&r[2]==='卡普拉职员')"))
  dom.q.value='';await run('render()')
  assert(run("matches.some(r=>r[4].startsWith('prontera ')&&r[2]==='卡普拉职员')"))
  await run('buttons.items.onclick()')
  const sorted="matches.every((r,i)=>!i||Number(matches[i-1][3])<Number(r[3]))"
  assert(run(sorted))
  assert.equal(run('matches.length'),run('new Set(records.map(r=>r[3])).size'))
  assert.equal(run('catalogue.total'),run("Object.values(catalogue.counts).reduce((a,b)=>a+b)-records.length+matches.length-chunks.mobs.length+new Set(chunks.mobs.map(r=>r[3])).size-chunks.maps.length+new Set(chunks.maps.map(r=>r[3])).size"))
  await run('buttons.mobs.onclick()')
  assert(run(sorted))
  assert.equal(run("matches.filter(r=>r[3]==='1002').length"),1)
  await run('buttons.items.onclick()')
  for(const source of ['','iRO','rAthena']){
    dom.src.value=source;dom.q.value='苹果';await run('render()')
    assert(run(sorted))
    assert.equal(run("matches.filter(r=>r[3]==='512').length"),1)
    assert.equal(run("matches.find(r=>r[3]==='512')[1]"),source||'rAthena')
  }
  await run('buttons.episodes.onclick()')
  assert.equal(run('matches.length'),24)
  assert.equal(dom.page.textContent,'1 / 2')
  assert.equal(dom.episodeIntro.hidden,false)
  assert(fs.existsSync(root+dom.episodeIntro.children[0].children[0].src))
  assert(fs.existsSync(root+dom.episodeIntro.children[1].children[2].href))
  assert(run("matches.every(r=>r[1]==='CasualRO')"))
  assert.equal(run('matches[0][3]'),'EP00')
  assert.equal(run('matches[23][3]'),'CH02')
  for (const [query,id] of [['EP13.3','EP13'],['17.2','EP17'],['守护者艾尔','CH02'],['2004-01-30','EP07']]){
    dom.q.value=query;await run('render()')
    assert(run('matches').some(row=>row[3]===id&&row[6]==='episodes.html#'+id),query)
  }
  dom.q.value='仙境传说章节图';await run('render()')
  assert.equal(dom.episodeIntro.hidden,false)
  assert.equal(dom.browse.hidden,true)
  await run('buttons.local.onclick()')
  assert.equal(dom.episodeIntro.hidden,true)
  await dom.quick.children.find(b=>b.textContent===(lang==='en'?'Rebirth costs':'转生筹款')).onclick()
  assert(run("matches[0][3]==='0206'&&matches[0][5].奖励.includes('129 P 点')"))
  dom.q.value='精灵蛋图鉴';await run('render()')
  assert(run("matches.length===1&&matches[0][6]==='eggs.html'&&matches[0][2]==='宝可梦世界 · 精灵蛋图鉴'"))
  dom.q.value='鲸鲨';await run('render()')
  assert(run("matches.some(r=>r[3]==='0215'&&r[5].步骤.some(s=>s.includes('北桥海湾区')&&s.includes('鲸鲨')))"))
  for(const dlc of ['0307','0308','0208','0215']){
    dom.q.value=dlc;await run('render()')
    assert(run("matches.some(r=>r[0]==='local'&&r[3]===q.value&&r[5].步骤.length>=3)"))
  }
  await dom.quick.children.find(b=>b.textContent===(lang==='en'?'Earn Zeny':'赚钱攻略')).onclick()
  assert.equal(run('category'),'local')
  assert.equal(dom.src.value,'CasualRO')
  assert(run("matches[0][5].奖励.includes('100 万 Zeny') && matches[0][5].步骤[0].includes('prontera (157, 121)')"))
  assert(run("matches.some(r=>r[3]==='0212'&&r[5].奖励.includes('45 万'))"))
  const snapshot=JSON.parse(fs.readFileSync(root+'database/casualro-dlc.json','utf8'))
  const recycling=snapshot.guides.find(r=>r.dlc==='0205'&&r.title.includes('材料回收'))
  const status={sweep:'走访测试',formal:'正式入口'}[recycling.status]
  assert(status)
  assert(run("matches.some(r=>r[3]==='0205'&&subtitle(r).includes("+JSON.stringify(status)+"))"))
  assert(run("matches.every(r=>r[0]==='local'&&r[1]==='CasualRO')"))
  // A bounty accepted in Payon pays on the last kill, with no second NPC visit.
  const bounty=run("matches.find(r=>r[3]==='0219'&&r[2].includes('每日赏金'))")
  assert(bounty)
  assert.match(bounty[5].步骤.join(' '),/payon_p \(80, 117\)[\s\S]*接受任务[\s\S]*各亲自击杀 10 只[\s\S]*自动结算/)
  assert(bounty[5].提示.some(t=>t.includes('综合服务接单要手动交付')))
  assert(run('matches').every(r=>r===bounty||r[5].步骤.length>=2))
  await run('reset("512")')
  assert.equal(run("matches.filter(r=>r[0]==='items'&&r[3]==='512').length"),1)
  assert(run("matches.some(r=>r[0]==='skills'&&r[3]==='512')"))
  await run('buttons.items.onclick()');run('$("next").onclick()')
  assert.equal(run('offset'),12)
  await run('reset("impossible-empty-result-test")')
  assert.equal(run('matches.length'),0)
  assert(run('records.length===Object.values(catalogue.counts).reduce((a,b)=>a+b)'))
  assert(run('records.every(r=>!r[6]||(r[0]==="episodes"&&r[6]==="episodes.html#"+r[3])||(r[0]==="local"&&r[6]==="eggs.html")||/^(guides|lookup)\\.html[?#]/.test(r[6]))'))
}
test('zh-CN').then(()=>test('en')).then(()=>console.log('Bilingual portal and lazy loading passed'))
