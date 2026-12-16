from PIL import Image, ImageDraw, ImageFilter

def icon_3d(path, size, depth=None):
    depth = depth or int(size*0.20)
    ic=Image.open(path).convert("RGBA").resize((size,size), Image.LANCZOS)
    r=int(size*0.24); mk=Image.new("L",(size,size),0)
    ImageDraw.Draw(mk).rounded_rectangle([0,0,size-1,size-1], radius=r, fill=255)
    ic.putalpha(Image.composite(ic.split()[3], Image.new("L",(size,size),0), mk))
    W,H=size,size+depth
    out=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, fill=(128,116,98,255))
    out.alpha_composite(ic,(0,0))
    hl=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hl)
    hd.polygon([(0,0),(size,0),(size,int(size*0.30)),(0,int(size*0.46))], fill=(255,255,255,46))
    m2=Image.new("L",(W,H),0)
    ImageDraw.Draw(m2).rounded_rectangle([0,0,size-1,H-1], radius=r, fill=255)
    out.alpha_composite(Image.composite(hl, Image.new("RGBA",(W,H),(0,0,0,0)), m2))
    d.rounded_rectangle([0,0,size-1,H-1], radius=r, outline=(255,255,255,90), width=max(1,size//55))
    return out

im=Image.open("正式封面_4x3.png").convert("RGBA")
# 擦掉顶栏残留图标
im.alpha_composite(Image.new("RGBA",(240,130),(250,246,238,255)),(958,420))

SZ=92; gap=34
x0, y0 = 762, 596
W_grp, H_grp = SZ*2+gap, SZ+int(SZ*0.20)

# 取窗口内部真实像素色，用它把图标背后的横线擦断
probe = im.getpixel((905, 545))[:3]
print("window px", probe)
bgp=Image.new("RGBA", im.size, (0,0,0,0)); bd=ImageDraw.Draw(bgp)
bd.rounded_rectangle([x0-12, y0-14, x0+W_grp+10, y0+H_grp+16], radius=22, fill=probe+(255,))
im.alpha_composite(bgp)

i1=icon_3d("图标/chatcut.png", SZ)
i2=icon_3d("图标/dsh.png", SZ)

# 轻投影
sh=Image.new("RGBA", im.size, (0,0,0,0))
for obj,pos in ((i1,(x0,y0)),(i2,(x0+SZ+gap,y0))):
    a=obj.split()[3].point(lambda v:int(v*0.20))
    col=Image.new("RGBA",obj.size,(58,48,34,255)); col.putalpha(a)
    sh.paste(col,(pos[0]+3,pos[1]+10),col)
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))

im.alpha_composite(i1,(x0,y0))
im.alpha_composite(i2,(x0+SZ+gap,y0))
im.convert("RGB").save("草图-纯图标.png")
print("ok")
