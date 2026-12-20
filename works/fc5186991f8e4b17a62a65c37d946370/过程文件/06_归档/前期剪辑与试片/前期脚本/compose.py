from projects import *
from plan import fmt
import subprocess as sp,math,re,shutil
from functools import lru_cache
from PIL import ImageFont
@lru_cache(None)
def font(sz):
 return ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',sz,index=1)
def width(s,sz):return max(font(sz).getlength(s),len(s)*.52*sz)
def stamp(t):
 a,b=divmod(round(t*100),6000);return f'0:{a:02}:{b//100:02}.{b%100:02}'
def asscolor(s):return '&H'+s[4:6]+s[2:4]+s[:2]+'&'
head="""[Script Info]
ScriptType: v4.00+
PlayResX: {}
PlayResY: {}
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Hiragino Sans GB,48,&H00FFFFFF,&H00000000,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def build(i,vertical,test=False):
 d,data,name,b=info(i); q=read(d/'plan.json'); T=q['total'];fr=q['frames'];W,H=(1080,1920) if vertical else (1920,1080); mode='v' if vertical else 'h'; out=d/(mode+'.ass');v=data['streams'][0];ww=v['width'];hh=v['height']
 black='19191B' if i==1 else '111713';paper='F8F5EE';muted='B2B6B6';white='FCFBF6';accent='FF474E' if i==1 else 'B8F22C';panel='303033' if i==1 else '263128';ink='FFFFFF' if i==1 else black;line='55565A' if i==1 else '48584A';red='F42D3A' if i==1 else accent
 ev=[head.format(W,H)]
 def item(a,z,t,layer=2):
    if z>a:ev.append(f'Dialogue: {layer},{stamp(a)},{stamp(z)},S,,0,0,0,,{t}\n')
 def text(a,z,x,y,s,sz,col=white,align=5,maxw=0,anim=0,extra='',layer=6):
    sz=int(sz)
    if maxw:
        while width(s,sz)>maxw and sz>15:sz-=1
    x=round(x);y=round(y)
    place=f'\\pos({x},{y})' if not anim else f'\\move({x},{y+12},{x},{y},0,180)\\fad(120,100)'
    item(a,z,'{'+f'\\an{align}{place}\\fs{sz}\\c{asscolor(col)}'+extra+'}'+s,layer)
 def poly(a,z,pts,col,layer=2,extra=''):
    path='m '+' l '.join(f'{round(x)} {round(y)}' for x,y in pts)
    item(a,z,'{\\an7\\pos(0,0)\\p1\\c'+asscolor(col)+extra+'}'+path+'{\\p0}',layer)
 def rect(a,z,x,y,w,h,c,layer=2,extra=''):
    poly(a,z,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,layer,extra)
 def line2(a,z,x,y,r,t,col=accent,w=3):
    dx=r-x;dy=t-y;L=max(1,math.hypot(dx,dy));dx*=w*.5/L;dy*=w*.5/L
    poly(a,z,[(x-dy,y+dx),(r-dy,t+dx),(r+dy,t-dx),(x+dy,y-dx)],col,4)
 def label(a,z,x,y,s,w,sz=37,col=white): text(a,z,x,y,s,sz,col,maxw=w,anim=1)
 def drawbox(a,z,x,y,w,h,c):
    off=12 if i==1 else 0
    poly(a,z,[(x+off,y),(x+w,y),(x+w-off,y+h),(x,y+h)],c,4,'\\fad(100,80)')
 # 纵版保留全宽并去掉录屏工具条。横屏保留母版全高。
 top=88 if vertical else 72
 if vertical:
    dx=0;dw=W;cut=110 if i==1 else 100;vh=round(W*(hh-cut)/ww/2)*2;vy=top;vw=W
    rail=vy+vh;by=rail+104;bh=1360-by;sub=1453
    vf=f'crop=iw:ih-{cut}:0:{cut},scale={W}:{vh}:flags=lanczos,pad={W}:{H}:0:{top}:color=0x{black}'
 else:
    hcut=110 if i==1 else 100;vw=round((H-top)*ww/(hh-hcut)/2)*2;dx=vw;dw=W-dx;rail=310;by=430;bh=312;sub=900
    vf=f'crop=iw:ih-{hcut}:0:{hcut},scale={vw}:{H-top}:flags=lanczos,pad={W}:{H}:0:{top}:color=0x{black}'
 middle=dx+dw/2;left=dx+40;right=W-40;space=dw-80
 title='B端科技公司的岗位地图' if i==1 else 'AI 做自媒体的第一周'
 # 片名及浅色网格
 topY,botY=(1550,1920) if vertical else (72,rail)
 rect(0,T,dx,topY,dw,botY-topY,paper)
 for x in range(dx, W,48):rect(0,T,x,topY,1,botY-topY,'E9E4D9',3)
 for y in range(topY,botY,48):rect(0,T,dx,y,dw,1,'E9E4D9',3)
 flag='CAREERS    /    B2B' if i==1 else 'WEEK    /    01'
 rect(0,T,left,topY+47,11,30,red,4)
 text(0,T,left+26,topY+62,flag,29,black,4,extra='\\fnArial\\fsp2')
 text(0,T,left,topY+141,title,69 if vertical else 63,black,4,space)
 text(0,T,right,topY+62,'JACOB',27,black,6,extra='\\fnArial\\fsp3')
 if not vertical:rect(0,T,dx,rail,5,1080-rail,accent)
 # 一条章节导航与时间
 rect(0,T,0,0,W,top,black);chs=q['chapters'];step=(W-(110 if vertical else 155))/len(chs)
 for j,(a,s) in enumerate(chs):
    z=chs[j+1][0] if j+1<len(chs) else T
    xx=j*step
    rect(a,z,xx+4,9,step-8,top-26,red,3)
    for m,n,c in [(0,a,white),(a,z,ink),(z,T,muted)]:
        text(m,n,xx+step/2,top/2-4,f'{j+1:02}  {s}',30 if vertical else 32,c,maxw=step-14)
    x=round(a/T*W)
    rect(0,T,x,top-11,4,11,white,5)
 rect(0,T,0,top-8,W,6,line,3)
 rect(0,T,0,top-8,W,6,accent,4,f'\\clip(0,0,1,{top})\\t(0,{round(T*1000)},\\clip(0,0,{W},{top}))')
 for n in range(math.ceil(T)):text(n,min(n+1,T),W-(56 if vertical else 76),top/2-3,fmt(n),27 if vertical else 32,white,extra='\\fnMenlo')
 rect(0,T,left,rail+82,space,2,line,3)
 # 主播信息和卡片题目在留白时也有效，图解按独立时间装配。
 extras=[];sourcebox={1:{90:(31,480,300,232,132),235:(31,488,512,300,110),358:(403,480,386,246,135),494:(589,502,160,328,134)},2:{64:(32,451,116,330,244),189:(288,32,304,592,156),324:(448,26,145,436,76),462:(448,30,364,370,83),586:(608,34,622,473,119)}}
 for j,f in enumerate(q['fx']):
    st,en,a,z=f['start'],f['end'],f['in'],f['out'];title2=f['title'];s=int(f['src']);k=f['type']
    labs=f['labels'];labs={1:{0:['市场 · 卖产品','产研 · 做产品','职能 · 支持'],39:['KA 大客户','BD 商务拓展'],47:['SEO / GEO','电话','渠道'],245:['20% – 30%','个人观察']},2:{0:['4 篇内容','6 个平台'],7:['7000+ 播放','近 300 次互动'],24:['3 篇没发出','1 篇发布'],32:['3000+ 播放'],44:['1 篇表现较好','3 篇浏览少'],92:['4 篇内容','3 篇表现较好'],181:['第三篇 4 小时','第四篇 3 小时'],228:['3 到 4 小时'],235:['目标','1 到 2 小时'],342:['12 种风格'],403:['60% 到 70%']}}[i].get(s,labs)
    text(st,en,left,rail+43,f['id'],38,accent,4,extra='\\fnMenlo')
    text(st,en,left+76,rail+42,title2,46 if vertical else 41,white,4,space-78,anim=1)
    n=len(labs);cy=by+bh/2;zone=space/n
    if k=='白板细节':
        sec,x,y,w,h=sourcebox[i][s]
        path=b/'05_过程素材/06_证据帧'/f'{s:03}_{sec}s.png'
        if test or not path.exists():sp.run(['ffmpeg','-v','error','-y','-i',d/'审片/候选帧'/f'f_{sec:04}.png','-vf',f'crop={w}:{h}:{x}:{y}',path],check=True)
        extras.append((path,a,z,left,by,round(space*.54/2)*2,round((bh-10)/2)*2))
        for u,lab in enumerate(labs):
            text(a+u*.18,z,left+space*.78,cy+(u-(n-1)/2)*58,lab,41,accent if not u else white,maxw=space*.40,anim=1)
    elif i==2 and s==102:
        for u,t in enumerate([30,8,4,3]):
            y=by+(u+.5)*bh/4;bl=space*.56*t/30
            text(a+.11*u,z,left,y,f'0{u+1}',29,white,4,extra='\\fnMenlo')
            rect(a+.11*u,z,left+75,y-10,bl,20,accent,4,'\\fad(130,90)')
            text(a+.11*u,z,left+96+bl,y,str(t)+' h',35,white,4,anim=1)
    elif k in ('逐行看板','竖向时间轴'):
        if k=='竖向时间轴':rect(a,z,left+22,by+bh/n/2,3,bh-bh/n,accent,4)
        for u,lab in enumerate(labs):
            t=a+.16*u;y=by+bh/n*(u+.5)
            if k=='逐行看板':
                drawbox(t,z,left,y-22,space,44,panel);text(t,z,left+24,y,f'0{u+1}',25,accent,4,anim=1)
            else:rect(t,z,left+15,y-8,17,17,accent,5)
            text(t,z,left+94,y,lab,min(42,bh/n*.81),white,4,space-114,anim=1)
    elif k=='关键词标注' or n==1:
        phrase='  /  '.join(labs)
        rect(a,z,left+2,cy+47,space,6,accent,4,'\\fad(180,100)')
        label(a,z,middle,cy-14,phrase,space-16,66,white)
    elif k in ('分支图','层级图'):
        if k=='分支图':
            rect(a,z,middle-8,by+6,16,16,accent,4);rect(a,z,middle-1,by+16,3,35,accent,4)
            rect(a,z,left+zone/2,by+49,space-zone,3,accent,4)
        for u,lab in enumerate(labs):
            t=a+.15*u;cx=left+zone*(u+.5)
            if k=='分支图':
                rect(t,z,cx-1,by+50,3,30,accent,4)
                drawbox(t,z,cx-zone/2+6,by+80,zone-12,85,panel);label(t,z,cx,by+122,lab,zone-35,40)
            else:
                yy=by+bh*(u+.5)/n;bw=space*(.6+.38*(u+1)/n)
                drawbox(t,z,middle-bw/2,yy-bh/n*.41,bw,bh/n*.82,red if not u else panel)
                label(t,z,middle,yy,lab,bw-30,min(40,bh/n*.7),ink if not u else white)
    elif k=='焦点框':
        for u,lab in enumerate(labs):
            t=a+.14*u;x=left+u*zone+6
            for m,dr in [(x,1),(x+zone-12,-1)]:
                rect(t,z,m,cy-55,3,110,accent,4)
                for y in [-55,53]:line2(t,z,m,cy+y,m+dr*22,cy+y)
            label(t,z,x+zone/2-6,cy,lab,zone-40,47)
    elif k=='阶梯图':
        for u,lab in enumerate(labs):
            t=a+.15*u;cx=left+zone*(u+.5);y=cy+(.5-u/(n-1))*bh*.50
            drawbox(t,z,cx-zone/2+4,y-32,zone-8,64,panel);rect(t,z,cx-zone/2+8,y+30,zone-20,4,accent,5)
            label(t,z,cx,y,lab,zone-24,37)
    else:
        for u,lab in enumerate(labs):
            cx=left+zone*(u+.5);t=a+.13*u
            if k=='横向对照':
                if u:rect(t,z,cx-zone/2,cy-44,2,90,line,4)
                label(t,z,cx,cy,lab,zone-24,48,accent if not u else white)
            if k=='节点连线':
                if u:rect(t,z,cx-zone,cy-33,zone,3,accent,4)
                poly(t,z,[(cx-13,cy-32),(cx,cy-45),(cx+13,cy-32),(cx,cy-19)],accent,5)
                label(t,z,cx,cy+31,lab,zone-10,39)
            if k=='编号流程':
                drawbox(t,z,cx-zone/2+7,cy-66,zone-14,132,panel)
                text(t,z,cx,cy-31,f'0{u+1}',34,accent,anim=1,extra='\\fnMenlo')
                label(t,z,cx,cy+22,lab,zone-38,42)
            if k=='数据刻度':
                for kk in range(11):rect(t,z,cx-zone*.40+kk*zone*.078,cy-53,4,25 if kk%5==0 else 12,accent if kk%5==0 else line,4)
                label(t,z,cx,cy+21,lab,zone-20,47)
    # 图解退出时只显示本章名
    for begin,finish in [(st,a),(z,en)]:
        if finish-begin<.08:continue
        num=next(v+1 for v,(_,ch) in enumerate(chs) if ch==f['chapter'])
        text(begin,finish,middle,cy-16,f'{num:02}   /   '+f['chapter'],60,white,anim=1)
        for u in range(len(chs)):
            rect(begin,finish,middle-39*len(chs)+u*78+6,cy+44,66,7,accent if u==num-1 else line,4)
 rect(0,T,left,1368 if vertical else 790,space,2,line,4)
 if not vertical:
    text(0,T,left,1030,'原声讲解',25,muted,4)
    text(0,T,right,1030,fmt(T),25,muted,6,extra='\\fnMenlo')
 for a,z,s in q['captions']:
    labelw=space-6;size=78 if vertical else 57
    if width(s,size)<labelw:
        text(a,z,middle,sub,s,size,white,maxw=labelw)
    else:
        choices=[j for j in range(2,len(s)-1) if not (s[j-1].isascii() and s[j].isascii() and ' ' not in s[j-1:j+1]) and s[j] not in '，。的、上和里']
        split=min(choices or [len(s)//2],key=lambda k:abs(width(s[:k],size)-width(s[k:],size))-(130 if s[k-1] in '、 ，' else 0))
        parts=[s[:split].strip(),s[split:].strip()]
        size-=5
        while max(width(h,size) for h in parts)>labelw:size-=1
        for j,part in enumerate(parts):text(a,z,middle,sub+(j-.5)*(size+6),part,size)
 out.write_text(''.join(ev))
 shutil.copy(out,b/'05_过程素材/09_字幕与校对'/out.name)
 master=b/'05_过程素材/08_视频预览与小样'/f'底片_无字幕无进度条_{name}.mp4'
 cmd=['ffmpeg','-y','-v','warning','-nostats','-filter_complex_threads','3','-i',master]
 graph=['[0:v]'+vf+',setsar=1,format=yuv420p[main0]']
 for idx,(file,a,z,x,y,pw,ph) in enumerate(extras):
    cmd+=['-i',file]
    graph.append(f'[{idx+1}:v]scale={pw}:{ph}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1[g{idx}]')
    graph.append(f"[main{idx}][g{idx}]overlay={x}+({pw}-w)/2:{y}+({ph}-h)/2:enable='between(t,{a},{z})'[main{idx+1}]")
 graph.append(f'[main{len(extras)}]ass={out},format=yuv420p[main]')
 if test:
    graph[-1]=graph[-1].replace('ass=',"select='eq(n,42)+eq(n,235)+eq(n,430)+eq(n,610)',ass=").replace('format=yuv420p[main]',f'scale={432 if vertical else 768}:-2,tile=2x2[main]')
    cmd+=['-filter_complex',';'.join(graph),'-map','[main]','-frames:v','1','-update','1',d/f'check{mode}.png']
 else:
    tag='main'
    if vertical:
        cmd+=['-framerate','30','-i',b/'03_封面文件/封面_首帧_1080x1920_小红书抖音.png']
        graph.extend([f'[{len(extras)+1}:v]format=yuv420p,setsar=1,trim=end_frame=1,setpts=PTS-STARTPTS[cover]','[main]tpad=start=1:start_mode=clone[delay]',"[delay][cover]overlay=0:0:enable='eq(n,0)'[deliver]"]);tag='deliver'
    final=b/(name+('_竖屏版.mp4' if vertical else '_横屏B站版.mp4'))
    cmd+=['-filter_complex',';'.join(graph),'-map','['+tag+']','-map','0:a:0','-c:v','h264_videotoolbox','-b:v','6400k','-allow_sw','1','-g','60','-c:a','copy','-movflags','+faststart','-pix_fmt','yuv420p','-progress',d/f'{mode}.status',d/f'{mode}.mp4']
 print(i,mode,'start',flush=True)
 with (d/f'{mode}.log').open('w') as f:sp.run(cmd,check=True,stderr=f)
 if not test:
    if final.exists():
        old=b/'06_归档'/(name+'_无封面首帧.mp4');assert not old.exists();final.rename(old)
    (d/f'{mode}.mp4').rename(final)
 print(i,mode,'end',flush=True)
if __name__=='__main__':
 import concurrent.futures as cf
 with cf.ThreadPoolExecutor(2) as pool:
    tasks=[pool.submit(build,i,m=='v','test' in sys.argv) for i in (1,2) for m in 'hv' if len(sys.argv)<3 or f'{i}{m}' in sys.argv[2:]]
    for f in tasks:f.result()
