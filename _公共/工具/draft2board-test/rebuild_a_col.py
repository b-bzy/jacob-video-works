#!/usr/bin/env python3
"""周复盘：单列版（宽 1000，任何屏幕都看得全），含 7 个 SKILL"""
import json, re

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
SPEC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/03_生成脚本/周复盘-单列.spec.json"

data = json.load(open(SRC))
texts = [e["text"] for e in data["elements"] if e["type"] == "text" and e["text"].strip()]

def get(p):
    for s in texts:
        if s.strip().startswith(p):
            return s
    raise KeyError(p)

def clean(s):
    return s.strip().replace("\n", "")

W, H = 1000, 1900
els = []
def T(x, y, s, fs=16, color="#1e1e1e"):
    els.append({"t": "text", "x": x, "y": y, "s": s, "fs": fs, "color": color})
def C(x, y, w, h, fill="#fffdf8", stroke="#d6cbb6", r=16, sw=1.2):
    els.append({"t": "card", "x": x, "y": y, "w": w, "h": h, "fill": fill, "stroke": stroke, "r": r, "sw": sw})
def BAR(x, y, w, frac, color):
    C(x, y, w, 18 if w > 700 else 18, "#eae2d2", "#d6cbb6", 9, 1.1)
    C(x, y, max(18, w * frac), 18, color, color, 9, 1.1)

INK, MUT = "#1e1e1e", "#6d665c"
TERRA, BLUE, SAGE, OCHRE, PLUM = "#c4643f", "#5e7c93", "#6e8b6a", "#c08a2e", "#8e5f75"

# ---- 第一周总结
body = get("第一周总结:")
bl = [l.strip() for l in body.split("\n") if l.strip()]
C(64, 54, 200, 46, "#f9dcb6", "transparent", 8, 0)
T(72, 58, "第一周总结:", 30)
T(60, 112, "4篇笔记:", 16, MUT)
for i, ln in enumerate(bl[2:8]):
    T(76, 142 + i * 24, ln, 16)
C(60, 296, 560, 88, "#fdf1cc", "#dcc58a", 8, 1.6)
T(84, 324, bl[8], 15.5)
C(656, 58, 308, 220, "transparent", "#d6cbb6", 10, 1.1)
img = next(e for e in data["elements"] if e["type"] == "image" and e.get("fileId") in data.get("files", {}))
els.append({"t": "image", "x": 660, "y": 62, "w": 300, "h": 210, "file": img["fileId"]})

# ---- 耗时
T(60, 420, "耗时情况:", 26)
for i, (ln, v, c) in enumerate([("第一篇: 30h(有爆-小红书)", 30, TERRA),
                               ("第二篇:8h(都一般)", 8, BLUE),
                               ("第三篇:4h(有爆-抖音)", 4, SAGE),
                               ("第四篇:3h(小爆-视频号)", 3, OCHRE)]):
    yy = 470 + i * 46
    T(76, yy, ln, 16)
    BAR(410, yy + 2, 550, v / 30, c)

# ---- SKILL
skill = get("制作SKILL")
items, cur = [], None
for ln in skill.split("\n"):
    s = ln.strip()
    if not s or s == "制作SKILL":
        continue
    if s[0].isdigit() and len(s) > 1 and s[1] == ".":
        if cur: items.append(cur)
        cur = [s]
    else:
        cur = [s] if cur is None else cur + [s]
if cur: items.append(cur)

T(60, 650, "制作SKILL", 26)
pct = [80, 90, 60, 10, 5, 5, 0]
cols = [SAGE if v >= 80 else (OCHRE if v >= 50 else (TERRA if v >= 5 else "#a8a093")) for v in pct]
for i, it in enumerate(items):
    y0 = 700 + i * 72
    T(76, y0, it[0], 16)
    T(76, y0 + 22, it[1], 14.5, MUT)
    C(76, y0 + 46, 884, 12, "#eae2d2", "#d6cbb6", 6, 1.0)
    if pct[i] > 0:
        C(76, y0 + 46, max(12, 884 * pct[i] / 100), 12, cols[i], cols[i], 6, 1.0)

# ---- 下周
w1 = get("下周改进方向和最大的问题是:")
wl = [l.strip() for l in w1.split("\n")[1:] if l.strip()]
T(60, 1230, "下周改进方向和最大的问题是:", 20)
T(76, 1276, re.sub(r"\s+——", "——", wl[0]), 16)
T(90, 1302, wl[1], 14.5, MUT)
T(76, 1350, re.sub(r"\s+——", "——", wl[2]), 16)
T(76, 1390, wl[3], 16)
T(76, 1430, wl[4], 16)

# ---- 方向
dl = [l.strip() for l in get("目前分享的两个方向:").split("\n") if l.strip()]
T(60, 1480, "目前分享的两个方向:", 24)
T(76, 1530, dl[1], 16)
T(76, 1562, dl[2], 16)
T(76, 1600, dl[3], 16, MUT)
for i, ln in enumerate(dl[4:7]):
    T(100, 1632 + i * 24, ln, 16)

# ---- 便签
C(60, 1720, 420, 100, "#fdf1cc", "#dcc58a", 8, 1.6)
T(84, 1750, get("增长产品:如何做数据埋点和分析").strip(), 14.5)
C(500, 1720, 420, 150, "#e9f0e5", "#b9c9ae", 8, 1.6)
T(524, 1746, get("选题的CRM系统").strip(), 16)
for i, ln in enumerate(["线索", "商机", "拜访"]):
    T(536, 1780 + i * 26, ln, 15)

spec = {"canvas": {"w": W, "h": H, "bg": "#faf6ec"}, "font_family": 5, "elements": els}
json.dump(spec, open(SPEC, "w"), ensure_ascii=False, indent=1)
print("wrote", SPEC, len(els), "elements")
