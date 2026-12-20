from common import *
import numpy as np,time,bisect
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from check_plan import verify
i=int(sys.argv[1]);v=sys.argv[2]=='v';key='竖屏' if v else '横屏'
q,name,orig,base,d=project(i)
s=d/'分镜'
spec,rows,version,report=verify(s/'任务.json',s/'分镜.json',s/'确认.json',True)
N=q['frames'];master=d/'剪辑底片.mp4'
dest=d/'验收/试讲到发布_原声片段.mp4';assert not v and i==2
chap=spec['chapters']
cap=q['captions'];heads=read(D/('bheads.json' if i==1 else 'wheads.json'))
fr=lambda x:round(30*x)
ci=[fr(x['start']) for x in chap]
si=[fr(x[0]) for x in cap]
hi=[fr(x[0]) for x in heads]
def idx(a,j):return max(0,bisect.bisect_right(a,j)-1)
clips=[(fr(r['range'][0]),fr(r['range'][1]),r)for r in rows if r.get('asset')]
vw,vh=(2160,3840)if v else (3840,2160)
aw,ah,ax,ay=(2160,1792,0,164)if v else(1904,1600,0,156)
bw,bh,bx,by=(1664,936,248,1956)if v else (1920,1080,1912,548)
sw,sh=(856,854)if i==1 else (870,836)
sy=124 if i==1 else 98
sourceH=round(ah*sw/aw/2)*2
nav='#191b1c' if i==1 else '#121813';accent='#e73938' if i==1 else '#b8f22c';onaccent='#fffdf5' if i==1 else '#10180f'
paper='#fffbf2';white='#fffefa';dark='#243132'
def yuv(im):
 # Native BT.709 limited-range YUV for each raster text layer.
 w,h=im.size
 a=im.convert('RGB',matrix=None) if im.mode!='RGB' else im
 mat=(.182586,.614231,.062007,16,-.100644,-.338572,.439216,128,.439216,-.398942,-.040274,128)
 y,u,z=a.convert('RGB',mat).split()
 return (np.asarray(y),np.asarray(u.resize((w//2,h//2),Image.Resampling.BOX)),np.asarray(z.resize((w//2,h//2),Image.Resampling.BOX)))
def planes(raw,w,h):
 b=np.frombuffer(raw,np.uint8);size=w*h
 return b[:size].reshape(h,w),b[size:size+size//4].reshape(h//2,w//2),b[size+size//4:].reshape(h//2,w//2)
def put(dst,src,x,y):
 for a,b,scale in zip(dst,src,[1,2,2]):
  xx=x//scale;yy=y//scale
  a[yy:yy+b.shape[0],xx:xx+b.shape[1]]=b
@lru_cache(20)
def col(c):return [p[0,0] for p in yuv(Image.new('RGB',(2,2),c))]
def fill(dst,c,x,y,w,h):
 for a,b,scale in zip(dst,col(c),[1,2,2]):a[y//scale:(y+h)//scale,x//scale:(x+w)//scale]=b
@lru_cache(120)
def font(k,latin=False,reg=False):
 return ImageFont.truetype('/System/Library/Fonts/'+('Avenir Next'if latin else'Hiragino Sans GB')+'.ttc',k,index=(2 if reg else 0) if latin else (0 if reg else 2))
def text(draw,x,y,txt,size,width,color,anchor='mm',latin=False,reg=False):
 f=font(size,latin,reg)
 if f.getlength(txt)>width:f=font(int(size*width/f.getlength(txt)),latin,reg)
 draw.text((x,y),txt,color,font=f,anchor=anchor)
@lru_cache(8)
def top(j):
 im=Image.new('RGB',(vw,ay),nav);g=ImageDraw.Draw(im)
 for k,entry in enumerate(chap):
  x=vw*k/len(chap);w=vw/len(chap);active=k==j
  if active:g.polygon([(x+19,0),(x+w+19,0),(x+w-19,ay-13),(x-19,ay-13)],fill=accent)
  label=entry['name']
  if v and i==1:label=['全景','销售','售前','市场','产品','研发','职能'][k]
  if v:
   text(g,x+w/2,35,f'{k+1:02}',34,w-24,onaccent if active else '#9da49e',latin=True)
   text(g,x+w/2,99,label,60,w-36,onaccent if active else '#ecefe7')
  else:
   size=59;offset=font(size).getlength(label)/2
   text(g,x+w/2-offset-15,75,f'{k+1:02}',43,75,onaccent if active else '#abb0aa','rm',True)
   text(g,x+w/2-offset+18,70,label,size,w-100,onaccent if active else '#efefe8','lm')
 g.rectangle((0,ay-12,vw,ay),fill='#494f49')
 return yuv(im)
@lru_cache(8)
def sub(j):
 im=Image.new('RGB',(vw,948 if v else 404),nav);g=ImageDraw.Draw(im)
 txt=cap[j][2].replace('B端','B 端').replace('好 今天','好，今天')
 text(g,vw/2,91 if v else 135,txt,122 if v else 132,vw-(190 if v else 260),white)
 if v:
  g.line((110,240,vw-110,240),fill='#434740',width=2)
  for x in range(1150,2130,48):
   for y in range(372,936,48):g.ellipse((x,y,x+5,y+5),fill='#30352f')
 else:g.line((100,301,vw-100,301),fill='#444943',width=2)
 return yuv(im)
@lru_cache(10)
def heading(j,active):
 first,second=heads[j][1:];combined=first+('' if first in ('谁负责让产品','Agent 为什么会')or not second else '，')+second
 if v and active:
  im=Image.new('RGB',(2160,320),nav);g=ImageDraw.Draw(im)
  g.rectangle((116,76,196,85),fill=accent)
  text(g,111,187,combined,79,1880,'#d7d9d3','lm')
 elif v or not active:
  w,h=(2160,936) if v else (1936,1600)
  im=Image.new('RGB',(w,h),paper);g=ImageDraw.Draw(im)
  y=h//2
  g.polygon([(160,y-245),(356,y-245),(341,y-220),(145,y-220)],fill=accent if i==1 else '#63912c')
  text(g,145,y-72,first,135,w-290,dark,'lm')
  text(g,145,y+143,second,138,w-290,'#b72f29'if i==1 else'#3d711f','lm')
 else:
  im=Image.new('RGB',(1936,392),paper);g=ImageDraw.Draw(im)
  g.rectangle((84,139,100,241),fill=accent if i==1 else '#659e24')
  text(g,144,188,combined,94,1710,dark,'lm')
  g.line((82,337,1854,337),fill='#d5d0c4',width=3)
 return yuv(im)
@lru_cache(10)
def identity(j):
 im=Image.new('RGB',(2160,320) if v else (3840,100),nav);g=ImageDraw.Draw(im)
 if v:
  g.rectangle((116,76,196,85),fill=accent)
  text(g,111,190,'B 端科技行业岗位全景' if i==1 else '用 AI 做自媒体的第一周',76,1880,'#d7d9d3','lm')
 else:
  text(g,100,45,'B 端科技行业岗位全景' if i==1 else '用 AI 做自媒体的第一周',42,1700,'#afbab3','lm')
  text(g,3736,45,f"{j+1:02}   /   {len(chap):02}     "+chap[j]['name'],41,1400,'#afbab3','rm')
 return yuv(im)
def stream(file,w,h,st=0,main=False,anno=False):
 filters=[]
 if main:
  # Clear only the editor controls, leave the live inset intact.
  filters+=['drawbox=x=0:y=768:w=217:h=42:c=0xf7f3e8:t=fill' if i==1 else 'drawbox=x=0:y=748:w=230:h=44:c=0xf7f3e8:t=fill',f'crop={sw}:{sourceH}:0:{sy}']
 if anno:filters+=[f'crop={sw}:{sourceH}:0:{sy}']
 filters+=[f'scale={w}:{h}:flags=lanczos:out_color_matrix=bt709','format=yuv420p']
 if main:filters+=['unsharp=5:5:0.32:3:3:0']
 return sp.Popen(['ffmpeg','-v','fatal','-threads','2','-ss',str(st/30),'-i',file,'-an','-filter_threads','2','-vf',','.join(filters),'-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
def getframe(pr,w,h):
 data=pr.stdout.read(w*h*3//2)
 if len(data)!=w*h*3//2:raise RuntimeError('帧数据不足')
 return planes(data,w,h)
def finish(pr):
 if pr:
  if pr.poll()==None:pr.terminate()
  pr.stdout.close();pr.wait()
def metadata():
 f=d/'工程'/(key+'章节.txt')
 f.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/30\nSTART={ci[k]+(int(v) if k else 0)}\nEND={(ci+[N])[k+1]+int(v)}\ntitle={c['name']}\n"for k,c in enumerate(chap)))
 return f
def encode():
 args=['ffmpeg','-hide_banner','-nostats','-v','error','-y','-f','rawvideo','-s',f'{vw}x{vh}','-pix_fmt','yuv420p','-framerate','30','-i','-','-ss','130.1','-t','19.233333','-i',d/'mix.wav','-f','ffmetadata','-i',metadata(),'-map','0:v','-map','1:a','-map_chapters','-1','-vf','scale=1920:1080:flags=lanczos']
 if v:args+=['-af','adelay=1600S:all=1']
 args+=['-c:v','libx264','-profile:v','high','-level:v','5.1','-preset','veryfast','-crf','15','-g','90','-threads','6','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',dest]
 return sp.Popen(args,stdin=sp.PIPE)
def render(samples):
 st=time.time();aux=None;last=None;log=[];raw=np.empty(vw*vh*3//2,np.uint8);frame=planes(raw,vw,vh)
 if not samples:
  src=stream(master,aw,ah,3903,True);enc=encode()
  if v:
   put(frame,yuv(Image.open(d.parent/'03_封面文件/首帧_4K.png').convert('RGB')),0,0)
   enc.stdin.write(memoryview(raw))
 for n in (list(map(fr,samples))if samples else range(3903,4480)):
  if samples:src=stream(master,aw,ah,n,True)
  c=idx(ci,n);p=idx(hi,n);u=idx(si,n)
  put(frame,top(c),0,0)
  advance=(c+(n-ci[c])/((ci+[N])[c+1]-ci[c]))/len(ci)
  fill(frame,accent,0,ay-12,int(vw*advance)//2*2,12)
  put(frame,getframe(src,aw,ah),ax,ay)
  edge=(655 if n<fr(16.4) else 724 if n<fr(165.65) else 754) if i==1 else 747
  endx=round((618 if i==1 else 637)*aw/sw/2)*2
  yy=ay+round((edge-sy)*ah/sourceH/2)*2
  fill(frame,'#f7f3e8',0,yy,endx,ay+ah-yy)
  if samples:finish(src)
  event=next(((a,b,r)for a,b,r in clips if a<=n<b),None)
  active=event is not None and event[2]['pick']!='annotation'
  put(frame,sub(u),0,2892 if v else 1756)
  if not v:put(frame,identity(c),0,2060)
  else:put(frame,heading(p,True) if active else identity(c),0,3140)
  if v:
   if not active:put(frame,heading(p,False),0,1956)
   else:
    fill(frame,paper,0,1956,248,936);fill(frame,paper,1912,1956,248,936)
  else:
   if active:fill(frame,paper,1904,548,1936,1208)
   put(frame,heading(p,active),1904,156)
  if event:
   a,b,r=event;anno=not active;ww,hh=(aw,ah)if anno else (bw,bh)
   if last!=a or samples:
    finish(aux);aux=stream(s/r['asset'],ww,hh,n-a,anno=anno);last=a
    log.append(dict(id=r['id'],asset=r['asset'],kind=r['pick'],layout=r['layout'],**{'in':n/30,'out':0}))
   board=getframe(aux,ww,hh);log[-1]['out']=(n+1)/30
   if anno:
    for m,f,scale,pixel in zip(board,frame,[1,2,2],col('#ca3820')):
     section=f[ay//scale:(ay+ah)//scale,:aw//scale]
     section[board[0][::scale,::scale]>85]=pixel
   else:put(frame,board,bx,by)
  if not v:fill(frame,'#ddd9cc',1902,156,4,1600)
  if samples:
   sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{vw}x{vh}','-pix_fmt','yuv420p','-i','-','-vf',f'scale={540 if v else 1152}:-2:in_color_matrix=bt709','-frames:v','1',D/f'{i}{key}{n}.png'],input=raw.tobytes(),check=True)
  else:
   enc.stdin.write(memoryview(raw))
   if n%900==0:print(n,N,round(time.time()-st,1),flush=True)
 finish(aux)
 if not samples:
  finish(src);enc.stdin.close();assert enc.wait()==0
  return
  save(d/'验收'/(key+'实轨.json'),log);print('完成',dest,flush=True)
if __name__=='__main__':render(list(map(float,sys.argv[3:])))
