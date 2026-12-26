globalThis.wikiPicture=function(parent,group,id,small=false,point){
 const art=globalThis.wikiArt
 if(!art)return
 const table=group==='items'?(small?'item':'collection'):group
 if(!Object.hasOwn(art[table]||{},id))return
 const value=art[table][id],frame=document.createElement('span')
 frame.className='illustration '+(small?'thumb':'portrait')
 if(group==='items'){
  frame.style.backgroundImage='url("assets/wiki/'+table+Math.floor(value/100)+'.webp")'
  frame.style.backgroundPosition=(value%10*100/9)+'% '+(Math.floor(value/10)%10*100/9)+'%'
 }else{
  const im=document.createElement('img')
  im.alt=''
  im.src='assets/wiki/'+(group==='maps'?'map-':group)+id+'.webp'
  frame.append(im)
  if(group==='maps'&&!small){
   frame.className='illustration mapView'
   im.alt=id
   if(point&&value.length===2&&point.every((n,i)=>n>=0&&n<value[i])){
    const pin=document.createElement('i')
    pin.style.left=(point[0]+.5)*100/value[0]+'%'
    pin.style.top=100-(point[1]+.5)*100/value[1]+'%'
    pin.title=id+' ('+point.join(', ')+')'
    frame.append(pin)
   }
  }
 }
 parent.append(frame)
}
