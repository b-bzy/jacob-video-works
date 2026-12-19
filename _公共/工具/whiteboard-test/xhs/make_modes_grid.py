#!/usr/bin/env python3
"""15s 四档对照：D 批注 / C 悬浮卡 / B 下半屏 / A 全屏切走，2x2 拼一格。"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CW,CH=540,960            # 单格
FPS=15; DUR=15.0
BASE="/Users/jacob/Desktop/Jacob-自媒体/已发布|钱去哪了-2026-12-15/05_过程素材/08_视频预览与小样/原片_无封面首帧.mp4"
BOARD="scene-01-v2-wb.mp4"
PAPER=(245,235,215)

FP=None
for p in ["/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/Supplemental/Songti.ttc"]:
    try: ImageFont.truetype(p,14); FP=p; break
    except Exception: continue
def F(sz): return ImageFont.truetype(FP,sz)

# 标签
labels=[]
for t in ("D 屏幕批注","C 悬浮卡","B 下半屏","A 全屏切走"):
    im=Image.new("RGBA",(CW,26),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,len(t)*15+16,26],fill=(30,24,20,170)); d.text((8,4),t,font=F(15),fill=(250,244,232))
    labels.append(im)

# C 的卡片（带阴影）
card_src=Image.open("../scene/frame_final.jpg").convert("RGB").resize((470,264),Image.LANCZOS)
m=Image.new("L",(470,264),0); ImageDraw.Draw(m).rounded_rectangle([0,0,469,263],radius=14,fill=255)
card=card_src.convert("RGBA"); card.putalpha(m)
sh=Image.new("RGBA",(520,314),(0,0,0,0)); sh.paste((30,24,20,70),(24,24),m)
sh=sh.filter(ImageFilter.GaussianBlur(10))

capA=cv2.VideoCapture(BASE); capB=cv2.VideoCapture(BOARD)
fpsA=capA.get(cv2.CAP_PROP_FPS) or 60
step=max(1,round(fpsA/FPS))
vw=cv2.VideoWriter("modes_grid_tmp.mp4",cv2.VideoWriter_fourcc(*"mp4v"),FPS,(1080,1920))
N=int(DUR*FPS)
for i in range(N):
    if i:
        for _ in range(step-1): capA.grab()
    ok,a=capA.read()
    okb,b=capB.read()
    if a is None: break
    a=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB)).resize((CW,CH),Image.LANCZOS)
    bimg=Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGB)) if b is not None else Image.new("RGB",(1920,1080),PAPER)
    # D：A-roll + 手写批注
    D=a.copy(); dd=ImageDraw.Draw(D)
    dd.ellipse([96,300,300,470],outline=(214,74,52),width=7)
    dd.line([(300,470),(392,556)],fill=(214,74,52),width=6)
    dd.line([(392,556),(348,540)],fill=(214,74,52),width=6)
    dd.line([(392,556),(384,510)],fill=(214,74,52),width=6)
    # C：A-roll + 悬浮卡
    C=a.copy().convert("RGBA")
    C.alpha_composite(sh,(44,392)); C.alpha_composite(card,(58,406)); C=C.convert("RGB")
    # B：上半 A-roll + 下半白板
    B=Image.new("RGB",(CW,CH),PAPER)
    B.paste(a.crop((0,0,CW,576)),(0,0))
    B.paste(bimg.resize((CW,304),Image.LANCZOS),(0,640))
    # A：整屏白板
    A=Image.new("RGB",(CW,CH),PAPER)
    A.paste(bimg.resize((CW,304),Image.LANCZOS),(0,328))
    canvas=Image.new("RGB",(1080,1920),(255,255,255))
    for k,(cell,(x,y)) in enumerate(zip((D,C,B,A),((0,0),(CW,0),(0,CH),(CW,CH)))):
        canvas.paste(cell,(x,y))
        canvas.paste(labels[k].convert("RGB"),(x,y),labels[k].split()[3])
        if k%2==0: ImageDraw.Draw(canvas).line([(x+CW-1,0),(x+CW-1,1919)],fill=(255,255,255),width=3)
        if k<2: ImageDraw.Draw(canvas).line([(0,y+CH-1),(1079,y+CH-1)],fill=(255,255,255),width=3)
    vw.write(cv2.cvtColor(np.array(canvas),cv2.COLOR_RGB2BGR))
vw.release(); print("frames",N)
