from projects import *
import subprocess as sp, numpy as np, concurrent.futures as cf,wave,re
def run(i):
 d,data,name,b=info(i);q=read(d/'plan.json'); v=data['streams'][0];w,h=v['width'],v['height'];mov=data['path']; out=b/'05_过程素材/08_视频预览与小样'/f'底片_无字幕无进度条_{name}.mp4'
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
 # 从可变帧率录屏按原时间采样，变速只跳画面帧，不改变音高。
 times=[int(15*(r['src']+(k+.5)/r['n']*(r['end']-r['src']))) for r in q['clips'] for k in range(r['n'])]
 dec=sp.Popen(['ffmpeg','-v','error','-i',mov,'-an','-vf','fps=15,format=yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
 enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','yuv420p','-framerate','30','-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','13','-threads','5','-c:a','aac','-b:a','160k','-movflags','faststart',out],stdin=sp.PIPE)
 j=-1
 for t in times:
    while j<t:
        block=dec.stdout.read(w*h*3//2);j+=1
        if not block:raise ValueError('frame not available')
    enc.stdin.write(block)
 enc.stdin.close();dec.stdout.read();dec.wait();assert enc.wait()==0
 print('done',i,out,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(run,[1,2]))
