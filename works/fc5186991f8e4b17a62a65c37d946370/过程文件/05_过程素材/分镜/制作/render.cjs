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
const crops=Object.fromEntries(plan.filter(x=>x.pick=='evidence').map(x=>[x.id,[x.area,x.marks]]))
function detail(c,id,img,t,len){
 let [area,keys]=crops[id], [x,y,w,h]=area
 let k=Math.min(659/w,344/h)*(1+.045*ease(t/len))
 c.save();c.translate(360,202.5);c.scale(k,k);c.translate(-x-w/2,-y-h/2)
 c.imageSmoothingQuality='high'
 c.drawImage(img,x,y,w,h,x,y,w,h)
 keys.forEach(([s,...box],j)=>{
  let a=keys[j+1]?.[0]??len
  
  
  mark(c,box,(t-s)/Math.min(.45,(a-s)*.6),1-ease((t-a+.12)/.23))
 })
 c.restore()
}
const pulses={L01:[[21.14,265,188],[24.52,554,290]],L04:[[90.42,141,182]],L11:[[181.3,174,198]],L16:[[256.7,185,222]],L19:[[300.8,602,258],[302.86,483,96],[304.3,344,224]],L20:[[315.01,121,175],[323.63,587,115]],L21:[[342.14,138,151]],L22:[[362.2,593,264]]}
async function run(r){
 let [a,b]=r.range,n=Math.ceil((b-a)*30-1e-5),ann=r.pick=='annotation'
 let arr=r.scene?setup(scenes[r.scene],r.options[0].beats,b):null
 if(arr)fs.writeFileSync('制作/'+r.scene+'-timing.json',JSON.stringify(arr.map(({start,dur,layer},i)=>({cue:r.options[0].beats[i],start,dur,paths:layer.length,boxes:layer.map(x=>x.box)}))))
 let img=crops[r.id]?await loadImage(r.sourceFrame):null
 await encode(r.asset,n,(c,t)=>{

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
