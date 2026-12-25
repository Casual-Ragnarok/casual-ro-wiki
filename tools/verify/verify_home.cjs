const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const root=__dirname+'/../../'
class Element {
  children=[];value='';textContent=''
  append(el){this.children.push(el)}
  replaceChildren(){this.children=[]}
}
const dom={},document={getElementById:id=>dom[id]??=new Element(),createElement:()=>new Element()}
const ctx=vm.createContext({document,URLSearchParams,location:{search:''},clearTimeout,setTimeout})
const run=code=>vm.runInContext(code,ctx)
const html=fs.readFileSync(root+'index.html','utf8')
run(html.split('<script>')[1].split('</script>')[0])
run(fs.readFileSync(root+'web/home.js','utf8'))
for(const key of run('Object.keys(groups)')){
  run('buttons.'+key+'.onclick()')
  assert(run('matches.length')>0,key)
}
for(const [term,src] of [['圣水','iRO'],['飞空艇坠落地','CasualRO'],['帝国圣卫军','kRO'],['929','rAthena']]){
  run('reset()');dom.q.value=term;dom.src.value=src;run('render()')
  assert(run('matches.length && matches.every(r=>r[1]===src.value)'),term)
}
assert(run("byKey.get('rAthena/mobs/1001')[5].栖息地图.some(x=>x[0]==='moc_fild11')"))
assert(run("byKey.get('rAthena/items/990')[5].掉落魔物.some(x=>x[0]==='1001')"))
run('reset();buttons.npcs.onclick()')
assert(run("matches.some(r=>r[4].startsWith('prontera '))"))
run('reset();buttons.items.onclick();$("next").onclick()')
assert.equal(run('offset'),12)
assert(run('records.every(r=>!r[6]||/^(guides|lookup)\\.html[?#]/.test(r[6]))'))
console.log('Portal navigation, search, source filters, links and paging passed')
