import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG=(250,248,245); INK=(17,24,39); LAV=(169,166,245); LAV_D=(126,120,214)
MUT=(120,122,130); RULE=(226,220,214)
SERIF="/System/Library/Fonts/Supplemental/Songti.ttc"
SANS="/System/Library/Fonts/Hiragino Sans GB.ttc"
import os
# 有人像-卡通.png 就优先用它，否则用真人抠像
PORTRAIT = "人像-卡通.png" if os.path.exists("人像-卡通.png") else "人像-透明.png"
TITLE=["B端产品最重要的是","做自己OPC工作台"]

# 人像大小（占画高比例）——想再小就调小这几个数
PERSON_H={"4x3":0.515,"3x4":0.375,"16x9":0.655}

STEPS=[("01","选题","搜集 · 储存 · 筛选"),
       ("02","脚本","结构 · 开头 · 转折"),
       ("03","拍摄","形式 · 视觉 · 声音"),
       ("04","成品","题目 · 封面 · 剪辑"),
       ("05","复盘","定位 · 数据 · 二创")]

def canvas(W,H):
    c=Image.new("RGB",(W,H),BG)
    n=Image.effect_noise((W,H),15).convert("L").filter(ImageFilter.GaussianBlur(0.6))
    c=Image.composite(Image.new("RGB",(W,H),(246,243,238)),c,n.point(lambda v:int(abs(v-128)*0.26)))
    g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g); step=max(30,W//32)
    for x in range(0,W,step): d.line([(x,0),(x,H)],fill=(24,50,42,6),width=1)
    for y in range(0,H,step): d.line([(0,y),(W,y)],fill=(24,50,42,6),width=1)
    c=Image.alpha_composite(c.convert("RGBA"),g)
    m=Image.new("RGBA",(W,H),(0,0,0,0)); md=ImageDraw.Draw(m)
    md.ellipse([W*0.62,-H*0.10,W*1.12,H*0.42],fill=LAV+(20,))
    md.ellipse([-W*0.12,H*0.68,W*0.30,H*1.10],fill=(238,222,196,20))
    c=Image.alpha_composite(c,m.filter(ImageFilter.GaussianBlur(int(W*0.11))))
    return c

def textlen(d,t,f): return d.textlength(t,font=f)

def fit(path,idx,text,maxw,start):
    F=start
    while F>18:
        f=ImageFont.truetype(path,F,index=idx)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text,font=f)<=maxw: return f,F
        F-=2
    return ImageFont.truetype(path,18,index=idx),18

def title_block(c,x,y,colw):
    d=ImageDraw.Draw(c)
    longest=max(TITLE,key=len)
    f,F=fit(SERIF,0,longest,int(colw*0.99),int(colw*0.24))
    lh=int(F*1.19)
    for i,t in enumerate(TITLE):
        d.text((x,y+i*lh),t,font=f,fill=INK)
    uw=textlen(d,TITLE[1],f)
    by=y+2*lh+int(F*0.16)
    lay=Image.new("RGBA",c.size,(0,0,0,0)); dd=ImageDraw.Draw(lay)
    dd.line([(x,by),(x+min(colw,int(uw*1.03)),by)],fill=LAV_D+(150,),width=max(4,int(F*0.055)))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
    return by+int(F*0.10), f, F

def pipeline_card(w, h, tilt=0.0):
    card=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(card)
    r=int(w*0.05)
    d.rounded_rectangle([0,0,w-1,h-1],radius=r,fill=(255,255,255,253))
    d.rounded_rectangle([0,0,w-1,h-1],radius=r,outline=RULE+(255,),width=max(1,w//500))
    pad=int(w*0.065)
    # 先按宽度估 header 高度，再用剩余高度约束行高与字号
    head_h=int(h*0.255)
    rowH=max(1,(h-head_h-int(h*0.05))//5)
    cap=rowH*0.50
    f_lab=ImageFont.truetype(SANS,max(9,int(min(w*0.026,cap*0.62))),index=0)
    f_h=ImageFont.truetype(SANS,max(12,int(min(w*0.072,head_h*0.42))),index=2)
    f_n=ImageFont.truetype(SANS,max(11,int(min(w*0.046,cap*0.92))),index=2)
    f_r=ImageFont.truetype(SANS,max(11,int(min(w*0.052,cap*1.00))),index=2)
    f_s=ImageFont.truetype(SANS,max(10,int(min(w*0.040,cap*0.78))),index=0)
    # header
    d.text((pad,int(head_h*0.24)),"P I P E L I N E",font=f_lab,fill=(170,166,174))
    d.text((pad,int(head_h*0.42)),"OPC · 内容流水线",font=f_h,fill=INK)
    uy=int(head_h*0.42)+f_h.size+int(h*0.020)
    d.rounded_rectangle([pad,uy,pad+int(w*0.115),uy+max(3,int(h*0.007))],radius=3,fill=LAV+(255,))
    top=uy+int(h*0.035); bottom=h-int(h*0.045)
    rowH=(bottom-top)//5
    for i,(num,label,sub) in enumerate(STEPS):
        cy=top+i*rowH+rowH//2
        d.text((pad,cy),num,font=f_n,fill=LAV_D,anchor="lm")
        d.text((pad+int(w*0.105),cy),label,font=f_r,fill=INK,anchor="lm")
        d.text((pad+int(w*0.30),cy),sub,font=f_s,fill=MUT,anchor="lm")
        if i<4:
            ly=top+(i+1)*rowH
            d.line([(pad,ly),(w-pad,ly)],fill=(239,235,231),width=1)
    if tilt:
        card=card.rotate(tilt,expand=True,resample=Image.BICUBIC)
    return card

def paste_shadow(c,obj,xy,soft=0.16,blur=None,dy=None):
    W=c.size[0]
    blur=blur or int(W*0.015); dy=dy or int(W*0.008)
    sh=Image.new("RGBA",c.size,(0,0,0,0))
    a=obj.split()[3].point(lambda v:int(v*soft))
    col=Image.new("RGBA",obj.size,(60,54,48,255)); col.putalpha(a)
    sh.paste(col,(xy[0]+int(W*0.004),xy[1]+dy),col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

def portrait(c, height, right_overflow=0.05, bottom_bleed=0.0, x=None, y=None):
    p=Image.open(PORTRAIT).convert("RGBA")
    k=height/p.height
    p=p.resize((int(p.width*k),height),Image.LANCZOS)
    W,H=c.size
    px = x if x is not None else int(W - p.width + p.width*right_overflow)
    py = y if y is not None else int(H - height + height*bottom_bleed)
    return p,(px,py)

def portrait_fit(c, target_w=None, target_h=None):
    p=Image.open(PORTRAIT).convert("RGBA")
    if target_w:
        k=target_w/p.width
    else:
        k=target_h/p.height
    return p.resize((int(p.width*k), int(p.height*k)), Image.LANCZOS)

def build(name):
    if name=="4x3":
        W,H=1280,960; c=canvas(W,H); m=58
        # 左列整体垂直居中：标题 + 卡片
        cw=int(W*0.52); ch=int(H*0.465)
        fz=fit(SERIF,0,max(TITLE,key=len),int(cw*0.99),int(cw*0.24))[1]
        colh=2*int(fz*1.19)+int(H*0.075)+ch
        top=(H-colh)//2-int(H*0.022)
        by,f,F=title_block(c,m,top,cw)
        cy=by+int(H*0.075)
        card=pipeline_card(cw,ch)
        paste_shadow(c,card,(m,cy),0.13); c.alpha_composite(card,(m,cy))
        # 人像：右列，底部出血
        p=portrait_fit(c,target_h=int(H*PERSON_H["4x3"]))
        px=W-p.width-int(W*0.028); py=H-p.height+int(H*0.010)
        paste_shadow(c,p,(px,py),0.09,int(W*0.011),int(H*0.006)); c.alpha_composite(p,(px,py))
    elif name=="3x4":
        W,H=960,1280; c=canvas(W,H); m=52
        by,f,F=title_block(c,m,int(H*0.046),int(W-2*m))
        cw=int(W-2*m); ch=int(H*0.300)
        cy=by+int(H*0.042)
        card=pipeline_card(cw,ch)
        paste_shadow(c,card,(m,cy),0.13); c.alpha_composite(card,(m,cy))
        # 人像：卡片下方完整露出，底部贴死
        p=portrait_fit(c,target_h=int(H*PERSON_H["3x4"]))
        px=W-p.width-int(W*0.040); py=H-p.height+int(H*0.006)
        paste_shadow(c,p,(px,py),0.09,int(W*0.012),int(H*0.005)); c.alpha_composite(p,(px,py))
    else:
        W,H=2048,1152; c=canvas(W,H); m=92
        cw=int(W*0.395); ch=int(H*0.52)
        fz=fit(SERIF,0,max(TITLE,key=len),int(cw*0.99),int(cw*0.24))[1]
        colh=2*int(fz*1.19)+int(H*0.07)+ch
        top=(H-colh)//2-int(H*0.022)
        by,f,F=title_block(c,m,top,cw)
        cy=by+int(H*0.07)
        card=pipeline_card(cw,ch)
        paste_shadow(c,card,(m,cy),0.13); c.alpha_composite(card,(m,cy))
        p=portrait_fit(c,target_h=int(H*PERSON_H["16x9"]))
        px=W-p.width-int(W*0.020); py=H-p.height+int(H*0.012)
        paste_shadow(c,p,(px,py),0.09,int(W*0.010),int(H*0.006)); c.alpha_composite(p,(px,py))
    return c.convert("RGB")

for a in ("4x3","3x4","16x9"):
    im=build(a); im.save(f"预览3_{a}.png"); print(f"预览3_{a}.png", im.size)
