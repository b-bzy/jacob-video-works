#!/usr/bin/env python3
"""岗位地图三种更花哨的版式方案（PNG 示意）"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc"
INK = (32, 26, 20)
PAPER = (250, 246, 236)
TERRA, BLUE, SAGE, OCHRE, PLUM = (196,100,63),(94,124,147),(110,139,106),(192,138,46),(142,95,117)
TINT = {"terra":(250,229,220),"blue":(228,238,244),"sage":(230,240,226),"plum":(244,232,239),"ochre":(250,241,219)}

MARKET = [
    ("销售(客户关系)", ["KA,BD,SEO(网络营销),", "电销,售后,渠道销售,", "客户成功,客服,顾问", "商务经理·商务拓展"], "terra", TERRA),
    ("售前(技术方案)", ["售前产品", "解决方案"], "blue", BLUE),
    ("市场(品牌,投放,策展)", ["品牌经理", "渠道投放", "GTM公关"], "plum", PLUM),
    ("运营(合同,销售管理)", ["媒体运营", "产品运营", "销售运营"], "sage", SAGE),
]
PROD = [
    ("产品", ["产品运营", "产品经理"], "blue", BLUE),
    ("项目管理", ["项目助理", "PMO"], "blue", BLUE),
    ("研发", ["前端", "后端", "Agent", "运维", "实施"], "blue", BLUE),
    ("算法", ["模型训练", "agent算法", "推理优化"], "blue", BLUE),
]
FUNC = [
    ("法务,财务,税务,人力", [], "plum", PLUM),
    ("供应链", ["采销,采购,供应链,采销,质量."], "plum", PLUM),
]


def paper(w, h):
    rng = np.random.default_rng(3)
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = PAPER
    m = rng.normal(0, 2.0, (h, w, 1))
    base += m
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


_f = {}
def F(size, bold=False):
    key = (int(size), bold)
    if key not in _f:
        _f[key] = ImageFont.truetype(FONT, key[0], index=2 if bold else 0)
    return _f[key]


def tw(s, fs, bold=False):
    return F(fs, bold).getlength(s)


def text(d, xy, s, fs, color=INK, bold=False):
    d.text(xy, s, font=F(fs, bold), fill=color + (255,))


def pill(d, x, y, s, fs, edge, fill):
    w = tw(s, fs) + 26
    h = fs * 1.7
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=fill + (255,), outline=edge + (255,), width=2)
    text(d, (x + 13, y + h * 0.20), s, fs, INK)
    return w


def hl(layer, x, y, w, h, color, alpha=70):
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=color + (alpha,))


def tape(layer, x, y, w, h, ang=0):
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(t).rectangle([0, 0, w, h], fill=(255, 253, 245, 130))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(t, (int(x - t.width / 2), int(y - t.height / 2)))


# ------------------------------------------------------------ 方案 A：彩色卡片
def variant_cards(path):
    W, H = 1500, 900
    img = paper(W, H)
    d = ImageDraw.Draw(img)

    def card(x, y, w, h, title, subs, color, tint):
        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(0, 0, 0, 40))
        shadow = shadow.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(shadow, (x + 4, y + 6))
        body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        bd.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(255, 253, 247, 255),
                             outline=color + (255,), width=2)
        bd.rounded_rectangle([0, 0, w - 1, 54], radius=22, fill=color + (255,))
        bd.rectangle([0, 34, w - 1, 54], fill=color + (255,))
        text(bd, (22, 10), title, 24, (255, 252, 245), bold=True)
        img.alpha_composite(body, (x, y))
        return

    # 市场
    card(60, 70, 620, 760, "市场序列", MARKET, TERRA, TINT["terra"])
    yy = 150
    for i, (head, items, tk, col) in enumerate(MARKET):
        cx = 90 + (0 if i % 2 == 0 else 310)
        cy = 150 + (i // 2) * 300
        hl(img, cx - 4, cy + 22, tw(head, 17) + 8, 10, col, 100)
        text(d, (cx, cy), head, 17, INK, True)
        yy = cy + 40
        for it in items:
            pill(d, cx, yy, it, 13, col, TINT[tk])
            yy += 36

    # 产研
    card(710, 70, 420, 470, "产研团队", PROD, BLUE, TINT["blue"])
    for i, (head, items, tk, col) in enumerate(PROD):
        cx = 740 + (0 if i % 2 == 0 else 210)
        cy = 150 + (i // 2) * 180
        hl(img, cx - 4, cy + 20, tw(head, 16) + 8, 10, col, 100)
        text(d, (cx, cy), head, 16, INK, True)
        yy = cy + 36
        for it in items:
            pill(d, cx, yy, it, 12.5, col, TINT[tk])
            yy += 32

    # 职能
    card(710, 570, 420, 260, "职能团队", FUNC, PLUM, TINT["plum"])
    text(d, (740, 645), "法务,财务,税务,人力", 15, INK, True)
    hl(img, 736, 663, tw("法务,财务,税务,人力", 15) + 10, 8, PLUM, 90)
    text(d, (740, 690), "供应链", 15, INK, True)
    hl(img, 736, 708, tw("供应链", 15) + 8, 8, PLUM, 90)
    pill(d, 756, 726, "采销,采购,供应链,采销,质量.", 12.5, PLUM, TINT["plum"])

    # 右上角留白处放说明
    text(d, 1180, 120, "① 每队一个色系", 15, INK)
    text(d, 1180, 150, "② 岗位做成胶囊", 15, INK)
    text(d, 1180, 180, "③ 子组标题加荧光笔", 15, INK)
    img.convert("RGB").save(path, quality=95)
    print("wrote", path)
