import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT="字体/LXGWWenKai-Medium.ttf"

def icon_3d(path, size, depth=None):
    depth = depth or int(size*0.22)
    ic=Image.open(path).convert("RGBA").resize((size,size), Image.LANCZOS)
    r=int(size*0.24); mk=Image.new("L",(size,size),0)
    ImageDraw.Draw(mk).rounded_rectangle([0,0,size-1,size-1], radius=r, fill=255)
    ic.putalpha(Image.composite(ic.split()[3], Image.new("L",(size,size),0), mk))
    W,H=size,size+depth
    out=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, fill=(126,114,96,255))
    out.alpha_composite(ic,(0,0))
    hl=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hl)
    hd.polygon([(0,0),(size,0),(size,int(size*0.30)),(0,int(size*0.46))], fill=(255,255,255,52))
    m2=Image.new("L",(W,H),0)
    ImageDraw.Draw(m2).rounded_rectangle([0,0,size-1,H-1], radius=r, fill=255)
    out.alpha_composite(Image.composite(hl, Image.new("RGBA",(W,H),(0,0,0,0)), m2))
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, outline=(255,255,255,95), width=max(1,size//55))
    return out

def ring_arrow(c, cx, cy, rw, rh, color=(138,108,74)):
    """环住两个图标的循环箭头（缺口在左下）"""
    lay=Image.new("RGBA", c.size, (0,0,0,0)); d=ImageDraw.Draw(lay)
    W=13
    bbox=[cx-rw, cy-rh, cx+rw, cy+rh]
    d.arc(bbox, start=196, end=344, fill=color+(225,), width=W)
    d.arc(bbox, start=16,  end=164, fill=color+(225,), width=W)
    def head(deg):
        a=math.radians(deg)
        x=cx+rw*math.cos(a); y=cy+rh*math.sin(a)
        # 切线方向
        tx,ty=-rw*math.sin(a), rh*math.cos(a)
        n=math.hypot(tx,ty) or 1; tx,ty=tx/n,ty/n
        nx,ny=-ty,tx
        L=W*2.2; Wd=W*1.35
        p1=(x+tx*L*0.5, y+ty*L*0.5)
        p2=(x-tx*L*0.5+nx*Wd, y-ty*L*0.5+ny*Wd)
        p3=(x-tx*L*0.5-nx*Wd, y-ty*L*0.5-ny*Wd)
        d.polygon([p1,p2,p3], fill=color+(225,))
    head(344); head(164)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.7)))

im=Image.open("正式封面_4x3.png").convert("RGBA")
# 擦掉顶栏里的旧图标
bar=Image.new("RGBA",(240,130),(250,246,238,255))
im.alpha_composite(bar,(958,420))

SZ=84; gap=38
cx, cy = 858, 668
x0 = cx - (SZ*2+gap)//2
y0 = cy - SZ//2
i1=icon_3d("图标/chatcut.png", SZ)
i2=icon_3d("图标/dsh.png", SZ)

# 组合整体阴影
grp=Image.new("RGBA",(SZ*2+gap+40, SZ+50),(0,0,0,0))
grp.alpha_composite(i1,(20,20)); grp.alpha_composite(i2,(20+SZ+gap,20))
sh=Image.new("RGBA",im.size,(0,0,0,0))
a=grp.split()[3].point(lambda v:int(v*0.24))
col=Image.new("RGBA",grp.size,(58,48,34,255)); col.putalpha(a)
sh.paste(col,(x0-20+3,y0-20+10),col)
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))

plate=Image.new("RGBA", im.size, (0,0,0,0)); pd=ImageDraw.Draw(plate)
pd.rounded_rectangle([cx-(SZ*2+gap)//2-56, cy-SZ//2-52, cx+(SZ*2+gap)//2+56, cy+SZ//2+46],
                     radius=30, fill=(251,246,236,255))
pd.rounded_rectangle([cx-(SZ*2+gap)//2-56, cy-SZ//2-52, cx+(SZ*2+gap)//2+56, cy+SZ//2+46],
                     radius=30, outline=(228,216,196,255), width=2)
im.alpha_composite(plate)
ring_arrow(im, cx, cy, (SZ*2+gap)//2+42, SZ//2+34)
im.alpha_composite(i1,(x0,y0))
im.alpha_composite(i2,(x0+SZ+gap,y0))

d=ImageDraw.Draw(im)
f=ImageFont.truetype(FONT, 46)
d.text((cx, y0+SZ*0.50), "×", font=f, fill=(116,100,80,235), anchor="mm")
im.convert("RGB").save("草图-组合.png")
print("ok")
