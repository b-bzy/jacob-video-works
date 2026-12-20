from common import *
from check_plan import verify
q,name,orig,base,d=project(2)
s=d/'分镜'
_,_,version,_=verify(s/'任务.json',s/'分镜.json')
save(s/'确认.json',dict(decision='approved',reviewer='agent',mode='自主审稿',version=version,confirmation='用户委托“完整的用这个skill，Jacob这个skill，把这个两个项目的原文件全部都跑一遍”。由执行者自审并通过本版，未作用户逐幕确认。',notes='按触发字幕核对23幕，7处原片取证。视频号冲突数据不另作卡片，计划用虚线和标题区分。'))
verify(s/'任务.json',s/'分镜.json',s/'确认.json')
shutil.copy2(ROOT/'jacob-ink/scripts/ink.cjs',s/'制作/ink.cjs')
script=(project(1)[-1]/'分镜/制作/render.cjs').read_text()
script=script[:script.index('const crops=')]+"""const crops=Object.fromEntries(plan.filter(x=>x.pick=='evidence').map(x=>[x.id,[x.area,x.marks]]))
"""+script[script.index('function detail'):]
script=script[:script.index('function annotation')]+"""const pulses={L01:[[21.14,265,188],[24.52,554,290]],L04:[[90.42,141,182]],L11:[[181.3,174,198]],L16:[[256.7,185,222]],L19:[[300.8,602,258],[302.86,483,96],[304.3,344,224]],L20:[[315.01,121,175],[323.63,587,115]],L21:[[342.14,138,151]],L22:[[362.2,593,264]]}
"""+script[script.index('async function run'):]
script=script[:script.index(" if(r.scene==='L01')")]+script[script.index(' if(arr)fs.writeFileSync'):]
script=script.replace("spec.segments.find(x=>x.id==r.id).frame","r.sourceFrame")
script=script.replace("if(id=='S17'&&j<4)a=3.37","").replace("if(id=='S32'&&j>0)a=keys[j+1]?.[0]??len","")
script=script.replace("  if(ann){c.scale(720/856,405/854);annotation(c,r.id,t);return}","")
(s/'制作/render.cjs').write_text(script)
sp.run(['node',s/'制作/render.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True)
print(verify(s/'任务.json',s/'分镜.json',s/'确认.json',True)[2:])
