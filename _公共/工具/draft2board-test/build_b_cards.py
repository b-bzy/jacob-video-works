#!/usr/bin/env python3
"""B端岗位地图：按原图的「三张竖卡 + 子组下划线 + 竖排词条」重画"""
import json, random, sys, time, uuid
from collections import Counter

SRC = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/其他/无标题-2025-10-29-1335.excalidraw"
A_FILE = "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材/周复盘-手绘稿.excalidraw"
OUT = "/Users/jacob/Desktop/Jacob-自媒体/制作中|B端产品岗位全景-2026-12-18/B端岗位地图-手绘稿.excalidraw"

INK, BG, BORDER = "#1e1e1e", "#faf6ec", "#8a8172"
TERRA, BLUE, PLUM = "#c4643f", "#5e7c93", "#8e5f75"

data = json.load(open(SRC))
texts = [e["text"] for e in data["elements"] if e["type"] == "text" and e["text"].strip()]
DELETED = next(s for s in texts if s.strip().startswith("包含软硬件"))
prims = []

def est_w(s, fs):
    return sum((0.30 if c == " " else 0.55 if ord(c) < 128 else 1.0) for c in s) * fs

def t(x, y, s, fs=16, color=INK, center=None):
    if center is not None:
        x = center - est_w(s, fs) / 2
    prims.append({"kind": "text", "x": x, "y": y, "s": s, "fs": fs, "color": color})

def rect(x, y, w, h, stroke=BORDER, sw=1.2, fill="transparent"):
    prims.append({"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "stroke": stroke, "sw": sw})

def line(x0, x1, y, color=BORDER, sw=1.0):
    prims.append({"kind": "line", "x": x0, "y": y, "w": x1 - x0, "h": 0, "color": color, "sw": sw})

def clean(s):
    return s.strip().replace("\n", "")


def vline(x, y0, y1, color=BORDER, sw=1.0):
    prims.append({"kind": "line", "x": x, "y": y0, "w": 0, "h": y1 - y0,
                  "color": color, "sw": sw})


def get(prefix):
    for s in texts:
        if s.strip().startswith(prefix):
            return s
    raise KeyError(prefix)

def group(x, y, head, w=None):
    """子组标题 + 手绘下划线"""
    t(x, y, head, 18)
    line(x, x + (w or est_w(head, 18) + 8), y + 27, INK, 1.4)

def stack(x, y, s, fs=16, gap=22):
    """竖排词条（保留原图的换行）"""
    for i, ln in enumerate(s.strip().split("\n")):
        t(x, y + i * gap, ln.strip(), fs)

CX = 470  # 卡片中心
t(70, 26, get("B端科技行业常见的岗位").strip(), 26)

# ---- 卡1 市场序列
rect(60, 80, 820, 420)
t(0, 104, "市场序列", 24, TERRA, center=CX)
group(110, 170, "销售(客户关系)")
for i, ln in enumerate(get("KA,BD,SEO").strip().split("\n")):
    t(110, 206 + i * 22, ln.strip(), 16)
stack(110, 286, get("商务\n经理")); stack(230, 286, get("商务\n拓展"))
group(490, 170, "售前(技术方案)")
stack(490, 206, get("售前\n产品")); stack(580, 206, get("解决\n方案"))
group(110, 350, "市场(品牌,投放,策展)")
stack(110, 386, get("品牌\n经理")); stack(210, 386, get("渠道\n投放")); stack(310, 386, get("GTM\n公关"))
group(490, 350, "运营(合同,销售管理)")
stack(490, 386, get("媒体\n运营")); stack(580, 386, get("产品\n运营")); stack(670, 386, get("销售\n运营"))

# ---- 卡2 产研团队
rect(60, 540, 820, 380)
t(0, 564, "产研团队", 24, BLUE, center=CX)
group(110, 620, "产品")
stack(110, 668, get("产品\n运营")); stack(200, 668, get("产品\n经理"))
group(490, 620, "项目管理")
stack(490, 668, get("项目\n助理")); t(580, 668, "PMO", 16)
group(110, 740, "研发")
stack(110, 776, get("前端\n后端\nAgent"), gap=22)
t(110, 844, clean(get("运维")), 16)
t(110, 870, clean(get("实施")), 16)
stack(210, 776, get("设计\n测试\n运维\n网安"), gap=22)
group(490, 740, "算法")
stack(490, 776, get("模型\n训练")); stack(580, 776, get("agent\n算法")); stack(670, 776, get("推理\n优化"))

# ---- 卡3 职能团队
rect(60, 960, 820, 230)
t(0, 984, "职能团队", 24, PLUM, center=CX)
t(110, 1036, get("法务,财务,税务,人力").strip(), 18)
line(110, 110 + est_w(get("法务,财务,税务,人力").strip(), 18) + 8, 1063, INK, 1.4)
t(110, 1100, get("供应链").strip(), 18)
line(110, 110 + est_w("供应链", 18) + 8, 1127, INK, 1.4)
# 供应链的下级

vline(122, 1128, 1162, INK, 1.3)
line(122, 148, 1162, INK, 1.3)
t(156, 1152, get("采销,采购,供应链,采销,质量.").strip(), 16)

# ---- 校验
src_all = "".join("".join(texts).split())
a_all = "".join("".join(e["text"] for e in json.load(open(A_FILE))["elements"] if e["type"] == "text").split())
exp = Counter(src_all) - Counter(a_all) - Counter("".join(DELETED.split()))
out = "".join("".join(p["s"] for p in prims if p["kind"] == "text").split())
print("expected:", sum(exp.values()), "out:", len(out), "equal:", exp == Counter(out))
if exp != Counter(out):
    print("MISS", "".join(list((exp - Counter(out)).elements())[:50]))
    print("EXTRA", "".join(list((Counter(out) - exp).elements())[:50]))
    sys.exit(1)

# ---- 写
elements = []
def base(kind, x, y, w, h, fill="transparent", stroke=INK, sw=1, r=False):
    now = int(time.time() * 1000)
    return {"id": uuid.uuid4().hex[:20], "type": kind, "x": round(x, 1), "y": round(y, 1),
            "width": round(w, 1), "height": round(h, 1), "angle": 0, "strokeColor": stroke,
            "backgroundColor": fill, "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
            "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
            "roundness": {"type": 3} if r else None, "seed": random.randint(1, 2147483000),
            "version": 1, "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
            "boundElements": [], "updated": now, "link": None, "locked": False}

for p in prims:
    if p["kind"] == "rect":
        elements.append(base("rectangle", p["x"], p["y"], p["w"], p["h"], stroke=p["stroke"], sw=p["sw"], r=True))
    elif p["kind"] == "line":
        e = base("line", p["x"], p["y"], p["w"], 0, stroke=p["color"], sw=p["sw"])
        e["points"] = [[0, 0], [round(p["w"], 1), round(p["h"], 1)]]
        e["lastCommittedPoint"] = None; e["startBinding"] = e["endBinding"] = None
        e["startArrowhead"] = e["endArrowhead"] = None
        elements.append(e)
    else:
        s, fs = p["s"], p["fs"]
        e = base("text", p["x"], p["y"], max(30, est_w(s, fs) * 1.08 + 6), fs * 1.25, stroke=p["color"])
        e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 5,
                  "textAlign": "left", "verticalAlign": "top", "containerId": None,
                  "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
        elements.append(e)

json.dump({"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
           "elements": elements,
           "appState": {"gridSize": None, "viewBackgroundColor": BG},
           "files": {}}, open(OUT, "w"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(elements), "elements")
