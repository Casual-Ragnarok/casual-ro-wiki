// Native icon construction. Design units are independent of the target SPR dimensions.
const tau=2*Math.PI
const rgb=s=>s.slice(1).match(/../g).map(v=>parseInt(v,16))
const mix=(a,b,t)=>'#'+rgb(a).map((v,i)=>Math.round(v*(1-t)+rgb(b)[i]*t).toString(16).padStart(2,'0')).join('')
const warm='#ff9656',white='#ffffff',gold='#ffcf53',green='#68bd73',red='#f86969',blue='#57beed',pink='#f78ebf',ink='#463456',pearl='#ffefce',steel='#9eb4d6',purple='#9262ce'
const dark=c=>mix(c,ink,.47),light=c=>mix(c,white,.6)
const canvas=(w,h)=>{let c=document.createElement('canvas');c.width=w;c.height=h;return c}
const img=async src=>{let m=new Image();m.src=src;await m.decode();return m}
let shell
async function init(src){shell=await img(src)}
function draw(f,small){
 let cv=canvas(640,640),c=cv.getContext('2d',{willReadFrequently:true})
 c.translate(320,320);c.scale(4,4); c.lineJoin='round';c.lineCap='round'
 const {dex:d,shape:s,colors:pal}=f, shiny=s.includes('shiny'), v=f.n
 const sat=k=>Math.max(...rgb(k))-Math.min(...rgb(k))
 const mid=pal.find(k=>Math.max(...rgb(k))>104&&Math.min(...rgb(k))<202&&sat(k)>36)
 let a=mid||pal[0]||steel
 if(pal[0]&&sat(pal[0])<35&&d!==1&&pal[0]!==white)a=pal[0]
 if(!shiny){
 const hues={10:'#abd84f',12:'#bda8dd',15:'#ffce35',17:'#dc9852',18:'#e0a755',37:'#ff9c68',38:'#ffdf88',52:'#ffe393',58:'#fe9155',59:'#ff9e55',62:'#466dbd',77:'#ffe79e',100:'#fc5247',101:'#fff8f1',113:'#ff96ab',129:'#ff7757',130:'#4b9de4',133:'#ce8955',134:'#55b8ee',135:'#ffd335',136:'#ff9955',144:'#84c9fa',145:gold,146:warmColor(),149:'#ffb65f',152:'#c8e376',155:'#476984',158:'#66c7e9',183:'#63c1fc',184:'#50b6fd',196:'#d89be8',249:'#d5defd',250:'#f56b41',257:'#f99468',282:'#f2fff5',315:'#79bb79',350:'#ffd999',382:'#407ad8',383:'#df4343',385:'#ffdb70',386:'#ff884c',448:'#528fd0',493:'#f9efde',658:'#557bcc',700:'#ffb8cf',778:'#ead298',888:'#5eaea9',889:'#e05a69'}
 function warmColor(){return '#ffba5b'}
 if(!s.includes('galar')&&!s.includes('alola'))a=hues[d]||a
 }
 let b=pal.find(k=>k!==a&&sat(k)>55&&Math.max(...rgb(k))>120)||mix(a,purple,.6)
 const accent={1:green,2:pink,3:red,4:'#ff7623',5:'#ff7526',6:'#46a8b4',7:'#b78056',8:'#d7efff',9:steel,12:'#d7d9ff',25:gold,26:gold,35:pink,37:'#db7347',38:'#ffe5a5',43:green,44:red,45:'#ed4961',92:purple,93:purple,94:purple,129:gold,130:blue,133:'#c08352',134:blue,135:gold,136:'#ffae51',144:blue,145:gold,146:'#ff8843',149:'#4bb3b0',150:'#af75d9',151:pink,196:purple,197:gold,249:'#5591d7',250:gold,282:green,384:gold,448:blue,658:'#eb7791',700:pink}
 if(!shiny&&accent[d])b=accent[d]
 if(!shiny&&[25,26,172].includes(d))a=gold
 if(!shiny&&[1,2,3].includes(d))a='#69c9b0'
 if(!shiny&&[4,5,6].includes(d))a=d===5?'#ef6252':'#ffa148'
 if(!shiny&&[7,8,9].includes(d))a='#75c7fa'
 if(d===6&&s.includes('mega_x')){a='#415269';b='#37dcff'}
 if(d===197&&!shiny)a='#393349'
 if(d===150&&!shiny)a='#d7c9e8'
 if(d===151&&!shiny)a='#ffc7dd'
 if(d===175&&!shiny)a=pearl
 if(d===384)a=shiny?'#435065':'#3cbb87'
 const [features,mark]=f.trait.split(':'),parts=features.split('+')
 const C=shiny?mix(a,gold,.25):b
 const line=small?1.9:1.15
 function path(p,fill,stroke,w=line){
  if(typeof p==='string')p=new Path2D(p)
  if(fill){c.fillStyle=fill;c.fill(p)}
  if(stroke){c.strokeStyle=stroke;c.lineWidth=w;c.stroke(p)}
 }
 function shade(x,y,w,h,col){
  const g=c.createLinearGradient(x,y,x+w*.32,y+h)
  g.addColorStop(0,light(col));g.addColorStop(.35,mix(col,white,.13));g.addColorStop(.68,col);g.addColorStop(1,mix(col,ink,.31));return g
 }
 const P=(p,col,x=-15,y=-20,w=30,h=40)=>path(p,shade(x,y,w,h,col),dark(col))
 const L=(p,col=white,w=1)=>path(p,null,col,w)
 function at(x,y,angle,scale,fn){c.save();c.translate(x,y);c.rotate(angle);c.scale(scale,scale);fn();c.restore()}
 const repeat=(n,fn)=>{for(let i=0;i<n;i++)fn(i)}
 function both(fn){fn();c.save();c.scale(-1,1);fn();c.restore()}
 function oval(x,y,w,h,col,stroke,rot=0){
  let p=new Path2D();p.ellipse(x,y,w,h,rot,0,tau);path(p,col,stroke)
 }
 function jewel(x,y,r,k){
  let g=c.createRadialGradient(x-r*.33,y-r*.46,0,x,y,r)
  g.addColorStop(0,light(k));g.addColorStop(.57,k);g.addColorStop(1,dark(k))
  oval(x,y,r,r,g,dark(k));oval(x-r*.27,y-r*.39,r*.29,r*.2,white,null,-.65)
 }
 function spark(x,y,r,k){
  at(x,y,0,r/10,()=>{path('M0 -11 Q1 -1 9 0 Q1 1 0 11 Q-1 1 -9 0 Q-1 -1 0 -11',white,k,1.9)})
 }
 function leaf(k){
  P('M0 1 Q-17 -9 -1 -32 Q13 -7 0 1Z',k,-10,-32,20,32)
  L('M0 0 Q-3 -10 -1 -25 M-1 -7 L-6 -13 M-2 -12 L3 -18',light(k),1.3)
 }
 function feather(k){
  P('M0 0 C-12 -8 -10 -25 3 -33 L6 -19 L3 -16 L7 -17 Q8 -6 0 0Z',k,-10,-33,20,34)
  L('M0 0L1 -25',light(k),1.6)
 }
 function bloom(n,col,r=1){
  at(0,0,.13,r,()=>{repeat(n,i=>at(0,0,i*tau/n,1,()=>{oval(0,-11,7,11,shade(-5,-22,12,18,col),dark(col));L('M0 -5 L-1 -14',light(col))}));jewel(0,0,7,gold)})
 }
 function star(k,n=5,r=17){
  let p=new Path2D()
  repeat(2*n,i=>{let z=i%2?r*.55:r; p.lineTo(Math.sin(i*Math.PI/n)*z,-Math.cos(i*Math.PI/n)*z)})
  p.closePath();P(p,k);jewel(0,0,r*.28,light(k))
 }
 function fire(){
  const k=d===6&&s.includes('mega_x')?'#22aafa':'#ff6e35'
  P('M0 0 C-18 -5 -10 -21 -5 -24 Q-6 -16 -3 -15 Q5 -28 0 -39 Q15 -28 9 -16 L14 -20 Q18 -2 0 0Z',k,-12,-39,25,39)
  path('M0 -1 Q-10 -5 0 -21 L2 -14 L6 -18 Q10 -4 0 -1',k[1]==='2'?white:'#ffe953')
  L('M-7 -7 Q-9 -11 -7 -16',light(k))
 }
 function ribbon(k){
  P('M0 0 Q12 -4 26 -19 Q36 -30 44 -25 C55 -18 38 -8 33 -1 Q50 -7 55 -1 Q39 -1 36 9 L28 4 Q20 -3 33 -14 C23 -6 8 8 0 5Z',k,0,-26,36,36)
  L('M13 -2 Q35 -20 40 -21',light(k),1.6)
 }
 function horn(k){
  P('M-9 0 Q-4 -9 3 -28 Q11 -12 8 0 Q0 5 -9 0Z',k,-9,-28,18,30)
  L('M-4 -3 L2 -22',white,1.4)
 }
 function wing(k){
  P('M-5 3 Q-11 -11 4 -14 Q18 -16 29 -32 Q32 -21 24 -15 L31 -18 Q30 -10 21 -6 L27 -6 Q23 4 11 5 Q4 9 -5 3Z',k,-4,-30,34,37)
  L('M0 1 Q2 -9 11 -9 Q22 -11 27 -21 M8 -3 Q15 -2 22 -7',light(k),1.6)
 }
 function fan(k,n=5){
  repeat(n,i=>at(0,0,(i-(n-1)/2)*.5,.78,()=>feather(i%2?k:light(k))))
 }
 function curl(k){
  P('M-6 4 C22 14 36 -15 17 -22 Q-1 -28 0 -12 C1 -3 14 -3 13 -12 C21 -5 10 3 -4 -5Z',k,-6,-23,30,32)
  L('M1 4 Q21 7 21 -11 M6 -11 Q8 -18 15 -15',light(k),1.6)
 }
 function tail(k){
  P('M-4 1 C3 -12 16 -6 17 -20 C17 -29 4 -32 10 -42 C15 -48 22 -42 19 -37 C17 -32 29 -26 25 -14 Q22 3 -4 6Z',k,-4,-41,30,48)
  L('M0 1 Q25 -6 19 -25',light(k),1.5)
 }
 function shellShape(k){
  P('M0 0 Q-20 -6 -18 -19 Q-15 -24 -8 -22 Q0 -32 8 -23 Q23 -26 18 -14 Q12 -3 0 0Z',k,-20,-27,40,27)
  L('M0 0 L-12 -18 M0 0 L0 -22 M0 0 L13 -17',light(k),1.8)
 }
 function crystal(k){
  P('M-10 -11 L-2 -28 L9 -18 L7 -2 L0 5 L-8 -2Z',k,-10,-26,20,31)
  path('M-9 -11L-2 -26L-3 -12 L0 3Z',light(k));L('M-9 -11L-3 -12L9 -17M-3 -12L0 4',white)
 }
 function spiral(k){L('M7 0 C17 -15 -17 -20 -16 1 C-15 18 14 20 15 2 Q17 -9 4 -8 Q-6 -9 -6 0 Q-6 6 1 5 Q5 4 2 0',k,3.2)}
 function cloud(k){for(let [x,y,r] of [[-11,-6,9],[10,-8,10],[0,-13,12],[0,-4,10]])oval(x,y,r,r,shade(x-r,y-r,2*r,2*r,k),dark(k))}
 function fin(k){
  P('M0 0 Q6 -22 18 -31 Q16 -19 26 -15 Q17 -12 20 -3 Q10 -6 0 0Z',k,0,-31,28,32)
  L('M2 -2 L17 -25 M2 -2 L22 -14 M2 -2 L17 -6',light(k))
 }
 function triangle(k){P('M0 -17 L15 10 L-14 10Z',k);path('M0 -8L7 6L-7 6Z',white)}
 function bow(k){
  both(()=>{P('M0 0 Q22 -20 20 0 Q22 18 0 0Z',k,-6,-11,16,22);L('M4 0L14 -3',light(k),2)})
  jewel(0,0,6,k)
 }
 function circuit(k){L('M-23 3 L-10 6 L0 -6 L10 6 L24 3',k,3);jewel(0,-5,5,k)}
 function ear(k,long=false){
  at(0,0,0,long?1.18:1,()=>{
   P('M-10 2 Q-16 -11 -1 -32 Q13 -19 10 1Z',k,-10,-30,20,36)
   path('M-6 -2 Q-9 -11 -1 -23 Q7 -15 6 -3Z',light(pink),dark(k),.8)
  })
 }
 function fork(k){
  P('M-5 1 L-5 -13 L-15 -24 L-9 -28 L-2 -20 L0 -35 L5 -20 L14 -27 L15 -19 L5 -11 L5 1Z',k,-15,-34,30,35)
  L('M0 -3 L0 -14 L-10 -23',light(k),1.7)
 }
 const top=(fn,scale=.87,angle=0)=>at(0,-31,angle,scale,fn)
 const side=(fn,scale=.95,ang=.15)=>at(24,12,ang,scale,fn)
 const pair=(fn,x=24,y=0,ang=.1,z=.96)=>both(()=>at(x,y,ang,z,fn))
 function hardware(k){
  P('M-8 2 L-11 -18 Q0 -26 11 -18 L8 2Z',k,-10,-24,20,25)
  oval(0,-18,11,5,dark(k),k);oval(0,-18,7,3,ink,light(k));L('M-6 -12L-5 0',white,2)
 }
 function rock(k){P('M-11 0L-16 -9L-8 -23L6 -26L15 -13L9 1Z',k,-14,-26,30,27);L('M-14 -9L-4 -10L6 -24 M-4 -10L6 0',light(k))}
 function bud(k){
  both(()=>at(0,0,.9,.84,()=>leaf(green)))
  P('M0 6 Q-28 0 -18 -18 Q-11 -27 1 -31 Q0 -24 12 -22 C27 -10 19 4 0 6Z',k,-20,-30,40,38)
  L('M0 5 Q-13 -9 -1 -29 M0 5 Q12 -7 3 -23',dark(k),1.25);L('M-14 -11 Q-14 -18 -8 -21',white,2.5)
 }


 function attachment(k){
  const metal=mix(steel,white,.24),snow='#e8faff',warm='#ff9656'
  switch(k){
   case 'bulb':case 'bud':top(()=>bud(k==='bulb'?(shiny?'#a6d92c':green):b),1);break
   case 'bloom':case 'hibiscus':case 'flower':case 'petals':case 'rose':
    top(()=>{pair(()=>leaf(green),8,4,.98,1);bloom(k==='rose'?9:5,k==='hibiscus'?pink:b,k==='bloom'?1.1:.89)},1,.14);break
   case 'leaf':case 'sprout':case 'twig':case 'bamboo':case 'leek':case 'branch':
    if(k==='leek'||k==='twig'||k==='bamboo')side(()=>{P('M-3 23L-3 -26L3 -27L4 20Z',pearl);pair(()=>leaf(green),0,-24,.36,.8)},.95,.36)
    else top(()=>{if(k==='branch'){fork('#a27152');jewel(1,-32,6,green);jewel(-12,-26,6,green);jewel(13,-23,6,green)}
     else{at(0,0,.66,1.1,()=>leaf(green));at(0,0,-.95,.79,()=>leaf(light(green)))}})
    break
   case 'palm':case 'tree':case 'pine':case 'pad':case 'cactus':
    top(()=>{if(k==='pad'){oval(0,0,32,10,green,dark(green));path('M0 0L-10 11L-1 11',a)}
    else if(k==='tree'){P('M-5 5L-4 -19L5 -19L6 5Z','#966549');at(0,-12,0,1,()=>cloud(green))}
    else if(k==='cactus'){cloud(green);at(7,-22,0,.46,()=>bloom(5,red))}
    else repeat(5,i=>at(0,0,(i-2)*.83,1,()=>leaf(i%2?green:'#91ca4f')))})
    break
   case 'fungus':case 'mushroom':case 'cap':case 'hump':case 'cream':case 'pie':
    top(()=>{if(k==='cream'){cloud(pearl);at(-4,-17,0,.69,()=>curl(pearl));return}
    P('M-24 2 Q-20 -25 0 -25 Q21 -23 24 2 Q0 13 -24 2Z',k==='fungus'?red:k==='mushroom'?green:b,-24,-26,48,34)
    if(k!=='hump')for(let [x,y,r]of[[-12,-7,4],[2,-15,5],[13,-6,3]])oval(x,y,r,r,pearl)},1.05);break
   case 'fruit':case 'apple':case 'berry':case 'pinecone':
    top(()=>{pair(()=>leaf(green),0,0,.88,.8);jewel(-5,-6,10,k==='pinecone'?b:red);if(k!=='apple')jewel(9,-3,8,k==='pinecone'?a:pink)})
    break
   case 'bellleaf':case 'fangplant':case 'bloomleaf':top(()=>{pair(()=>leaf(green),3,4,1.13,1);hardware(gold);oval(0,-19,12,5,dark(red),pink)});break
   case 'flame':case 'candle':case 'lava':case 'maneFire':case 'fireback':case 'volcano':
    if(k==='flame'){
     at(14,30,.14,1,()=>{L('M0 0Q32 -4 27 -31',dark(a),11);L('M0 0Q32 -4 27 -31',a,8);L('M3 -2 Q29 -7 26 -29',light(a),2);at(27,-26,-.17,.9,fire)})
    }else if(k==='candle')top(fire)
    else if(k==='volcano')top(()=>{rock(dark(red));at(0,-13,0,.65,fire)})
    else repeat(5,i=>at(-30+i*15,-12-Math.sin(i*.79)*19,(i-2)*.44,.82,fire))
    break
   case 'bolt':case 'wire':case 'plasma':case 'plug':
    if(k==='plug'){top(()=>pair(()=>hardware(gold),10,1,0,.65));break}
    if(k==='plasma')pair(()=>{P('M0 4L12 -11L6 -14L28 -30L16 -17L27 -12Z',blue)},25,10)
    else at(10,34,0,1,()=>{
     P('M-5 1 Q12 -4 19 -12 L17 -24 L33 -32 L20 -46 L50 -69 L54 -46 L37 -43 L47 -30 L25 -17 L27 -8 Q15 6 -5 1Z',shiny?warm:gold,0,-68,50,70)
     path('M40 -61 L50 -69 L54 -46 L45 -45Z',ink);path('M-5 1Q6 -2 17 -10L11 0Z',dark('#985539'));L('M24 -45L40 -58 M21 -23 L36 -31',pearl,2)
    });break
   case 'wing':case 'steelwing':case 'phoenix':case 'fairy':case 'crescentWing':case 'jet':
    pair(()=>wing(k==='steelwing'?steel:k==='fairy'?pink:k==='phoenix'?gold:k==='jet'?a:light(b)),24,-1,k==='jet'?.7:-.09,k==='fairy'?.76:1.03);break
   case 'bat':case 'dragon':case 'shadowwing':case 'manta':
    pair(()=>{P('M-3 -6 Q4 -32 31 -35 Q24 -21 32 -6 Q21 -12 17 3 Q7 -5 3 9Z',k==='shadowwing'?ink:b,0,-34,32,42)
     L('M0 2L8 -20L29 -33 M8 -20L17 2 M8 -20L30 -7',dark(a),3.5)
     L('M0 1L8 -21L28 -34 M8 -21L17 0',light(a),1.6)},23,2,k==='bat'?-.14:.19,k==='shadowwing'?1.17:1);break
   case 'butterfly':case 'moth':case 'bug':case 'bee':
    pair(()=>{for(let [y,ang,r] of [[-14,.81,1],[7,1.98,.73]]){
     at(8,y,ang,r,()=>{oval(0,-7,12,23,shade(0,-30,20,45,k==='bug'?snow:light(b)),dark(b));oval(0,-15,6,10,light(a),b);jewel(0,-20,3,white)})}
    },25,0,0,k==='bug'?.76:1)
    top(()=>pair(()=>{L('M0 4 Q4 -21 14 -16',ink,2);jewel(14,-16,3,b)},4,0));break
   case 'quill':case 'tuft':case 'crest':case 'feather':case 'fan':case 'brow':
    top(()=>{if(k==='brow')pair(()=>feather(b),6,5,.82,1)
    else if(k==='quill')feather(b)
    else fan(k==='crest'?b:a,k==='tuft'?3:k==='fan'?6:4)},k==='tuft'?.69:.99,-.27);break
   case 'cat':case 'ear':case 'rabbit':case 'fox':case 'foxnine':case 'round':case 'pig':case 'sonar':
    pair(()=>{if(['round','pig','sonar'].includes(k)){jewel(0,-4,k==='sonar'?17:13,a);jewel(0,-4,k==='sonar'?10:7,k==='sonar'?b:light(pink))}
     else ear(a,k==='rabbit'||k==='fox')},18,-25,k==='cat'?.28:k==='rabbit'?.18:.52,k==='cat'?.67:.93)

    break
   case 'coil':case 'curl':case 'seatail':case 'squirrel':case 'tadpole':case 'spiral':
    if(k==='spiral')side(()=>{jewel(10,-5,19,b);at(10,-5,0,.82,()=>spiral(dark(b)))})
    else at(18,19,0,k==='squirrel'?1.68:1.28,()=>curl(k==='seatail'?a:b))
    break
   case 'tail':case 'pinktail':case 'cattail':case 'thinTail':case 'blacktail':case 'psy':case 'fork':case 'balltail':case 'startail':case 'brush':case 'hand':case 'stinger':case 'heart':case 'paddle':
    at(20,23,0,1,()=>{
     if(['tail','pinktail','psy','thinTail','blacktail','fork'].includes(k))at(0,0,.02,k==='psy'?1.33:1.1,()=>tail(k==='pinktail'?pink:k==='blacktail'?ink:b))
     else{L('M0 0 Q27 0 22 -23',dark(b),5);L('M0 0 Q27 0 22 -23',light(b),1.7)}
     at(22,-25,.21,.83,()=>{
      if(k==='fork')fork(a)
      if(k==='startail')star(gold)
      if(k==='stinger')horn(steel)
      if(k==='brush')feather(green)
      if(k==='paddle')oval(0,-3,12,21,b,dark(b))
      if(k==='heart')P('M0 13Q-30 -10 -10 -15Q-2 -15 0 -9Q12 -23 17 -8 Q19 -1 0 13',pink)
      if(k==='hand'){jewel(0,0,10,gold);repeat(3,i=>jewel(-11+11*i,-11,5,gold))}
      if(['balltail','cattail'].includes(k))jewel(0,0,13,a)
     })
    });break
   case 'fin':case 'flipper':case 'fins':case 'gill':case 'dorsal':case 'whale':
    if(k==='dorsal')top(()=>P('M-14 0 Q-5 -18 18 -25 Q7 -11 14 3Z',a))
    else if(k==='fins')top(()=>fan(b,3))
    else pair(()=>fin(k==='flipper'?a:b),23,k==='gill'?0:15,k==='flipper'||k==='whale'?1.37:.12,k==='whale'?1.32:.95)
    break
   case 'feeler':case 'lamp':case 'antenna':case 'drop':case 'twin':
    top(()=>pair(()=>{L('M0 1 Q6 -27 17 -18',dark(b),3);jewel(17,-18,k==='lamp'?8:5,k==='lamp'?gold:b)},4,0,.17));break
   case 'pincer':case 'antler':case 'ram':case 'bull':case 'tusk':case 'beetle':case 'horn':case 'drill':case 'spikes':case 'spike':
    if(k==='ram')pair(()=>curl(pearl),16,-13,-.37,1.25)
    else if(k==='antler')pair(()=>fork(b),14,-24,.42)
    else if(k==='tusk')pair(()=>horn(pearl),24,10,2.85)
    else if(k==='beetle')top(()=>fork(a),1.13)
    else if(k==='horn'||k==='drill')top(()=>horn(k==='drill'?steel:pearl),1.11,.15)
    else if(k==='pincer'||k==='bull')pair(()=>P('M-2 7Q20 -2 10 -27Q37 2 6 13Z',pearl),17,-21)
    else repeat(7,i=>at(27*Math.sin(i*.72-2.16),-32*Math.cos(i*.72-2.16),i*.72-2.16,k==='spike'?.64:.91,()=>horn(b)))
    break
   case 'cannon':case 'speaker':case 'magnet':case 'steam':case 'disk':case 'gear':
    pair(()=>{if(k==='magnet'){L('M12 6Q-15 6 -13 -6Q-12 -16 12 -16',steel,8);path('M4 1h11v9H4ZM4 -20h11v9H4Z',red,ink)}
    else if(k==='gear'||k==='disk')star(steel,9)
    else hardware(metal)},26,-4,.76,1.05);break
   case 'bone':case 'blade':case 'swordpair':case 'lance':case 'scythe':case 'sickle':case 'axe':case 'spoon':case 'beam':case 'log':
    const weapon=()=>{
     L('M0 20V-28',dark(pearl),6);L('M0 20V-28',pearl,3)
     if(k==='bone')for(let y of [17,-26])pair(()=>jewel(0,y,5,pearl),3,0,0,1)
     else if(k==='spoon')oval(0,-25,8,12,shade(-7,-35,14,22,steel),ink)
     else if(k==='scythe'||k==='sickle'||k==='axe')P('M0 8 Q18 -13 0 -38 Q39 -14 0 8Z',k==='sickle'?ink:metal)
     else if(k==='beam'||k==='log')P('M-6 -24H7V20H-6Z',k==='log'?warm:steel)
     else{P('M0 -40L8 -9L0 1L-8 -9Z',steel);L('M-11 1H11',gold,5);jewel(0,0,4,b)}
    }
    if(['swordpair','scythe','bone'].includes(k))pair(weapon,30,1,.4,.9)
    else side(weapon,1,.32)
    break
   case 'arm':case 'glove':case 'claw':case 'fist':case 'bite':
    pair(()=>{jewel(4,1,13,k==='glove'?red:b);if(k==='claw'||k==='bite')P('M0 -4Q-8 -23 9 -24L4 -14L17 -22Q24 -10 9 -3Z',b)
     else repeat(3,i=>jewel(i*7-4,-7,5,k==='glove'?red:b))},27,9,.45,.95);break
   case 'halo':case 'moon':case 'sun':case 'wheel':case 'ring':case 'rings':case 'mirror':case 'float':
    if(k==='moon')side(()=>P('M0 16Q44 -5 9 -39 Q19 -9 -8 2Z',gold))
    else if(k==='sun')repeat(12,i=>at(Math.sin(tau*i/12)*29,-Math.cos(tau*i/12)*37,tau*i/12,.7,()=>horn(gold)))
    else if(k==='halo')oval(0,-47,19,6,null,gold)
    else if(k==='rings')pair(()=>{c.lineWidth=4;oval(0,0,10,17,null,gold)},26,-9,.5)
    else {oval(0,6,49,k==='wheel'?32:14,null,dark(gold),-.36);oval(0,5,49,k==='wheel'?32:14,null,gold,-.36)}
    break


   case 'gas':case 'ghost':case 'nebula':case 'smoke':case 'cloud':case 'wool':case 'foam':case 'storm':case 'puff':case 'sand':case 'soil':case 'ooze':
    const fog=['gas','ghost','nebula','storm'].includes(k)
    repeat(fog?7:4,i=>at(34*Math.cos(tau*i/(fog?7:4)),fog?36*Math.sin(tau*i/7):15+(i%2)*13,i*.44,.83,()=>{if(fog)fireGhost();else cloud(k==='soil'?dark(warm):k==='sand'?pearl:k==='ooze'?b:k==='smoke'?steel:snow)}))
    function fireGhost(){P('M-12 6Q-21 -8 -6 -25 L-4 -15L7 -29Q6 -18 13 -10Q20 5 0 9Z',k==='nebula'?purple:b)}
    break
   case 'rock':case 'ice':case 'prism':case 'crystal':case 'mountain':case 'armor':case 'skeleton':case 'scale':case 'sky':
    repeat(k==='ice'||k==='rock'?5:3,i=>at(28*Math.sin((i-1)*1.77),-33*Math.cos((i-1)*1.77),(i-1)*1.77,.86,()=>['rock','mountain','armor'].includes(k)?rock(k==='armor'?steel:b):crystal(k==='ice'?blue:b)))
    break
   case 'ribbon':case 'gown':case 'tutu':case 'frill':case 'fur':case 'mane':case 'hair':case 'scarf':case 'whisker':case 'helix':case 'vine':case 'octo':case 'coral':case 'jelly':case 'balloon':case 'chandelier':case 'spider':
    if(['fur','mane','hair','gown','tutu','frill'].includes(k)){
     repeat(k==='mane'?10:6,i=>{let u=k==='mane'?tau*i/10:1.54+i*.64;at(24*Math.sin(u),-30*Math.cos(u),u,.78,()=>feather(k==='fur'?pearl:b))})
    }else if(k==='ribbon'||k==='scarf'||k==='whisker'||k==='helix')pair(()=>ribbon(b),14,11,.1,.84)
    else if(k==='coral')pair(()=>fork(pink),23,0,.7)
    else pair(()=>repeat(3,i=>{const y=i*11-9;L('M0 '+y+' q25 -10 23 5 t10 4',dark(b),6);L('M0 '+y+' q25 -10 23 5 t10 4',light(b),3.2);if(k==='chandelier')at(33,y+9,0,.46,fire)}),16,5,.15,.93)
    break
   case 'victory':case 'trident':case 'crown':case 'wish':case 'witch':case 'hat':case 'helmet':case 'hood':case 'knot':case 'dome':
    top(()=>{
     if(k==='hat'||k==='witch'){oval(0,5,31,6,ink,dark(b));P('M-17 4 L-2 -26 L20 -30 L10 -21 L16 4Z',dark(b));L('M-15 -2Q0 2 14 -2',gold,4)}
     else if(k==='wish')star(gold,5,26)
     else if(k==='knot')bow(b)
     else if(k==='victory')pair(()=>feather(warm),1,1,.48,1.2)
     else if(k==='trident')fork(gold)
     else if(k==='crown'){P('M-17 5 L-23 -17L-10 -8L0 -25L11 -8L23 -17L16 5Z',gold);jewel(0,-5,5,red)}
     else {P('M-27 16 C-22 -29 21 -29 27 16 L0 5Z',k==='helmet'?metal:b);jewel(0,4,5,red)}
    },.95,-.12);break
   case 'shell':case 'clam':case 'turtle':case 'shield':case 'hive':case 'hexagon':case 'cocoon':case 'cobra':
    if(k==='clam'||k==='shell')top(()=>shellShape(k==='clam'?purple:pearl),1.18)
    else pair(()=>{P('M-10 -24L7 -29L18 -10L15 14L1 26L-9 7Z',k==='shield'?metal:b,-10,-29,31,47)
     L('M-3 -19L8 -7L4 10L-2 17M8 -7L17 -10M4 10L15 14',light(b),2)},23,3,k==='cobra'?.48:.03,k==='cobra'?1.3:1)
    break
   case 'orb':case 'pearls':case 'pearl':case 'coin':case 'pouch':case 'tooth':case 'sack':case 'zip':case 'belt':case 'beak':case 'trunk':case 'tongue':case 'scallop':case 'collar':case 'button':case 'mask':case 'pendulum':case 'skull':case 'mouth':case 'milk':case 'rune':case 'cross':case 'bell':case 'nose':case 'star':case 'gem':case 'shard':case 'bow':case 'note':case 'pot':case 'drum':
    break
   default:throw Error(k)
  }
 }
 function front(k){
  switch(k){
   case 'coin':oval(1,-24,7,15,shade(0,-38,4,30,gold),dark(gold));L('M1 -31L1 -16',dark(gold),1.7);break
   case 'zip':L('M-25 6 Q0 25 26 6',dark(b),5);repeat(8,i=>L('M'+(i*6-20)+' '+(11-Math.pow(i-3.5,2)*.44)+' l0 6',gold,2));jewel(23,12,4,gold);break
   case 'sack':case 'pouch':case 'pot':case 'milk':
    oval(0,16,10,14,shade(0,0,0,26,pearl),dark(a));P('M-21 13 Q0 25 21 13 Q18 37 0 36 Q-17 35 -21 13Z',k==='pot'?red:light(a),0,13,10,22);break
   case 'ribbon':case 'bow':case 'collar':case 'scarf':case 'belt':case 'drum':
    const col=k==='scarf'&&d===658?pink:k==='belt'?ink:b
    L('M-29 9 Q0 24 30 8',dark(col),10);L('M-29 8 Q0 23 30 7',col,7);L('M-29 6 Q0 21 30 5',light(col),1.6)
    at(-3,15,0,.83,()=>k==='bow'||k==='ribbon'?bow(pink):jewel(0,0,7,k==='scarf'?light(col):gold));break
   case 'pearl':case 'pearls':case 'orb':case 'gem':case 'star':case 'pendulum':case 'scallop':case 'bell':case 'shard':case 'button':case 'note':
    if(k==='pearls'){repeat(7,i=>jewel(i*9-27,15-(i-3)**2,5,d===200?red:light(b)));break}
    if(['bell','pendulum'].includes(k))L('M-25 -12Q-21 5 -3 16L25 -12',dark(b),2)
    at(0,['scallop','bell','pendulum'].includes(k)?17:k==='gem'?-11:3,0,1,()=>{
     if(k==='star')star(gold)
     else if(k==='note'){L('M-5 7V-14L8 -7',ink,4);jewel(-8,7,6,ink)}
     else if(k==='scallop')shellShape(pearl)
     else if(k==='shard')triangle(red)
     else if(k==='gem')crystal(b)
     else jewel(0,0,k==='pearl'?14:10,k==='bell'||k==='pendulum'?gold:k==='button'?white:b)
    });break
   case 'rune':case 'skull':case 'mask':case 'mouth':case 'cross':
    if(k==='cross'){L('M-21 -11L21 21 M-21 21L21 -11',dark(steel),11);L('M-21 -11L21 21 M-21 21L21 -11',steel,8)}
    else if(k==='skull'){oval(0,6,14,12,pearl,ink);pair(()=>oval(0,0,4,5,ink),6,7)}
    else if(k==='rune'){let id=s.endsWith('question')?'?':s.endsWith('exclamation')?'!':s.includes('letter')?s.slice(-1).toUpperCase():'A'
     c.font='bold 54px Arial';c.textAlign='center';c.fillStyle=dark(a);c.fillText(id,0,24);jewel(0,6,8,white);oval(0,6,3,4,ink)}
    else if(k==='mask')P('M-32 -8L-9 -3L0 5L12 -5L32 -9L21 8L0 14L-21 7Z',ink)
    else oval(0,6,17,12,dark(red),red)
    break
   case 'tooth':case 'beak':case 'nose':case 'tongue':case 'trunk':
    if(k==='trunk'||k==='tongue')at(0,33,-.4,.88,()=>curl(k==='trunk'?a:pink))
    else at(0,13,3.14,.82,()=>horn(k==='nose'?red:k==='tooth'?pearl:gold));break
   case 'cocoon':L('M-29 -4L23 23M-22 26L29 -5M-23 -18L24 6',light(b),4);break
   case 'wheel':case 'ring':case 'float':L('M-36 19Q-10 36 38 2',dark(b),7);L('M-36 19Q-10 36 38 2',k==='float'?gold:b,5);jewel(-12,24,4,light(a));break
  }
 }

 function flourish(){
  // Raised details continue over the edge of the shell.
  if(d<=3){
   at(-2,-29,.13,.64,()=>{
    pair(()=>leaf(green),0,0,1.7,.94)
    if(d===3)bloom(5,shiny?gold:'#fc7383',1.38)
    else bud(d===1?green:shiny?gold:pink)
   })
  }
  if([4,5,6,146,390,391].includes(d)){
   const blueFire=d===6&&s.includes('mega_x')
   const k=blueFire?'#489ce0':a
   P('M3 36 Q32 32 37 9 L45 4 Q42 37 3 36Z',k,9,10,18,26)
   L('M17 32Q34 26 39 12',light(k),1.8)
   at(40,9,.16,.91,fire)
  }
  if([7,8,9].includes(d)){
   P('M-25 6Q-8 0 4 8Q13 21 27 16Q15 41 -7 35Q-23 32 -25 6Z',pearl,-10,4,4,33)
   L('M-23 12L-12 16L1 9M-12 16L-11 25L-19 29M-11 25L5 25L11 15M5 25L10 34','#c39483',1)
   if(d===9)pair(()=>hardware(steel),26,-7,.52,1.14)
   if(d===8)at(18,26,-.35,1,()=>curl('#daeaff'))
  }
  if([37,38].includes(d)){
   for(let i=0;i<(d===37?6:9);i++){
    const angle=(i%2===0?-1:1)*(1.21+Math.floor(i/2)*.32)
    at(0,12,angle,.99,()=>{
     P('M0 -14 C-19 -20 -3 -35 -6 -52 C16 -42 16 -19 0 -14Z',b,-12,-52,19,40)
     L('M-2 -21Q-6 -28 -1 -38',light(b),2)
    })
   }
  }
  if(d===10)top(()=>{L('M-9 -10L0 6L10 -11',dark(red),8);L('M-9 -10L0 6L10 -11',red,6)})
  if([27,28,76,95,208,246,247,248,305,306,621,720,800,890].includes(d))
   repeat(3,i=>at(i*12-16,23-i*3,.28,.47,()=>rock(mix(a,b,i*.25))))
  if([39,40,173,174,186,225,352].includes(d))at(1,-28,1,.86,()=>curl(light(a)))
  if([58,59,133,135,136,197,470,471,744,745].includes(d)){
   repeat(7,i=>{let x=(i-3)*8;at(x,9-Math.abs(x)*.39,Math.PI-x/37,.72,()=>feather(d===197?a:d===470?green:d===471?blue:pearl))})
   if(d===197)oval(0,19,6,9,null,gold)
  }
  if([63,64,65].includes(d))at(-23,7,.23,1,()=>{L('M0 24 V-15',ink,4);L('M0 24 V-15',steel,2.5);oval(0,-17,6,10,metallic(),ink)})
  function metallic(){return shade(-6,-24,12,17,steel)}
  if(d===81||d===82||d===462)pair(()=>{L('M5 -11Q-10 1 5 9L12 8',ink,10);L('M5 -11Q-10 1 5 9L12 8',steel,8);L('M3 -11H11',red,8);L('M4 9H12',blue,8)},28,9,.26)
  if([104,105].includes(d))at(0,7,.44,1,()=>{L('M-20 0H20',dark(pearl),9);L('M-20 0H20',pearl,6);pair(()=>{jewel(0,-4,5,pearl);jewel(0,4,5,pearl)},19,0)})
  if([129,130,148,149,230,350].includes(d)){
   both(()=>{L('M16 14 Q58 -4 39 28 Q35 36 27 33',dark(gold),3.7);L('M16 13 Q58 -5 39 27 Q35 35 27 32',gold,2)})
   if(d===130)top(()=>fork(steel),1)
  }
  if([144,145,146].includes(d))at(-15,13,-.68,.88,()=>feather(d===144?blue:d===145?gold:warm))
  if(d===150||d===151)P('M-2 37Q17 26 24 14L33 12Q29 37 -2 37Z',b,0,14,30,23)
  if(d===175||d===176||d===468)both(()=>at(19,-20,.25,.43,()=>triangle(red)))
  if([183,184,298].includes(d)){L('M22 18L32 16L28 10L39 5',ink,2);jewel(40,3,11,a)}
  if([193,267,269,284,469,666].includes(d))pair(()=>{jewel(0,0,6,b);jewel(7,4,3,light(b))},29,-16)
  if([249,250,643,644].includes(d))pair(()=>wing(d===250?gold:light(b)),13,18,.18,1.1)
  if([252,253,254,387,388,389,470,495,496,497].includes(d))at(-12,20,-.8,.86,()=>leaf(green))
  if(d===282||d===475){pair(()=>leaf(green),4,19,1.31,.83);at(4,6,1,.72,()=>crystal(red))}
  if(d===315||d===407)both(()=>at(22,14,0,.68,()=>bloom(6,c.getTransform().a>0?red:blue)))
  if(d===359)at(13,-22,-.26,1.13,()=>P('M-8 0Q9 -3 20 -32 Q25 5 -6 9Z',ink))
  if(d===382||d===383)pair(()=>{L('M12 12L1 4L1 -4L13 -12',dark(b),4);jewel(1,0,5,d===382?red:ink)},22,0)
  if(d===384){
    pair(()=>{P('M-4 3L24 -23L18 -5L6 3L17 8L0 9Z',a);L('M4 -1L20 -18L15 -5',gold,2.2)},22,-20,.06)
    P('M-26 26 Q-12 45 38 18 Q21 52 -16 40Z',a,-12,19,20,22)
    L('M-11 37 Q15 40 30 26',gold,2.2)
    for(let x of [-13,9,25])jewel(x,36-x*x*.012,3,gold)
  }
  if(d===385){at(0,-22,.08,1.8,()=>star(gold));pair(()=>ribbon(blue),9,-14,1,.5)}
  if(d===386)pair(()=>{L('M-2 26C-21 8 21 -2 0 -24','#2ecfbb',6);L('M3 26C21 8 -18 -2 1 -24',warm,6)},25,0,.19)
  if([403,404,405,417,587,702,807].includes(d))at(24,12,.12,.82,()=>star(gold))
  if(d===448)at(0,13,.32,.92,()=>crystal(steel))
  if([483,484,487].includes(d))at(4,12,.17,.89,()=>crystal(d===483?blue:d===484?pink:gold))
  if(d===493)repeat(4,i=>at(0,4,i*tau/4,1,()=>{L('M0 -24L0 -47',gold,4);jewel(0,-39,5,green)}))
  if([571,570].includes(d))at(0,-29,-.63,.7,()=>{bud(red);jewel(8,0,6,blue)})
  if(d===609)top(()=>fire(),.91)
  if([658,656,657].includes(d)){
   if(d===658){at(-20,14,.21,1.14,()=>star(steel,4));at(19,15,-.3,.67,()=>ribbon(pink))}
   else repeat(6,i=>jewel(10*i-25,11-(i-2.5)**2,7,'#dbf3ff'))
  }
  if(d===700){at(-18,-16,-.51,.95,()=>bow(pink));pair(()=>{L('M0 0Q29 33 23 -17',pink,8);L('M0 0Q29 33 23 -17',white,5);L('M23 -14L23 -20',blue,8)},20,14,.2)}
  if(d===778)pair(()=>{L('M-4 -5L4 5M4 -5L-4 5',ink,2.5)},13,3)
  if(d===888||d===889)at(0,20,.1,.89,()=>{if(d===888){L('M-35 0H36',ink,9);L('M-32 0H36',steel,7);L('M-17 -11V11',gold,5)}else{P('M-15 -11H15L12 6L0 17L-13 5Z',gold);star(red,5,11)}})
 }

 // Reserve profile space for visible appendages on every species.
 if(!parts.some(k=>['pouch','bell','pendulum','mouth','skull','shard','scallop','gem','beak','star','nose','button','pearl','orb','pearls','pot','coin','sack','note','rune','cross','zip','mask','milk','tongue','tooth','trunk','collar','drum','bow','belt'].indexOf(k)<0))
  pair(()=>{if(parts.includes('rune'))horn(ink);else if(parts.includes('star'))crystal(gold);else if(parts.includes('coin'))ear(a);else feather(b)},23,0,.92,.58)
 const grad=c.createRadialGradient(-6,50,0,-6,50,29)
 grad.addColorStop(0,'#c2ace9a8');grad.addColorStop(.72,'#ceb9f582');grad.addColorStop(1,'#dfc5ff00')
 if(!small)at(0,54,0,1,()=>{c.scale(1,.24);c.translate(0,-50);oval(-6,50,29,29,grad)})
 const angle=(v%5-2)*.056+.019*Math.floor(v/5)
 at(0,0,angle,1,()=>{
  parts.forEach(attachment)
  if(s.includes('_mega')||s.includes('primal'))pair(()=>crystal(light(b)),23,-12,.77,1.28)
  if(s.includes('armor'))pair(()=>rock(steel),23,13,.77)
  const egg=new Path2D('M0 -40 C16 -40 33 -13 33 8 C33 51 -33 51 -33 8 C-33 -13 -16 -40 0 -40Z')
  c.save();c.clip(egg)
  c.drawImage(shell,148,261,775,957,-34,-41,68,83)
  const tint=c.createRadialGradient(-13,-23,2,0,3,46)
  tint.addColorStop(0,mix(a,white,.83));tint.addColorStop(.47,mix(a,white,.48))
  tint.addColorStop(.8,mix(a,pink,.12));tint.addColorStop(1,mix(a,purple,.49))
  c.globalAlpha=.87;path(egg,tint);c.globalAlpha=1
  const color=mix(dark(b),a,.14)
  if(mark==='tri'){
   for(let [x,y,k]of [[-21,15,red],[8,-16,blue],[17,24,red]])at(x,y,.5,.5,()=>triangle(k))
  }else if(mark==='spiral')at(0,5,0,1.17,()=>spiral(color))
  else if(mark==='line'&&[382,383].includes(d))at(0,1,0,1,()=>circuit(red))
  else if(mark==='braille')repeat(7,i=>jewel(13*Math.sin(tau*i/7),3+13*Math.cos(tau*i/7),3,gold))
  else if(mark==='half')path('M-40 0 Q0 13 40 0V50H-40Z',d===100?white:red)
  else if(mark==='plus'||mark==='minus')L('M-14 4H14'+(mark==='plus'?'M0 -10V18':''),mark==='plus'?red:blue,6)
  else if(mark==='bib')oval(0,29,23,25,light(pearl))
  else if(mark==='ring'||mark==='moon'||mark==='circle'||kIncludes('rings')){
    oval(0,2,12,15,null,gold);oval(0,2,10,13,null,gold);pair(()=>oval(0,0,6,9,null,gold),26,15)
  }else if(mark==='spot'||mark==='dot'||mark==='trio'||mark==='pair'||mark==='diamond'){
   for(let [x,y,z]of [[-26,1,6],[-16,12,4],[23,-4,6],[26,9,3],[8,28,5]])
    if(mark==='diamond')at(x,y,.8,1,()=>path('M-5 -5h10v10h-10Z',color));else oval(x,y,z,z*.84,color,null,.45)
  }else if(mark==='chev'||mark==='teeth'){
   path('M-35 5 L-16 16 L0 6 L15 16 L35 2 L35 15 L17 26 L0 17 L-15 27 L-35 17Z',color)
  }else{
   if(!mark&&d%3===0&&d!==25){
    for(let i=0;i<3;i++)at(-24+i*9,5+i*7,.28,.52,()=>{oval(0,0,8-i,7-i,light(b),dark(b))})
   }else if(!mark&&d%3===1&&d>10){
    path('M-37 1 Q-4 39 38 15 L33 46 L-40 47Z',light(a))
    L('M-37 1 Q-4 39 38 15',light(b),2)
   }else{
   let n=mark==='stripe'?3:1+(v+d)%3
   at(0,0,angle,1,()=>{for(let i=0;i<n;i++)at(-33,-1+10*i,0,.91-i*.09,()=>path('M-5 -9 Q3 -1 21 3 Q8 7 -5 1Z',color))
    if(mark==='stripe'||v%2)at(32,7,0,-.8,()=>path('M-5 -8Q4 0 21 4Q10 7 -5 1Z',color))})
  }
  }
  function kIncludes(k){return parts.includes(k)}
  at(-10,-22,.62,1,()=>{oval(0,0,4.1,9,'#ffffffce');oval(1,13,1.8,2.6,'#ffffffb8')})
  c.restore()
  L(egg,mix(dark(a),pink,.3),line)
  parts.forEach(front)
  flourish()
  if(s.includes('costume_ash'))top(()=>{P('M-21 4Q-16 -19 0 -17Q21 -19 23 6Z',red);oval(15,3,19,4,red,ink)})
  else if(s.includes('costume')&&d===25)at(-14,-28,.42,.72,()=>[()=>star(gold),()=>bow(red),()=>bloom(5,pink),()=>feather(blue),()=>crystal(ink),()=>bow(purple)][+s.slice(-1)||0]())
  else if(s.includes('costume'))at(-13,-31,-.5,.7,()=>s.includes('queen')?star(gold):bow(b))
  if(v>=5)at(-16,18,0,.55,()=>{repeat(1+Math.floor(v/5),i=>jewel(i*10,-i*3,4.1,light(b)))})
  if(shiny)at(20,-16,.12,1,()=>spark(0,0,7,gold))
 })
 if(!small){spark(-37,-27,3.6,gold);spark(22,-44,4.5,shiny?pink:gold);spark(35,32,3.9,gold)}
 return cv
}


function render(f){
 return [false,true].map(small=>{
  const src=draw(f,small), width=src.width, pixels=src.getContext('2d').getImageData(0,0,width,width).data
  let left=width,right=0,top=width,bottom=0
  for(let i=3;i<pixels.length;i+=4){
   if(pixels[i]<12)continue
   const x=(i>>2)%width,y=Math.floor((i>>2)/width)
   if(x<left)left=x;if(x>right)right=x;if(y<top)top=y;if(y>bottom)bottom=y
  }
  if(!left||!top||right===width-1||bottom===width-1)throw Error('clip '+f.mob+' '+f.trait)
  const sw=right-left+1,sh=bottom-top+1,w=small?24:75,h=small?24:100,scale=Math.min((w-(small?1:4))/sw,(h-(small?1:6))/sh)
  const result=canvas(w,h),ctx=result.getContext('2d')
  if(!small){ctx.fillStyle='white';ctx.fillRect(0,0,w,h)}
  ctx.imageSmoothingQuality='high'
  ctx.drawImage(src,left,top,sw,sh,Math.floor((w-sw*scale)/2),Math.floor((h-sh*scale)/2),Math.round(sw*scale),Math.round(sh*scale))
  const raw=ctx.getImageData(0,0,w,h).data
  let value=''
  for(let i=0;i<raw.length;i+=8192)value+=String.fromCharCode(...raw.subarray(i,i+8192))
  src.width=0;result.width=0
  return btoa(value)
 })
}

