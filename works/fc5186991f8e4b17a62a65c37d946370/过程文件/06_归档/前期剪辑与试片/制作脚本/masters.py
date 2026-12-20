from common import *
import bisect
import subprocess as sp, numpy as np, concurrent.futures as cf,wave,re
def run(i):
 d,data,name,b=info4(i);q=read(d/'plan.json'); v=data['streams'][0];w,h=v['width'],v['height'];mov=data['path']; out=d/'剪辑底片.mp4';assert Path(mov)==Path(q['src'])
 signal=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',mov,'-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4')
 signal=np.pad(signal,([0,710,129][i],0));samples=[]
 for r in q['clips']:
    x=signal[round(r['src']*48000):round(r['end']*48000)].copy()
    fade=np.linspace(0,1,220);x[:220]*=fade;x[-220:]*=fade[::-1];samples.append(x)
 def process(g):
    xx=np.concatenate([s for s,r in zip(samples,q['clips']) if g['start']<=r['frame']<g['start']+g['n']])
    need=g['n']*1600;factor=len(xx)/need
    buff=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={factor},apad,atrim=end_sample={need}','-f','f32le','-'],input=xx.tobytes())
    return buff
 with cf.ThreadPoolExecutor(4) as pool:audio=b''.join(pool.map(process,q['groups']))
 wav=d/'mix.wav';sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-af','highpass=f=63,acompressor=threshold=0.13:ratio=2:attack=7:release=75,loudnorm=I=-15.4:LRA=8:TP=-2.0,aresample=48000','-ar','48000',wav],input=audio,check=True)
 print('audio',i,flush=True)

 times=[r['src']+(k+.5)/r['n']*(r['end']-r['src']) for r in q['clips'] for k in range(r['n'])]
 stamps=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',mov]))['packets']
 pts=sorted(float(k['pts_time'])for k in stamps)
 index=[max(0,bisect.bisect_right(pts,t)-1)for t in times]
 assert index==sorted(index)
 save(d/'原片逐帧映射.json',dict(sourcePts=pts,frames=index))
 dec=sp.Popen(['ffmpeg','-v','error','-i',mov,'-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
 enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','yuv420p','-framerate','30','-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','0','-threads','4','-c:a','aac','-b:a','192k','-movflags','faststart',out],stdin=sp.PIPE)
 j=-1
 for t in index:
    while j<t:
        block=dec.stdout.read(w*h*3//2);j+=1
        if len(block)!=w*h*3//2:raise ValueError('missing frame')
    enc.stdin.write(block)
 enc.stdin.close();dec.stdout.read();assert dec.wait()==0 and enc.wait()==0
 print('done',i,out,flush=True)
if __name__=='__main__':
 for i in (1,2):
    q,name,orig,base,d=project(i)
    work=W/str(i);src=Path(q['src'])
    shutil.copy2(src,d/'原片'/src.name)
    assert sha(src)==sha(d/'原片'/src.name)
    shutil.copy2(work/'plan.json',d/'plan.json')
    for p in (orig/'01_稿件').glob('*'):
        if '画面安排' not in p.name:shutil.copy2(p,d.parent/'01_稿件'/p.name)
    for p in (orig/'05_过程素材/09_字幕与校对').glob('*'):
        if p.suffix in ('.md','.json') and p.name!='特效表.json':shutil.copy2(p,d/p.name)
    for p in orig.glob('*.png'):shutil.copy2(p,base/p.name)
    shutil.copy2(next((orig/'03_封面文件').glob('封面_首帧*')),d.parent/'03_封面文件/首帧.png')
    style=json.loads(sp.check_output([ROOT/'run','python',ROOT/'Jacob风格库/jacob-pipeline/scripts/choose.py','--profile','cut-cover-publish','--stage','cut',src]))
    save(d/'预设.json',style)
    save(d/'原片摘要.json',dict(path=str(src),sha256=sha(src),duration=q['sourceDuration'],name=name))
    for k,query in enumerate((name,'线稿' if i==1 else '白板 耗时')):
        with (d/('检索%d.json'%k)).open('wb') as f:
            sp.run([ROOT/'run','python',ROOT/'jacob-publish/scripts/assets.py','suggest',orig,'--query',query,'--limit','4'],stdout=f,check=True)
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(run,[1,2]))
