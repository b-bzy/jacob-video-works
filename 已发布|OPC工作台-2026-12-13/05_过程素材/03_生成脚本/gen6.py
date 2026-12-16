from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "字体/LXGWWenKai-Medium.ttf"
INK = (32, 28, 24); INK2 = (86, 78, 68); CREAM = (255, 252, 245)
ACCENT = (108, 120, 128)   # 雾蓝灰笔刷
TITLE = ["B端产品最重要的是", "做自己OPC工作台"]
STEPS = [("01","选题","搜集 · 储存 · 筛选"),
         ("02","脚本","结构 · 开头 · 转折"),
         ("03","拍摄","形式 · 视觉 · 声音"),
         ("04","成品","题目 · 封面 · 剪辑"),
         ("05","复盘","定位 · 数据 · 二创")]

def fit(text, maxw, start):
    F = start
    while F > 16:
        f = ImageFont.truetype(FONT, F)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text, font=f) <= maxw:
            return f, F
        F -= 2
    return ImageFont.truetype(FONT, 16), 16

def bg(path, W, H):
    b = Image.open(path).convert("RGB").resize((W,H), Image.LANCZOS)
    v = Image.new("L",(W,H),0); d=ImageDraw.Draw(v)
    for i in range(60):
        a=int(158*(1-i/60)**1.5)
        d.ellipse([-W*0.34+i*W*0.011, -H*0.28+i*H*0.009,
                   W*0.78-i*W*0.005, H*0.98-i*H*0.008], fill=a)
    v=v.filter(ImageFilter.GaussianBlur(int(W*0.05)))
    return Image.composite(Image.new("RGB",(W,H),(253,249,240)), b, v).convert("RGBA")

def window_face(w, h, title="OPC · 内容流水线", tools=True, tools_scale=1.0):
    """带顶栏的窗口：三个点 + 标题 + 5 行"""
    im = Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    r=int(w*0.022)
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, fill=(255,252,246,252))
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, outline=(224,214,198,255), width=max(2,w//420))
    bar=int(h*0.155)
    d.rounded_rectangle([0,0,w-1,bar], radius=r, fill=(250,246,238,255))
    d.rectangle([0,bar-int(bar*0.45),w-1,bar], fill=(250,246,238,255))
    for i,c in enumerate([(238,120,108),(240,190,96),(140,196,140)]):
        cx=int(w*0.024)+i*int(w*0.021); cy=int(bar*0.50)
        rr=max(3,int(w*0.0042))
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr], fill=c+(255,))
    f_bar=ImageFont.truetype(FONT, max(10,int(bar*0.44)))
    d.text((int(w*0.095), int(bar*0.30)), title, font=f_bar, fill=(78,70,60))
    pad=int(w*0.038); top=bar+int(h*0.055)
    rowH=(h-top-int(h*0.05))//5; cap=rowH*0.46
    f_s0=ImageFont.truetype(FONT, max(9,int(min(w*0.028,cap*0.80))))
    text_col_w=int(max(ImageDraw.Draw(im).textlength(sub,font=f_s0) for _,_,sub in STEPS))+int(w*0.012)
    f_n=ImageFont.truetype(FONT, max(10,int(min(w*0.030,cap*0.92))))
    f_r=ImageFont.truetype(FONT, max(10,int(min(w*0.036,cap*1.00))))
    f_s=ImageFont.truetype(FONT, max(9, int(min(w*0.028,cap*0.80))))
    for i,(num,lab,sub) in enumerate(STEPS):
        cy=top+i*rowH+rowH//2
        d.text((pad,cy), num, font=f_n, fill=(150,118,88), anchor="lm")
        d.text((pad+int(w*0.072),cy), lab, font=f_r, fill=INK, anchor="lm")
        d.text((pad+int(w*0.150),cy), sub, font=f_s, fill=(120,110,98), anchor="lm")
        if i<4:
            ly=top+(i+1)*rowH
            # 分隔线只到文字列尾部，不横贯窗口
            sub_x = pad+int(w*0.150)
            line_end = sub_x + text_col_w
            d.line([(pad,ly),(line_end,ly)], fill=(216,206,192,130), width=1)
    if tools:
        # 紧贴文字列右端，垂直居中：文字→图标→人像 连成一个层次
        isz=int(w*0.088*tools_scale); gp=int(isz*0.24)
        gw=isz*2+gp
        content_top, content_bottom = top, top+5*rowH
        gx=pad+int(w*0.150)+text_col_w+int(w*0.032)
        gy=(content_top+content_bottom)//2-isz//2
        i1=icon_3d("图标/chatcut.png", isz)
        i2=icon_3d("图标/dsh.png", isz)
        sh=Image.new("RGBA",(w,h),(0,0,0,0))
        for obj,pos in ((i1,(gx,gy)),(i2,(gx+isz+gp,gy))):
            a=obj.split()[3].point(lambda v:int(v*0.20))
            col=Image.new("RGBA",obj.size,(70,58,42,255)); col.putalpha(a)
            sh.paste(col,(pos[0]+int(isz*0.04),pos[1]+int(isz*0.10)),col)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(isz*0.12))))
        im.alpha_composite(i1,(gx,gy))
        im.alpha_composite(i2,(gx+isz+gp,gy))
    return im

def extrude(face, depth=10, tilt=0.0):
    W,H=face.size; a=face.split()[3]
    dark=Image.new("RGBA",(W,H),(150,138,118,255)); dark.putalpha(a)
    out=Image.new("RGBA",(W,H+depth),(0,0,0,0))
    out.alpha_composite(dark,(0,depth)); out.alpha_composite(face,(0,0))
    if tilt: out=out.rotate(tilt, resample=Image.BICUBIC, expand=True)
    bb=out.getbbox(); return out.crop(bb) if bb else out

def place(c, obj, xy, soft=0.18, blur=30, dy=16):
    sh=Image.new("RGBA", c.size, (0,0,0,0))
    a=obj.split()[3].point(lambda v:int(v*soft))
    col=Image.new("RGBA", obj.size, (58,48,34,255)); col.putalpha(a)
    sh.paste(col, (xy[0]+int(c.size[0]*0.004), xy[1]+dy), col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(obj, xy)

def icon_cube(path, size, depth=None):
    depth = depth or int(size*0.16)
    ic=Image.open(path).convert("RGBA").resize((size,size), Image.LANCZOS)
    r=int(size*0.24); mask=Image.new("L",(size,size),0)
    ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1], radius=r, fill=255)
    ic.putalpha(Image.composite(ic.split()[3], Image.new("L",(size,size),0), mask))
    W,H=size,size+depth
    out=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, fill=(140,128,110,255))
    out.alpha_composite(ic,(0,0))
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, outline=(255,255,255,80), width=max(1,size//60))
    return out

def icon_3d(path, size, depth=None):
    depth = depth or int(size*0.20)
    ic=Image.open(path).convert("RGBA").resize((size,size), Image.LANCZOS)
    r=int(size*0.24); mk=Image.new("L",(size,size),0)
    ImageDraw.Draw(mk).rounded_rectangle([0,0,size-1,size-1], radius=r, fill=255)
    ic.putalpha(Image.composite(ic.split()[3], Image.new("L",(size,size),0), mk))
    W,H=size,size+depth
    out=Image.new("RGBA",(W,H),(0,0,0,0)); d2=ImageDraw.Draw(out)
    d2.rounded_rectangle([0,0,size-1,H-1], radius=r, fill=(130,118,100,255))
    out.alpha_composite(ic,(0,0))
    hl=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hl)
    hd.polygon([(0,0),(size,0),(size,int(size*0.30)),(0,int(size*0.46))], fill=(255,255,255,46))
    m2=Image.new("L",(W,H),0)
    ImageDraw.Draw(m2).rounded_rectangle([0,0,size-1,H-1], radius=r, fill=255)
    out.alpha_composite(Image.composite(hl, Image.new("RGBA",(W,H),(0,0,0,0)), m2))
    d2.rounded_rectangle([0,0,size-1,H-1], radius=r, outline=(255,255,255,90), width=max(1,size//55))
    return out

def kicker(c, x, y, size):
    """标题上方的眉标：两个 3D 小图标 + 文字"""
    i1=icon_cube("图标/chatcut.png", size, int(size*0.14))
    i2=icon_cube("图标/dsh.png", size, int(size*0.14))
    c.alpha_composite(i1,(x,y)); c.alpha_composite(i2,(x+i1.width+int(size*0.30),y+int(size*0.06)))
    f=ImageFont.truetype(FONT, int(size*0.86))
    d=ImageDraw.Draw(c)
    tx=x+i1.width*2+int(size*0.72)
    d.text((tx, y+int(size*0.30)), "ChatCut × DeepSeek Harness 制作", font=f, fill=(96,86,74))
    return y+i1.height+int(size*0.42)

def title_block(c, x, y, colw, sub=True):
    d=ImageDraw.Draw(c)
    f,F=fit(max(TITLE,key=len), int(colw*0.995), int(colw*0.26))
    lh=int(F*1.20)
    lay=Image.new("RGBA",c.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
    sw=max(2,int(F*0.018))
    for i,t in enumerate(TITLE):
        ld.text((x,y+i*lh),t,font=f,fill=(255,253,246,200),stroke_width=sw,stroke_fill=(255,253,246,200))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.1)))
    for i,t in enumerate(TITLE):
        d.text((x,y+i*lh),t,font=f,fill=INK)
    end=y+len(TITLE)*lh
    # 笔刷下划线
    uw=int(d.textlength(TITLE[1],font=f)*1.02)
    by=end-int(F*0.02)
    br=Image.new("RGBA",c.size,(0,0,0,0)); bd=ImageDraw.Draw(br)
    bd.line([(x,by),(x+uw,by)], fill=ACCENT+(120,), width=max(4,int(F*0.05)))
    c.alpha_composite(br.filter(ImageFilter.GaussianBlur(1.4)))
    return by+int(F*0.16)

def portrait(c, W, H, ratio, x_shift=0.0, y_lift=0.0):
    p=Image.open("卡通/卡通-ghibli-透明.png").convert("RGBA")
    ph=int(H*ratio); k=ph/p.height
    p=p.resize((int(p.width*k),ph), Image.LANCZOS)
    px=W-p.width+int(W*0.012)-int(W*x_shift); py=H-p.height+int(H*0.006)-int(H*y_lift)
    sh=Image.new("RGBA",c.size,(0,0,0,0))
    a=p.split()[3].point(lambda v:int(v*0.18))
    col=Image.new("RGBA",p.size,(56,70,44,255)); col.putalpha(a)
    sh.paste(col,(px+int(W*0.003),py+int(H*0.008)),col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(W*0.025))))
    c.alpha_composite(p,(px,py))

def build_4x3():
    W,H=1280,960; m=56
    c=bg("卡通/bg-4x3.png", W, H)
    ty=title_block(c, m, int(H*0.055), int(W*0.90))
    face=window_face(int(W*0.80), int(H*0.395))
    win=extrude(face, depth=12, tilt=-1.2)
    wx, wy = m, ty+int(H*0.022)
    place(c, win, (wx, wy), 0.17, 34, 18)
    portrait(c, W, H, 0.375, 0.008)
    return c.convert("RGB")

def build_3x4():
    W,H=960,1280; m=50
    c=bg("卡通/bg-3x4.png", W, H)
    ty=title_block(c, m, int(H*0.040), int(W*0.92))
    face=window_face(int(W*0.88), int(H*0.335), tools_scale=1.30)
    win=extrude(face, depth=10, tilt=-1.0)
    place(c, win, (m, ty+int(H*0.035)), 0.17, 26, 14)
    portrait(c, W, H, 0.385, 0.006, 0.0)
    return c.convert("RGB")

def build_16x9():
    W,H=2048,1152; m=88
    c=bg("卡通/bg-16x9.png", W, H)
    ty=title_block(c, m, int(H*0.050), int(W*0.58))
    face=window_face(int(W*0.80), int(H*0.44))
    win=extrude(face, depth=14, tilt=-1.0)
    place(c, win, (m, ty+int(H*0.030)), 0.17, 34, 16)
    portrait(c, W, H, 0.52, 0.010)
    return c.convert("RGB")

im=build_4x3(); im.save("R_4x3.png"); print("R_4x3.png", im.size)
im=build_3x4(); im.save("R_3x4.png"); print("R_3x4.png", im.size)
im=build_16x9(); im.save("R_16x9.png"); print("R_16x9.png", im.size)
