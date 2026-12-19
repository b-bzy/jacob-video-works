#!/usr/bin/env python3
"""把 Jacob 的周复盘 Excalidraw 画布重排成一份「排版稿」.excalidraw + 预览 PNG。
文字一个字不删，只改版式（分组、字号、色、卡片、对齐）。
"""
import json
import os
import random
import sys
import time
import uuid

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
OUT_DIR = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材"
OUT_JSON = os.path.join(OUT_DIR, "周复盘-排版稿.excalidraw")
OUT_PNG = "/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/周复盘-排版稿-预览.png"

W, H = 2400, 2010

INK = "#1f1b16"
MUT = "#6d665c"
TERRA = "#c4643f"
BLUE = "#5e7c93"
OCHRE = "#c08a2e"
SAGE = "#6e8b6a"
PLUM = "#8e5f75"
CARD_FILL = "#fffdf8"
CARD_STROKE = "#e2d9c6"
SHADOW = "#e8e1d2"

prims = []          # 绘制顺序
src_texts = []      # 原始全部非空文字


def add(kind, **kw):
    kw["kind"] = kind
    prims.append(kw)
    return kw


def card(x, y, w, h, accent, fill=CARD_FILL, stroke=CARD_STROKE, group=None, rail=True):
    g = group or ("g-" + str(uuid.uuid4())[:6])
    add("shadow", x=x + 5, y=y + 6, w=w, h=h, group=g)
    add("rect", x=x, y=y, w=w, h=h, fill=fill, stroke=stroke, radius=16, group=g, sw=1.4)
    if rail:
        add("rect", x=x, y=y + 14, w=6, h=h - 28, fill=accent, stroke=accent, radius=3,
            group=g, sw=0)
    return g


def txt(x, y, s, fs, color=INK, group=None, bold=False):
    add("text", x=x, y=y, s=s, fs=fs, color=color, group=group, bold=bold)
    return fs * 1.25


def lines(text, x, y, fs, color=INK, gap=None, group=None, bold=False, indent=0):
    gap = gap if gap is not None else fs * 1.45
    yy = y
    for ln in text.split("\n"):
        if ln.strip():
            txt(x + indent, yy, ln.strip(), fs, color, group, bold)
            yy += gap
    return yy


# ---------------------------------------------------------------- 读原文
data = json.load(open(SRC))
T = {}
for e in data["elements"]:
    if e["type"] == "text" and e["text"].strip():
        src_texts.append(e["text"])
        T[e["text"].strip()[:9]] = e["text"]


def get(prefix):
    for e in data["elements"]:
        if e["type"] == "text" and e["text"].strip().startswith(prefix):
            return e["text"]
    raise KeyError(prefix)


# ================================================================ A 第一周总结
g = card(70, 70, 1120, 440, TERRA, group="A")
txt(110, 100, "第一周总结:", 30, TERRA, g, bold=True)
txt(110, 158, "4篇笔记:", 18, MUT, g)
body = get("第一周总结:")
ls = [l.strip() for l in body.split("\n") if l.strip()]
platform = ls[2:8]                     # 6 条平台记录
y = 196
for ln in platform:
    txt(110, y, ln, 14.5, INK, g)
    y += 27
txt(110, 380, ls[8], 15.5, TERRA, g, bold=True)   # 全网总计

# ================================================================ B 耗时情况
g = card(70, 540, 1120, 300, BLUE, group="B")
txt(110, 568, "耗时情况:", 24, BLUE, g, bold=True)
rows = [("第一篇: 30h(有爆-小红书)", 30), ("第二篇:8h(都一般)", 8),
        ("第三篇:4h(有爆-抖音)", 4), ("第四篇:3h(小爆-视频号)", 3)]
for i, (ln, v) in enumerate(rows):
    yy = 618 + i * 44
    txt(110, yy, ln, 17, INK, g)
    add("rect", x=660, y=yy + 13, w=420, h=9, fill="#e7e1d4", stroke="#e7e1d4",
        radius=4, group=g, sw=0)
    add("rect", x=660, y=yy + 13, w=max(10, 420 * v / 30), h=9, fill=BLUE,
        stroke=BLUE, radius=4, group=g, sw=0)

# ================================================================ D 分享方向
g = card(70, 870, 1120, 320, OCHRE, group="D")
txt(110, 896, "目前分享的两个方向:", 24, OCHRE, g, bold=True)
d1 = get("目前分享的两个方向:")
dl = [l.strip() for l in d1.split("\n") if l.strip()]
txt(110, 942, dl[1], 17, INK, g)
txt(110, 982, dl[2], 17, INK, g)
txt(110, 1032, dl[3], 17, OCHRE, g, bold=True)
for i, ln in enumerate(dl[4:7]):
    txt(140, 1065 + i * 30, ln, 15, INK, g)

# ================================================================ 两张选题便签
add("shadow", x=75, y=1226, w=540, h=200, group="N1")
add("rect", x=70, y=1220, w=540, h=200, fill="#fdf1cc", stroke="#dcc58a",
    radius=8, group="N1", sw=1.6)
txt(110, 1302, get("增长产品:如何做数据埋点和分析").strip(), 18, INK, "N1")

add("shadow", x=635, y=1226, w=560, h=200, group="N2")
add("rect", x=630, y=1220, w=560, h=200, fill="#e9f0e5", stroke="#b9c9ae",
    radius=8, group="N2", sw=1.6)
txt(660, 1262, get("选题的CRM系统").strip(), 18, INK, "N2")
crm = get("线索")
for i, ln in enumerate(["线索", "商机", "拜访"]):
    txt(660, 1305 + i * 34, ln, 15, MUT, "N2")

# ================================================================ C 制作 SKILL
g = card(1260, 70, 1070, 780, SAGE, group="C")
txt(1300, 100, "制作SKILL", 28, SAGE, g, bold=True)
skill = get("制作SKILL")
items = []
cur = None
for ln in skill.split("\n"):
    s = ln.strip()
    if not s or s == "制作SKILL":
        continue
    if s[0].isdigit() and len(s) > 1 and s[1] == ".":
        if cur:
            items.append(cur)
        cur = [s]
    else:
        if cur is None:
            cur = [s]
        else:
            cur.append(s)
if cur:
    items.append(cur)

pct = [80, 90, 60, 10, 5, 5, 0]
for i, it in enumerate(items):
    y0 = 155 + i * 88
    txt(1300, y0, it[0], 16, INK, g, bold=True)
    txt(1300, y0 + 24, it[1], 13.5, MUT, g)
    add("rect", x=1810, y=y0 + 18, w=470, h=9, fill="#e7e1d4", stroke="#e7e1d4",
        radius=3, group=g, sw=0)
    add("rect", x=1810, y=y0 + 18, w=max(6, 470 * pct[i] / 100), h=9, fill=SAGE,
        stroke=SAGE, radius=3, group=g, sw=0)

# ================================================================ E 下周改进
g = card(1260, 880, 1070, 420, PLUM, group="E")
txt(1300, 908, "下周改进方向和最大的问题是:", 20, PLUM, g, bold=True)
w1 = "1.小红书限流.          ——封面/内容的多样性"
a1, b1 = w1.split("——", 1)
txt(1300, 955, a1.rstrip() + "——", 15.5, INK, g, bold=True)
txt(1750, 955, b1.strip(), 15, INK, g)
txt(1750, 985, "(不只是excalidraw,真人口播比例增加)", 13, MUT, g)

w2 = "2.抖音经常风控       ——选题上规避一些敏感话题"
a2, b2 = w2.split("——", 1)
txt(1300, 1030, a2.rstrip() + "——", 15.5, INK, g, bold=True)
txt(1750, 1030, b2.strip(), 15, INK, g)

w3 = "3.视频号正常发就可以——"
txt(1300, 1090, w3, 15, INK, g)
w4 = "4.yutube和bilibili 素人号(继续发)——"
txt(1300, 1145, w4, 15, INK, g)

# ================================================================ G 岗位地图
add("rect", x=48, y=1506, w=2334, h=470, fill="#f2ecdf", stroke="transparent",
    radius=22, group=None, sw=0)
add("line", x=70, y=1500, w=2330, h=0, color=CARD_STROKE, group=None, sw=1.2)
txt(70, 1545, "B端科技行业常见的岗位", 30, INK, None, bold=True)

soft = get("包含软硬件的方向")
sl = [l.strip() for l in soft.split("\n") if l.strip()]
txt(70, 1600, sl[0], 17, SAGE, None, bold=True)
yy = 1640
for ln in sl[1:]:
    txt(70, yy, ln, 14, INK, None)
    yy += 23

# --- 市场序列
g = card(560, 1600, 640, 340, SAGE, group="M")
txt(590, 1625, "市场序列", 24, SAGE, g, bold=True)
txt(600, 1676, "销售(客户关系)", 16, TERRA, g, bold=True)
sale = get("KA,BD,SEO").strip()
for i, ln in enumerate(sale.split("\n")):
    txt(600, 1704 + i * 21, ln, 14, INK, g)
txt(600, 1778, get("商务\n经理").replace("\n", "").strip(), 13, INK, g)
txt(700, 1778, get("商务\n拓展").replace("\n", "").strip(), 13, INK, g)

txt(890, 1676, "售前(技术方案)", 16, TERRA, g, bold=True)
txt(890, 1704, get("售前\n产品").replace("\n", "").strip(), 13, INK, g)
txt(890, 1726, get("解决\n方案").replace("\n", "").strip(), 13, INK, g)

txt(600, 1804, "市场(品牌,投放,策展)", 16, TERRA, g, bold=True)
txt(600, 1834, get("品牌\n经理").replace("\n", "").strip(), 13, INK, g)
txt(700, 1834, get("渠道\n投放").replace("\n", "").strip(), 13, INK, g)
txt(810, 1834, get("GTM\n公关").replace("\n", "").strip(), 13, INK, g)

txt(890, 1804, "运营(合同,销售管理)", 16, TERRA, g, bold=True)
txt(890, 1834, get("媒体\n运营").replace("\n", "").strip(), 13, INK, g)
txt(975, 1834, get("产品\n运营").strip().replace("\n", ""), 13, INK, g)
txt(1065, 1834, get("销售\n运营").replace("\n", "").strip(), 13, INK, g)

# --- 产研团队
g = card(1220, 1600, 340, 340, BLUE, group="P")
txt(1245, 1625, "产研团队", 20, BLUE, g, bold=True)
T["产品"] = get("产品\n经理").replace("\n", "")
place = [("产品", 1245, 1676), ("产品经理", 1370, 1676),
         ("产品运营", 1245, 1706), ("项目管理", 1370, 1706),
         ("项目助理", 1245, 1736), ("PMO", 1370, 1736)]
for s, x, y in place:
    txt(x, y, s, 14, INK, g)

# --- 研发
g = card(1580, 1600, 380, 340, TERRA, group="R")
txt(1605, 1625, "研发", 20, TERRA, g, bold=True)
front = get("前端\n后端\nAgent").split("\n")
for i, s in enumerate(front):
    txt(1605, 1668 + i * 24, s.strip(), 13.5, INK, g)
dt = get("设计\n测试\n运维\n网安").split("\n")
for i, s in enumerate(dt):
    txt(1605, 1740 + i * 24, s.strip(), 13, MUT, g)
col2 = ["运维", "算法", "模型训练", "推理优化", "agent算法", "实施"]
vals = [get("运维").strip(), get("算法").strip(),
        get("模型\n训练").replace("\n", "").strip(),
        get("推理\n优化").replace("\n", "").strip(),
        get("agent\n算法").replace("\n", "").strip(),
        get("实施").strip()]
for i, s in enumerate(vals):
    txt(1730, 1668 + i * 24, s, 13.5, INK, g)

# --- 职能团队
g = card(1980, 1600, 340, 340, PLUM, group="F")
txt(2005, 1625, "职能团队", 20, PLUM, g, bold=True)
txt(2005, 1676, get("法务,财务,税务,人力").strip(), 13.5, INK, g)
txt(2005, 1712, get("供应链").strip(), 13.5, INK, g)
txt(2005, 1748, get("采销,采购,供应链,采销,质量.").strip(), 13.5, INK, g)

# --- 截图放进 A 卡
img = None
for e in data["elements"]:
    if e["type"] == "image":
        img = e
add("image", x=770, y=126, w=400, h=282, fileId=img.get("fileId"), group="A")

# ---------------------------------------------------------------- 校验
def compact(s):
    return "".join(s.split())


from collections import Counter
src_all = compact("".join(src_texts))
out_all = compact("".join(p["s"] for p in prims if p["kind"] == "text"))
cs, co = Counter(src_all), Counter(out_all)
print("src chars:", len(src_all), "out chars:", len(out_all), "multiset equal:", cs == co)
if cs != co:
    miss = cs - co
    extra = co - cs
    print("MISSING:", "".join(list(miss.elements())[:40]))
    print("EXTRA:", "".join(list(extra.elements())[:40]))
    sys.exit(1)
if False:
    for i, (a, b) in enumerate(zip(src_all, out_all)):
        if a != b:
            print("first diff at", i, repr(src_all[max(0, i - 25):i + 25]),
                  "||", repr(out_all[max(0, i - 25):i + 25]))
            break
    print("tail src", repr(src_all[len(out_all):][:80]))
    sys.exit(1)


# ---------------------------------------------------------------- 写 excalidraw
def est_w(s, fs):
    w = 0.0
    for c in s:
        if c == " ":
            w += 0.30
        elif ord(c) < 128:
            w += 0.55
        else:
            w += 1.0
    return w * fs


elements = []
files = {}


def base_el(kind, x, y, w, h, **kw):
    now = int(time.time() * 1000)
    e = {
        "id": kw.pop("id", uuid.uuid4().hex[:20]),
        "type": kind,
        "x": round(x, 1), "y": round(y, 1),
        "width": round(w, 1), "height": round(h, 1),
        "angle": 0,
        "strokeColor": kw.get("stroke", "#1e1e1e"),
        "backgroundColor": kw.get("fill", "transparent"),
        "fillStyle": "solid",
        "strokeWidth": kw.get("sw", 1),
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [kw["group"]] if kw.get("group") else [],
        "frameId": None,
        "roundness": kw.get("roundness"),
        "seed": random.randint(1, 2147483000),
        "version": 1,
        "versionNonce": random.randint(1, 2147483000),
        "isDeleted": False,
        "boundElements": [],
        "updated": now,
        "link": None,
        "locked": False,
    }
    return e


for p in prims:
    k = p["kind"]
    if k == "shadow":
        e = base_el("rectangle", p["x"], p["y"], p["w"], p["h"],
                    fill=SHADOW, stroke="transparent", sw=0,
                    roundness={"type": 3}, group=p.get("group"))
        elements.append(e)
    elif k == "rect":
        e = base_el("rectangle", p["x"], p["y"], p["w"], p["h"],
                    fill=p["fill"], stroke=p["stroke"], sw=p.get("sw", 1),
                    roundness={"type": 3} if p.get("radius") else None,
                    group=p.get("group"))
        elements.append(e)
    elif k == "line":
        e = base_el("line", p["x"], p["y"], p["w"], p["h"],
                    stroke=p["color"], sw=1.2, group=None)
        e["points"] = [[0, 0], [round(p["w"], 1), round(p["h"], 1)]]
        e["lastCommittedPoint"] = None
        e["startBinding"] = None
        e["endBinding"] = None
        e["startArrowhead"] = None
        e["endArrowhead"] = None
        elements.append(e)
    elif k == "text":
        s = p["s"]
        fs = p["fs"]
        w = max(30, est_w(s, fs) * 1.10 + 6)
        h = fs * 1.25
        e = base_el("text", p["x"], p["y"], w, h,
                    stroke=p["color"], sw=1, group=p.get("group"))
        e.update({
            "text": s,
            "originalText": s,
            "fontSize": fs,
            "fontFamily": 2,
            "textAlign": "left",
            "verticalAlign": "top",
            "containerId": None,
            "lineHeight": 1.25,
            "baseline": round(fs * 0.75),
            "roundness": None,
        })
        elements.append(e)
    elif k == "image":
        fid = p["fileId"]
        src_file = data.get("files", {}).get(fid)
        if not src_file:
            continue
        files[fid] = src_file
        e = base_el("image", p["x"], p["y"], p["w"], p["h"],
                    stroke="transparent", fill="transparent", sw=0, group=p.get("group"))
        e.update({"fileId": fid, "status": "saved", "scale": [1, 1], "crop": None})
        elements.append(e)

doc = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": elements,
    "appState": {"gridSize": None, "viewBackgroundColor": "#f7f3ea"},
    "files": files,
}
os.makedirs(OUT_DIR, exist_ok=True)
json.dump(doc, open(OUT_JSON, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT_JSON, len(elements), "elements")
