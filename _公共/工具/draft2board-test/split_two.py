#!/usr/bin/env python3
"""把周复盘原画布拆成两份独立手绘稿：
   A 自媒体周复盘  B B端岗位地图
内容零删减：A+B 的字符多重集 == 原文件。
"""
import json
import os
import random
import re
import sys
import time
import uuid
from collections import Counter

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
OUT_A = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材"
OUT_B = "/Users/jacob/Desktop/Jacob-自媒体/制作中|B端产品岗位全景-2026-12-18"
F_A = os.path.join(OUT_A, "周复盘-手绘稿.excalidraw")
F_B = os.path.join(OUT_B, "B端岗位地图-手绘稿.excalidraw")

INK, MUT, BG = "#1e1e1e", "#6d665c", "#faf6ec"
TRACK, BORDER = "#eae2d2", "#d6cbb6"
STICKY, STICKY_B = "#fdf1cc", "#dcc58a"
TERRA, BLUE, SAGE, OCHRE, PLUM = "#c4643f", "#5e7c93", "#6e8b6a", "#c08a2e", "#8e5f75"

data = json.load(open(SRC))
all_texts = [e["text"] for e in data["elements"] if e["type"] == "text" and e["text"].strip()]
prims = []


def est_w(s, fs):
    return sum((0.30 if c == " " else 0.55 if ord(c) < 128 else 1.0) for c in s) * fs


def t(x, y, s, fs=16, color=INK, group=None):
    prims.append({"kind": "text", "x": x, "y": y, "s": s, "fs": fs, "color": color, "group": group})


def rect(x, y, w, h, fill="transparent", stroke=BORDER, sw=1.2, group=None):
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill,
                  "stroke": stroke, "sw": sw, "group": group})


def bar(x, y, w, h, frac, color):
    rect(x, y, w, h, TRACK, BORDER, 1.1)
    if frac > 0:
        rect(x, y, max(h, w * frac), h, color, color, 1.1)


def frame(x, y, w, h, g):
    rect(x, y, w, h, "transparent", BORDER, 1.4, g)


def note(x, y, w, h, g, fill=STICKY, stroke=STICKY_B):
    rect(x, y, w, h, fill, stroke, 1.6, g)


def get(prefix):
    for s in all_texts:
        if s.strip().startswith(prefix):
            return s
    raise KeyError(prefix)


def clean(s):
    return s.strip().replace("\n", "")


def emit(path, items):
    elements, files = [], {}

    def base(kind, x, y, w, h, fill="transparent", stroke=INK, sw=1, group=None, r=False):
        now = int(time.time() * 1000)
        return {"id": uuid.uuid4().hex[:20], "type": kind,
                "x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1),
                "angle": 0, "strokeColor": stroke, "backgroundColor": fill,
                "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
                "roughness": 1, "opacity": 100,
                "groupIds": [group] if group else [], "frameId": None,
                "roundness": {"type": 3} if r else None,
                "seed": random.randint(1, 2147483000), "version": 1,
                "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
                "boundElements": [], "updated": now, "link": None, "locked": False}

    for p in items:
        if p["kind"] == "rect":
            elements.append(base("rectangle", p["x"], p["y"], p["w"], p["h"],
                                 fill=p["fill"], stroke=p["stroke"], sw=p["sw"],
                                 group=p.get("group"), r=True))
        elif p["kind"] == "text":
            s, fs = p["s"], p["fs"]
            e = base("text", p["x"], p["y"], max(30, est_w(s, fs) * 1.08 + 6), fs * 1.25,
                     stroke=p["color"], group=p.get("group"))
            e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 5,
                      "textAlign": "left", "verticalAlign": "top", "containerId": None,
                      "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
            elements.append(e)
        elif p["kind"] == "image":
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
    json.dump(doc, open(path, "w"), ensure_ascii=False, indent=1)
    return elements


# ==================================================================== A
def build_a():
    body = get("第一周总结:")
    bl = [l.strip() for l in body.split("\n") if l.strip()]
    hx = est_w("第一周总结:", 30)
    rect(72, 56, hx + 30, 46, "#f9dcb6", "transparent", 0)
    t(84, 60, "第一周总结:", 30)
    t(80, 118, "4篇笔记:", 16, MUT)
    for i, ln in enumerate(bl[2:8]):
        t(96, 148 + i * 26, ln, 16)
    note(80, 312, 600, 92, "A")
    t(104, 342, bl[8], 15.5, group="A")

    img = next(e for e in data["elements"] if e["type"] == "image"
               and e.get("fileId") in data.get("files", {}))
    rect(576, 56, 288, 206, "transparent", BORDER, 1.1)
    prims.append({"kind": "image", "x": 580, "y": 60, "w": 280, "h": 198,
                  "fileId": img["fileId"]})

    t(80, 450, "耗时情况:", 26)
    for i, (ln, v, c) in enumerate([("第一篇: 30h(有爆-小红书)", 30, TERRA),
                                   ("第二篇:8h(都一般)", 8, BLUE),
                                   ("第三篇:4h(有爆-抖音)", 4, SAGE),
                                   ("第四篇:3h(小爆-视频号)", 3, OCHRE)]):
        yy = 504 + i * 50
        t(96, yy, ln, 16)
        bar(360, yy + 2, 420, 18, v / 30, c)

    dl = [l.strip() for l in get("目前分享的两个方向:").split("\n") if l.strip()]
    t(80, 700, "目前分享的两个方向:", 26)
    t(96, 754, dl[1], 16)
    t(96, 786, dl[2], 16)
    t(96, 826, dl[3], 16, MUT)
    for i, ln in enumerate(dl[4:7]):
        t(120, 858 + i * 26, ln, 16)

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
            cur = [s] if cur is None else cur + [s]
    if cur:
        items.append(cur)
    t(920, 60, "制作SKILL", 26)
    pct = [80, 90, 60, 10, 5, 5, 0]
    cols = [SAGE if v >= 80 else (OCHRE if v >= 50 else (TERRA if v >= 5 else "#a8a093")) for v in pct]
    for i, it in enumerate(items):
        y0 = 112 + i * 76
        t(936, y0, it[0], 16)
        t(936, y0 + 22, it[1], 14.5, MUT)
        bar(936, y0 + 46, 800, 12, pct[i] / 100, cols[i])

    w1 = get("下周改进方向和最大的问题是:")
    wl = [l.strip() for l in w1.split("\n")[1:] if l.strip()]
    t(920, 660, "下周改进方向和最大的问题是:", 20)
    t(936, 712, re.sub(r"\s+——", "——", wl[0]), 16)
    t(950, 738, wl[1], 14.5, MUT)
    t(936, 786, re.sub(r"\s+——", "——", wl[2]), 16)
    t(936, 826, wl[3], 16)
    t(936, 866, wl[4], 16)

    note(80, 960, 380, 100, "N1")
    t(104, 992, get("增长产品:如何做数据埋点和分析").strip(), 14.5, group="N1")
    note(478, 960, 380, 140, "N2", fill="#e9f0e5", stroke="#b9c9ae")
    t(502, 990, get("选题的CRM系统").strip(), 16, group="N2")
    for i, ln in enumerate(["线索", "商机", "拜访"]):
        t(514, 1024 + i * 28, ln, 15, group="N2")


# ==================================================================== B
def build_b():
    t(80, 60, "B端科技行业常见的岗位", 30)
    sl = [l.strip() for l in get("包含软硬件的方向").split("\n") if l.strip()]
    t(96, 116, sl[0], 18, MUT)
    for i, ln in enumerate(sl[1:]):
        t(96, 150 + i * 24, ln, 16)

    frame(80, 300, 900, 300, "M")
    t(104, 320, "市场序列", 22, group="M")
    t(104, 362, "销售(客户关系)", 16, TERRA, "M")
    for i, ln in enumerate(get("KA,BD,SEO").strip().split("\n")):
        t(104, 394 + i * 24, ln, 16, group="M")
    t(104, 470, clean(get("商务\n经理")), 16, group="M")
    t(250, 470, clean(get("商务\n拓展")), 16, group="M")

    t(500, 362, "售前(技术方案)", 16, BLUE, "M")
    t(500, 394, clean(get("售前\n产品")), 16, group="M")
    t(500, 418, clean(get("解决\n方案")), 16, group="M")

    t(104, 512, "市场(品牌,投放,策展)", 16, PLUM, "M")
    t(104, 544, clean(get("品牌\n经理")), 16, group="M")
    t(250, 544, clean(get("渠道\n投放")), 16, group="M")
    t(390, 544, clean(get("GTM\n公关")), 16, group="M")

    t(500, 512, "运营(合同,销售管理)", 16, SAGE, "M")
    t(500, 544, clean(get("媒体\n运营")), 16, group="M")
    t(620, 544, clean(get("产品\n运营")), 16, group="M")
    t(740, 544, clean(get("销售\n运营")), 16, group="M")

    frame(1000, 300, 340, 300, "P")
    t(1024, 320, "产研团队", 22, BLUE, "P")
    for s_, xx, yy in [("产品", 1024, 380), ("产品经理", 1150, 380),
                       ("产品运营", 1024, 416), ("项目管理", 1150, 416),
                       ("项目助理", 1024, 452), ("PMO", 1150, 452)]:
        t(xx, yy, s_, 16, group="P")

    frame(1360, 300, 380, 300, "R")
    t(1384, 320, "研发", 22, TERRA, "R")
    for i, s_ in enumerate(get("前端\n后端\nAgent").split("\n")):
        t(1384, 380 + i * 24, s_.strip(), 16, group="R")
    for i, s_ in enumerate(get("设计\n测试\n运维\n网安").split("\n")):
        t(1384, 452 + i * 24, s_.strip(), 16, group="R")
    for i, s_ in enumerate([clean(get("运维")), clean(get("算法")), clean(get("模型\n训练")),
                            clean(get("推理\n优化")), clean(get("agent\n算法")), clean(get("实施"))]):
        t(1500, 380 + i * 24, s_, 16, group="R")

    frame(1760, 300, 340, 300, "F")
    t(1784, 320, "职能团队", 22, PLUM, "F")
    t(1784, 380, get("法务,财务,税务,人力").strip(), 16, group="F")
    t(1784, 426, get("供应链").strip(), 16, group="F")
    t(1784, 462, get("采销,采购,供应链,采销,质量.").strip(), 16, group="F")


def compact(items):
    return "".join("".join(p["s"] for p in items if p["kind"] == "text").split())


prims.clear()
build_a()
a_items = list(prims)
prims.clear()
build_b()
b_items = list(prims)

ea = emit(F_A, a_items)
eb = emit(F_B, b_items)

src = "".join("".join(all_texts).split())
ca, cb = compact(a_items), compact(b_items)
print("chars src/A/B:", len(src), len(ca), len(cb), "sum equal:", Counter(ca) + Counter(cb) == Counter(src))
print("A elements:", len(ea), " B elements:", len(eb))
print("A text:", sum(1 for p in a_items if p["kind"] == "text"),
      " B text:", sum(1 for p in b_items if p["kind"] == "text"))
if Counter(ca) + Counter(cb) != Counter(src):
    sys.exit(1)
print("wrote", F_A, "|", F_B)
