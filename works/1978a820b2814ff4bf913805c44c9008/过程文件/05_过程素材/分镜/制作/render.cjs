const fs=require('fs'),path=require('path')
process.chdir(path.resolve(__dirname,'..'))
const {loadImage,Path2D}=require('@napi-rs/canvas'),{setup,ink,encode,clamp,ease}=require('./ink.cjs')
const read=f=>JSON.parse(fs.readFileSync(f)),plan=read('分镜.json'),spec=read('任务.json'),scenes=read('制作/paths.json')
const lerp=(a,b,u)=>a+(b-a)*u
function mark(c,box,u,opacity=1,color='#c5502c'){
 if(u<=0||opacity<=0)return
 c.save();c.globalAlpha=opacity;c.lineWidth=3.6;c.lineCap='round';c.strokeStyle=color
 let p=new Path2D();p.roundRect(...box,9)
 c.stroke(u>=1?p:p.trim(0,ease(u)));c.globalAlpha=opacity*ease(u)*.09;c.fillStyle='#f2a329';c.fill(p);c.restore()
}
const crops={
 S04:[[18,294,345,224],[[.08,61,357,33,27],[1.4,93,357,34,27],[2.7,124,357,151,27],[5.62,62,386,174,26],[7.24,62,387,173,51]]],
 S12:[[26,511,364,147],[[0,59,566,58,60],[1,177,566,55,60],[2.7,291,566,62,60]]],
 S17:[[31,374,700,211],[[0,68,394,77,50],[.55,509,394,125,50],[1.1,69,531,74,50],[1.65,511,531,76,50],[3.46,68,394,77,50],[4.12,65,449,175,65]]],
 S24:[[29,518,262,216],[[0,72,578,58,54],[2.15,186,578,62,54],[5.43,70,630,90,29]]],
 S32:[[15,509,310,108],[[0,47,538,213,46],[2.55,52,538,49,46],[3.04,105,538,49,46],[3.51,158,538,49,46],[3.95,211,538,50,46]]]
}
function detail(c,id,img,t,len){
 let [area,keys]=crops[id], [x,y,w,h]=area
 let k=Math.min(659/w,344/h)*(1+.045*ease(t/len))
 c.save();c.translate(360,202.5);c.scale(k,k);c.translate(-x-w/2,-y-h/2)
 c.imageSmoothingQuality='high'
 c.drawImage(img,x,y,w,h,x,y,w,h)
 keys.forEach(([s,...box],j)=>{
  let a=keys[j+1]?.[0]??len
  if(id=='S17'&&j<4)a=3.37
  if(id=='S32'&&j>0)a=keys[j+1]?.[0]??len
  mark(c,box,(t-s)/Math.min(.45,(a-s)*.6),1-ease((t-a+.12)/.23))
 })
 c.restore()
}
function annotation(c,id,t){
 c.fillStyle='#000';c.fillRect(0,0,856,854)
 if(id=='S03'){
  let u=ease((t-1.04)/.55),v=ease((t-3.83)/.64),q=[44,233,748,357].map((x,i)=>lerp(lerp(x,[31,229,774,390][i],u),[52,304,238,208][i],v))
  mark(c,q,t/.72,1,'#ffffff')
  if(t>1.56&&t<4.34)for(let [j,[x,y,w]] of [[58,356,166],[498,356,178],[60,563,243],[500,563,223]].entries()){
   let a=ease((t-1.56-j*.46)/.36);c.strokeStyle='white';c.lineWidth=5;c.beginPath();c.moveTo(x,y);c.lineTo(x+w*a,y);c.stroke()
  }
 }else{
  mark(c,[49,307,188,58],t/.39,1-ease((t-1.15)/.5),'#fff')
  let p=new Path2D('M255 338Q369 270 485 338L461 339M485 338L475 316')
  c.strokeStyle='#fff';c.lineWidth=5;c.lineCap='round';c.stroke(p.trim(0,ease((t-.37)/1.05)))
  mark(c,[494,305,187,61],(t-1.19)/.45,1,'white')
  if(t>2.4){c.beginPath();c.moveTo(560,351);c.lineTo(560+86*ease((t-2.4)/.7),351);c.stroke()}
 }
}
const pulses={L01:[[8.54,127,123],[10.55,578,125],[11.64,360,307],[13.02,358,310]],L02:[[39.6,160,295],[44.44,528,155]],L04:[[79.22,448,106],[88,564,299]],L05:[[94.1,225,205]],L08:[[143.65,195,194]],L11:[[197.86,146,127],[199.08,211,326]],L14:[[230.44,222,261]],L15:[[258.85,335,202]],L18:[[299.26,124,162],[300.04,586,135]]}
async function run(r){
 let [a,b]=r.range,n=Math.ceil((b-a)*30-1e-5),ann=r.pick=='annotation'
 let arr=r.scene?setup(scenes[r.scene],r.options[0].beats,b):null
 if(r.scene==='L01'){
  const last=arr.at(-1),ratio=.86/last.dur
  for(let path of last.layer){path.start=last.start+(path.start-last.start)*ratio;path.duration*=ratio}
  last.dur=.86
 }
 if(arr)fs.writeFileSync('制作/'+r.scene+'-timing.json',JSON.stringify(arr.map(({start,dur,layer},i)=>({cue:r.options[0].beats[i],start,dur,paths:layer.length,boxes:layer.map(x=>x.box)}))))
 let img=crops[r.id]?await loadImage(spec.segments.find(x=>x.id==r.id).frame):null
 await encode(r.asset,n,(c,t)=>{
  if(ann){c.scale(720/856,405/854);annotation(c,r.id,t);return}
  c.fillStyle=img?'#f7f3e8':'#fffbf2';c.fillRect(0,0,720,405)
  if(img){detail(c,r.id,img,t,b-a);return}
  for(let [s,x,y] of pulses[r.scene]||[]){
    let u=(t+a-s)/1.2;if(u<0||u>1)continue
    c.save();c.globalAlpha=Math.sin(Math.PI*u)*.50;c.fillStyle='#ffdb84';c.beginPath();c.arc(x,y,64+ease(u)*18,0,7);c.fill();c.restore()
  }
  ink(c,arr,t+a+.032)
 },ann?856:2176,ann?854:1224)
 console.log(r.scene||r.id,'done',n)
}
let queue=plan.filter(r=>r.asset&&(!process.argv[2]||process.argv.slice(2).includes(r.scene||r.id)))
async function work(){while(queue.length)await run(queue.shift())}
Promise.all([work(),work()]).catch(e=>{console.error(e);process.exit(1)})
