from pathlib import Path
from notes import updates,motion,alternatives
import json,sys,hashlib,csv,math
p=Path(__file__).resolve().parents[1];root=p.parent
sys.path.insert(0,str(root/'jacob-cut/scripts'))
from check_plan import verify
from review_inputs import task_version
d=json.loads((p/'制作/时间基准.json').read_text())
src=Path(d['src'])
assert src.name=='原片_CleanShot_2026-12-19.mp4'
cap=d['captions']
clips=d['clips']
assert sum(x['n'] for x in clips)==d['frames']
def clock(x):
 t=round(x*100)
 return f'{t//6000:02d}:{t//100%60:02d}.{t%100:02d}'
def raw(t,end=False):
 if end:t-=.0001
 for x in clips:
  k=t*30-x['frame']
  if 0<=k<x['n']:return round(x['src']+(x['end']-x['src'])*k/x['n'],3)
 return clips[-1]['end']
def dump(x):return json.dumps(x,ensure_ascii=False,indent=2)
def save(name,x):(p/name).write_text(dump(x))
rows=[l.split('|') for l in (p/'制作/方案.txt').read_text().splitlines()]
chaps=[(0,'岗位全景'),(11,'销售'),(31,'售前'),(55,'市场与运营'),(91,'产品与项目'),(130,'研发与算法'),(181,'职能与回顾')]
def ch(i):return max(k for k,(j,_) in enumerate(chaps) if i>=j)
sections=[];plan=[];n=0
ends={1:13.86,2:48.48,3:69.51,4:89.5,5:104.1,6:124,7:139.75,8:152.6,9:163.74,10:186.68,11:201.8,12:213.09,13:221.06,14:235.97,15:264.32,16:278.47,17:289.15,18:303.16,19:314.9,20:324.23,21:339.96,22:363.43,23:368.4}
other={11:(15.2,21.9),15:(23,30.95),31:(49.07,53.37),59:(105.22,110.22),91:(169.61,175.94),134:(245,252.74),181:(345.43,350.32)}
for ix,r in enumerate(rows):
 a,ty,q,fr,idea,why,risk=r[:7]
 i=int(a); j=int(rows[ix+1][0]) if ix+1<len(rows) else len(cap)
 lo=cap[i][0];hi=cap[j][0] if j<len(cap) else round(d['total'],6)
 sframe=f'源帧/{int(fr):03}.jpg'
 vis='岗位地图以市场四格为主，右下保留讲述者。' if int(fr)<280 else '产研四栏可见，右下角人像挡住部分算法区。' if int(fr)<555 else '职能栏进入画面，行政没有独立列出。' if int(fr)<590 else '视图返回开头三类岗位标题。'
 label='S%02d'%(ix+1)
 task=dict(id=label,chapter=ch(i)+1,span=[lo,hi],question=q,sourceSpan=[raw(lo),raw(hi,True)],captionIds=[i+1,j],cue=' / '.join(x[2] for x in cap[i:j]),need=ty if len(r)==8 and ty not in ('annotation','evidence') else 'context' if ty=='hold' else 'proof',frame=sframe)
 row=dict(id=label,visible=vis,options=[],reason=why,risk=risk)
 source=f'原片 {fr} 秒 · {sframe}'
 if ty=='hold':
  row.update(pick=ty,layout='original',options=[dict(type='hold',idea=idea)])
 elif ty in ('evidence','annotation'):
  row.update(pick=ty,layout='inset' if ty=='evidence' else 'mark',options=[dict(type=ty,idea=idea,source=source),dict(type='hold',idea=r[7])],range=list(other[i]),asset='待制作/'+label+'.mp4')
 else:
  n+=1;name='L%02d'%n
  idea=alternatives[n-1]
  beats=[]
  for k,item in enumerate(r[7].split('/')):
   idx,action=item.split(' ',1);idx=int(idx)
   if (n,k)==(6,0):idx=65
   if (n,k)==(16,0):idx=144
   if (n,k)==(21,0):idx=176
   assert i<=idx<j
   beats.append([cap[idx][0],cap[idx][2],action])
  if n in updates:
   rev=updates[n];actions=rev[0].split('/')
   if len(actions)==len(beats):
    for beat,action in zip(beats,actions):beat[2]=action
   else:
    beats[{2:2,22:1}.get(n,-1)][2]=actions[0]
   row['risk']=rev[1]
   if len(rev)>2:row['reason']=rev[2]
  row['motion']=motion[n-1].replace('；','。')
  task['anchors']=[x[:2] for x in beats]
  frames=[f'线稿/{name}-{b+1}.svg' for b in range(len(beats))]
  assert all((p/f).exists() for f in frames)
  art=dict(type='line_art',idea=''.join(x[-1] for x in beats),beats=beats,frames=frames,sketch=frames[-1])
  row.update(scene=name,pick='line_art',layout='inset',range=[beats[0][0],ends[n]],asset=f'待制作/{name}.mp4',options=[art,dict(type='annotation',idea=idea,source=source) if n in (1,3,15) else dict(type='hold',idea=idea) if n==23 else dict(type='concept',idea=idea)])
 sections.append(task);plan.append(row)
brief=dict(source=f"{src.name} / 139 段剪辑映射 / 30 fps / {d['frames']} 帧，源时码仅作定位",timebase='剪辑计划秒',sourceDuration=d['sourceDuration'],window=[0,round(d['total'],6)],require_new_visual=True,chapters=[dict(name=t,start=cap[i][0]) for i,t in chaps],segments=sections)
save('任务.json',brief)
lock=p/'任务.lock'
if not lock.exists():lock.write_text(task_version(brief))
save('分镜.json',plan)
_,_,version,report=verify(p/'任务.json',p/'分镜.json')
print(version,report)
report['version']=version
for k in ['line_art','evidence','annotation']:
 report[k]=round(sum(row['range'][1]-row['range'][0] for row in plan if row['pick']==k),3)
print(report)
save('初案预检.json',report)
with (p/'时间映射.csv').open('w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['片段','原片入点','原片出点','计划入点','计划出点','速率','此前移除秒数'])
 prev=0
 for k,x in enumerate(clips):
  w.writerow([k+1,clock(x['src']),clock(x['end']),clock(x['frame']/30),clock((x['frame']+x['n'])/30),x['rate'],round(x['src']-prev,3)])
  prev=x['end']
 w.writerow(['尾部留白',clock(prev),clock(d['sourceDuration']),'','','',round(d['sourceDuration']-prev,3)])
with (p/'全片镜头表.csv').open('w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['段','幕','章节','语义起','语义止','原片起','原片止','画面','入点','出点','问题','选用','另案','理由','风险','台词'])
 for t,r in zip(sections,plan):
  w.writerow([t['id'],r.get('scene',''),chaps[t['chapter']-1][1],*map(clock,t['span']),*map(clock,t['sourceSpan']),r['pick'],*([clock(x) for x in r['range']] if 'range' in r else ['','']),t['question'],r['options'][0]['idea'],r['options'][1]['idea'] if len(r['options'])>1 else '',r['reason'],r['risk'],t['cue']])
