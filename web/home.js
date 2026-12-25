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
const terms=records.map(([k,s,title,id,hint,d])=>[title,id,hint,d.地图,d.入口,d.坐标,d.材料,d.步骤,d.魔物编号,d.栖息地图,d.起点&&JSON.stringify(d.起点)].join(' ').toLowerCase())
function add(parent,tag,text,cls=''){
  const el=document.createElement(tag)
  el.className=cls
  el.textContent=text
  parent.append(el)
  return el
}
function reset(term=''){
  category='all';src.value='';q.value=term;render()
}
const buttons={}
for(const [key,[name,path]] of Object.entries(groups)){
  const section=({items:'资料查询',quests:'冒险手册',local:'本服'})[key]
  if(section)add($('menu'),'small',section)
  const b=buttons[key]=add($('menu'),'button','')
  b.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+path+'"/></svg>'+name
  b.onclick=()=>{
    category=key;q.value='';src.value=key==='local'?'CasualRO':'';render()
  }
}
for(const name of ['帝国圣卫军','圣水','毒药瓶','木乃伊犬','飞空艇坠落地']){
  add($('quick'),'button',name,'chip').onclick=()=>reset(name)
}
const byKey=new Map(records.filter(r=>r[3]||r[0]==='maps').map(r=>[[r[1],r[0],r[3]||r[2]].join('/'),r]))
function related(dl,source,key,val){
  const group=({'掉落魔物':'mobs','掉落道具':'items','栖息地图':'maps','魔物编号':'mobs'})[key]
  if(!group)return false
  const dd=add(dl,'dd','')
  for(const pair of val){
    const [id,rate]=Array.isArray(pair)?pair:[pair,null]
    const ref=byKey.get([source,group,id].join('/'))
    const title=ref?ref[2]:String(id)
    const label=title+(rate==null?'':group==='maps'?' × '+rate:' · '+rate)
    if(!ref){add(dd,'span',label+' ');continue}
    const link=add(dd,'a',label,'chip')
    link.href='?'+new URLSearchParams({group,source,q:String(id)})
  }
  return true
}
function show(row,button){
  for(const el of list.children)el.className='entry'
  button.className='entry selected'
  detail.replaceChildren()
  const [group,source,title,id,hint,fields,url]=row
  add(detail,'span',source+'　/　'+groups[group][0],'tag')
  add(detail,'h2',title)
  add(detail,'p',[id&&'#'+id,hint!==title&&hint].filter(Boolean).join(' · '),'muted')
  const dl=add(detail,'dl','')
  for(const [key,val] of Object.entries(fields)){
    if(val==null||val===''||Array.isArray(val)&&!val.length)continue
    add(dl,'dt',key)
    if(related(dl,source,key,val))continue
    const fmt=v=>typeof v==='object'?Object.entries(v).map(([k,x])=>k+' '+fmt(x)).join(' · '):String(v)
    add(dl,'dd',Array.isArray(val)?val.map(fmt).join(['步骤','材料'].includes(key)?'\n':' · '):fmt(val))
  }
  if(url)add(detail,'a',url.startsWith('guides')?'阅读攻略 →':'查看关联资料 →','primary').href=url
  if(source==='rAthena')add(detail,'p','上游静态资料，实际开放情况以服务器为准。','muted')
  if(group==='items'||group==='mobs'){
    const key=group==='items'?'items':'monsters'
    if(source==='rAthena'&&records.some(r=>r[0]===group&&r[1]==='iRO'&&r[3]===id))
      add(detail,'a','对照 iRO 同编号 →','primary').href='lookup.html#'+key+'='+id
    add(detail,'a','查关联攻略').href='guides.html?q='+({items:'item:',mobs:'monster:'})[group]+id
  }
  detail.scrollTop=0
}
function page(){
  list.replaceChildren();detail.replaceChildren()
  for(const row of matches.slice(offset,offset+size)){
    const [key,s,title,id,hint]=row,b=add(list,'button','','entry')
    add(b,'b',title);add(b,'span',s,'tag')
    add(b,'small',[groups[key][0],id&&'#'+id,hint!==title&&hint].filter(Boolean).join(' · '))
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
function render(){
  clearTimeout(timer)
  const term=q.value.trim().toLowerCase().replace(/^#/,'')
  const words=term.split(/\s+/)
  for(const [k,b] of Object.entries(buttons))b.className=k===category?'active':''
  const exact=[],other=[]
  records.forEach((r,i)=>{
    if(category!=='all'&&(category==='local'?r[1]!=='CasualRO':r[0]!==category))return
    if(src.value&&src.value!==r[1]||term&&!words.every(w=>terms[i].includes(w)))return
    const hit=term?(r[2].toLowerCase()===term||r[3]===term):(!src.value&&category==='all'&&['帝国圣卫军转职','毒药瓶','飞空艇坠落地','圣水'].includes(r[2]))
    ;(hit?exact:other).push(r)
  })
  matches=exact.concat(other)
  $('heading').textContent=category==='all'?(term?'搜索结果':'全部资料'):groups[category][0]
  $('count').textContent='共 '+matches.length.toLocaleString('zh-CN')+' 条'
  offset=0;page()
}
$('clear').onclick=()=>reset()
$('next').onclick=()=>{offset+=size;page()}
$('prev').onclick=()=>{offset-=size;page()}
q.oninput=()=>{clearTimeout(timer);timer=setTimeout(render,120)}
src.onchange=()=>{if(category==='local'&&src.value!=='CasualRO')category='all';render()}
q.value=params.get('q')||''
src.value=params.get('source')||''
render()
