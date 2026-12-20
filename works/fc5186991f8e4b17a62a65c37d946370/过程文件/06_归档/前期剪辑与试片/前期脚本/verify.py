from projects import *
import math,re,concurrent.futures as cf, numpy as np
def get(cmd,**opts):return sp.check_output(cmd,**opts)
def run(job):
 i,m=job;d,data,name,b=info(i);q=read(d/'plan.json');vert=m=='v';mov=next(b.glob('*竖屏版.mp4' if vert else '*横屏B站版.mp4'))
 raw=sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,duration,width,height,avg_frame_rate,nb_frames','-of','json',mov]);vv,aa=json.loads(raw)['streams']
 assert vv['nb_frames']==str(q['frames']+vert) and vv['avg_frame_rate']=='30/1' and abs(float(vv['duration'])-float(aa['duration']))<.04
 snd=sp.run(['ffmpeg','-nostats','-hide_banner','-i',mov,'-vn','-af','silencedetect=noise=-30dB:d=0.3,ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr
 db=float(re.findall(r'I:\s*(-?[\d.]+) LUFS',snd)[-1]);peak=float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',snd)[-1]);sil=[l for l in snd.splitlines() if 'silence_' in l]
 ch=dict(video=vv,audio=aa,lufs=db,peak=peak,sil=sil)
 if vert:
    cover=next((b/'03_封面文件').glob('封面_首帧*.png'))
    for j in (0,1):
        logs=sp.run(['ffmpeg','-nostats','-hide_banner','-i',mov,'-i',cover,'-filter_complex',f'[0:v]trim=start_frame={j}:end_frame={j+1},setpts=PTS-STARTPTS,format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]psnr','-an','-frames:v','1','-f','null','-'],capture_output=True,text=True,check=True).stderr
        ch['psnr'+str(j)]=float(re.search('average:([.0-9]+)',logs)[1])
    assert ch['psnr0']>=35 and ch['psnr1']<27
 # 每秒抽 5 帧，在图解区单独检查可见内容，排除常驻章节、主题、台词。
 ww,hh=(270,480) if vert else (480,270)
 cmd=['ffmpeg','-v','error','-xerror','-i',mov,'-an','-vf',f'fps=5,scale={ww}:{hh}:flags=area,format=gray','-f','rawvideo','-']
 arr=np.frombuffer(get(cmd),dtype='uint8').reshape((-1,hh,ww))
 zone=arr[:,287:339,10:260] if vert else arr[:,109:187,321:469]
 white=(zone>110).mean(axis=(1,2))
 counts=[];sims=[]
 for f in q['fx']:
    k=round(((f['in']+f['out'])/2)*5)
    samples=white[math.ceil((f['in']+.4)*5):math.floor((f['out']-.08)*5)]
    counts.append([f['id'],round(float(samples.max()),4)])
 # 画面变化取去除进度条的帧差，统计最长近似静止区间。
 prev=None;static=mx=0
 for x in arr:
    static=static+1 if prev is not None and np.count_nonzero(np.abs(x[24:].astype('int16')-prev[24:])>=12)<30 else 0
    mx=max(mx,static);prev=x
 ch.update(counts=counts,missing=[a for a,r in counts if r<.001],static=round(mx/5,2),sampled=len(arr))
 save(d/(m+'.qa.json'),ch);print(i,m,str({k:v for k,v in ch.items() if k not in ('counts','video','audio')})[:480],flush=True)
 assert not sil and -16<=db<=-14 and peak<=-1 and not ch['missing']
def preview(i):
 d,data,name,b=info(i);q=read(d/'plan.json')
 for m in ['v','h']:
    vert=m=='v';mov=next(b.glob('*竖屏版.mp4' if vert else '*横屏B站版.mp4'))
    grid='4x2' if vert else '2x4'
    points=[1.8]+[.5*(f['in']+f['out']) for f in q['fx'] if f['type']=='白板细节']+[q['total']*.8,q['total']*.93,q['total']-.7]
    points=sorted(points[:8])
    sp.run(['ffmpeg','-v','error','-y','-i',mov,'-vf',"select='"+'+'.join('eq(n,'+str(round(k*30))+')' for k in points)+f"',scale={252 if vert else 560}:-2,tile={grid}",'-an','-frames:v','1',d/(m+'-qa.png')],check=True)
with cf.ThreadPoolExecutor(3) as pool:
 jobs=[pool.submit(run,(i,m)) for i in [1,2] for m in 'vh']+[pool.submit(preview,i) for i in (1,2)]
 for j in jobs:j.result()
