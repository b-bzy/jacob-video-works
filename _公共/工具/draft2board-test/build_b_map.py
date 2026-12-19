#!/usr/bin/env python3
"""B端岗位地图 v2：删掉“包含软硬件的方向”，改成「团队泳道 + 岗位胶囊」表格式地图"""
import json
import os
import random
import sys
import time
import uuid
from collections import Counter

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
OUT = "/Users/jacob/Desktop/Jacob-自媒体/制作中|B端产品岗位全景-2026-12-18/B端岗位地图-手绘稿.excalidraw"

INK, MUT, BG = "#1e1e1e", "#6d665c", "#faf6ec"
BORDER = "#d6cbb6"
TERRA, BLUE, SAGE, PLUM = "#c4643f", "#5e7c93", "#6e8b6a", "#8e5f75"
L_TERRA, L_BLUE, L_SAGE, L_PLUM = "#f8e4da", "#e4edf2", "#e6efe1", "#f0e4ea"

data = json.load(open(SRC))
texts = [e["text"] for e in data["elements"] if e["type"] == "text" and e["text"].strip()]
DELETED = next(s for s in texts if s.strip().startswith("包含软硬件"))

prims = []


def est_w(s, fs):
    return sum((0.30 if c == " " else 0.55 if ord(c) < 128 else 1.0) for c in s) * fs


def t(x, y, s, fs=16, color=INK, group=None):
    prims.append({"kind": "text", "x": x, "y": y, "s": s, "fs": fs, "color": color, "group": group})


def rect(x, y, w, h, fill="transparent", stroke=BORDER, sw=1.2, group=None, r=True):
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill,
                  "stroke": stroke, "sw": sw, "group": group, "r": r})


def chip(x, y, s, color, fill, group=None):
    w = est_w(s, 15) + 28
    rect(x, y, w, 32, fill, color, 1.2, group)
    t(x + 14, y + 7, s, 15, group=group)
    return w


def line(x0, x1, y):
    prims.append({"kind": "line", "x": x0, "y": y, "w": x1 - x0, "h": 0})


def vline(x, y0, y1):
    prims.append({"kind": "line", "x": x, "y": y0, "w": 0, "h": y1 - y0})


def get(prefix):
    for s in texts:
        if s.strip().startswith(prefix):
            return s
    raise KeyError(prefix)


def clean(s):
    return s.strip().replace("\n", "")


def chips_row(x0, y, items, color, fill, g=None):
    x = x0
    for s in items:
        x += chip(x, y, s, color, fill, g) + 10
    return x


# ---------------------------------------------------------------- 标题
hx = est_w("B端科技行业常见的岗位", 30)
rect(72, 56, hx + 30, 46, "#f9dcb6", "transparent", 0)
t(84, 60, "B端科技行业常见的岗位", 30)

# ---------------------------------------------------------------- 市场序列（4 泳道）
t(100, 150, "市场序列", 22, TERRA)
sale = get("KA,BD,SEO").strip().split("\n")
t(120, 205, "销售(客户关系)", 15, TERRA)
chips_row(470, 203, [s.strip() for s in sale] +
          [clean(get("商务\n经理")), clean(get("商务\n拓展"))], TERRA, L_TERRA)

t(120, 275, "售前(技术方案)", 15, BLUE)
chips_row(470, 273, [clean(get("售前\n产品")), clean(get("解决\n方案"))], BLUE, L_BLUE)

t(120, 345, "市场(品牌,投放,策展)", 15, PLUM)
chips_row(470, 343, [clean(get("品牌\n经理")), clean(get("渠道\n投放")),
                     clean(get("GTM\n公关"))], PLUM, L_PLUM)

t(120, 415, "运营(合同,销售管理)", 15, SAGE)
chips_row(470, 413, [clean(get("媒体\n运营")), clean(get("产品\n运营")),
                     clean(get("销售\n运营"))], SAGE, L_SAGE)

line(80, 1440, 490)

# ---------------------------------------------------------------- 产研团队
t(100, 510, "产研团队", 22, BLUE)
chips_row(470, 508, ["产品", clean(get("产品\n经理")), clean(get("产品\n运营")),
                     "项目管理", clean(get("项目\n助理")), "PMO"], BLUE, L_BLUE)
line(80, 1440, 580)

# ---------------------------------------------------------------- 研发
t(100, 600, "研发", 22, SAGE)
rnd = [s.strip() for s in get("前端\n后端\nAgent").split("\n")]
rnd += [s.strip() for s in get("设计\n测试\n运维\n网安").split("\n")]
rnd += [clean(get("运维")), clean(get("算法")), clean(get("模型\n训练")),
        clean(get("推理\n优化")), clean(get("agent\n算法")), clean(get("实施"))]
chips_row(470, 598, rnd, SAGE, L_SAGE)
line(80, 1440, 670)

# ---------------------------------------------------------------- 职能团队
t(100, 690, "职能团队", 22, PLUM)
chips_row(470, 688, [get("法务,财务,税务,人力").strip(), get("供应链").strip(),
                     get("采销,采购,供应链,采销,质量.").strip()], PLUM, L_PLUM)
line(80, 1440, 760)

vline(440, 140, 760)
line(80, 1440, 140)

# ---------------------------------------------------------------- 校验
A_FILE = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材/周复盘-手绘稿.excalidraw"
src_all = "".join("".join(texts).split())
a_all = "".join("".join(e["text"] for e in json.load(open(A_FILE))["elements"]
                        if e["type"] == "text").split())
exp = Counter(src_all) - Counter(a_all) - Counter("".join(DELETED.split()))
out = "".join("".join(p["s"] for p in prims if p["kind"] == "text").split())
print("expected chars:", sum(exp.values()), "out:", len(out), "equal:", exp == Counter(out))
if exp != Counter(out):
    print("MISS", "".join(list((exp - Counter(out)).elements())[:40]))
    print("EXTRA", "".join(list((Counter(out) - exp).elements())[:40]))
    sys.exit(1)

# ---------------------------------------------------------------- 写文件
elements, files = [], {}


def base(kind, x, y, w, h, fill="transparent", stroke=INK, sw=1, group=None, r=False):
    now = int(time.time() * 1000)
    return {"id": uuid.uuid4().hex[:20], "type": kind,
            "x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1),
            "angle": 0, "strokeColor": stroke, "backgroundColor": fill, "fillStyle": "solid",
            "strokeWidth": sw, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
            "groupIds": [group] if group else [], "frameId": None,
            "roundness": {"type": 3} if r else None,
            "seed": random.randint(1, 2147483000), "version": 1,
            "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
            "boundElements": [], "updated": now, "link": None, "locked": False}


for p in prims:
    if p["kind"] == "rect":
        elements.append(base("rectangle", p["x"], p["y"], p["w"], p["h"],
                             fill=p["fill"], stroke=p["stroke"], sw=p["sw"],
                             group=p.get("group"), r=True))
    elif p["kind"] == "line":
        e = base("line", p["x"], p["y"], p["w"], p["h"], stroke=BORDER, sw=1.1)
        e["points"] = [[0, 0], [round(p["w"], 1), round(p["h"], 1)]]
        e["lastCommittedPoint"] = None
        e["startBinding"] = e["endBinding"] = None
        e["startArrowhead"] = e["endArrowhead"] = None
        elements.append(e)
    elif p["kind"] == "text":
        s, fs = p["s"], p["fs"]
        e = base("text", p["x"], p["y"], max(30, est_w(s, fs) * 1.08 + 6), fs * 1.25,
                 stroke=p["color"], group=p.get("group"))
        e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 5,
                  "textAlign": "left", "verticalAlign": "top", "containerId": None,
                  "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
        elements.append(e)

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
       "elements": elements,
       "appState": {"gridSize": None, "viewBackgroundColor": BG},
       "files": files}
json.dump(doc, open(OUT, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(elements), "elements")
