import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "字体/LXGWWenKai-Medium.ttf"
INK = (30, 26, 22)
INK_SOFT = (96, 86, 74)
CREAM = (255, 252, 245)

TITLE = ["B端产品最重要的是", "做自己OPC工作台"]
STEPS = [("01","选题","搜集 · 储存 · 筛选"),
         ("02","脚本","结构 · 开头 · 转折"),
         ("03","拍摄","形式 · 视觉 · 声音"),
         ("04","成品","题目 · 封面 · 剪辑"),
         ("05","复盘","定位 · 数据 · 二创")]

def fit(text, maxw, start):
    F = start
    while F > 18:
        f = ImageFont.truetype(FONT, F)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text, font=f) <= maxw:
            return f, F
        F -= 2
    return ImageFont.truetype(FONT, 18), 18

def _coeffs(dst, wh):
    src=[(0,0),(wh[0],0),(wh[0],wh[1]),(0,wh[1])]
    A,B=[],[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); B.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]); B.append(v)
    M=[r[:]+[B[i]] for i,r in enumerate(A)]
    for i in range(8):
        p=max(range(i,8),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        dd=M[i][i] or 1e-9; M[i]=[v/dd for v in M[i]]
        for r in range(8):
            if r!=i:
                f=M[r][i]; M[r]=[a-f*b for a,b in zip(M[r],M[i])]
    return tuple(M[i][8] for i in range(8))

def card_face(w, h, depth=18):
    """正面卡：白底 + 细边（后续做透视）"""
    im = Image.new("RGBA", (w, h), (0,0,0,0)); d = ImageDraw.Draw(im)
    r = int(w*0.05)
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, fill=(255,251,243,250))
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, outline=(226,216,200,255), width=max(2,w//300))
    # 内容
    pad = int(w*0.065); head = int(h*0.255)
    rowH = max(1, (h-head-int(h*0.05))//5); cap = rowH*0.50
    f_lab = ImageFont.truetype(FONT, max(9,int(min(w*0.026,cap*0.62))))
    f_h   = ImageFont.truetype(FONT, max(12,int(min(w*0.072,head*0.42))))
    f_n   = ImageFont.truetype(FONT, max(11,int(min(w*0.046,cap*0.92))))
    f_r   = ImageFont.truetype(FONT, max(11,int(min(w*0.052,cap*1.00))))
    f_s   = ImageFont.truetype(FONT, max(10,int(min(w*0.040,cap*0.78))))
    d.text((pad,int(head*0.22)), "P I P E L I N E", font=f_lab, fill=(150,140,130))
    d.text((pad,int(head*0.42)), "OPC · 内容流水线", font=f_h, fill=INK)
    uy = int(head*0.42)+f_h.size+int(h*0.018)
    d.rounded_rectangle([pad,uy,pad+int(w*0.115),uy+max(3,int(h*0.007))], radius=3, fill=(126,118,165,220))
    top = uy+int(h*0.035); bottom = h-int(h*0.045)
    for i,(num,label,sub) in enumerate(STEPS):
        cy = top+i*rowH+rowH//2
        d.text((pad,cy), num, font=f_n, fill=(150,120,90), anchor="lm")
        d.text((pad+int(w*0.105),cy), label, font=f_r, fill=INK, anchor="lm")
        d.text((pad+int(w*0.30),cy), sub, font=f_s, fill=(120,110,98), anchor="lm")
        if i<4:
            d.line([(pad,top+(i+1)*rowH),(w-pad,top+(i+1)*rowH)], fill=(196,186,172,110), width=1)
    return im

def to_3d(face, tilt_deg=1.4, depth=11):
    """立起来的板子：用同一 alpha 向下挤出厚度，再整体轻旋转"""
    W, H = face.size
    a = face.split()[3]
    dark = Image.new("RGBA", (W, H), (128,116,96,255)); dark.putalpha(a)
    shadow_side = Image.new("RGBA", (W, H), (92,82,66,255)); shadow_side.putalpha(a)
    out = Image.new("RGBA", (W, H+depth), (0,0,0,0))
    out.alpha_composite(shadow_side, (0, depth))
    out.alpha_composite(dark, (0, depth))
    out.alpha_composite(face, (0, 0))
    out = out.rotate(-tilt_deg, resample=Image.BICUBIC, expand=True)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out

def icon_cube(path, size, depth=None):
    """图标做成 3D 小方块：正面 + 底厚度 + 顶部高光，圆角统一"""
    depth = depth or int(size*0.18)
    ic = Image.open(path).convert("RGBA").resize((size,size), Image.LANCZOS)
    r = int(size*0.23)
    mask = Image.new("L",(size,size),0)
    ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1], radius=r, fill=255)
    ic.putalpha(Image.composite(ic.split()[3], Image.new("L",(size,size),0), mask))
    W, H = size, size+depth
    out = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(out)
    # 只在图标下方画厚度（不与正面重叠）
    d.rounded_rectangle([0, 0, size-1, H-1], radius=r, fill=(132,120,102,255))
    out.alpha_composite(ic, (0,0))
    # 顶部斜向高光
    hl = Image.new("RGBA",(W,H),(0,0,0,0)); hd = ImageDraw.Draw(hl)
    hd.polygon([(0,0),(size,0),(size,int(size*0.34)),(0,int(size*0.52))], fill=(255,255,255,46))
    hl = hl.filter(ImageFilter.GaussianBlur(int(size*0.05)))
    out.alpha_composite(Image.composite(hl, Image.new("RGBA",(W,H),(0,0,0,0)), mask.resize((W,H)) if False else Image.new("L",(W,H),0)))
    out.alpha_composite(hl.crop((0,0,W,size)).convert("RGBA"), (0,0)) if False else None
    # 边缘细线
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, outline=(255,255,255,90), width=max(1,size//60))
    return out

def place(c, obj, xy, soft=0.26, blur=22, dy=14):
    sh = Image.new("RGBA", c.size, (0,0,0,0))
    a = obj.split()[3].point(lambda v:int(v*soft))
    col = Image.new("RGBA", obj.size, (62,52,38,255)); col.putalpha(a)
    sh.paste(col, (xy[0]+6, xy[1]+dy), col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(obj, xy)

def bg(path, W, H):
    b = Image.open(path).convert("RGB").resize((W,H), Image.LANCZOS)
    veil = Image.new("L",(W,H),0); d=ImageDraw.Draw(veil)
    for i in range(60):
        a=int(150*(1-i/60)**1.6)
        d.ellipse([-W*0.35+i*W*0.011, -H*0.30+i*H*0.009,
                   W*0.72-i*W*0.006, H*0.95-i*H*0.008], fill=a)
    veil=veil.filter(ImageFilter.GaussianBlur(int(W*0.05)))
    return Image.composite(Image.new("RGB",(W,H),(253,249,240)), b, veil).convert("RGBA")

def title(c, x, y, colw):
    d=ImageDraw.Draw(c)
    f,F = fit(max(TITLE,key=len), int(colw*0.99), int(colw*0.22))
    lh=int(F*1.26)
    lay=Image.new("RGBA",c.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
    sw=max(2,int(F*0.022))
    for i,t in enumerate(TITLE):
        ld.text((x,y+i*lh),t,font=f,fill=(255,253,246,190),stroke_width=sw,stroke_fill=(255,253,246,190))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.0)))
    for i,t in enumerate(TITLE): d.text((x,y+i*lh),t,font=f,fill=INK)
    by=y+2*lh+int(F*0.14)
    uw=min(colw,int(d.textlength(TITLE[1],font=f)*1.02))
    lay2=Image.new("RGBA",c.size,(0,0,0,0)); dd=ImageDraw.Draw(lay2)
    dd.line([(x,by),(x+uw,by)],fill=INK_SOFT+(90,),width=max(3,int(F*0.035)))
    c.alpha_composite(lay2.filter(ImageFilter.GaussianBlur(1.2)))
    return by

def portrait(c, W, H, ph_ratio, x_shift=0, y_lift=0):
    p=Image.open("卡通/卡通-ghibli-透明.png").convert("RGBA")
    ph=int(H*ph_ratio); k=ph/p.height
    p=p.resize((int(p.width*k),ph), Image.LANCZOS)
    px=W-p.width+int(W*0.015)-int(W*x_shift); py=H-p.height+int(H*0.008)-int(H*y_lift)
    sh=Image.new("RGBA",c.size,(0,0,0,0))
    a=p.split()[3].point(lambda v:int(v*0.20))
    col=Image.new("RGBA",p.size,(60,72,48,255)); col.putalpha(a)
    sh.paste(col,(px+int(W*0.004),py+int(H*0.01)),col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(W*0.03))))
    c.alpha_composite(p,(px,py))

def build_4x3():
    W,H=1280,960; m=58
    c=bg("卡通/bg-4x3.png", W, H)
    by=title(c, m, int(H*0.085), int(W*0.42))
    face=card_face(int(W*0.50), int(H*0.52))
    board=to_3d(face, tilt_deg=0, depth=11)
    bxx, byy = m, by+int(H*0.055)
    place(c, board, (bxx, byy), 0.16, 34, 16)
    # 两个 3D 图标方块摆在板子左下角前方，半压边缘
    ic1=icon_cube("图标/chatcut.png", int(W*0.058))
    ic2=icon_cube("图标/dsh.png", int(W*0.058))
    ix = bxx+int(W*0.050); iy = byy+board.height-int(H*0.015)
    place(c, ic2, (ix+ic1.width+int(W*0.016), iy-int(H*0.012)), 0.26, 14, 9)
    place(c, ic1, (ix, iy), 0.26, 14, 9)
    portrait(c, W, H, 0.57, 0.155)
    return c.convert("RGB")

def build_3x4():
    W,H=960,1280; m=52
    c=bg("卡通/bg-3x4.png", W, H)
    by=title(c, m, int(H*0.050), int(W-2*m))
    face=card_face(int(W-2*m), int(H*0.30))
    board=to_3d(face, tilt_deg=0, depth=10)
    bxx, byy = m, by+int(H*0.040)
    place(c, board, (bxx, byy), 0.16, 26, 12)
    ic1=icon_cube("图标/chatcut.png", int(W*0.072))
    ic2=icon_cube("图标/dsh.png", int(W*0.072))
    ix=bxx+int(W*0.035); iy=byy+board.height-int(H*0.010)
    place(c, ic2, (ix+ic1.width+int(W*0.022), iy-int(H*0.006)), 0.20, 12, 7)
    place(c, ic1, (ix, iy), 0.20, 12, 7)
    portrait(c, W, H, 0.375, 0.030, 0.045)
    return c.convert("RGB")

def build_16x9():
    W,H=2048,1152; m=92
    c=bg("卡通/bg-16x9.png", W, H)
    by=title(c, m, int(H*0.095), int(W*0.40))
    face=card_face(int(W*0.32), int(H*0.50))
    board=to_3d(face, tilt_deg=0, depth=14)
    bxx, byy = m, by+int(H*0.050)
    place(c, board, (bxx, byy), 0.16, 34, 18)
    ic1=icon_cube("图标/chatcut.png", int(W*0.046))
    ic2=icon_cube("图标/dsh.png", int(W*0.046))
    ix=bxx+int(W*0.030); iy=byy+board.height-int(H*0.012)
    place(c, ic2, (ix+ic1.width+int(W*0.014), iy-int(H*0.008)), 0.20, 14, 9)
    place(c, ic1, (ix, iy), 0.20, 14, 9)
    portrait(c, W, H, 0.62, 0.055)
    return c.convert("RGB")

im=build_4x3(); im.save("3D_4x3.png"); print("3D_4x3.png", im.size)
im=build_3x4(); im.save("3D_3x4.png"); print("3D_3x4.png", im.size)
im=build_16x9(); im.save("3D_16x9.png"); print("3D_16x9.png", im.size)
