#!/usr/bin/env python3
"""四轨合成：底片A-roll + 白板 + 进度条 + 台词，输出 1080x1920。"""
import re, sys, cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS,USER_D = 1080,1920,30,229.6
BASE = Path(sys.argv[1]); SRT = Path(sys.argv[2]); OUT = Path(sys.argv[3])
BOARD = sys.argv[4] if len(sys.argv)>4 else "board_all.mp4"
D = float(sys.argv[5]) if len(sys.argv)>5 else USER_D
FONT=None
for p in ["/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/Supplemental/Songti.ttc"]:
    try:
        ImageFont.truetype(p,20); FONT=p; break
    except Exception: pass
PAPER=(245,235,215); DARK=(36,28,24); TXT=(250,244,232); ACC=(196,178,110)

def parse_srt(p):
    out=[]
    for b in re.split(r"\n\s*\n", p.read_text(encoding="utf-8-sig").strip()):
        ls=b.split("\n")
        if len(ls)<3: continue
        m=re.match(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", ls[1])
        if not m: continue
        a=int(m[1])*3600+int(m[2])*60+int(m[3])+int(m[4])/1000
        e=int(m[5])*3600+int(m[6])*60+int(m[7])+int(m[8])/1000
        out.append((a,e," ".join(x.strip() for x in ls[2:])))
    return out

def band(text):
    im=Image.new("RGBA",(W,150),(0,0,0,0)); d=ImageDraw.Draw(im)
    fs=64; lines=None
    while fs>=44:
        f=ImageFont.truetype(FONT,fs)
        if d.textlength(text,font=f)<=940: lines=[text]; break
        for cut in range(len(text)//2-8, len(text)//2+9):
            if 0<cut<len(text):
                a,b=text[:cut],text[cut:]
                if d.textlength(a,font=f)<=940 and d.textlength(b,font=f)<=940:
                    lines=[a,b]; break
        if lines: break
        fs-=6
    if not lines:
        lines=[text[:len(text)//2], text[len(text)//2:]]; fs=44
    # 两行时按可用高度回压字号，保证 2*fs*1.18 <= 126
    if len(lines)>1: fs=min(fs, int(126/(1.18*len(lines))))
    f=ImageFont.truetype(FONT,fs)
    d.rounded_rectangle([20,10,W-21,140],radius=16,fill=DARK+(238,))
    lh=int(f.size*1.18); y0=(150-lh*len(lines))//2+4
    for i,ln in enumerate(lines):
        tw=d.textlength(ln,font=f)
        d.text(((W-tw)//2,y0+i*lh), ln, font=f, fill=TXT)
    return np.array(im)

cues=parse_srt(SRT)
bands={i:band(c[2]) for i,c in enumerate(cues)}
bar=np.array(Image.open("bar_labels.png").convert("RGBA"))   # 1080x88

capA=cv2.VideoCapture(str(BASE)); fpsA=capA.get(cv2.CAP_PROP_FPS) or 60
step=max(1,round(fpsA/FPS))
capB=cv2.VideoCapture(BOARD)
vw=cv2.VideoWriter(str(OUT), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W,H))
N=int(D*FPS); ci=0
for i in range(N):
    t=i/FPS
    if i: 
        for _ in range(step-1): capA.grab()
    ok,a=capA.read()
    frame=np.full((H,W,3),PAPER[::-1],dtype=np.uint8)
    if a is not None:
        crop=a[134:134+642, 0:1080]
        if crop.shape[0]==642: frame[104:746]=crop
    okb,b=capB.read()
    if b is not None:
        frame[762:1370]=cv2.resize(b,(1080,608))
    # 进度条
    al=bar[:,:,3:4]/255.0
    y0,y1,x0,x1=0,88,0,1080
    frame[y0:y1,x0:x1]=(bar[:,:,:3][:,:,::-1]*al+frame[y0:y1,x0:x1]*(1-al)).astype(np.uint8)
    fw=int(1080*min(1,t/D))
    frame[78:88,0:fw]=(ACC[2],ACC[1],ACC[0])
    # 台词
    while ci<len(cues) and t>=cues[ci][1]: ci+=1
    if ci<len(cues) and cues[ci][0]-0.05<=t<cues[ci][1]:
        bd=bands[ci]; bb=bd[:,:,3:4]/255.0
        frame[1386:1386+bd.shape[0],0:1080]=(bd[:,:,:3][:,:,::-1]*bb+frame[1386:1386+bd.shape[0],0:1080]*(1-bb)).astype(np.uint8)
    vw.write(frame)
vw.release(); print("frames",N,"cues",len(cues))
