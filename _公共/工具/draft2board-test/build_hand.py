#!/usr/bin/env python3
"""周复盘画布 → 手绘稿（纸底 + 小赖手写体 + 彩色进度条 + 便签，参考 draft2board 的板式）"""
import json
import os
import random
import re
import sys
import time
import uuid
from collections import Counter

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
OUT_DIR = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材"
OUT = os.path.join(OUT_DIR, "周复盘-手绘稿.excalidraw")

INK = "#1e1e1e"
MUT = "#6d665c"
BG = "#faf6ec"
PANEL = "#fdfaf2"
TRACK = "#eae2d2"
BORDER = "#d6cbb6"
STICKY = "#fdf1cc"
STICKY_B = "#dcc58a"
TERRA = "#c4643f"
BLUE = "#5e7c93"
SAGE = "#6e8b6a"
OCHRE = "#c08a2e"
PLUM = "#8e5f75"

W, H = 2120, 1630
prims = []
src_texts = []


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


def t(x, y, s, fs=16, color=INK, group=None):
    prims.append({"kind": "text", "x": x, "y": y, "s": s, "fs": fs,
                  "color": color, "group": group})


def bar(x, y, w, h, frac, color, group=None):
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h,
                  "fill": TRACK, "stroke": BORDER, "sw": 1.2, "group": group, "r": True})
    if frac > 0:
        prims.append({"kind": "rect", "x": x, "y": y, "w": max(h, w * frac), "h": h,
                      "fill": color, "stroke": color, "sw": 1.2, "group": group, "r": True})


def frame(x, y, w, h, group=None):
    g = group or uuid.uuid4().hex[:6]
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h,
                  "fill": "transparent", "stroke": BORDER, "sw": 1.4, "group": g, "r": True})
    return g


def note(x, y, w, h, group=None, fill=STICKY, stroke=STICKY_B):
    g = group or uuid.uuid4().hex[:6]
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h,
                  "fill": fill, "stroke": stroke, "sw": 1.6, "group": g, "r": True})
    return g


def clean(s):
    return s.strip().replace("\n", "")


data = json.load(open(SRC))
for e in data["elements"]:
    if e["type"] == "text" and e["text"].strip():
        src_texts.append(e["text"])


def get(prefix):
    for e in data["elements"]:
        if e["type"] == "text" and e["text"].strip().startswith(prefix):
            return e["text"]
    raise KeyError(prefix)


# ============================================================ 第一周总结
body = get("第一周总结:")
bl = [l.strip() for l in body.split("\n") if l.strip()]
hx = est_w("第一周总结:", 30)
prims.append({"kind": "rect", "x": 72, "y": 66, "w": hx + 30, "h": 46,
              "fill": "#f9dcb6", "stroke": "transparent", "sw": 0, "group": None, "r": False})
t(84, 70, "第一周总结:", 30)
t(80, 122, "4篇笔记:", 16, MUT)
for i, ln in enumerate(bl[2:8]):
    t(96, 152 + i * 26, ln, 16)
g = note(80, 312, 620, 92, "A")
t(104, 342, bl[8], 15.5, group="A")

# ============================================================ 耗时
t(80, 450, "耗时情况:", 26)
rows = [("第一篇: 30h(有爆-小红书)", 30, TERRA), ("第二篇:8h(都一般)", 8, BLUE),
        ("第三篇:4h(有爆-抖音)", 4, SAGE), ("第四篇:3h(小爆-视频号)", 3, OCHRE)]
for i, (ln, v, c) in enumerate(rows):
    yy = 500 + i * 52
    t(96, yy, ln, 16)
    bar(556, yy + 2, 448, 20, v / 30, c)

# ============================================================ 方向
dl = [l.strip() for l in get("目前分享的两个方向:").split("\n") if l.strip()]
t(80, 730, "目前分享的两个方向:", 26)
t(96, 784, dl[1], 16)
t(96, 816, dl[2], 16)
t(96, 856, dl[3], 16, MUT)
for i, ln in enumerate(dl[4:7]):
    t(120, 888 + i * 28, ln, 16)

# ============================================================ 制作 SKILL
skill = get("制作SKILL")
items, cur = [], None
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

t(1160, 60, "制作SKILL", 26)
pct = [80, 90, 60, 10, 5, 5, 0]
cols = [SAGE if v >= 80 else (OCHRE if v >= 50 else (TERRA if v >= 5 else "#a8a093")) for v in pct]
for i, it in enumerate(items):
    y0 = 112 + i * 74
    t(1176, y0, it[0], 16)
    t(1176, y0 + 22, it[1], 14.5, MUT)
    bar(1176, y0 + 46, 868, 12, pct[i] / 100, cols[i])

# ============================================================ 下周改进
w1 = get("下周改进方向和最大的问题是:")
wl = [l.strip() for l in w1.split("\n")[1:] if l.strip()]
t(1160, 640, "下周改进方向和最大的问题是:", 20)
r1 = re.sub(r"\s+——", "——", wl[0])
t(1176, 690, r1, 16)
t(1190, 716, wl[1], 14.5, MUT)
r2 = re.sub(r"\s+——", "——", wl[2])
t(1176, 758, r2, 16)
t(1176, 800, wl[3], 16)
t(1176, 842, wl[4], 16)

# ============================================================ 两张选题便签
g = note(80, 968, 430, 110, "N1")
t(104, 1002, get("增长产品:如何做数据埋点和分析").strip(), 14.5, group="N1")

g = note(530, 968, 430, 150, "N2", fill="#e9f0e5", stroke="#b9c9ae")
t(554, 996, get("选题的CRM系统").strip(), 16, group="N2")
for i, ln in enumerate(["线索", "商机", "拜访"]):
    t(566, 1030 + i * 28, ln, 15, group="N2")

# ============================================================ 岗位地图
t(80, 1140, "B端科技行业常见的岗位", 30)
sl = [l.strip() for l in get("包含软硬件的方向").split("\n") if l.strip()]
t(96, 1192, sl[0], 18, MUT)
for i, ln in enumerate(sl[1:]):
    t(96, 1226 + i * 22, ln, 16)

# 市场序列
frame(80, 1340, 880, 340, "M")
t(104, 1360, "市场序列", 22, group="M")
t(104, 1404, "销售(客户关系)", 16, TERRA, "M")
for i, ln in enumerate(get("KA,BD,SEO").strip().split("\n")):
    t(104, 1436 + i * 24, ln, 16, group="M")
t(104, 1512, clean(get("商务\n经理")), 16, group="M")
t(250, 1512, clean(get("商务\n拓展")), 16, group="M")

t(470, 1404, "售前(技术方案)", 16, BLUE, "M")
t(470, 1436, clean(get("售前\n产品")), 16, group="M")
t(470, 1460, clean(get("解决\n方案")), 16, group="M")

t(104, 1540, "市场(品牌,投放,策展)", 16, PLUM, "M")
t(104, 1572, clean(get("品牌\n经理")), 16, group="M")
t(250, 1572, clean(get("渠道\n投放")), 16, group="M")
t(390, 1572, clean(get("GTM\n公关")), 16, group="M")

t(470, 1540, "运营(合同,销售管理)", 16, SAGE, "M")
t(470, 1572, clean(get("媒体\n运营")), 16, group="M")
t(590, 1572, clean(get("产品\n运营")), 16, group="M")
t(710, 1572, clean(get("销售\n运营")), 16, group="M")

# 产研团队
frame(980, 1340, 340, 340, "P")
t(1004, 1360, "产研团队", 22, BLUE, "P")
for s_, xx, yy in [("产品", 1004, 1420), ("产品经理", 1130, 1420),
                   ("产品运营", 1004, 1456), ("项目管理", 1130, 1456),
                   ("项目助理", 1004, 1492), ("PMO", 1130, 1492)]:
    t(xx, yy, s_, 16, group="P")

# 研发
frame(1340, 1340, 340, 340, "R")
t(1364, 1360, "研发", 22, TERRA, "R")
for i, s_ in enumerate(get("前端\n后端\nAgent").split("\n")):
    t(1364, 1420 + i * 24, s_.strip(), 16, group="R")
for i, s_ in enumerate(get("设计\n测试\n运维\n网安").split("\n")):
    t(1364, 1492 + i * 24, s_.strip(), 16, group="R")
for i, s_ in enumerate([clean(get("运维")), clean(get("算法")), clean(get("模型\n训练")),
                        clean(get("推理\n优化")), clean(get("agent\n算法")), clean(get("实施"))]):
    t(1480, 1420 + i * 24, s_, 16, group="R")

# 职能
frame(1700, 1340, 340, 340, "F")
t(1724, 1360, "职能团队", 22, PLUM, "F")
t(1724, 1420, get("法务,财务,税务,人力").strip(), 16, group="F")
t(1724, 1466, get("供应链").strip(), 16, group="F")
t(1724, 1502, get("采销,采购,供应链,采销,质量.").strip(), 16, group="F")

# 截图 + 细框
img = next(e for e in data["elements"] if e["type"] == "image"
           and e.get("fileId") in data.get("files", {}))
prims.append({"kind": "rect", "x": 736, "y": 62, "w": 344, "h": 244,
              "fill": "transparent", "stroke": BORDER, "sw": 1.2, "group": None, "r": True})
prims.append({"kind": "image", "x": 740, "y": 66, "w": 336, "h": 236,
              "fileId": img.get("fileId"), "group": None})

# 岗位整块下移 20，给上面便签留呼吸
for q in prims:
    if q["y"] >= 1120:
        q["y"] += 20

# ---------------------------------------------------------------- 校验
src_all = "".join("".join(src_texts).split())
out_all = "".join("".join(p["s"] for p in prims if p["kind"] == "text").split())
cs, co = Counter(src_all), Counter(out_all)
print("src chars:", len(src_all), "out chars:", len(out_all), "multiset equal:", cs == co)
if cs != co:
    print("MISSING:", "".join(list((cs - co).elements())[:60]))
    print("EXTRA:", "".join(list((co - cs).elements())[:60]))
    sys.exit(1)

# ---------------------------------------------------------------- 写文件
elements, files = [], {}


def base(kind, x, y, w, h, fill="transparent", stroke=INK, sw=1, group=None, r=False):
    now = int(time.time() * 1000)
    return {
        "id": uuid.uuid4().hex[:20], "type": kind,
        "x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1),
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill, "fillStyle": "solid",
        "strokeWidth": sw, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": {"type": 3} if r else None,
        "seed": random.randint(1, 2147483000), "version": 1,
        "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
        "boundElements": [], "updated": now, "link": None, "locked": False,
    }


for p in prims:
    k = p["kind"]
    if k == "rect":
        elements.append(base("rectangle", p["x"], p["y"], p["w"], p["h"],
                             fill=p["fill"], stroke=p["stroke"], sw=p["sw"],
                             group=p.get("group"), r=p.get("r", False)))
    elif k == "text":
        s, fs = p["s"], p["fs"]
        e = base("text", p["x"], p["y"], max(30, est_w(s, fs) * 1.08 + 6), fs * 1.25,
                 stroke=p["color"], sw=1, group=p.get("group"))
        e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 5,
                  "textAlign": "left", "verticalAlign": "top", "containerId": None,
                  "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
        elements.append(e)
    elif k == "image":
        fid = p["fileId"]
        f = data.get("files", {}).get(fid)
        if not f:
            continue
        files[fid] = f
        e = base("image", p["x"], p["y"], p["w"], p["h"], sw=0)
        e.update({"fileId": fid, "status": "saved", "scale": [1, 1], "crop": None})
        elements.append(e)

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
       "elements": elements,
       "appState": {"gridSize": None, "viewBackgroundColor": BG},
       "files": files}
json.dump(doc, open(OUT, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(elements), "elements")
