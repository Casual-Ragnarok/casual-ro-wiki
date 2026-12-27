// Node.js export for RO GRF 2.x. Run with an output path with Playwright Core installed.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),{chromium}=require('playwright-core')
if(!process.argv[2])throw Error('Pass the GRF artwork output directory')
const root=path.resolve(process.argv[2])
process.chdir(__dirname)
const forms=require('./forms.json'),templates={}, counts={}
for(let line of fs.readFileSync('traits.txt','utf8').trim().split(/\r?\n/)){
 let [i,...traits]=line.split(' ');for(let t of traits){if(templates[i])throw Error(i);templates[i++]=t}
}
const resources=require('./aliases.cjs')(forms)
const bmp=(id,kind)=>path.join(root,'data','texture/蜡历牢磐其捞胶',kind,resources.get(id)+'.bmp')
const actor=(id,ext)=>path.join(root,'data','sprite/酒捞袍',resources.get(id)+'.'+ext)
const act=fs.readFileSync(actor('1831159','act'))
const write=(file,buf)=>{fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,buf)}
function bitmap(base,w,h){
 const row=(w*3+3)&~3, buf=Buffer.alloc(row*h+54)
 buf.write('BM');for(let [i,v] of [[2,buf.length],[10,54],[14,40],[18,w],[22,h],[26,1],[28,24],[34,h*row]])buf.writeUInt32LE(v,i)
 const raw=Buffer.from(base,'base64'),palette=[0xff00ff],pixels=[]
 for(let i=0;i<w*h;i++){
  const x=i%w,y=Math.floor(i/w),p=54+row*(h-y-1)+x*3
  let color=raw[i*4+3]<99?0xff00ff:raw.readUIntBE(i*4,3)
  if(w===24){
   let n=palette.indexOf(color)
   if(n<0&&palette.length<256){n=palette.length;palette.push(color)}
   if(n<0){
    let best=1e7
    for(let j=1;j<palette.length;j++){
     let score=0;for(const delta of [0,8,16])score+=(((palette[j]>>delta)&255)-((color>>delta)&255))**2
     if(score<best){best=score;n=j}
    }
    color=palette[n]
   }
   pixels.push(n)
  }
  buf.writeUIntLE(color,p,3)
 }
 return {buf,pixels,palette}
}
function sprite({pixels,palette}){
 const data=[]
 for(let i=0;i<pixels.length;i++){
  data.push(pixels[i]);if(pixels[i])continue
  let count=1;while(pixels[i+1]===0&&count<255){count++;i++}data.push(count)
 }
 const buf=Buffer.alloc(14+data.length+1024)
 buf.set([83,80,1,2,1,0,0,0,24,0,24,0]);buf.writeUInt16LE(data.length,12);buf.set(data,14)
 palette.forEach((v,i)=>buf.writeUIntBE(v,14+data.length+i*4,3))
 return buf
}
function verify(id){
 const sm=fs.readFileSync(bmp(id,'item')),lg=fs.readFileSync(bmp(id,'collection')),spr=fs.readFileSync(actor(id,'spr'))
 if(sm.length!==1782||lg.length!==22854||!fs.readFileSync(actor(id,'act')).equals(act))throw Error(id)
 const stop=14+spr.readUInt16LE(12)
 let pixels=[]
 for(let i=14;i<stop;i++){let n=spr[i];if(n)pixels.push(n);else pixels.push(...Array(spr[++i]).fill(0))}
 if(pixels.length!==576||!pixels.includes(0)||!pixels.some(Boolean)||stop+1024!==spr.length)throw Error('bad SPR '+id)
 pixels.forEach((n,i)=>{const rgb=sm.readUIntLE(54+(23-Math.floor(i/24))*72+i%24*3,3);if(rgb!==spr.readUIntBE(stop+n*4,3))throw Error('mismatch '+id)})
 return [lg,sm].map(data=>crypto.createHash('sha256').update(data).digest('hex'))
}
async function run(){
 const browser=await chromium.launch({channel:'chrome',headless:true})
 const page=await browser.newPage({offline:true})
 try{
 await page.addScriptTag({content:fs.readFileSync('render.js','utf8')})
 await page.evaluate(async src=>init(src),'data:image/png;base64,'+fs.readFileSync('shell.png').toString('base64'))
 let all=[],bad=[]
 for(let f of forms){
  f.n=counts[f.dex]||0;counts[f.dex]=f.n+1;f.trait=templates[f.dex]
  if(!f.trait)throw Error(f.id)
  all.push(f)
 }
 for(let i=0;i<all.length;i+=25){
  const rows=all.slice(i,i+25)
  const bits=await page.evaluate(batch=>batch.map(f=>{
    if(f.id==='1831159')return null
    try{return render(f)}catch(e){return e.message}
  }),rows)
  rows.forEach((f,j)=>{
   const pair=bits[j],id=f.id
   if(typeof pair==='string'){bad.push(pair);return}
   if(pair&&process.argv[3]!=='verify'){
    const sm=bitmap(pair[1],24,24)
    write(bmp(id,'collection'),bitmap(pair[0],75,100).buf)
    write(bmp(id,'item'),sm.buf);write(actor(id,'spr'),sprite(sm));write(actor(id,'act'),act)
   }
   const [l,s]=verify(id); f.large=l;f.small=s
  })
  if(i%200===0)console.log(i,'/',all.length)
 }
 console.log('Failures',bad.length,bad.slice(0,12),'distinct',new Set(all.map(v=>v.large)).size,new Set(all.map(v=>v.small)).size)
 if(bad.length)throw Error(bad[0])
 const list=all.map(f=>[f.id,f.mob,f.dex,f.name,f.shape,f.alias,f.trait,f.resource,'data',f.large,f.small])
 write('eggs.tsv','\ufeff'+'ItemId\tMobId\tDex\tName\tForm\tAegisName\tFeatures\tResource\tFolder\tCollectionHash\tItemHash\n'+list.map(line=>line.join('\t')).join('\n')+'\n')
 } finally {await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})

