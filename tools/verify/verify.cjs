const fs=require('fs'),vm=require('vm'), assert=require('assert/strict')
class El{
 value='';children=[];append(e){this.children.push(e)}replaceChildren(){this.children=[]}
}
const dom={},document={getElementById:id=>dom[id]??=new El(),createElement:()=>new El()}
vm.runInNewContext(fs.readFileSync(__dirname+'/../../guides.html','utf8').split('<script>')[1].split('</script>')[0],{locale:{en:false,t:x=>x},document,URLSearchParams,location:{search:''}})
assert.equal(dom.results.children[0].children[1].textContent,'剑士转职')
for(const [q,t] of [['强酸瓶','盐酸瓶'],['prt_cas 181 10','帝国圣卫军转职'],['十字军','十字军转职'],['Holy Water','圣水']]){
dom.q.value=q;dom.q.oninput();assert.equal(dom.results.children[0].children[1].textContent,t)}
dom.q.value='吟游诗人转职';dom.mode.value='离线流程';dom.q.oninput()
const bard=dom.results.children[0],route=bard.children.find(el=>el.className==='route')
assert.equal(route.children.at(-1).children.length,12)
assert.match(route.children.at(-1).children[5].textContent,/xmas 176,236/)
assert.match(route.children.at(-1).children[10].textContent,/六次/)
dom.mode.value=''
dom.q.value='帝国圣卫军';dom.q.oninput()
const gallery=dom.results.children[0].children.find(el=>el.ontoggle)
assert(gallery);gallery.open=true;gallery.ontoggle()
assert.equal(gallery.children.filter(el=>el.children.some(c=>c.src?.startsWith('assets/kro/4258/'))).length,5)
const localGuard=dom.results.children[0].children.find(e=>e.className==='route')
assert.match(localGuard.children.at(-1).children[0].textContent,/prt_cas 179,28/)
assert.match(localGuard.children.at(-1).children[1].textContent,/信仰与忠诚/)
dom.q.value='仙人掌刺';dom.q.oninput()
for(const name of ['毒药瓶','红色纤细药水'])assert(dom.results.children.some(el=>el.children[1].textContent===name))
dom.q.value='item:523';dom.mode.value='结构数据';dom.q.oninput()
assert(dom.results.children.some(el=>el.children[1].textContent==='十字军转职'))
dom.mode.value='';dom.q.value='';dom.cat.value='四转';dom.cat.oninput();dom.more.onclick();assert.equal(dom.results.children.length,20)
dom.cat.value='';dom.mode.value='外链';dom.mode.oninput();dom.more.onclick();assert.equal(dom.results.children.length,Math.min(36,JSON.parse(fs.readFileSync(__dirname+'/../../data/catalog.json','utf8')).filter(r=>r.mode==='外链').length))
dom.mode.value='';dom.q.value='仙境传说章节图';dom.q.oninput()
assert.equal(dom.results.children.length,1)
assert.equal(dom.results.children[0].children[1].textContent,'章节总览')
assert(dom.results.children[0].children.some(e=>e.href==='episodes.html'&&e.children[0]?.src.startsWith('assets/iro/')))
console.log('Offline search smoke checks passed')

dom.mode.value=dom.cat.value=dom.src.value=''
dom.q.value='卡勒波迪药水'
dom.q.oninput()
const poison=dom.results.children.find(a=>a.children[1]?.textContent==='毒药瓶')
assert.ok(poison)
const buttons=poison.children.flatMap(e=>e.children.map(b=>b.textContent))
for(const label of ['菠色克药水 #657','卡勒波迪药水 #972','毒魔菇芽孢 #7033'])
 assert.ok(buttons.includes(label+' × 1'),label)
