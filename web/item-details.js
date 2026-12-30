'use strict'
globalThis.wikiItems=(()=>{
 const pages=new Map(),jobs=new Map()
 const rules=[
  ['NoTrade','玩家交易','Trade'],['NoDrop','丢弃','Drop'],['NoSell','卖给 NPC','Sell to NPC'],
  ['NoCart','手推车','Cart'],['NoStorage','个人仓库','Storage'],['NoGuildStorage','公会仓库','Guild storage'],
  ['NoMail','邮件','Mail'],['NoAuction','原生拍卖','Native auction']
 ]
 function load(n){
  if(!jobs.has(n)){
   const task=new Promise((resolve,reject)=>{
    const script=document.createElement('script')
    script.src='data/item-details/'+n+'.js'
    script.onload=()=>pages.has(n)?resolve(pages.get(n)):reject(Error(n))
    script.onerror=reject
    document.head.append(script)
   })
   jobs.set(n,task.catch(e=>{jobs.delete(n);throw e}))
  }
  return jobs.get(n)
 }
 function add(parent,tag,text='',cls=''){
  const el=document.createElement(tag)
  el.textContent=text
  el.className=cls
  parent.append(el)
  return el
 }
 function show(parent,id,type,en){
  const box=add(parent,'div','','itemInfo')
  load(Math.floor(Number(id)/500)).then(page=>{
   // A newly selected item gets its own box. Late responses cannot change it.
   const item=page[id]
   if(!item)return
   const {trade,desc,effect,state}=item
   const title=(cn,eg)=>add(box,'h3',en?eg:cn,'sectionTitle')
   const note=(cn,eg)=>add(box,'small',en?eg:cn,'itemHint')
   const labels=desc.filter(s=>!/^((道具)?重量|要求等级|装备等级|攻击力?|防御力?|武器等级|防具等级)\s*[:：]\s*(无|[\d.]+)$/.test(s))
   const stats=Object.entries(item.bonus||{}).map(([key,value])=>key.replace('%','')+' '+(value>=0?'+':'')+value+(key.endsWith('%')?'%':''))
   const server=item.server||[]
   if(labels.length||effect||stats.length||server.length){
    title('道具介绍', 'Description · Chinese client')
    const first=add(box,'div','','itemText')
    if(stats.length)add(first,'strong',stats.join(' · '))
    const normalize=s=>s.toUpperCase().replace(/MHP/g,'MAXHP').replace(/MSP/g,'MAXSP').replace(/[.。\s]/g,'')
    const lines=labels.filter(line=>!line.split(/[,，]/).every(t=>stats.some(stat=>normalize(t)===normalize(stat)))).map(s=>effect?s.replace(effect,'').trim():s).filter(Boolean)
    if(effect)add(first,'strong',effect)
    for(const text of server)add(first,'p',text)
    for(const text of lines.slice(0,3))add(first,'p',text)
    if(lines.length>3){
     const more=add(first,'details')
     add(more,'summary',en?'Full description':'展开完整说明')
     for(const text of lines.slice(3))add(more,'p',text)
    }
    if(stats.length)note('固定加成取自装备脚本，套装效果另计。','Fixed script bonuses only. Set effects are separate.')
    if(state==='manual'&&labels.length)note('客户端说明，复杂脚本效果待核对。','Client text. Script effects pending review.')
    if(!labels.length)note('来源为 rAthena 复兴版配置。','Source: rAthena Renewal.')
    if(state==='conflict')note('客户端同号道具名称不同，未引用其介绍。','Client item name differs. Client text omitted.')
   }else if(state==='conflict')note('客户端同号道具名称不同，暂不引用介绍。','Client item identity pending review.')
   else note('客户端暂无可用介绍。','No client description available.')
   if(item.cooldown>0)note('使用冷却 '+item.cooldown/1000+' 秒','Cooldown '+item.cooldown/1000+' s')
   if(item.use.includes('NoConsume'))note('使用后不消耗。','Not consumed on use.')
   if(['Armor','Weapon','ShadowGear','Shadowgear'].includes(type))
    note('卡槽 '+item.slots+'　'+(item.refine?'可精炼':'不可精炼')+(item.max?'　最高装备等级 '+item.max:''),'Slots '+item.slots+' · '+(item.refine?'Refinable':'Not refinable')+(item.max?' · Max level '+item.max:''))
   title('交易与存放','Trade and storage')
   const grid=add(box,'div','','tradeRules')
   for(const [key,zh,english] of rules){
    const blocked=trade.includes(key)
    const spouse=blocked&&key==='NoTrade'&&trade.includes('TradePartner')
    const rule=add(grid,'span',en?english:zh,blocked?'blocked':'allowed')
    add(rule,'b',spouse?(en?'Spouse only':'仅配偶'):blocked?(en?'No':'禁止'):(en?'Yes':'允许'))
   }
   note('按 rAthena 复兴版普通未绑定道具判断。绑定、插卡、租赁及本服市场另有规则。','Renewal defaults for unbound items. Cards, rentals, binding and custom markets may add restrictions.')
  }).catch(()=>add(box,'p',en?'Item details unavailable.':'未能加载道具详情，请检查离线数据文件。'))
 }
 return {register:(n,page)=>pages.set(n,page),show}
})()
