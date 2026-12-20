from common import *
from check_plan import verify
from audit_coverage import audit
import re,numpy as np
from PIL import Image
i=int(sys.argv[1]);v=sys.argv[2]=='v';key='竖屏' if v else '横屏'
q,name,orig,base,d=project(i)
s=d/'分镜';p=d/'验收'
spec,rows,ver,_=verify(s/'任务.json',s/'分镜.json',s/'确认.json',True)
active=[r for r in rows if r.get('asset')]
log=read(p/(key+'实轨.json'));assert len(log)==len(active)
f=target(i,v)
raw=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
vid,snd=raw['streams'][:2];N=q['frames'];w,h=(2160,3840)if v else (3840,2160)
assert (w,h)==(vid['width'],vid['height']) and vid['avg_frame_rate']=='30/1' and int(vid['nb_frames'])==N+v
assert abs(float(vid['duration'])-float(snd['duration']))<.035 and len(raw['chapters'])==len(spec['chapters'])
audio=sp.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-vn','-af','silencedetect=noise=-30dB:d=0.3,ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr
lufs=float(re.findall(r'I:\s*(-?[\d.]+) LUFS',audio)[-1]);peak=float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',audio)[-1]);sil=[l for l in audio.splitlines()if 'silence_start' in l]
print(i,key,lufs,peak,len(sil),flush=True)
dat=dict(file=f.name,frameCount=N+v,width=w,height=h,seconds=float(vid['duration']),fps=30,chapters=len(raw['chapters']),audio=float(snd['duration']),lufs=lufs,peak=peak,silences=sil,sha256=sha(f),version=ver)
shots=p/(key+'抽帧');shots.mkdir(exist_ok=True)
indices={0:'开头',1:'第一帧后',N//2:'中间',N-3:'结尾'}
bounds=[]
for r,a in zip(active,log):
 lo,hi=round(a['in']*30),round(a['out']*30)
 sid=r.get('scene',r['id']);bounds.append((lo,hi,sid))
 for k,t in [('前',lo-1),('入',lo+4),('中',(lo+hi)//2),('末',hi-5)]:indices[t]=sid+k
 if r.get('scene'):
  for j,step in enumerate(read(s/'制作'/(sid+'-timing.json'))):
   indices.setdefault(min(hi-6,round((step['start']+step['dur'])*30)+1),sid+'动作'+str(j+1))
ww,hh=w//8,h//8
pr=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','3','-i',f,'-an','-filter_threads','2','-vf',f'scale={ww}:{hh}:flags=bilinear:in_color_matrix=bt709,format=rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
scene=0;statics=[];snaps={};metrics=[]
for k in range(-int(v),N):
 frame=np.frombuffer(pr.stdout.read(ww*hh*3),np.uint8).reshape(hh,ww,3)
 if k in indices or k==-1:
  im=Image.fromarray(frame);snaps[k]=im;im.save(shots/(f'{k+int(v):05}_'+indices.get(k,'封面')+'.jpg'),quality=92)
 if k%6==0:assert frame.mean()>25,(k,'black')
 if scene>=len(bounds):continue
 lo,hi,sid=bounds[scene]
 if not lo<=k<hi:continue
 if active[scene]['pick']=='annotation':zone=frame[63:176,20:180] if v else frame[34:148,14:171]
 else:zone=frame[245:361,31:239] if v else frame[69:203,239:479]
 arr=zone.astype(np.int16)
 if k==lo:ref=arr;last=k;mx=0;count=0
 if np.count_nonzero(np.abs(arr-ref)>16)>30:
  mx=max(mx,k-last);last=k;count+=1;ref=arr
 if k==hi-1:
  span=round(max(mx,hi-last)/30,3);statics.append(span)
  metrics.append([sid,span,count])
  print(sid,span,count,flush=True);scene+=1
assert not pr.stdout.read(1) and pr.wait()==0 and len(metrics)==len(active)
dat.update(longest=max(statics),metrics=metrics,added=round(sum(x['out']-x['in']for x in log if x['kind']!='annotation')/q['total']*100,1),charactersPer10s=round(q['chars']*10/q['total'],2))
if v:
 cover=np.asarray(Image.open(d.parent/'03_封面文件/首帧_4K.png').convert('RGB').resize((ww,hh))).astype(float)
 dat['firstFrameError']=[round(float(np.abs(cover-np.asarray(snaps[t])).mean()),2) for t in (-1,0)]
 assert dat['firstFrameError'][0]<8<dat['firstFrameError'][1]
def sheet(images,cols,file,scale):
 tw=int(ww*scale);th=int(hh*scale);img=Image.new('RGB',(cols*tw,math.ceil(len(images)/cols)*th),'#f5f1e2')
 for j,x in enumerate(images):img.paste(x.resize((tw,th)),(j%cols*tw,j//cols*th))
 img.save(file,quality=93)
sheet([snaps[t] for t in (2*15 if 30 in snaps else 1,N//2,N-3)],3 if v else 1,p/(key+'首中尾.jpg'),1.0)
sheet([snaps[hi-5] for lo,hi,sid in bounds],6 if v else 4,p/(key+'逐镜.jpg'),.66 if v else .72)
dat['ok']=False
save(p/(key+'.json'),dat)
assert -16<=lufs<=-14 and peak<=-1 and not sil and min(x[2]for x in metrics)>3
audit(log,q['total'],statics,rows)
dat['ok']=True;save(p/(key+'.json'),dat)
print('verified',i,key,dat['added'],max(statics))
