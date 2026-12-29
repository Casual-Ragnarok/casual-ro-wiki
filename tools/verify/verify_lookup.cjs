const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
class Element{
 value='';children=[];textContent=''
 append(e){this.children.push(e)}
 replaceChildren(){this.children=[]}
 all(){return [this,...this.children.flatMap(e=>e.all())]}
}
const elements={},document={createElement:()=>new Element(),getElementById:id=>elements[id]??=new Element()}
const location={hash:'#items=929'},window={}
const code=fs.readFileSync(__dirname+'/../../lookup.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(code,{locale:{en:false,t:x=>x},document,location,window})
function view(hash,...values){
 location.hash='#'+hash;window.onhashchange()
 const s=elements.panel.all().map(el=>el.textContent).join(' ')
 for(const value of values)assert(s.includes(value),hash+' missing '+value)
}
view('items=929','毕莱特','90.00%','moc_pryd05','盐酸瓶','Soul Linker')
view('items=7136','不死心脏','空瓶','药钵','盐酸瓶制作说明书')
view('items=7134','Kafra Mail Annex','8 Z','auction_03')
view('monsters=1032','不死心脏','moc_pryd03')
view('monsters=2040','Crown Alphoccio','Divine Pride','Tirfing R','Ogretooth','CasualRO #2240')
view('monsters=345','Lost Lamb','尚未核实','引用页面','#3453','预留')
view('monsters=4092','Skel Worker','邪骸矿工','#1169','脚本召唤','monster_summoner_room.txt')
view('monsters=20521','地图刷新','prt_mz03_i','混沌服事安德烈')
view('monsters=20387','脚本召唤','古城陨落 · 困难','fogh.txt')
view('monsters=20668','水上花园 · 困难','WaterGarden.txt')
view('items=3','只有编号')
view('shops=alde_tool','空瓶','aldebaran')
view('items=523','浅水','空瓶')
view('items=678','仙人掌刺','蜂针')
elements.type.value='monsters';elements.q.value='moc_pryd05';elements.q.oninput()
assert(elements.matches.all().some(n=>n.textContent.includes('毕莱特')))
console.log('Item, recipe, monster, map, shop and quest UI passed')
