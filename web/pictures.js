globalThis.wikiPicture=function(parent,group,id,small=false,point,localMap){
 if(!['items','mobs','npc','maps'].includes(group))return
 const table=group==='items'?(small?'item':'collection'):group
 const entries=globalThis.wikiArt?.[table]
 const mapView=group==='maps'&&!small
 const frame=document.createElement('span')
 frame.className='illustration '+(small?'thumb':mapView?'mapView':'portrait')
 parent.append(frame)
 function missing(){
  // A missing map must not leave a position pin on the placeholder.
  frame.replaceChildren()
  frame.classList.add('missingArt')
  frame.setAttribute('aria-hidden','true')
  frame.title=document.documentElement.lang==='en'?'Image unavailable':'暂无配图'
 }
 const extraMap=group==='maps'&&globalThis.wikiWorld?.extra.includes(id)
 if(!localMap?.customArt&&!extraMap&&(id==null||!Object.hasOwn(entries||{},id)||entries[id]==null))return missing()
 const value=localMap?.size||entries?.[id]||[]
 const im=document.createElement('img')
 im.alt=mapView?id:''
 im.onerror=missing
 frame.append(im)
 if(group==='items'){
  // Keep the 10 x 10 sprite layout, with an error event for missing sheets.
  frame.classList.add('itemSheet')
  im.style.left=-(value%10)*100+'%'
  im.style.top=-(Math.floor(value/10)%10)*100+'%'
  im.src='assets/wiki/'+table+Math.floor(value/100)+'.webp'
 }else{
  im.src=localMap?.customArt?'assets/wiki/dimensions/'+id+'.bmp':extraMap?'assets/wiki/world/'+id+'.bmp':'assets/wiki/'+(group==='maps'?'map-':group)+id+'.webp'
  if(mapView&&point?.length===2&&value.length===2&&point.every((n,i)=>n>=0&&n<value[i])){
   const pin=document.createElement('i')
   pin.style.left=(point[0]+.5)*100/value[0]+'%'
   pin.style.top=100-(point[1]+.5)*100/value[1]+'%'
   pin.title=id+' ('+point.join(', ')+')'
   frame.append(pin)
  }
 }
}
