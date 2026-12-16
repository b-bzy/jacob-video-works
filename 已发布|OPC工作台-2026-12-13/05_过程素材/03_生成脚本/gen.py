import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG      = (250, 248, 245)
INK     = (17, 24, 39)
LAV     = (169, 166, 245)
LAV_D   = (138, 134, 224)
MUTED   = (128, 130, 138)
SERIF   = "/System/Library/Fonts/Supplemental/Songti.ttc"   # idx0 Black
SANS_H  = "/System/Library/Fonts/Hiragino Sans GB.ttc"      # idx2 W6
SANS_R  = "/System/Library/Fonts/Hiragino Sans GB.ttc"      # idx0 W3
PHOTO   = "原始照片.jpg"

TITLE = ["B端产品最重要的是", "做自己OPC工作"]
STEPS = [("01","选题"),("02","脚本"),("03","拍摄"),("04","成品"),("05","复盘")]

def bg(W,H):
    c=Image.new("RGB",(W,H),BG)
    n=Image.effect_noise((W,H),16).convert("L").filter(ImageFilter.GaussianBlur(0.6))
    c=Image.composite(Image.new("RGB",(W,H),(246,243,238)),c,n.point(lambda v:int(abs(v-128)*0.28)))
    g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    step=max(28,W//34)
    for x in range(0,W,step): d.line([(x,0),(x,H)],fill=(24,50,42,7),width=1)
    for y in range(0,H,step): d.line([(0,y),(W,y)],fill=(24,50,42,7),width=1)
    c=Image.alpha_composite(c.convert("RGBA"),g)
    m=Image.new("RGBA",(W,H),(0,0,0,0)); md=ImageDraw.Draw(m)
    md.ellipse([W*0.70,H*0.02,W*1.06,H*0.34],fill=LAV+(26,))
    md.ellipse([-W*0.10,H*0.74,W*0.24,H*1.04],fill=(240,225,200,24))
    m=m.filter(ImageFilter.GaussianBlur(int(W*0.10)))
    return Image.alpha_composite(c,m)

def photo_card(cw,ch,radius=24):
    im=Image.open(PHOTO).convert("RGB")
    # 轻微暖调 + 提亮，使其与暖瓷白底融合
    from PIL import ImageEnhance
    im=ImageEnhance.Brightness(im).enhance(1.03)
    im=ImageEnhance.Color(im).enhance(0.96)
    r,g,b=im.split()
    r=r.point(lambda v:min(255,int(v*1.015+3))); b=b.point(lambda v:int(v*0.985))
    im=Image.merge("RGB",(r,g,b))
    r=max(cw/im.width,ch/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=int((im.width-cw)*0.58); y=int((im.height-ch)*0.36)   # 偏向人物所在的右下
    im=im.crop((x,y,x+cw,y+ch))
    mask=Image.new("L",(cw,ch),0)
    ImageDraw.Draw(mask).rounded_rectangle([0,0,cw-1,ch-1],radius=radius,fill=255)
    card=im.convert("RGBA"); card.putalpha(mask)
    edge=Image.new("RGBA",(cw,ch),(0,0,0,0))
    ImageDraw.Draw(edge).rounded_rectangle([0,0,cw-1,ch-1],radius=radius,outline=(226,218,208,255),width=2)
    card=Image.alpha_composite(card,edge)
    return card

def shadow(c,obj,xy,soft=0.16,blur=30,dy=16):
    sh=Image.new("RGBA",c.size,(0,0,0,0))
    a=obj.split()[3].point(lambda v:int(v*soft))
    col=Image.new("RGBA",obj.size,(60,55,50,255)); col.putalpha(a)
    sh.paste(col,(xy[0]+4,xy[1]+dy),col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

def fit(path,idx,text,maxw,start):
    F=start
    while F>20:
        f=ImageFont.truetype(path,F,index=idx)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text,font=f)<=maxw: return f,F
        F-=2
    return ImageFont.truetype(path,20,index=idx),20

def draw_title(c, lines, x, y, colw):
    d=ImageDraw.Draw(c)
    longest=max(lines,key=lambda s: ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(s,font=ImageFont.truetype(SERIF,60,index=0)))
    f,F=fit(SERIF,0,longest,int(colw*0.99),int(colw*0.20))
    lh=int(F*1.20)
    for i,ln in enumerate(lines):
        d.text((x,y+i*lh),ln,font=f,fill=INK)
    return y+len(lines)*lh, f, F

def brush_line(c,x,y,w,color=LAV_D):
    lay=Image.new("RGBA",c.size,(0,0,0,0)); dd=ImageDraw.Draw(lay)
    dd.line([(x,y),(x+w,y)],fill=color+(150,),width=max(4,int(w*0.012)))
    for k in range(2):
        dd.line([(x,y+k*2),(x+w-k*14,y+k*2)],fill=color+(70-k*30,),width=max(2,int(w*0.004)))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.0)))

def steps_bar(c, x, y, w, h):
    d=ImageDraw.Draw(c)
    card=Image.new("RGBA",(w,h),(0,0,0,0)); cd=ImageDraw.Draw(card)
    cd.rounded_rectangle([0,0,w-1,h-1],radius=int(h*0.30),fill=(255,255,255,235))
    cd.rounded_rectangle([0,0,w-1,h-1],radius=int(h*0.30),outline=(232,228,224,255),width=1)
    c.alpha_composite(card,(x,y))
    n=len(STEPS); cell=w//n
    fs=ImageFont.truetype(SANS_H, int(h*0.16))
    fz=ImageFont.truetype(SANS_H, int(h*0.30))
    d=ImageDraw.Draw(c)
    for i,(num,label) in enumerate(STEPS):
        cx=x+i*cell
        mid=cx+cell//2
        d.text((mid,y+int(h*0.20)),num,font=fs,fill=LAV_D,anchor="ma")
        d.text((mid,y+int(h*0.46)),label,font=fz,fill=INK,anchor="ma")
        if i<n-1:
            ax=mid+cell//2-6
            d.line([(ax,y+int(h*0.34)),(ax+11,y+int(h*0.34))],fill=(206,200,212),width=2)
            d.line([(ax+7,y+int(h*0.34)-4),(ax+11,y+int(h*0.34))],fill=(206,200,212),width=2)
            d.line([(ax+7,y+int(h*0.34)+4),(ax+11,y+int(h*0.34))],fill=(206,200,212),width=2)

def render(name):
    if name=="4x3":
        W,H=1280,960
        c=bg(W,H)
        m=62
        pw,ph=int(W*0.385),int(H*0.855)
        px=W-m-pw; py=(H-ph)//2
        card=photo_card(pw,ph)
        shadow(c,card,(px,py),0.15,34,18); c.alpha_composite(card,(px,py))
        colw=px-m-int(W*0.032)
        fz=fit(SERIF,0,max(TITLE,key=len),int(colw*0.99),int(colw*0.22))[1]
        lh=int(fz*1.20)
        gap=int(H*0.055); bh=int(H*0.122)
        total=2*lh+int(fz*0.22)+gap+bh
        ty=(H-total)//2
        yend,f,F=draw_title(c,TITLE,m,ty,colw)
        uw=ImageDraw.Draw(c).textlength(TITLE[1],font=f)
        brush_line(c,m,yend+int(F*0.16),min(colw,int(uw*1.04)))
        steps_bar(c,m,yend+int(F*0.16)+gap,colw,bh)
    elif name=="3x4":
        W,H=960,1280
        c=bg(W,H)
        m=58
        colw=int(W-2*m)
        ty=int(H*0.052)
        yend,f,F=draw_title(c,TITLE,m,ty,colw)
        uw=ImageDraw.Draw(c).textlength(TITLE[1],font=f)
        brush_line(c,m,yend+int(F*0.16),min(colw,int(uw*1.04)))
        bh=int(H*0.100)
        by=yend+int(F*0.16)+int(H*0.042)
        steps_bar(c,m,by,colw,bh)
        py=by+bh+int(H*0.040)
        ph=H-py-int(H*0.036)
        pw=min(int(W*0.70), ph)      # 1:1 方卡，人物更近
        ph=min(ph, pw)
        px=(W-pw)//2
        card=photo_card(pw,ph,radius=26)
        shadow(c,card,(px,py),0.15,32,16); c.alpha_composite(card,(px,py))
    else:
        W,H=2048,1152
        c=bg(W,H)
        m=88
        pw,ph=int(W*0.278),int(H*0.825)
        px=W-m-pw; py=(H-ph)//2
        card=photo_card(pw,ph,radius=28)
        shadow(c,card,(px,py),0.15,40,20); c.alpha_composite(card,(px,py))
        colw=px-m-int(W*0.048)
        fz=fit(SERIF,0,max(TITLE,key=len),int(colw*0.99),int(colw*0.22))[1]
        lh=int(fz*1.20)
        gap=int(H*0.055); bh=int(H*0.128)
        total=2*lh+int(fz*0.22)+gap+bh
        ty=(H-total)//2
        yend,f,F=draw_title(c,TITLE,m,ty,colw)
        uw=ImageDraw.Draw(c).textlength(TITLE[1],font=f)
        brush_line(c,m,yend+int(F*0.16),min(colw,int(uw*1.04)))
        steps_bar(c,m,yend+int(F*0.16)+gap,colw,bh)
    return c.convert("RGB")

for a in ("4x3","3x4","16x9"):
    img=render(a)
    out=f"预览_{a}.png"; img.save(out); print(out, img.size)
