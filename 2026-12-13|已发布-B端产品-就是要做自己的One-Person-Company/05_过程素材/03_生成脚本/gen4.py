import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "字体/LXGWWenKai-Medium.ttf"
PORTRAIT_CARTOON = "卡通/卡通-ghibli-透明.png"
INK = (30, 26, 22)          # 墨褐，不用纯黑，配暖调背景
INK_SOFT = (78, 70, 60)
CREAM = (255, 252, 246)
LAV = (126, 118, 165)

TITLE = ["B端产品最重要的是", "做自己OPC工作台"]
STEPS = [("01","选题","搜集 · 储存 · 筛选"),
         ("02","脚本","结构 · 开头 · 转折"),
         ("03","拍摄","形式 · 视觉 · 声音"),
         ("04","成品","题目 · 封面 · 剪辑"),
         ("05","复盘","定位 · 数据 · 二创")]
PERSON_H = {"4x3":0.52, "3x4":0.38, "16x9":0.66}

def fit(text, maxw, start):
    F = start
    while F > 20:
        f = ImageFont.truetype(FONT, F)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text, font=f) <= maxw:
            return f, F
        F -= 2
    return ImageFont.truetype(FONT, 20), 20

def bg_layer(path, W, H):
    bg = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    # 左上角加一层暖白渐晕，保证标题可读
    veil = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(veil)
    for i in range(60):
        a = int(150 * (1 - i/60)**1.6)
        d.ellipse([-W*0.35 + i*W*0.011, -H*0.30 + i*H*0.009,
                   W*0.72 - i*W*0.006, H*0.95 - i*H*0.008], fill=a)
    veil = veil.filter(ImageFilter.GaussianBlur(int(W*0.05)))
    cream = Image.new("RGB", (W, H), (253, 249, 240))
    return Image.composite(cream, bg, veil).convert("RGBA")

def title_block(c, x, y, colw):
    d = ImageDraw.Draw(c)
    longest = max(TITLE, key=len)
    f, F = fit(longest, int(colw*0.99), int(colw*0.22))
    lh = int(F*1.26)
    # 先铺一层奶白描边 + 柔影，避免标题在亮天空上发飘
    lay = Image.new("RGBA", c.size, (0,0,0,0)); ld = ImageDraw.Draw(lay)
    sw = max(2, int(F*0.022))
    for i, t in enumerate(TITLE):
        ld.text((x, y + i*lh), t, font=f, fill=(255,253,246,190),
                stroke_width=sw, stroke_fill=(255,253,246,190))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.0)))
    for i, t in enumerate(TITLE):
        d.text((x, y + i*lh), t, font=f, fill=INK)
    # 墨线
    by = y + 2*lh + int(F*0.14)
    uw = min(colw, int(d.textlength(TITLE[1], font=f)*1.02))
    lay = Image.new("RGBA", c.size, (0,0,0,0)); dd = ImageDraw.Draw(lay)
    dd.line([(x, by), (x+uw, by)], fill=INK_SOFT+(90,), width=max(3, int(F*0.035)))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    return by + int(F*0.10), f, F

def card(c, x, y, w, h):
    lay = Image.new("RGBA", (w, h), (0,0,0,0)); d = ImageDraw.Draw(lay)
    r = int(w*0.05)
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, fill=(255,251,243,216))
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, outline=(255,255,255,200), width=max(2,w//380))
    pad = int(w*0.065)
    head = int(h*0.255)
    rowH = max(1, (h - head - int(h*0.05))//5)
    cap = rowH*0.50
    f_lab = ImageFont.truetype(FONT, max(9, int(min(w*0.026, cap*0.62))))
    f_h   = ImageFont.truetype(FONT, max(12, int(min(w*0.072, head*0.42))))
    f_n   = ImageFont.truetype(FONT, max(11, int(min(w*0.046, cap*0.92))))
    f_r   = ImageFont.truetype(FONT, max(11, int(min(w*0.052, cap*1.00))))
    f_s   = ImageFont.truetype(FONT, max(10, int(min(w*0.040, cap*0.78))))
    d.text((pad, int(head*0.22)), "P I P E L I N E", font=f_lab, fill=(150,140,130))
    d.text((pad, int(head*0.42)), "OPC · 内容流水线", font=f_h, fill=INK)
    uy = int(head*0.42) + f_h.size + int(h*0.018)
    d.rounded_rectangle([pad, uy, pad+int(w*0.115), uy+max(3,int(h*0.007))], radius=3, fill=LAV+(220,))
    top = uy + int(h*0.035); bottom = h - int(h*0.045)
    for i, (num, label, sub) in enumerate(STEPS):
        cy = top + i*rowH + rowH//2
        d.text((pad, cy), num, font=f_n, fill=(150,120,90), anchor="lm")
        d.text((pad+int(w*0.105), cy), label, font=f_r, fill=INK, anchor="lm")
        d.text((pad+int(w*0.30), cy), sub, font=f_s, fill=(120,110,98), anchor="lm")
        if i < 4:
            d.line([(pad, top+(i+1)*rowH), (w-pad, top+(i+1)*rowH)], fill=(196,186,172,110), width=1)
    sh = Image.new("RGBA", (c.size[0], c.size[1]), (0,0,0,0))
    a = lay.split()[3].point(lambda v: int(v*0.30))
    col = Image.new("RGBA", (w,h), (70,60,45,255)); col.putalpha(a)
    sh.paste(col, (x+int(w*0.01), y+int(h*0.03)), col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(w*0.035))))
    c.alpha_composite(lay, (x, y))

def portrait(c, W, H, key):
    p = Image.open(PORTRAIT_CARTOON).convert("RGBA")
    ph = int(H*PERSON_H[key]); k = ph/p.height
    p = p.resize((int(p.width*k), ph), Image.LANCZOS)
    px = W - p.width + int(W*0.02)
    py = H - p.height + int(H*0.012)
    # 轮廓软影
    sh = Image.new("RGBA", c.size, (0,0,0,0))
    a = p.split()[3].point(lambda v: int(v*0.22))
    col = Image.new("RGBA", p.size, (60,72,48,255)); col.putalpha(a)
    sh.paste(col, (px+int(W*0.004), py+int(H*0.01)), col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(W*0.03))))
    c.alpha_composite(p, (px, py))


def tools_badge(c, x, y, scale=1.0):
    """右上角的制作工具贴纸：ChatCut × DeepSeek Harness"""
    ic1 = Image.open("图标/chatcut.png").convert("RGBA")
    ic2 = Image.open("图标/dsh.png").convert("RGBA")
    icw = int(78*scale)
    gap = int(18*scale)
    lab_f = ImageFont.truetype(FONT, int(23*scale))
    d0 = ImageDraw.Draw(Image.new("RGB",(4,4)))
    label = "ChatCut × DeepSeek Harness"
    tw = d0.textlength(label, font=lab_f)
    two_icons = icw*2 + gap
    content_w = max(two_icons, tw)
    pad_x, pad_y = int(18*scale), int(16*scale)
    w = int(content_w + pad_x*2)
    h = int(pad_y*2 + icw + int(10*scale) + int(19*scale)*1.25)

    card = Image.new("RGBA", (w, h), (0,0,0,0)); d = ImageDraw.Draw(card)
    r = int(14*scale)
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, fill=(255,252,245,205))
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, outline=(255,255,255,190), width=max(1,int(2*scale)))
    # 图标居中并排
    ix = (w - two_icons)//2
    for k, ic in ((0, ic1), (1, ic2)):
        scaled = ic.resize((icw,icw), Image.LANCZOS)
        bx = int(ix + k*(icw+gap))
        card.alpha_composite(scaled, (bx, pad_y))
        # 浅色底图标加一圈细边，避免和卡片糊在一起
        d.rounded_rectangle([bx, pad_y, bx+icw-1, pad_y+icw-1],
                            radius=int(icw*0.22), outline=(206,196,182,190), width=max(1,int(2*scale)))
    ty = pad_y + icw + int(10*scale)
    d.text(((w-tw)//2, ty), label, font=lab_f, fill=(96,86,74))
    # 轻阴影
    sh = Image.new("RGBA", c.size, (0,0,0,0))
    a = card.split()[3].point(lambda v: int(v*0.22))
    col = Image.new("RGBA", card.size, (70,60,45,255)); col.putalpha(a)
    sh.paste(col, (x+int(3*scale), y+int(8*scale)), col)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(10*scale))))
    c.alpha_composite(card, (x, y))

def build(name):
    if name == "4x3":
        W, H = 1280, 960; m = 58
        c = bg_layer("卡通/bg-4x3.png", W, H)
        cw, ch = int(W*0.46), int(H*0.44)
        by, f, F = title_block(c, m, int(H*0.115), int(W*0.44))
        card(c, m, by+int(H*0.085), cw, ch)
        portrait(c, W, H, name)
        tools_badge(c, W-int(W*0.305), int(H*0.045), 0.82)
    elif name == "3x4":
        W, H = 960, 1280; m = 52
        c = bg_layer("卡通/bg-3x4.png", W, H)
        by, f, F = title_block(c, m, int(H*0.055), int(W-2*m))
        cw, ch = int(W-2*m), int(H*0.285)
        card(c, m, by+int(H*0.042), cw, ch)
        portrait(c, W, H, name)
        tools_badge(c, m, by+int(H*0.042)+ch+int(H*0.022), 0.82)
    else:
        W, H = 2048, 1152; m = 92
        c = bg_layer("卡通/bg-16x9.png", W, H)
        cw, ch = int(W*0.33), int(H*0.50)
        by, f, F = title_block(c, m, int(H*0.125), int(W*0.40))
        card(c, m, by+int(H*0.075), cw, ch)
        portrait(c, W, H, name)
        tools_badge(c, W-int(W*0.215), int(H*0.042), 0.95)
    return c.convert("RGB")

for a in ("4x3","3x4","16x9"):
    im = build(a); im.save(f"吉卜力_{a}.png"); print(f"吉卜力_{a}.png", im.size)
