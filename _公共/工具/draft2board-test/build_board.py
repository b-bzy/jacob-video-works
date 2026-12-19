#!/usr/bin/env python3
"""周复盘画布 → 手绘白板稿（沿用原文件的字体/黑白墨线语言，只重排）"""
import json
import os
import random
import sys
import time
import uuid
from collections import Counter

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
OUT_DIR = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材"
OUT = os.path.join(OUT_DIR, "周复盘-白板稿.excalidraw")

INK = "#1e1e1e"
prims = []
src_texts = []


def txt(x, y, s, fs=16, color=INK, underline=False, group=None):
    prims.append({"kind": "text", "x": x, "y": y, "s": s, "fs": fs,
                  "color": color, "group": group})
    if underline:
        w = est_w(s, fs)
        prims.append({"kind": "line", "x": x, "y": y + fs * 1.32,
                      "w": max(20, w + 4), "color": color, "sw": 1.4, "group": group})


def frame(x, y, w, h, group=None):
    prims.append({"kind": "frame", "x": x, "y": y, "w": w, "h": h,
                  "color": INK, "group": group or uuid.uuid4().hex[:6]})
    return group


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


# ============================================================ 左栏 第一周总结
txt(80, 60, "第一周总结:", 24, underline=True)
txt(80, 104, "4篇笔记:", 16)
body = get("第一周总结:")
bl = [l.strip() for l in body.split("\n") if l.strip()]
for i, ln in enumerate(bl[2:8]):
    txt(96, 136 + i * 26, ln, 16)
txt(80, 300, bl[8], 16)

# ============================================================ 左栏 耗时
txt(80, 380, "耗时情况:", 24, underline=True)
for i, ln in enumerate(["第一篇: 30h(有爆-小红书)", "第二篇:8h(都一般)",
                        "第三篇:4h(有爆-抖音)", "第四篇:3h(小爆-视频号)"]):
    txt(96, 436 + i * 28, ln, 16)

# ============================================================ 左栏 方向
txt(80, 600, "目前分享的两个方向:", 24, underline=True)
dl = [l.strip() for l in get("目前分享的两个方向:").split("\n") if l.strip()]
txt(96, 656, dl[1], 16)
txt(96, 688, dl[2], 16)
txt(96, 724, dl[3], 16)
for i, ln in enumerate(dl[4:7]):
    txt(120, 756 + i * 28, ln, 16)

# ============================================================ 两张选题便签
frame(80, 860, 400, 120, "N1")
txt(104, 896, get("增长产品:如何做数据埋点和分析").strip(), 16, group="N1")

frame(500, 860, 380, 190, "N2")
txt(524, 896, get("选题的CRM系统").strip(), 16, group="N2")
for i, ln in enumerate(["线索", "商机", "拜访"]):
    txt(540, 934 + i * 30, ln, 16, group="N2")

# ============================================================ 右栏 制作 SKILL
txt(980, 60, "制作SKILL", 24, underline=True)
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
for i, it in enumerate(items):
    y0 = 112 + i * 58
    txt(980, y0, it[0], 16)
    txt(996, y0 + 24, it[1], 14.5)

# ============================================================ 右栏 下周改进
txt(980, 560, "下周改进方向和最大的问题是:", 20, underline=True)
import re
w1 = get("下周改进方向和最大的问题是:")
wl = [l.strip() for l in w1.split("\n")[1:] if l.strip()]
r1 = re.sub(r"\s+——", "——", wl[0])
txt(996, 608, r1, 16)
txt(1010, 636, wl[1], 14.5)
r2 = re.sub(r"\s+——", "——", wl[2])
txt(996, 676, r2, 16)
txt(996, 716, wl[3], 16)
txt(996, 756, wl[4], 16)

# ============================================================ 底部 岗位地图
txt(80, 1110, "B端科技行业常见的岗位", 24, underline=True)
sl = [l.strip() for l in get("包含软硬件的方向").split("\n") if l.strip()]
txt(96, 1162, sl[0], 18)
for i, ln in enumerate(sl[1:]):
    txt(96, 1196 + i * 24, ln, 16)

# --- 市场序列
frame(80, 1320, 740, 320, "M")
txt(104, 1340, "市场序列", 20, underline=True, group="M")
txt(104, 1382, "销售(客户关系)", 16, group="M")
for i, ln in enumerate(get("KA,BD,SEO").strip().split("\n")):
    txt(104, 1416 + i * 24, ln, 16, group="M")
txt(104, 1492, clean(get("商务\n经理")), 16, group="M")
txt(250, 1492, clean(get("商务\n拓展")), 16, group="M")

txt(470, 1382, "售前(技术方案)", 16, group="M")
txt(470, 1416, clean(get("售前\n产品")), 16, group="M")
txt(470, 1440, clean(get("解决\n方案")), 16, group="M")

txt(104, 1520, "市场(品牌,投放,策展)", 16, group="M")
txt(104, 1554, clean(get("品牌\n经理")), 16, group="M")
txt(250, 1554, clean(get("渠道\n投放")), 16, group="M")
txt(390, 1554, clean(get("GTM\n公关")), 16, group="M")

txt(470, 1520, "运营(合同,销售管理)", 16, group="M")
txt(470, 1554, clean(get("媒体\n运营")), 16, group="M")
txt(590, 1554, clean(get("产品\n运营")), 16, group="M")
txt(710, 1554, clean(get("销售\n运营")), 16, group="M")

# --- 产研团队
frame(860, 1320, 330, 320, "P")
txt(884, 1340, "产研团队", 20, underline=True, group="P")
pl = [("产品", 884, 1400), ("产品经理", 1010, 1400),
      ("产品运营", 884, 1436), ("项目管理", 1010, 1436),
      ("项目助理", 884, 1472), ("PMO", 1010, 1472)]
for s, x, y in pl:
    txt(x, y, s, 16, group="P")

# --- 研发
frame(1210, 1320, 350, 320, "R")
txt(1234, 1340, "研发", 20, underline=True, group="R")
for i, s in enumerate(get("前端\n后端\nAgent").split("\n")):
    txt(1234, 1400 + i * 24, s.strip(), 16, group="R")
for i, s in enumerate(get("设计\n测试\n运维\n网安").split("\n")):
    txt(1234, 1472 + i * 24, s.strip(), 16, group="R")
for i, s in enumerate([clean(get("运维")), clean(get("算法")), clean(get("模型\n训练")),
                       clean(get("推理\n优化")), clean(get("agent\n算法")), clean(get("实施"))]):
    txt(1360, 1400 + i * 24, s, 16, group="R")

# --- 职能团队
frame(1580, 1320, 340, 320, "F")
txt(1604, 1340, "职能团队", 20, underline=True, group="F")
txt(1604, 1400, get("法务,财务,税务,人力").strip(), 16, group="F")
txt(1604, 1446, get("供应链").strip(), 16, group="F")
txt(1604, 1482, get("采销,采购,供应链,采销,质量.").strip(), 16, group="F")

# --- 截图
img = next(e for e in data["elements"] if e["type"] == "image"
           and e.get("fileId") in data.get("files", {}))
prims.append({"kind": "image", "x": 560, "y": 70, "w": 360, "h": 254,
              "fileId": img.get("fileId"), "group": None})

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
elements = []
files = {}


def base(kind, x, y, w, h, color=INK, fill="transparent", sw=1, group=None, round_=None):
    now = int(time.time() * 1000)
    return {
        "id": uuid.uuid4().hex[:20], "type": kind,
        "x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1),
        "angle": 0, "strokeColor": color, "backgroundColor": fill, "fillStyle": "solid",
        "strokeWidth": sw, "strokeStyle": "solid", "roughness": 1, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None, "roundness": round_,
        "seed": random.randint(1, 2147483000), "version": 1,
        "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
        "boundElements": [], "updated": now, "link": None, "locked": False,
    }


for p in prims:
    k = p["kind"]
    if k == "frame":
        elements.append(base("rectangle", p["x"], p["y"], p["w"], p["h"],
                             sw=1.5, group=p.get("group"), round_={"type": 3}))
    elif k == "line":
        e = base("line", p["x"], p["y"], p["w"], 0, color=p["color"], sw=p["sw"],
                 group=p.get("group"))
        e["points"] = [[0, 0], [round(p["w"], 1), 0]]
        e["lastCommittedPoint"] = None
        e["startBinding"] = None
        e["endBinding"] = None
        e["startArrowhead"] = None
        e["endArrowhead"] = None
        elements.append(e)
    elif k == "text":
        s = p["s"]
        fs = p["fs"]
        e = base("text", p["x"], p["y"], max(30, est_w(s, fs) * 1.08 + 6), fs * 1.25,
                 color=p["color"], sw=1, group=p.get("group"))
        e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 1,
                  "textAlign": "left", "verticalAlign": "top", "containerId": None,
                  "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
        elements.append(e)
    elif k == "image":
        fid = p["fileId"]
        f = data.get("files", {}).get(fid)
        if not f:
            continue
        files[fid] = f
        e = base("image", p["x"], p["y"], p["w"], p["h"], sw=0, group=p.get("group"))
        e.update({"fileId": fid, "status": "saved", "scale": [1, 1], "crop": None})
        elements.append(e)

doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
       "elements": elements,
       "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
       "files": files}
json.dump(doc, open(OUT, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(elements), "elements")
