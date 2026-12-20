from projects import *
from listwords import words
import bisect,re,difflib,math,subprocess as sp
import numpy as np
def subs(i,d,marks,total):
    src='';times=[]
    def norm(s):return ''.join(c for c in s.lower() if c.isalnum())
    for t,w in marks:
        src+=norm(w);times.extend([t]*len(norm(w)))
    captions=re.split(r'[|\n]',(d/'script').read_text().strip())
    target=''.join(norm(l) for l in captions)
    match=difflib.SequenceMatcher(None,src,target,autojunk=False)
    anchors=[(j+k,times[a+k]) for a,j,l in match.get_matching_blocks() for k in range(l)]
    print('align',len(anchors)/len(target))
    a,b=zip(*anchors);ys=np.interp(np.arange(len(target)),a,b)
    st=[];j=0
    for line in captions:
        st.append(float(ys[j]));j+=len(norm(line))
    st[0]=0
    for k in range(len(st)):
        if k and st[k]-st[k-1]<.69: st[k]=st[k-1]+.69
    for k in reversed(range(len(st))):
        st[k]=min(st[k],(st[k+1] if k+1<len(st) else total)-.69)
    st.append(total);out=[]
    for k,s in enumerate(captions):
        out.append([round(st[k],3), round(st[k+1],3),s])
    (d/'aligncheck.txt').write_text('\n'.join(f'{t:.1f} {u-t:.1f} {s}  '+''.join(w for m,w in marks if t-.01<=m<u-.01) for t,u,s in out))
    return out
def smpte(t):
 m,s=divmod(round(t*1000),60000);h,m=divmod(m,60)
 return f'{h:02}:{m:02}:{s//1000:02},{s%1000:03}'
def fmt(t):return smpte(t)[3:8]
manual={1:[(75.92,84.38),(97.5,103.13),(146.68,148.03),(189.92,196.93),(257.5,258.32),(273.03,274.39),(325.81,329.38),(375.4,377.06),(534.36,549.91)],2:[(38.21,43.9),(137.22,139.67),(145.01,146.97),(166.77,173.68),(209.24,214.01),(298.52,323.79),(331.97,342.2),(350.78,354.98),(381.21,386.51),(432.77,435.04),(517.87,519.48)]}
def make(i):
 d,data,name,b=info(i); dur=float(data['format']['duration']); w=words(i); ed=manual[i]
 sl=[tuple(map(float,v)) for v in re.findall('silence_start: ([.0-9]+)\nsilence_end: ([.0-9]+)',(d/'审片/停顿候选.txt').read_text())]
 remove=ed+[(a+.106,y-.09) for a,y in sl if y-a>.301]
 for k,(t,c) in enumerate(w[1:-1],1):
    if c in ('嗯','呃') and t-w[k-1][0]>.42 and w[k+1][0]-t>.35:remove.append((t-.085,w[k+1][0]-.075))
 tail=[0,602.27,617.76][i]; t=.60;clips=[]
 for a,y in sorted(remove)+[(tail,dur)]:
    a=min(a,tail)
    if t+.19<a:clips.append([round(t,5),round(a,5)])
    t=max(t,y)
    if t>=tail:break
 clips=[(a,z) for a,z in clips if any(a<=x<z for x,c in w) or z-a>.68]
 # 分组以真实气口为界，每秒滑动检测语速
 raw=[];short=0
 for a,z in clips:
    raw.extend((short+x-a,c) for x,c in w if a<=x<z)
    short+=z-a
 def cnt(words,a,z):return sum(len(c) for x,c in words if a<=x<z and c not in ['嗯','呃'])
 scan=[[j,cnt(raw,j,j+5)] for j in range(0,int(short-4))]
 groups=[];cur=[];base=0;tm=0
 for a,z in clips:
    cur.append((a,z));tm+=z-a
    if tm-base>=9 or (tm-base>=5 and any(j>=base and j<=tm-4 and s<30.5 for j,s in scan)):
        groups.append((cur,base,tm));base=tm;cur=[]
 if cur:
    old,x,_=groups.pop();groups.append((old+cur,x,tm))
 # 分段提速，画面对齐到整帧
 out=[];frame=0; g=[]
 for j,(gg,base,end) in enumerate(groups):
    count=cnt(raw,base,end);speed=min(1.5,max(1,6.82*(end-base)/max(1,count)))
    if speed<1.03:speed=1
    f0=frame;acc=0
    for a,z in gg:
        acc+=(z-a)*30/speed
        f1=max(frame+1,f0+round(acc));out.append(dict(src=a,end=z,frame=frame,n=f1-frame,rate=round((z-a)*30/(f1-frame),7)));frame=f1
    g.append(dict(start=f0,n=frame-f0,speed=round(speed,4),count=count))
 def tm(t):
    for r in out:
        if t<r['end']:return (r['frame']+r['n']*max(0,t-r['src'])/(r['end']-r['src']))/30
    return frame/30
 total=frame/30
 marks=[(tm(t),c) for t,c in w if any(k['src']<=t<k['end'] for k in out)]
 char=cnt(marks,0,total);print(i,len(out),short,total,char,char*10/total,min(v['speed'] for v in g),max(v['speed'] for v in g))
 captions=subs(i,d,marks,total)
 chs=[];fx=[]
 for row in (d/'topics').read_text().splitlines():
    if row.count('|')==1:row=row.replace(' ','|',1)
    mark,topic,labs=row.split('|');time,*ch=mark.split();start=float(time)
    if ch:chs.append([round(tm(start),2),ch[0]])
    fx.append(dict(start=round(tm(start),3),src=start,title=topic,labels=labs.split(),chapter=chs[-1][1]))
 trans=[];fixed=[]
 for j,f in enumerate(fx):
    a=f['start'];z=fx[j+1]['start'] if j+1<len(fx) else total
    for k in range(max(1,math.ceil((z-a)/11.8))):
        n=max(1,math.ceil((z-a)/11.8));start=a+(z-a)*k/n;L=(z-a)/n
        if L<1:continue
        s1=start+L*.08;s2=start+L*.756;idx=len(fixed)
        v=['分支图','编号流程','横向对照','焦点框','数据刻度','层级图','节点连线','白板细节','逐行看板','竖向时间轴','阶梯图','关键词标注'][idx%12]
        if len(f['labels'])==1:v='关键词标注'
        if '小时' in f['title'] or f['src']==102:v='数据刻度'
        trig=''.join(c for t,c in marks if s1-.2<=t<s2)[:16]
        fixed.append({**f,'start':round(start,3),'end':round(start+L,3),'in':round(s1,3),'out':round(s2,3),'id':f'{idx+1:02}','kind':'B','type':v,'trigger':trig})
 fx=fixed
 plan=dict(name=name,src=data['path'],sourceDuration=dur,short=short,total=total,chars=char,frames=frame,clips=out,groups=g,chapters=chs,captions=captions,fx=fx)
 save(d/'plan.json',plan);save(d/'5s.json',scan);save(d/'fx.json',fx)
 md=b/'01_稿件'; process=b/'05_过程素材/09_字幕与校对'
 for suffix,shift in [('',0),('_竖屏',1/30)]:
    (md/(name+suffix+'.srt')).write_text('\n\n'.join(f'{j+1}\n{smpte(a+shift)} --> {smpte(z+shift)}\n{s}' for j,(a,z,s) in enumerate(captions))+'\n')
 save(process/'成片逐词时间.json',[dict(time=round(a,3),word=c) for a,c in marks]);save(process/'剪切点.json',out);save(process/'特效表.json',fx);save(process/'滑窗语速.json',scan)
 (md/'剪辑稿.md').write_text(f'# {name} · 剪辑稿\n\n原片 {fmt(dur)}，剪后 {fmt(total)}。保留原声，字幕删去语气词、缩短重复表达。时间以横屏版为准，竖屏多一帧封面。\n\n'+'\n\n'.join(f"## {fmt(a)}　{ch}\n\n"+'\n\n'.join(f'**{fmt(t)}**　'+ '，'.join(h[2] for h in captions[k:k+4] if h[0]<stop)+'。' for k,(t,u,s) in enumerate(captions) if a<=t<stop and (k-sum(1 for v in captions if v[0]<a))%4==0) for (a,ch),stop in zip(chs,[c[0] for c in chs[1:]]+[total]))+'\n')
 (md/'画面安排.md').write_text(f'# {name} · 画面安排\n\n双版同一剪切表，30 fps。原片保留白板与人像，横版右侧、竖版下方展示图解。背景使用 ChatCut 的 '+read(d/'preset.json')['name']+'。章节栏固定在顶部。\n\n|成片时间|原片锚点|画面|主旨|信息|\n|---|---|---|---|---|\n'+'\n'.join(f"|{fmt(r['in'])}–{fmt(r['out'])}|{fmt(r['src'])}|{r['type']}|{r['title']}|{' / '.join(r['labels'])}|" for r in fx)+'\n')
 sp.run([sys.executable,'../../jacob-cut/scripts/audit_coverage.py','--table',d/'fx.json','--duration',str(total)],check=True,stdout=(d/'coverage.txt').open('w'))
if __name__=='__main__':
 for i in [1,2]:make(i)
