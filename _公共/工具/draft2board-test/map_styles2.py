#!/usr/bin/env python3
"""岗位地图三种风格方案 v2"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HAND = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc"
SERIF = "/System/Library/Fonts/Supplemental/Songti.ttc"
SANS = "/System/Library/Fonts/Hiragino Sans GB.ttc"

INK, MUT, PAPER = (30, 26, 20), (110, 102, 90), (250, 246, 236)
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
KIND = {"hand": (HAND, 2), "handR": (HAND, 0), "serifB": (SERIF, 1), "serifL": (SERIF, 3),
        "sans": (SANS, 0), "sansB": (SANS, 2)}

def F(fs, kind="sans"):
    path, idx = KIND[kind]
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

def hl(layer, x, y, w, h, color, alpha=60):
    ImageDraw.Draw(layer).rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=color + (alpha,))

def rule(d, x0, x1, y, color=(70, 62, 50), w=1):
    d.line([(x0, y), (x1, y)], fill=color + (255,), width=w)

def pill(d, x, y, s, fs, edge, fill):
    pad = 15
    w = tw(s, fs) + pad * 2
    h = fs * 1.8
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=fill + (255,), outline=edge + (255,), width=2)
    text(d, (x + pad, y + h * 0.17), s, fs, INK)
    return w, h


# ------------------------------------------------------------------ A 编辑部
def v_editorial(path):
    W, H = 1500, 860
    img = paper(W, H)
    d = ImageDraw.Draw(img)
    text(d, (80, 44), "B端科技行业常见的岗位", 38, INK, "serifB")
    text(d, (84, 94), "MARKET / PRODUCT / R&D / FUNCTION", 12, MUT, "sans")
    rule(d, 80, 1420, 124, (60, 52, 42), 2)

    def block(x, w, idx, head, subs, color):
        text(d, (x, 168), f"0{idx}", 13, color, "serifB")
        text(d, (x + 30, 158), head, 26, INK, "serifB")
        d.rectangle([x + 30, 196, x + 30 + 32, 199], fill=color + (255,))
        yy = 222
        for sub, items, tk, col in subs:
            hl(img, x + 26, yy + 15, tw(sub, 14) + 8, 7, col, 55)
            text(d, (x + 30, yy), sub, 14, INK, "sansB")
            yy += 30
            for it in items:
                text(d, (x + 36, yy), it, 13, MUT)
                yy += 21
            yy += 16

    block(80, 520, 1, "市场序列", MARKET, TERRA)
    block(660, 380, 2, "产研团队", PROD, BLUE)
    block(1120, 300, 3, "职能团队", FUNC, PLUM)
    rule(d, 80, 1420, 820, (190, 182, 166), 1)
    img.convert("RGB").save(path, quality=95)
    print("A", path)


# ------------------------------------------------------------------ B 彩色色带海报
def v_cards(path):
    W = 1500

    def band_h(subs):
        return 54 + 22 + 38 + max(len(s[1]) for s in subs) * 29 + 22

    h1, h2, h3 = band_h(MARKET), band_h(PROD), 190
    H = 60 + h1 + 16 + h2 + 16 + h3 + 50
    img = paper(W, H)
    d = ImageDraw.Draw(img)

    def band(y, h, title, subs, color, tint):
        body = Image.new("RGBA", (1380, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        bd.rounded_rectangle([0, 0, 1379, h - 1], radius=18, fill=(255, 253, 247, 255), outline=color + (255,), width=2)
        bd.rounded_rectangle([0, 0, 1379, 54], radius=18, fill=color + (255,))
        bd.rectangle([0, 34, 1379, 54], fill=color + (255,))
        text(bd, (26, 10), title, 22, (255, 252, 245), "sansB")
        img.alpha_composite(body, (60, y))

        x0 = 26
        colw = 1379 // max(1, len(subs))
        for i, (sub, items, tk, col) in enumerate(subs):
            cx = 60 + x0 + i * colw
            cy = y + 76
            hl(img, cx - 4, cy + 17, tw(sub, 15, "sansB") + 10, 9, col, 85)
            text(d, (cx, cy), sub, 15, INK, "sansB")
            yy = cy + 38
            for it in items:
                _, hh = pill(d, cx, yy, it, 12.5, col, tint)
                yy += hh + 6

    band(60, h1, "市场序列", MARKET, TERRA, TINT["terra"])
    band(60 + h1 + 16, h2, "产研团队", PROD, BLUE, TINT["blue"])
    y3 = 60 + h1 + 16 + h2 + 16
    band(y3, h3, "职能团队", [], PLUM, TINT["plum"])
    # 职能带内容：两组并列
    cy = y3 + 76
    text(d, (90, cy), "法务,财务,税务,人力", 15, INK, "sansB")
    hl(img, 86, cy + 17, tw("法务,财务,税务,人力", 15, "sansB") + 10, 9, PLUM, 85)
    cy2 = y3 + 76
    text(d, (600, cy2), "供应链", 15, INK, "sansB")
    hl(img, 596, cy2 + 17, tw("供应链", 15, "sansB") + 10, 9, PLUM, 85)
    pill(d, 606, cy2 + 38, "采销,采购,供应链,采销,质量.", 12.5, PLUM, TINT["plum"])

    img.convert("RGB").save(path, quality=95)
    print("B", path)


# ------------------------------------------------------------------ C 便利贴墙
def v_sticky(path):
    W, H = 1180, 880
    img = paper(W, H)

    def tape(layer, x, y, w=64, h=16, ang=-4):
        t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(t).rectangle([0, 0, w - 1, h - 1], fill=(255, 253, 243, 150))
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
        layer.alpha_composite(t, (int(x - t.width / 2), int(y)))

    def note(x, y, w, rot, fill, edge, title, subs, col, cols_n=1, sub_w=230):
        # 先算高度
        groups = [[], []]
        for i, s_ in enumerate(subs):
            groups[i % cols_n].append(s_)
        heights = []
        for g in groups:
            hh = 0
            for sub, items, tk, cc in g:
                hh += 20 + max(1, len(items)) * 17 + 10
            heights.append(hh)
        h = 74 + max(heights) + 26

        layer = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
        nd = ImageDraw.Draw(layer)
        nd.rounded_rectangle([24, 24, 24 + w, 24 + h], radius=5, fill=fill + (255,), outline=edge + (255,), width=2)
        tape(layer, 24 + w / 2, 17)
        text(nd, (44, 34), title, 18, INK, "hand")
        nd.line([(44, 60), (44 + tw(title, 18, "handR") + 4, 60)], fill=col + (235,), width=3)

        top = [74, 74]
        for i, (sub, items, tk, cc) in enumerate(subs):
            c = i % cols_n
            cx = 44 + c * sub_w
            cy = top[c]
            text(nd, (cx, cy), sub, 13, cc, "hand")
            for k, it in enumerate(items):
                text(nd, (cx + 8, cy + 19 + k * 17), it, 11.5, INK, "handR")
            top[c] = cy + 20 + max(1, len(items)) * 17 + 10

        shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle([30, 30, 30 + w, 30 + h], radius=5, fill=(0, 0, 0, 36))
        shadow = shadow.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(shadow, (x - 24, y - 24))
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=False, center=(layer.width / 2, layer.height / 2))
        img.alpha_composite(layer, (x - 24, y - 24))

    text(ImageDraw.Draw(img), (56, 30), "B端科技行业常见的岗位", 20, INK, "hand")
    note(56, 96, 470, -1.4, (255, 242, 194), (214, 192, 136), "市场序列 · 客户侧", MARKET[:2], TERRA)
    note(566, 108, 470, 1.2, (233, 240, 229), (183, 199, 172), "市场序列 · 品牌侧", MARKET[2:], PLUM)
    note(56, 360, 470, 0.7, (232, 238, 244), (176, 192, 208), "产研团队", PROD, BLUE, 2, 220)
    note(566, 360, 470, -0.8, (245, 228, 236), (201, 173, 188), "职能团队", FUNC, PLUM)
    img.convert("RGB").save(path, quality=95)
    print("C", path)


BASE = "/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/"
v_editorial(BASE + "风格A-编辑部.png")
v_cards(BASE + "风格B-彩色卡片.png")
v_sticky(BASE + "风格C-便利贴墙.png")
