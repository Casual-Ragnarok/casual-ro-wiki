'use strict'
const groups = {
  all:['百科首页','M3 11 12 3l9 8v10H3z M9 21v-7h6v7'],
  start:['新手指南','M12 22V10Q3 11 3 3q9 0 9 7 1-6 9-6 0 9-9 9'],
  jobs:['职业与转职','M5 21v-3a7 5 0 0 1 14 0v3z M16 7a4 4 0 1 0-8 0 4 4 0 0 0 8 0'],
  skills:['技能百科','M12 2l3 7 7 3-7 3-3 7-3-7-7-3 7-3z'],
  items:['道具数据库','M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5M12 12v10'],
  mobs:['魔物数据库','M3 15Q2 12 12 3q10 9 9 12c0 9-18 9-18 0M9 14v1m6-1v1'],
  maps:['世界地图','M2 6l7-3 6 3 7-3v15l-7 3-6-3-7 3zM9 3v15M15 6v15'],
  npcs:['NPC 百科','M3 4h18v13H9l-6 4z M7 9h10M7 13h6'],
  shops:['商店','M3 10l2-7h14l2 7H3zm2 0v11h14V10M9 21v-6h6v6'],
  quests:['任务攻略','M5 3h14v18H5z M8 12l3 3 5-6'],
  instances:['副本攻略','M3 21V5h4v4h3V3h4v6h3V5h4v16zM10 21v-6h4v6'],
  recipes:['制作与合成','M8 3h8M10 3v7L3 21h18l-7-11V3M7 15h10'],
  events:['活动攻略','M3 5h18v16H3zM7 3v4M17 3v4M3 10h18M9 15h6'],
  episodes:['EP 章节','M2 4q6-2 10 1 4-3 10-1v16q-6-2-10 1-4-3-10-1zM12 5v16'],
  local:['随缘仙境特色','M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z']
}
const $ = id => document.getElementById(id)
const q=$('q'), src=$('src'), detail=$('detail'), list=$('list')
const params=new URLSearchParams(location.search)
let category=Object.hasOwn(groups,params.get('group'))?params.get('group'):'all'
let offset=0, matches=[], timer
const size=12
const {en,t}=locale
const titles=r=>en?r[7]||r[2]:r[2]
const terms=new WeakMap(),byKey=new Map(),chunks={},pending=new Map()
let records=[],generation=0
function indexRows(rows){
  for(const r of rows){
    if(terms.has(r))continue
    const [k,s,title,id,hint,d,,english]=r
    terms.set(r,[title,english,id,hint,d.mapAliases,d.地图,d.入口,d.坐标,d.材料,d.步骤,d.魔物编号,d.栖息地图,d.起点&&JSON.stringify(d.起点)].join(' ').toLowerCase())
    if(id||k==='maps')byKey.set([s,k,id||title].join('/'),r)
  }
}
function register(group,start,rows){
  const target=chunks[group]??=[]
  rows.forEach((r,i)=>target[start+i]=r)
  indexRows(rows)
}
function fetchGroup(group){
  if(!pending.has(group)){
    const jobs=catalogue.files[group].map(name=>new Promise((resolve,reject)=>{
      const script=document.createElement('script')
      script.onload=resolve
      script.onerror=()=>reject(Error(name))
      script.src='data/portal/'+name
      document.head.append(script)
    }))
    pending.set(group,Promise.all(jobs).then(()=>{
      if(chunks[group]?.filter(Boolean).length!==catalogue.counts[group])throw Error(group)
    }).catch(err=>{pending.delete(group);throw err}))
  }
  return pending.get(group)
}
indexRows(catalogue.featured)
function add(parent,tag,text,cls=''){
  const el=document.createElement(tag)
  el.className=cls
  el.textContent=t(text)
  parent.append(el)
  return el
}
function reset(term=''){
  category='all';src.value='';q.value=term;return render()
}
const buttons={}
for(const [key,[name,path]] of Object.entries(groups)){
  const section=({items:'资料查询',quests:'冒险手册',local:'本服'})[key]
  if(section)add($('menu'),'small',section)
  const b=buttons[key]=add($('menu'),'button','')
  b.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+path+'"/></svg>'+t(name)
  b.onclick=()=>{
    category=key;q.value='';src.value=key==='local'?'CasualRO':'';return render()
  }
}
add($('quick'),'button',en?'Earn Zeny':'赚钱攻略','chip').onclick=()=>{
  category='local';src.value='CasualRO';q.value='赚钱';return render()
}
for(const name of ['帝国圣卫军','圣水','毒药瓶','毕莱特','飞空艇坠落地']){
  add($('quick'),'button',name,'chip').onclick=()=>reset(t(name))
}
function related(dl,source,key,val){
  const group=({'掉落魔物':'mobs','掉落道具':'items','任务限定魔物':'mobs','任务限定掉落':'items','栖息地图':'maps','魔物编号':'mobs','商店编号':'shops'})[key]
  if(!group)return false
  const dd=add(dl,'dd','')
  for(const pair of val){
    const [id,rate]=Array.isArray(pair)?pair:[pair,null]
    const ref=byKey.get([source,group,id].join('/'))
    const title=ref?titles(ref):String(id)
    const link=add(dd,'a',title,'chip')
    if(rate!=null)add(link,'span',(group==='maps'?'× ':'')+rate)
    link.href='?'+new URLSearchParams({group,source,q:String(id)})
  }
  return true
}
// Retain source-specific records for lookup and filtering. Merge item IDs, monster IDs and map codes within each category.
function itemList(rows,sort){
  const seen=new Set(),items=[],positions=[],result=[]
  for(const row of rows){
    const id=row[3]
    if(!['items','mobs','maps'].includes(row[0])||!id){result.push(row);continue}
    const identity=row[0]+"/"+id
    if(seen.has(identity))continue
    seen.add(identity)
    const primary=src.value?row:byKey.get('rAthena/'+row[0]+'/'+id)||row
    positions.push(result.length)
    items.push(primary)
    result.push(primary)
  }
  if(sort){
    items.sort((a,b)=>Number(a[3])-Number(b[3]))
    positions.forEach((pos,i)=>{result[pos]=items[i]})
  }
  return result
}
function subtitle(row){
  if(row[0]==='local'&&row[5].来源)return row[5].来源.replace(/^DLC [0-9]+ · /,'')
  if(row[5].layer)return wikiLayers.subtitle(row)
  if(row[0]==='maps'){
    const data=row[5],mobs=data.魔物编号.length,npcs=data['NPC 与传送点'],shops=data.商店编号?.length
    return [!en&&row[3],mobs&&(en?mobs+' monster species':mobs+' 种魔物'),
      npcs&&(en?npcs+' NPCs and portals':npcs+' 个 NPC 与传送点'),shops&&(en?shops+' shops':shops+' 家商店')].filter(Boolean).join(' · ')
  }
  const parts=row[4].split(' · ').filter(x=>x&&x!==titles(row))
  return [...new Set(parts)].map(t).join(' · ')
}
function illustrate(parent,row,small){
 if(row[5].pokemon)return wikiLayers.portrait(parent,row,small)
 if(row[5].layer)return wikiLayers.picture(parent,row,small)
 const [group,,title,id,,fields,,english]=row
 const map=fields.地图
 if(group==='npcs'){
  const actor=globalThis.wikiArt?.actors?.[[map,...(fields.坐标||[]),english].join('|')]
  globalThis.wikiPicture?.(parent,'npc',actor,small)
 }else globalThis.wikiPicture?.(parent,group,id||title,small)
}
function show(row,button){
 for(const el of list.children)el.className='entry'
 if(button)button.className='entry selected'
 detail.replaceChildren()
 if(row[5].pokemon){wikiLayers.showEntry(row);detail.scrollTop=0;return}
 if(row[5].layer){wikiLayers.showMap(row,button);detail.scrollTop=0;return}
 const [group,source,title,id,hint,fields,url]=row
 const head=add(detail,'div','','profile')
 if(group!=='maps')illustrate(head,row,false)
 add(head,'span',source+'　/　'+t(groups[group][0]),'tag')
 add(head,'h2',titles(row))
 add(head,'p',[group!=='maps'&&id&&'#'+id,subtitle(row)].filter(Boolean).join(' · '),'muted')
 if(group==='maps')illustrate(detail,row,false)
 if(group==='items'&&source==='rAthena')globalThis.wikiItems?.show(detail,id,fields.类型,en)
 const sets=new Map(),links=[]
 for(const [key,val] of Object.entries(fields)){
  if(key==='mapAliases'||key==='NPC 与传送点')continue
  if(key==='ingredients'&&!en||key==='材料'&&en&&fields.ingredients)continue
  if(val==null||val===''||Array.isArray(val)&&!val.length)continue
  if(['掉落魔物','掉落道具','任务限定魔物','任务限定掉落','栖息地图','魔物编号','商店编号'].includes(key)){links.push([key,val]);continue}
  const section=['基础经验','职业经验'].includes(key)?(en?'Experience':'经验奖励'):
    ['攻击','防御','生命值'].includes(key)?(en?'Combat stats':'战斗属性'):
    ['买价','卖价'].includes(key)?(en?'NPC prices · Zeny':'NPC 价格 · Zeny'):
    ['步骤','材料','ingredients','目标','脚本'].includes(key)?(en?'Details':'详细资料'):(en?'Overview':'基本信息')
  if(!sets.has(section))sets.set(section,[])
  sets.get(section).push([key,val])
 }
 const fmt=v=>v!=null&&typeof v==='object'?Object.entries(v).map(([k,x])=>k+' '+fmt(x)).join(' · '):t(String(v))
 for(const [section,entries] of sets){
  add(detail,'h3',section,'sectionTitle')
  const dl=add(detail,'dl','','facts')
  for(const [key,val] of entries){
   const cell=add(dl,'div','')
   add(cell,'dt',key==='ingredients'?'Ingredients':key==='重量'&&en?'Weight':key)
   if(key==='地图'&&typeof val==='string'&&byKey.has(source+'/maps/'+val)){
     const location=byKey.get(source+'/maps/'+val)
     const link=add(add(cell,'dd',''),'a',en?val:titles(location)+' · '+val)
     link.href='?'+new URLSearchParams({group:'maps',source,q:val})
     continue
   }
   const display=key==='类型'&&!en?({Healing:'恢复道具',Usable:'消耗品',Etc:'材料及其他',Armor:'防具',Weapon:'武器',Ammo:'弹药',Card:'卡片',PetEgg:'宠物蛋',PetArmor:'宠物装备',Delayconsume:'延迟消耗品',DelayConsume:'延迟消耗品',ShadowGear:'影子装备',Shadowgear:'影子装备',Petegg:'宠物蛋',Petarmor:'宠物装备',Cash:'商城道具'}[val]||val):val
   add(cell,'dd',Array.isArray(val)?val.map(fmt).join(['步骤','材料','ingredients'].includes(key)?'\n':key==='坐标'?', ':' · '):fmt(display))
  }
 }
 if(group==='npcs')globalThis.wikiPicture?.(detail,'maps',fields.地图,false,fields.坐标)
 for(const [key,val] of links){
  add(detail,'h3',t(key)+' · '+val.length,'sectionTitle')
  related(add(detail,'dl','','linksBlock'),source,key,val.slice(0,6))
  if(val.length>6){
   const more=add(detail,'details','')
   add(more,'summary',(en?'Show more':'查看更多')+' ('+(val.length-6)+')')
   related(add(more,'dl','','linksBlock'),source,key,val.slice(6))
  }
 }
 const resources=add(detail,'div','','resources')
  if(group==='local'&&id==='0307'){
    for(const k of ['maps','mobs','items','npcs'])
      add(resources,'a',t(groups[k][0]),k==='maps'?'primary':'').href='index.html?group='+k+'&world=pokemon'
  }
  if(group==='local'&&id!=='0307'){
    const maps=new Set(fields.步骤.map(s=>s.match(/ · ([a-z0-9_@]+) \(/)?.[1]).filter(Boolean))
    for(const code of maps)add(resources,'a',code+' →').href='index.html?group=maps&q='+encodeURIComponent(code)
  }
  if(group==='maps'&&fields['NPC 与传送点']){
    const link=add(resources,'a',en?'NPCs and portals →':'查看本图 NPC 和传送点 →','primary')
    link.href='?'+new URLSearchParams({group:'npcs',source,q:id,map:id})
  }
  if(group==='maps'){
    const other=source==='rAthena'?'iRO':'rAthena'
    if(byKey.has(other+'/maps/'+id)){
      const link=add(resources,'a',(en?'Compare ':'对照 ')+other+' →')
      link.href='?'+new URLSearchParams({group:'maps',source:other,q:id})
    }
  }
  if(url)add(resources,'a',url.startsWith('guides')?'阅读攻略 →':'查看关联资料 →','primary').href=url
  if(source==='rAthena')add(detail,'p','上游静态资料，实际开放情况以服务器为准。','muted')
  if(group==='items'||group==='mobs'){
    const key=group==='items'?'items':'monsters'
    if(source==='rAthena'&&byKey.has(['iRO',group,id].join('/')))
      add(resources,'a','对照 iRO 同编号 →','primary').href='lookup.html#'+key+'='+id
    add(resources,'a','查关联攻略').href='guides.html?q='+({items:'item:',mobs:'monster:'})[group]+id
  }
  if(group==='maps'&&button)globalThis.wikiAtlas?.locate(resources,id)
  detail.scrollTop=0
}
function page(){
  list.replaceChildren();detail.replaceChildren()
  for(const row of matches.slice(offset,offset+size)){
    const [key,s,title,id,hint]=row,b=add(list,'button','','entry')
    const both=!row[5].pokemon&&!row[5].layer&&['items','mobs','maps'].includes(key)&&!src.value&&byKey.has('rAthena/'+row[0]+'/'+id)&&byKey.has('iRO/'+key+'/'+id)
    illustrate(b,row,true)
    add(b,'b',titles(row));add(b,'span',both?'rAthena · iRO':s,'tag')
    add(b,'small',[t(groups[key][0]),key!=='maps'&&!(key==='npcs'&&row[5].pokemon)&&id&&'#'+id,subtitle(row)].filter(Boolean).join(' · '))
    b.onclick=()=>{show(row,b);if(matchMedia('(max-width:720px)').matches)detail.scrollIntoView({block:'start'})}
    if(list.children.length===1)show(row,b)
  }
  if(!matches.length){
    add(detail,'h3','没有匹配的记录')
    add(detail,'p','试试其他译名、编号或切换资料来源。')
    add(detail,'a','在攻略全文中搜索 →').href='guides.html?q='+encodeURIComponent(q.value)
  }
  $('page').textContent=(matches.length?offset/size+1:0)+' / '+Math.ceil(matches.length/size)
  $('prev').disabled=!offset;$('next').disabled=offset+size>=matches.length
}
async function render(){
  clearTimeout(timer)
  const term=q.value.trim().toLowerCase().replace(/^#/,'')
  const words=term.split(/\s+/)
  for(const [k,b] of Object.entries(buttons))b.className=k===category?'active':''
  const ticket=++generation
  const home=category==='all'&&!src.value&&!term
  const keys=category==='local'||(category==='all'&&src.value==='CasualRO')?['local','instances']:category==='all'?Object.keys(catalogue.files):[category]
  const required=new Set(keys)
  const usePokemon=globalThis.wikiLayers?.mode==='pokemon'&&['items','mobs','npcs'].includes(category)
  if(!home&&!usePokemon){
    if(keys.includes('items')||keys.includes('maps'))required.add('mobs')
    if(keys.includes('mobs'))required.add('items')
    if(keys.includes('mobs')||keys.includes('npcs'))required.add('maps')
    if(keys.includes('maps'))required.add('shops')
    $('count').textContent=t('正在加载…')
    try{await Promise.all([...required].map(fetchGroup))}
    catch{
      if(ticket===generation)$('count').textContent=t('资料文件加载失败，请确认 data/portal 目录完整。')
      return
    }
    if(ticket!==generation)return
  }
  if(globalThis.wikiLayers){
    try{await wikiLayers.prepare(category)}
    catch{if(ticket===generation)$('count').textContent=t('资料文件加载失败，请确认次元资料文件完整。');return}
    if(ticket!==generation)return
  }
  const layer=category==='maps'&&globalThis.wikiLayers?.data
  globalThis.wikiAtlas?.setLayer(layer)
  const pokemon=globalThis.wikiLayers?.entries(category)
  records=pokemon||(layer?[...layer.rows.values()]:home?catalogue.featured:keys.flatMap(k=>chunks[k]))
  if(!layer&&category==='maps')globalThis.wikiAtlas?.includeClientMaps(records)
  const exact=[],other=[]
  records.forEach(r=>{
    if(src.value&&src.value!==r[1])return
    if(!pokemon&&category==='npcs'&&term&&term===params.get('map')&&r[5].地图!==term)return
    const onMap=!pokemon&&r[0]==='npcs'?byKey.get(r[1]+'/maps/'+r[5].地图):null
    if(term&&!words.every(w=>terms.get(r).includes(w)||(onMap&&terms.get(onMap).includes(w))))return
    const hit=term?(r[2].toLowerCase()===term||r[7]?.toLowerCase()===term||r[3]===term||category==='npcs'&&onMap&&(onMap[2]===term||onMap[3]===term)):(!src.value&&category==='all'&&['帝国圣卫军转职','毒药瓶','飞空艇坠落地','圣水'].includes(r[2]))
    ;(hit?exact:other).push(r)
  })
  // Global search preserves exact hits across categories. The item list is always numeric.
  matches=(layer||pokemon)?exact.concat(other):itemList(exact.concat(other),['items','mobs'].includes(category))
  if(pokemon&&category==='items')matches=wikiLayers.filterEggs(matches)
  $('heading').textContent=home?(en?'Featured':'精选条目'):t(category==='all'?(term?'搜索结果':'全部资料'):groups[category][0])
  const total=home?catalogue.total:matches.length
  $('count').textContent=en?total.toLocaleString('en')+' entries':(home?'全站 ':'共 ')+total.toLocaleString('zh-CN')+' 条'
  offset=0;page()
  globalThis.wikiAtlas?.sync(category==='maps',term)
}
$('clear').onclick=()=>{
  if(!['items','mobs','npcs','maps','local'].includes(category))return reset()
  globalThis.wikiLayers?.clearFilter()
  q.value='';src.value=category==='local'?'CasualRO':'';render()
}
$('next').onclick=()=>{offset+=size;page()}
$('prev').onclick=()=>{offset-=size;page()}
q.oninput=()=>{clearTimeout(timer);timer=setTimeout(render,120)}
src.onchange=()=>{if(category==='local'&&src.value!=='CasualRO')category='all';render()}
q.value=params.get('q')||''
src.value=category==='local'?'CasualRO':params.get('source')||''
render()
