#!/usr/bin/env python3
"""岗位地图三种风格方案（PNG 示意）"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HAND = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc"
SERIF = "/System/Library/Fonts/Supplemental/Songti.ttc"
SANS = "/System/Library/Fonts/Hiragino Sans GB.ttc"

INK = (30, 26, 20)
MUT = (110, 102, 90)
PAPER = (250, 246, 236)
TERRA, BLUE, SAGE, PLUM = (196, 100, 63), (94, 124, 147), (110, 139, 106), (142, 95, 117)
TINT = {"terra": (250, 231, 222), "blue": (229, 238, 244), "sage": (231, 240, 227), "plum": (244, 233, 240)}

MARKET = [
    ("销售(客户关系)", ["KA,BD,SEO(网络营销),", "电销,售后,渠道销售,", "客户成功,客服,顾问", "商务经理", "商务拓展"], "terra", TERRA),
    ("售前(技术方案)", ["售前产品", "解决方案"], "blue", BLUE),
    ("市场(品牌,投放,策展)", ["品牌经理", "渠道投放", "GTM公关"], "plum", PLUM),
    ("运营(合同,销售管理)", ["媒体运营", "产品运营", "销售运营"], "sage", SAGE),
]
PROD = [
    ("产品", ["产品运营", "产品经理"], "blue", BLUE),
    ("项目管理", ["项目助理", "PMO"], "blue", BLUE),
    ("研发", ["前端", "后端", "Agent", "设计", "测试", "运维", "网安", "运维", "实施"], "blue", BLUE),
    ("算法", ["模型训练", "agent算法", "推理优化"], "blue", BLUE),
]
FUNC = [
    ("法务,财务,税务,人力", [], "plum", PLUM),
    ("供应链", ["采销,采购,供应链,采销,质量."], "plum", PLUM),
]

_f = {}
def F(fs, kind):
    idx = {"hand": 2, "handR": 0, "serifB": 1, "serifL": 3, "sans": 0, "sansB": 2}[kind]
    path = {"hand": HAND, "handR": HAND, "serifB": SERIF, "serifL": SERIF, "sans": SANS, "sansB": SANS}[kind]
    key = (int(fs), kind)
    if key not in _f:
        _f[key] = ImageFont.truetype(path, int(fs), index=idx)
    return _f[key]

def tw(s, fs, kind="sans"):
    return F(fs, kind).getlength(s)

def text(d, xy, s, fs, color=INK, kind="sans"):
    d.text(xy, s, font=F(fs, kind), fill=color + (255,))

def paper(w, h):
    rng = np.random.default_rng(5)
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = PAPER
    base += rng.normal(0, 1.8, (h, w, 1))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

def hl(layer, x, y, w, h, color, alpha=68):
    ImageDraw.Draw(layer).rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=color + (alpha,))

def rule(d, x0, x1, y, color=(150, 140, 124), w=1):
    d.line([(x0, y), (x1, y)], fill=color + (255,), width=w)

def pill(d, x, y, s, fs, edge, fill, pad=13):
    w = tw(s, fs) + pad * 2
    h = fs * 1.75
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=fill + (255,), outline=edge + (255,), width=2)
    text(d, (x + pad, y + h * 0.19), s, fs, INK)
    return w


# ============================================================ 1 编辑部
def v_editorial(path):
    W, H = 1500, 880
    img = paper(W, H)
    d = ImageDraw.Draw(img)
    text(d, (80, 46), "B端科技行业常见的岗位", 38, INK, "serifB")
    text(d, (84, 96), "MARKET  ·  PRODUCT  ·  R&D  ·  FUNCTION", 12, MUT, "sans")
    rule(d, 80, 1420, 128, (60, 52, 42), 2)

    cols = [(80, 620), (660, 1080), (1120, 1420)]
    nums = ["01", "02", "03"]

    def block(x, y, w, head, subs, color, tint):
        text(d, (x, y), nums[cols.index((x, w)) if (x, w) in cols else 0], 13, color, "serifB")
        text(d, (x + 26, y - 4), head, 26, INK, "serifB")
        d.rectangle([x + 26, y + 34, x + 26 + 34, y + 37], fill=color + (255,))
        yy = y + 56
        for sub, items, tk, col in subs:
            hl(img, x + 24, yy + 13, tw(sub, 14) + 8, 7, col, 70)
            text(d, (x + 28, yy), sub, 14, INK, "sansB")
            yy += 30
            for it in items:
                text(d, (x + 34, yy), it, 13, MUT, "sans")
                yy += 22
            yy += 16
        return yy

    block(80, 160, 620, "市场序列", MARKET, TERRA, TINT["terra"])
    block(660, 160, 400, "产研团队", PROD, BLUE, TINT["blue"])
    block(1120, 160, 300, "职能团队", FUNC, PLUM, TINT["plum"])

    img.convert("RGB").save(path, quality=95)
    print("A", path)


# ============================================================ 2 彩色卡片
def v_cards(path):
    W, H = 1500, 900
    img = paper(W, H)
    d = ImageDraw.Draw(img)

    def card(x, y, w, h, title, subs, color, tint, cols_n=2, sub_w=270, row_h=190):
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(0, 0, 0, 46))
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        img.alpha_composite(sh, (x + 5, y + 7))
        body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        bd.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(255, 253, 247, 255), outline=color + (255,), width=2)
        bd.rounded_rectangle([0, 0, w - 1, 58], radius=22, fill=color + (255,))
        bd.rectangle([0, 36, w - 1, 58], fill=color + (255,))
        text(bd, (26, 12), title, 24, (255, 252, 245), "sansB")
        img.alpha_composite(body, (x, y))
        for i, (sub, items, tk, col) in enumerate(subs):
            cx = x + 26 + (i % cols_n) * sub_w
            cy = y + 88 + (i // cols_n) * row_h
            hl(img, cx - 4, cy + 18, tw(sub, 15, "sansB") + 10, 9, col, 90)
            text(d, (cx, cy), sub, 15, INK, "sansB")
            yy = cy + 38
            for it in items:
                pill(d, cx, yy, it, 12.5, col, tint)
                yy += 33

    card(50, 60, 640, 780, "市场序列", MARKET, TERRA, TINT["terra"], 2, 300, 300)
    card(710, 60, 420, 470, "产研团队", PROD, BLUE, TINT["blue"], 2, 200, 180)
    card(710, 560, 420, 280, "职能团队", FUNC, PLUM, TINT["plum"], 1, 380, 120)

    text(d, (1160, 90), "DESIGN NOTES", 11, MUT, "sansB")
    for i, note in enumerate(["每队一个主色，胶囊用 10% 淡底", "子组标题加荧光笔横条", "圆角卡片 / 轻投影", "手写字保留在标题与备注"]):
        text(d, (1160, 120 + i * 26), note, 12, MUT)

    img.convert("RGB").save(path, quality=95)
    print("B", path)


# ============================================================ 3 便利贴墙
def v_sticky(path):
    W, H = 1180, 980
    img = paper(W, H)
    d = ImageDraw.Draw(img)

    def note(x, y, w, h, rot, fill, edge, title, subs, col, cols_n=1, sub_w=0):
        layer = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        nd = ImageDraw.Draw(layer)
        nd.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=6, fill=fill + (255,), outline=edge + (255,), width=2)
        tape(layer, 20 + w / 2, 18, 86, 22, -3)
        text(nd, (40, 34), title, 19, INK, "hand")
        nd.line([(40, 62), (40 + tw(title, 19, "handR") + 6, 62)], fill=col + (230,), width=3)
        top = 78
        for sub, items, tk, cc in subs:
            cx = 40 + (0 if cols_n == 1 else 0)
            text(nd, (cx, top), sub, 13.5, cc, "hand")
            top += 20
            xx = cx + 6
            for it in items:
                text(nd, (xx, top), it, 12, INK, "handR")
                top += 18
            top += 12
        shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle([26, 26, 26 + w, 26 + h], radius=6, fill=(0, 0, 0, 40))
        shadow = shadow.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(shadow, (x - 20, y - 20))
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=False, center=(layer.width / 2, layer.height / 2))
        img.alpha_composite(layer, (x - 20, y - 20))

    def tape(layer, x, y, w, h, ang=0):
        t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(t).rectangle([0, 0, w, h], fill=(255, 253, 243, 140))
        layer.alpha_composite(t, (int(x - w / 2), int(y)))

    text(d, (60, 40), "B端科技行业常见的岗位", 22, INK, "hand")

    n1 = [MARKET[0], MARKET[1]]
    n2 = [MARKET[2], MARKET[3]]
    note(60, 110, 470, 300, -1.6, (255, 242, 194), (216, 194, 138), "市场序列 · 客户侧", n1, TERRA)
    note(580, 130, 470, 270, 1.4, (233, 240, 229), (185, 201, 174), "市场序列 · 品牌侧", n2, PLUM)
    note(60, 470, 470, 340, 0.9, (232, 238, 244), (178, 194, 210), "产研团队", PROD, BLUE)
    note(580, 470, 470, 300, -1.2, (245, 228, 236), (203, 175, 190), "职能团队", FUNC, PLUM)

    img.convert("RGB").save(path, quality=95)
    print("C", path)


v_editorial("/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/风格A-编辑部.png")
v_cards("/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/风格B-彩色卡片.png")
v_sticky("/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/风格C-便利贴墙.png")
