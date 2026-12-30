'use strict'
// Own rows for each layer: never fall back to Midgard NPCs or monsters.
globalThis.wikiLayers=(()=>{
  const zh=(a,b)=>locale.en?b:a
  const control=document.getElementById('mapLayers')
  const modes={ro:zh('原世界','Midgard'),pokemon:zh('宝可梦世界','Pokémon World'),custom:zh('自定义地图','Custom maps')}
  const query=new URLSearchParams(location.search)
  let mode=Object.hasOwn(modes,query.get('world'))?query.get('world'):'ro'
  const layers={}, keys={}
  const pending={}, groupsCache={}
  const types={bug:'虫',ground:'地面',steel:'钢',dragon:'龙',normal:'一般',rock:'岩石',ghost:'幽灵',water:'水',
    psychic:'超能力',ice:'冰',poison:'毒',flying:'飞行',electric:'电',dark:'恶',fighting:'格斗',fairy:'妖精',grass:'草',fire:'火'}
  const kinds={'普通':'Normal','小首领':'Mini-boss','闪光小首领':'Shiny rotation','MVP':'MVP','闪光MVP':'Shiny MVP'}
  const range=r=>r.levels?'Lv. '+[...new Set(r.levels)].join('–'):zh('城镇','Town')
  const categoryName=k=>zh(k,kinds[k])
  function load(file='dimensions'){
    if(!pending[file])pending[file]=new Promise((resolve,reject)=>{
      const script=document.createElement('script')
      script.src='data/'+file+'.js'
      script.onload=()=>resolve()
      script.onerror=()=>{delete pending[file];reject(Error(script.src))}
      document.head.append(script)
    })
    return pending[file]
  }
  let eggFilter
  function controls(){
    eggFilter=add(src.parentElement,'select','')
    eggFilter.id='eggFilter'
    eggFilter.setAttribute('aria-label',zh('宝可梦道具筛选','Pokémon item filter'))
    for(const [id,label] of [['',zh('全部道具','All items')],['all',zh('精灵蛋 · 全部形态','Eggs · All forms')],['species',zh('精灵蛋 · 每种一颗','Eggs · By species')]]){
      add(eggFilter,'option',label).value=id
    }
    if(['all','species'].includes(query.get('eggs')))eggFilter.value=query.get('eggs')
    eggFilter.onchange=()=>render()
    for(const [id,text] of Object.entries(modes)){
      const button=add(control,'button',text)
      keys[id]=button
      button.dataset.world=id
      button.onclick=()=>{
        if(mode===id)return
        mode=id
        q.value='';src.value=''
        return render()
      }
    }
  }
  function build(){
    const catalog=wikiDimensions[mode],rows=new Map()
    for(const [id,r] of Object.entries(catalog)){
      const base=byKey.get('rAthena/maps/'+id)||byKey.get('iRO/maps/'+id)
      const original=mode==='pokemon'&&id!=='prontera'?base:null
      const title=original?.[2]||r.name
      const english=r.art==='prontera2'||id==='prontera2'?'Wafu Capital':original?.[7]||id
      const aliases=[r.name,r.art,...(original?.[5].mapAliases||[]),...(r.npcs||[]).map(n=>n[0])]
      for(const [key] of r.spawns||[]){
        const m=wikiDimensions.species[key]
        aliases.push(m.name,key,m.kind,m.types,categoryName(m.kind))
      }
      const entry=['maps','CasualRO',title,id,'',{layer:mode,record:r,mapAliases:aliases},'',english]
      terms.set(entry,[title,english,id,...aliases].join(' ').toLowerCase())
      rows.set(id,entry)
    }
    const regions=wikiWorld.regions.map(r=>({...r,cells:r.cells.map(c=>({
      ...c,maps:c.maps.filter(m=>rows.has(m.id)).map(m=>({...m,level:range(catalog[m.id])}))
    })).filter(c=>c.maps.length)})).filter(r=>r.cells.length)
    return {rows,regions}
  }
  const searchable=group=>['items','mobs','npcs'].includes(group)
  async function prepare(group){
    const isMaps=group==='maps'
    control.hidden=!isMaps&&!searchable(group)
    if(!keys.ro)controls()
    keys.custom.hidden=!isMaps
    if(!isMaps&&mode==='custom')mode='ro'
    const active=!control.hidden&&mode!=='ro'
    eggFilter.hidden=group!=='items'||mode!=='pokemon'
    src.hidden=active
    if(control.hidden)return
    for(const [id,b] of Object.entries(keys))b.setAttribute('aria-pressed',String(id===mode))
    if(active){
      src.value=''
      if(!isMaps)return Promise.all([load('pokemon'),load('pokemon_art'),load('pokemon_eggs'),load()])
      const target=mode
      if(!layers[target]){
        await load()
        if(target===mode)layers[mode]=build()
      }
    }
  }
  function picture(parent,row,small,point){
    const {layer,record:r}=row[5]
    const art=layer==='custom'?row[3]:r.art
    wikiPicture(parent,'maps',art||row[3],small,point,{size:r.size,customArt:!!art})
  }
  function subtitle(row){
    const {layer,record:r}=row[5]
    return [r.art||row[3],layer==='custom'?r.size.join(' × '):range(r)].join(' · ')
  }
  function time(sec){
    return sec%60?sec+zh(' 秒',' s'):sec/60+zh(' 分钟',' min')
  }
  function population(r){
    for(const k of Object.keys(kinds)){
      const rows=r.spawns.filter(a=>wikiDimensions.species[a[0]].kind===k)
      if(!rows.length)continue
      const rotate=k==='闪光小首领'
      const total=rows.reduce((n,a)=>n+a[2],0)
      add(detail,'h3',categoryName(k)+' · '+(rotate?zh(rows.length+' 种候选，最多 1 只','1 of '+rows.length):zh(total+' 只',String(total))),'sectionTitle')
      for(const [key,lv,count,delay,spread] of rows){
        const m=wikiDimensions.species[key]
        const block=add(detail,'details','','pokeSpawn')
        const line=add(block,'summary','')
        dexPicture(line,'mobs',key,true)
        add(line,'b',m.name)
        add(line,'span','Lv. '+lv+(!rotate?' × '+count:''),'pokeLv')
        const type=m.types.split('/').map(t=>zh(types[t]||t,t)).join(' / ')
        add(block,'p',['#'+key,type,m.catchable?zh('可捕捉','Catchable'):zh('不可捕捉','Not catchable')].join(' · '))
        add(block,'a',zh('查看掉落与进化 →','Drops and evolution →'),'atlasLocate').href=href('mobs',key)
        add(block,'p',zh('刷新间隔 ','Respawn ')+time(delay)+(spread?' – '+time(delay+spread):''))
      }
    }
    add(detail,'p',zh('按 DLC 0307 脚本显示出生等级和配置数量。闪光小首领轮换，MVP 独立刷新。','Configured levels and counts, not live sightings. Shiny mini-bosses rotate. MVPs spawn independently.'),'muted')
  }
  function showMap(row,button){
    const {layer,record:r}=row[5]
    const head=add(detail,'div','','profile')
    add(head,'span',layer==='pokemon'?modes.pokemon+' · DLC 0307':modes.custom+' · GRF','tag')
    add(head,'h2',titles(row))
    add(head,'p',subtitle(row),'muted')
    const wrap=add(detail,'div','')
    picture(wrap,row,false)
    if(layer==='custom'){
      add(detail,'p',zh('图档来源为 data_maps_custom.grf。是否开放以服务器配置为准。','Artwork from data_maps_custom.grf. Availability depends on the server.'),'muted')
      if(row[3]==='prontera2')add(detail,'button',zh('查看宝可梦次元首都','Open Pokémon capital'),'atlasLocate').onclick=async()=>{
        await keys.pokemon.onclick()
        if(mode==='pokemon'&&layers.pokemon)wikiAtlas.open('prontera')
      }
      return
    }
    if(r.town){
      add(detail,'h3',zh('次元服务','Services'),'sectionTitle')
      for(const [title,x,y] of r.npcs){
        const name=zh(title,({'异空间引路人':'Dimension gate','次元向导':'Travel guide','宝可梦补给员':'Supplies'})[title]||title)
        if(wrap.querySelector('.missingArt')){
          add(detail,'p',name+' · '+x+', '+y)
          continue
        }
        const b=add(detail,'button',name+' · '+x+', '+y,'atlasLocate')
        b.onclick=()=>{wrap.replaceChildren();picture(wrap,row,false,[x,y])}
      }
      add(detail,'a',zh('查看本城 NPC 与商品 →','Services and stock →'),'pokeServices').href=href('npcs',row[3])
      add(detail,'p',zh('向导落点','Arrival')+' ('+r.landing.join(', ')+')','muted')
      add(detail,'p',zh('从原世界普隆德拉（154，185）进入。找次元向导可免费传送，找异空间引路人返回原世界。城镇不刷新野生宝可梦。',
        'Enter via Prontera (154, 185). Use the travel guide for free travel and the dimension gate to return. No wild spawns in town.'))
    }else population(r)
    if(button)wikiAtlas.locate(detail,row[3])
  }
  const href=(group,id)=>'index.html?'+new URLSearchParams(group==='base'?
    {group:'items',source:'rAthena',q:id}:{group,world:'pokemon',q:id})
  const actors={gate:435,guide:621,supplies:840}
  // Distinguish artwork within a species without changing its colour, rarity or event.
  let variants
  function variantLabel(id){
    if(!variants){
      variants=new Map()
      const groups=new Map()
      for(const [mob,dex,shape] of Object.values(wikiPokemonEggs)){
        const record=wikiPokemon.mobs[mob]
        if(!record)continue
        const key=[dex,record.festival||'',record.name].join('|')
        if(!groups.has(key))groups.set(key,[])
        groups.get(key).push([mob,shape])
      }
      for(const forms of groups.values()){
        const ordinary=forms.filter(([,shape])=>!shape.includes('_hd2024'))
        ordinary.sort(([a],[b])=>Number(a)-Number(b))
        for(const [mob,shape] of forms){
          if(shape.includes('_hd2024'))variants.set(mob,zh('高清版','HD'))
          else if(ordinary.length>1){
            const letter=String.fromCharCode(65+ordinary.findIndex(([key])=>key===mob))
            variants.set(mob,zh('造型 ','Style ')+letter)
          }else if(forms.length>1)variants.set(mob,zh('标准版','Standard'))
        }
      }
    }
    return variants.get(id)
  }
  function entries(group){
    if(mode!=='pokemon'||!searchable(group))return
    if(!groupsCache[group])groupsCache[group]=Object.entries(wikiPokemon[group]).map(([id,r])=>{
      const hint=group==='npcs'?[r.world?modes.pokemon:modes.ro,r.location,r.map,r.coords.join(', ')]:
        group==='mobs'?[categoryName(r.kind),r.types.split('/').map(k=>zh(types[k]||k,k)).join(' / '),r.catchable?zh('可捕捉','Catchable'):zh('不可捕捉','Not catchable')]:[r.kind]
      if(r.festival)hint.unshift(zh(r.festival,r.festival.split('怀')[0]+' Festival')+' · '+zh('每年 '+r.annual+' 起连续 '+r.durationDays+' 天',r.durationDays+' days from '+r.annual+' each year'))
      const egg=group==='items'&&wikiPokemonEggs[id]
      const variant=group==='mobs'?variantLabel(id):egg&&variantLabel(egg[0])
      if(variant)hint.unshift(variant)
      if(egg)hint.push(zh('全国','Dex')+' #'+String(egg[1]).padStart(4,'0'),zh('魔物','Mob')+' #'+egg[0])
      if(r.card)hint.push(r.card.slot,zh('全国','Dex')+' #'+String(r.card.dex).padStart(4,'0'),r.card.theme)
      const english=group==='npcs'?({gate:'Dimension gate',guide:'Travel guide',supplies:'Supplies'})[id.split('-')[0]]:r.alias
      const row=[group,'CasualRO',r.name,id,hint.join(' · '),{pokemon:r},'',english]
      const maps=r.links.filter(l=>['栖息地','活动地点'].includes(l[0])).map(l=>l[2]+' '+wikiPokemon.maps[l[2]].name)
      const aliases=egg?['精灵蛋','egg',egg[2],wikiPokemon.mobs[egg[0]].name]:[]
      if(r.card)aliases.push(r.name.replace(/[\[\]]/g,''),...r.card.effects)
      if(r.description)aliases.push(...r.description)
      terms.set(row,[id,r.name,r.alias,r.types,english,...hint,...maps,...aliases].join(' ').toLowerCase())
      return row
    })
    return groupsCache[group]
  }
  function filterEggs(rows){
    if(!eggFilter||eggFilter.hidden||!eggFilter.value)return rows
    const seen=new Set()
    return rows.filter(row=>{
      const egg=wikiPokemonEggs[row[3]]
      if(!egg||eggFilter.value==='species'&&seen.has(egg[1]))return false
      seen.add(egg[1])
      return true
    })
  }
  function dexPicture(parent,group,key,small){
    if(group==='npcs')return wikiPicture(parent,'npc',actors[key.split('-')[0]],small)
    if(group==='base')return wikiPicture(parent,'items',key,small)
    const item=group==='items',ref=item?wikiPokemonArt[key]:key
    if(item&&ref<0)return wikiPicture(parent,'items',-ref,small)
    const folder=item?(small?'item':'collection'):group
    const frame=add(parent,'span','','illustration '+(small?'thumb':group==='cards'?'pokeCard':'portrait'))
    const im=add(frame,'img','',group==='mobs'?'pokeSprite':'')
    im.alt=''
    im.onerror=()=>{frame.replaceChildren();frame.classList.add('missingArt')}
    im.src='assets/wiki/pokemon/'+folder+'/'+ref+'.webp'
    return frame
  }
  function portrait(parent,row,small){
    dexPicture(parent,row[0],row[3],small)
  }
  function showEntry(row){
    const [group,,,id,hint,{pokemon:r}]=row
    const head=add(detail,'div','','profile')
    portrait(head,row,false)
    add(head,'span',(r.world===0?modes.ro:modes.pokemon)+' · DLC 0307','tag')
    add(head,'h2',titles(row))
    add(head,'p',(group==='npcs'?'':'#'+id+' · ')+hint,'muted')
    if(r.description){
      const info=add(detail,'section','','pokeEffects')
      const heading=add(info,'h3',zh('道具说明','Item description'))
      if(r.properties.Weight!=null)add(heading,'small',zh('重量 ','Weight ')+r.properties.Weight/10)
      for(const line of r.description)add(info,'p',line)
      add(info,'small',zh('本服配置与客户端说明','Server data and Chinese client'))
    }
    if(group==='items'&&r.kind==='卡片'){
      if(r.card){
        const info=add(detail,'section','','pokeEffects')
        const heading=add(info,'h3',zh('卡片效果','Card effects'))
        add(heading,'small',zh('重量 ','Weight ')+r.properties.Weight/10)
        const effects=add(info,'ul','')
        for(const line of r.card.effects)add(effects,'li',line)
        add(info,'small',zh('本服装备效果 · 已核对客户端说明','Server effects · checked against the Chinese client'))
      }
      const art=dexPicture(detail,'cards',id,false)
      art.querySelector('img').alt=titles(row)
    }
    if(r.stats){
      const s=r.stats
      add(detail,'h3',zh('数据库基准 · 地图等级见栖息地','Base stats · see habitat for spawn level'),'sectionTitle')
      add(detail,'p','Lv. '+s.Level+' · HP '+s.Hp+' · DEF '+s.Defense+' · MDEF '+s.MagicDefense)
      add(detail,'p','Base EXP '+s.BaseExp+' · Job EXP '+s.JobExp,'muted')
    }
    if(group==='npcs'){
      add(detail,'p',r.kind)
      if(r.world)picture(detail,['maps','',r.location,r.map,'',{layer:'pokemon',record:wikiDimensions.pokemon[r.map]}],false,r.coords)
      else wikiPicture(detail,'maps',r.map,false,r.coords)
    }
    const buckets=new Map()
    for(const [rel,g,key,note] of r.links){
      if(!buckets.has(rel))buckets.set(rel,[])
      buckets.get(rel).push([g,key,note])
    }
    for(const [rel,links] of buckets){
      add(detail,'h3',rel+' · '+links.length,'sectionTitle')
      const box=add(detail,'div','','pokeLinks')
      let start=0
      function more(){
        const end=Math.min(start+12,links.length)
        for(const [g,key,note] of links.slice(start,end)){
          const record=wikiPokemon[g][key]
          const label=zh(record.name,record.alias||record.name)
          const a=add(box,'a','','chip')
          if(rel==='宠物蛋'&&g==='items')dexPicture(a,g,key,false).classList.add('eggPreview')
          else if(g!=='maps')dexPicture(a,g,key,true)
          const text=add(a,'span',label+(g==='maps'?' · '+key:''),'pokeName')
          if(note)add(text,'span',' · '+note)
          if(rel==='孵化')a.classList.add('pokeHatch')
          a.href=href(g,key)
        }
        start=end
        if(start<links.length){
          const b=add(box,'button',zh('查看更多','Show more')+' ('+(links.length-start)+')','atlasLocate')
          b.onclick=()=>{b.remove();more()}
        }
      }
      more()
    }
    if(r.properties?.Script){
      const script=add(detail,'details','')
      add(script,'summary',zh('道具效果脚本','Item script'))
      add(script,'pre',r.properties.Script,'pokeCode')
    }
    const resources=add(detail,'div','','resources')
    add(resources,'a',zh('宝可梦世界入门 →','Getting started →'),'primary').href='index.html?group=local&q=0307'
    add(resources,'a',zh('查看次元地图','World map')).href=href('maps','')
  }
  return {prepare,filterEggs,clearFilter(){if(eggFilter)eggFilter.value=""},picture,subtitle,showMap,entries,portrait,showEntry,get mode(){return mode},get data(){return layers[mode]}}
})()
