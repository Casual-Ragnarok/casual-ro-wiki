'use strict'
// The client draws fields in sheet coordinates and stacks multiple destinations
// at a single entrance. Keep the index by map code independent of UI language.
if(globalThis.wikiWorld)globalThis.wikiAtlas=(()=>{
  let regions=wikiWorld.regions,layer
  const locations=new Map(), clientRows=new Map()
  function setLayer(next){
    if(locations.size&&next===layer)return
    layer=next
    regions=layer?.regions||wikiWorld.regions
    region=null
    locations.clear()
    for(const r of regions)for(const cell of r.cells){
      for(const map of cell.maps)locations.set(map.id,{region:r,cell,map})
    }
    if(regionMenu)fillRegions()
  }
  function fillRegions(){
    regionMenu.replaceChildren()
    for(const r of regions)add(regionMenu,'option',regionName(r)).value=r.image
  }
  const label=(zh,english)=>locale.en?english:zh
  const regionName=r=>locale.en?r.en:r.name
  const rowFor=id=>layer?.rows.get(id)||byKey.get('rAthena/maps/'+id)||byKey.get('iRO/maps/'+id)||clientRows.get(id)
  function includeClientMaps(rows){
    for(const [id,{map}] of locations){
      if(byKey.has('rAthena/maps/'+id)||byKey.has('iRO/maps/'+id))continue
      if(!clientRows.has(id)){
        const row=['maps',label('客户端','Client'),map.name,id,'',{魔物编号:[]},'',id]
        clientRows.set(id,row)
        indexRows([row])
      }
      rows.push(clientRows.get(id))
    }
  }

  const atlas=document.getElementById('atlas'), mode=document.getElementById('mapMode')
  let region, selected, currentCell, activeButton, scale=1
  let regionMenu, areaMenu, viewport, sheet, caption, zoomOut, zoomIn, fit, toggle, listing
  const pins=new Map()
  function destinationCount(cell){
    const n=cell.maps.length
    return cell.floors?label(n+' 层',n+' floors'):label(n+' 个区域',n+' areas')
  }
  function name(map){
    const title=titles(rowFor(map.id))
    const code=layer?.rows.get(map.id)?.[5].record.art||map.id
    return title===code?title:title+' · '+code
  }
  function createMenu(parent,title){
    const menu=add(parent,'select','')
    menu.setAttribute('aria-label',title)
    return menu
  }
  function setup(){
    toggle=add(mode,'button',label('地图浏览','Atlas'))
    listing=add(mode,'button',label('地图列表','List'))
    toggle.onclick=()=>open(detail.querySelector('.atlasLocate')?.dataset.map||
      selected||matches.find(r=>locations.has(r[3]))?.[3]||'prontera')
    listing.onclick=()=>{switchView(false);page()}
    const bar=add(atlas,'div','','atlasBar')
    regionMenu=createMenu(bar,label('切换地区','Select region'))
    fillRegions()
    regionMenu.onchange=()=>{
      const next=regions[regionMenu.selectedIndex]
      const maps=next.cells.flatMap(c=>c.maps)
      open((maps.find(m=>m.id==='prontera')||maps.find(m=>!m.level)||maps[0]).id)
    }
    zoomOut=add(bar,'button','−')
    fit=add(bar,'button','100%','atlasFit')
    zoomIn=add(bar,'button','+')
    zoomOut.title=label('缩小','Zoom out')
    zoomIn.title=label('放大','Zoom in')
    fit.title=label('显示全图','Fit map')
    for(const b of [zoomOut,zoomIn,fit])b.setAttribute('aria-label',b.title)
    zoomOut.onclick=()=>zoom(scale/1.5)
    zoomIn.onclick=()=>zoom(scale*1.5)
    fit.onclick=()=>zoom(1)
    viewport=add(atlas,'div','','atlasViewport')
    sheet=add(viewport,'div','','atlasSheet')
    enablePan()
    new ResizeObserver(layoutMarkers).observe(sheet)
    const foot=add(atlas,'div','','atlasFoot')
    areaMenu=createMenu(foot,label('本区域地图','Maps in this region'))
    areaMenu.onchange=()=>select(areaMenu.value,true)
    caption=add(foot,'span','','atlasCaption')
    add(atlas,'div',label('点击地图格查看详情 · ◆ 单一入口 · 数字表示楼层或区域数 · 放大后可拖动',
      'Select a cell · ◆ Single entrance · Numbers show floors or areas · Zoom to pan'),'atlasHint')
  }
  function enablePan(){
    let drag
    viewport.addEventListener('pointerdown',e=>{
      if(e.pointerType!=='mouse'||e.button!==0||scale===1)return
      drag={x:e.clientX,y:e.clientY,left:viewport.scrollLeft,top:viewport.scrollTop}
    })
    viewport.addEventListener('pointermove',e=>{
      if(!drag||!e.buttons)return
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y
      if(!drag.moved&&Math.hypot(dx,dy)<5)return
      drag.moved=true
      viewport.setPointerCapture(e.pointerId)
      viewport.scrollTo(drag.left-dx,drag.top-dy)
    })
    for(const event of ['pointerup','pointercancel','pointerleave'])
      viewport.addEventListener(event,()=>{drag=null})
  }
  function center(){
    const [x,y,w,h]=currentCell.box
    viewport.scrollTo(sheet.offsetWidth*(x+w/2)/region.width-viewport.clientWidth/2,
                      sheet.offsetHeight*(y+h/2)/region.height-viewport.clientHeight/2)
  }
  function zoom(value){
    scale=Math.min(5,Math.max(1,value))
    sheet.style.width=scale*100+'%'
    viewport.classList.toggle('zoomed',scale>1)
    fit.textContent=Math.round(scale*100)+'%'
    zoomOut.disabled=scale===1
    zoomIn.disabled=scale===5
    layoutMarkers()
    center()
  }
  // Keep a direct hit on each field centre, even where the client puts a
  // dungeon entrance over it. Move only the marker, in display pixels.
  function layoutMarkers(){
    if(atlas.hidden||!region)return
    const width=sheet.clientWidth,height=sheet.clientHeight
    const occupied=[]
    const markers=[]
    for(const [cell,pin] of pins){
      const [x,y,w,h]=cell.box
      const cx=(x+w/2)*width/region.width,cy=(y+h/2)*height/region.height
      if(cell.marker)markers.push({pin,cx,cy})
      else occupied.push([cx,cy,3])
    }
    for(const marker of markers)marker.radius=marker.pin.offsetWidth/2
    for(const {pin,cx,cy,radius} of markers){
      let x=cx,y=cy
      for(let i=0;i<500;i++){
        const angle=i*2.4,dist=2*Math.sqrt(i)
        x=Math.min(width-radius,Math.max(radius,cx+Math.cos(angle)*dist))
        y=Math.min(height-radius,Math.max(radius,cy+Math.sin(angle)*dist))
        if(occupied.every(([a,b,r])=>Math.hypot(x-a,y-b)>=radius+r))break
      }
      occupied.push([x,y,radius+1])
      pin.style.left=x+'px'
      pin.style.top=y+'px'
    }
  }
  function draw(){
    regionMenu.value=region.image
    pins.clear()
    areaMenu.replaceChildren()
    sheet.replaceChildren()
    sheet.style.aspectRatio=viewport.style.aspectRatio=region.width+'/'+region.height
    const bg=add(sheet,'img','')
    bg.alt=regionName(region)
    bg.draggable=false
    bg.src='assets/wiki/world/'+region.image
    const tip=add(sheet,'span','','atlasTip')
    tip.hidden=true
    for(const cell of region.cells){
      // A label-only overlay (e.g. Prontera market) belongs to its containing
      // field. Never cover the city button with an unresolvable destination.
      if(!cell.maps.length)continue
      const first=cell.maps[0]
      const [x,y,w,h]=cell.box
      const pin=add(sheet,'button','','atlasArea'+(cell.marker?' entrance':''))
      pins.set(cell,pin)
      pin.dataset.map=first.id
      Object.assign(pin.style,{
        left:(x+w/2)*100/region.width+'%',top:(y+h/2)*100/region.height+'%',
        width:w*100/region.width+'%',height:h*100/region.height+'%'
      })
      const title=cell.heading?label(...cell.heading)+' · '+destinationCount(cell):name(first)
      if(cell.heading){
        pin.classList.add('multiple')
        pin.textContent=cell.maps.length
      }
      pin.setAttribute('aria-label',title)
      pin.onmouseenter=pin.onfocus=()=>{
        caption.textContent=title
        tip.textContent=title
        tip.hidden=false
        const cx=pin.offsetLeft+pin.offsetWidth/2
        const left=Math.min(viewport.scrollLeft+viewport.clientWidth-tip.offsetWidth-4,cx-tip.offsetWidth/2)
        tip.style.left=Math.max(viewport.scrollLeft+4,left)+'px'
        tip.style.top=(pin.offsetTop-viewport.scrollTop<tip.offsetHeight+9?
          pin.offsetTop+pin.offsetHeight+6:pin.offsetTop-tip.offsetHeight-6)+'px'
      }
      pin.onmouseleave=pin.onblur=()=>{caption.textContent=summary();tip.hidden=true}
      pin.onclick=()=>select(first.id,false,true)
      for(const map of cell.maps){
        const text=map.short?label(...cell.heading)+' · '+label(...map.short)+' · '+map.id:name(map)
        add(areaMenu,'option',text).value=map.id
      }
    }
  }
  function summary(){
    const {map}=locations.get(selected)
    if(layer)return map.level
    return map.level?label('客户端标注等级 ','Client level ')+map.level:
      label('本区 ','Region · ')+areaMenu.options.length+label(' 张地图',' maps')
  }
  function npcLocator(id,row){
    const picture=detail.querySelector('.mapView')
    if(!picture||!row[5]['NPC 与传送点']||globalThis.wikiArt?.maps[id]?.length!==2)return
    const panel=add(detail,'details','','atlasNPC')
    picture.after(panel)
    add(panel,'summary',label('在小地图定位 NPC 和传送点','Locate NPCs and portals'))
    panel.ontoggle=async()=>{
      if(!panel.isConnected)return
      const clear=()=>detail.querySelector('.mapView i')?.remove()
      if(!panel.open){clear();return}
      if(panel.querySelector('select')){panel.querySelector('select').onchange();return}
      panel.querySelector('p')?.remove()
      const status=add(panel,'p',label('正在加载…','Loading…'),'muted')
      try{await fetchGroup('npcs')}catch{
        status.textContent=label('NPC 资料加载失败，请检查本地资料文件。','Could not load the local NPC data.')
        return
      }
      if(!panel.isConnected||!panel.open||!status.isConnected)return
      const choices=chunks.npcs.filter(n=>n[1]===row[1]&&n[5].地图===id&&n[5].坐标?.length===2)
      if(!choices.length){status.textContent=label('暂无坐标','No coordinates');return}
      status.remove()
      const menu=createMenu(panel,label('定位 NPC 或传送点','Choose an NPC or portal'))
      choices.forEach((n,i)=>{add(menu,'option',titles(n)+' · '+n[5].坐标.join(', ')).value=String(i)})
      menu.onchange=()=>{
        const old=detail.querySelector('.mapView')
        const holder=document.createElement('div')
        wikiPicture(holder,'maps',id,false,choices[menu.selectedIndex][5].坐标)
        old.replaceWith(holder.firstChild)
      }
      menu.onchange()
    }
  }
  function floorPicker(cell,id){
    const panel=add(detail,'div','','atlasFloors')
    const header=add(panel,'div','','floorHeader')
    add(header,'strong',label(...cell.heading))
    add(header,'span',destinationCount(cell),'muted')
    const choices=add(panel,'div','','floorChoices')
    choices.setAttribute('role','group')
    choices.setAttribute('aria-label',label('切换楼层或区域','Select floor or area'))
    for(const map of cell.maps){
      const b=add(choices,'button','','floorChoice')
      b.dataset.map=map.id
      const short=label(...map.short)
      b.title=name(map)
      b.setAttribute('aria-label',[short,map.id,map.level&&label('客户端标注等级 ','Client level ')+map.level].filter(Boolean).join(' · '))
      if(map.id===id)b.setAttribute('aria-current','true')
      if(layer)wikiLayers.picture(b,rowFor(map.id),true)
      else wikiPicture(b,'maps',map.id,true)
      const text=add(b,'span','')
      add(text,'b',short)
      if(map.level)add(text,'small',layer?map.level:'Lv. '+map.level)
      b.onclick=()=>{
        if(map.id===id)return
        const keyboard=document.activeElement===b
        select(map.id)
        if(keyboard)detail.querySelector('.floorChoice[aria-current]').focus({preventScroll:true})
      }
    }
    detail.prepend(panel)
  }
  function select(id,recenter=false,jump=false){
    const {cell}=locations.get(id)
    sheet.querySelector('.atlasTip').hidden=true
    currentCell=cell
    selected=id
    areaMenu.value=id
    activeButton?.removeAttribute('aria-current')
    activeButton=pins.get(cell)
    activeButton.setAttribute('aria-current','true')
    caption.textContent=summary()
    if(recenter)center()
    const row=rowFor(id)
    show(row)
    if(!layer)npcLocator(id,row)
    if(cell.heading)floorPicker(cell,id)
    const [x,y,w,h]=cell.box
    for(const note of region.cells.filter(c=>!c.maps.length)){
      const [u,v]=note.box
      if(u>=x&&u<x+w&&v>=y&&v<y+h)
        add(detail,'p',label('客户端在此标注「'+note.label+'」，未提供独立地图代码。',
          'Prontera Market is marked here without a separate map code.'),'muted')
    }
    if(!layer&&clientRows.has(id))add(detail,'p',label('仅有客户端地图资料，尚无对应的魔物和 NPC 记录。','Client map only. Monster and NPC data are unavailable.'),'muted')
    if(jump&&matchMedia('(max-width:720px)').matches)detail.scrollIntoView({block:'start'})
  }
  function switchView(on){
    document.body.classList.toggle('atlasOpen',on)
    atlas.hidden=!on
    $('results').hidden=on
    toggle.setAttribute('aria-pressed',String(on))
    listing.setAttribute('aria-pressed',String(!on))
  }
  function open(id){
    if(q.value.trim()||src.value){
      selected=id
      q.value='';src.value=''
      return render()
    }
    const next=locations.get(id).region
    const changed=next!==region
    switchView(true)
    if(changed){region=next;draw()}
    select(id,true)
    if(changed)zoom(1)
    else layoutMarkers()
  }
  function sync(isMaps,term){
    mode.hidden=!isMaps||!regions.length
    document.body.classList.toggle('mapsPage',isMaps)
    if(!isMaps&&!toggle)return
    if(!toggle)setup()
    if(!isMaps||!regions.length||term||src.value)return switchView(false)
    if(!locations.has(selected))selected='prontera'
    open(selected||'prontera')
  }
  function locate(parent,id){
    if(category!=='maps'||!locations.has(id))return
    const button=add(parent,'button',label('在世界地图定位','Show on atlas'),'atlasLocate')
    button.dataset.map=id
    button.onclick=async()=>{await open(id);atlas.scrollIntoView({block:'nearest'})}
  }
  return {sync,locate,includeClientMaps,setLayer,open}
})()
