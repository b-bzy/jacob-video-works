#!/usr/bin/env python3
"""把排版稿 .excalidraw 渲染成 PNG 预览（近似 Excalidraw 的观感）。"""
import base64
import io
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else "/Users/jacob/Desktop/Jacob-自媒体/制作中|周复盘-2026-12-20/05_过程素材/04_卡通素材/周复盘-排版稿.excalidraw"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/Users/jacob/Desktop/Jacob-自媒体/_公共/工具/draft2board-test/out/周复盘-排版稿-预览.png"
FONT = sys.argv[3] if len(sys.argv) > 3 else "/System/Library/Fonts/Hiragino Sans GB.ttc"
BG = tuple(int((sys.argv[4] if len(sys.argv) > 4 else "ffffff")[i:i+2], 16) for i in (0, 2, 4))
SS = 2

doc = json.load(open(SRC))
W = int(max(e["x"] + e["width"] for e in doc["elements"]) + 80)
H = int(max(e["y"] + e["height"] for e in doc["elements"]) + 70)
base = Image.new("RGBA", (W * SS, H * SS), BG + (255,))


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def wob(pts, amp=1.4, seed=0):
    pts = np.array(pts, dtype=float)
    if len(pts) < 3:
        return pts
    rng = np.random.default_rng(seed)
    d = np.gradient(pts, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], axis=1)
    ln = np.linalg.norm(n, axis=1)
    ln[ln < 1e-6] = 1
    n /= ln[:, None]
    k = max(3, len(pts) // 30)
    xs = np.linspace(0, k - 1, len(pts))
    noise = np.interp(xs, np.arange(k), rng.normal(0, 1, k))
    return pts + n * (noise * amp)[:, None]


def rrect(x, y, w, h, r):
    x, y, w, h, r = x * SS, y * SS, w * SS, h * SS, min(r * SS, w / 2, h / 2)
    p = [(x + r, y), (x + w - r, y)]

    def arc(cx, cy, a0, a1, n=8):
        return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
                for a in np.linspace(a0, a1, n)]
    p += arc(x + w - r, y + r, -90, 0)
    p += [(x + w, y + h - r)]
    p += arc(x + w - r, y + h - r, 0, 90)
    p += [(x + r, y + h)]
    p += arc(x + r, y + h - r, 90, 180)
    p += [(x, y + r)]
    p += arc(x + r, y + r, 180, 270)
    p.append(p[0])
    return p


def paste_text(x, y, s, fs, color, bold):
    f = ImageFont.truetype(FONT, int(fs * SS), index=2 if bold else 0)
    d = ImageDraw.Draw(base)
    d.text((x * SS, y * SS - fs * 0.06 * SS), s, font=f, fill=color + (255,))


def rrect_draw(x, y, w, h, r, fill, stroke, sw, seed):
    pts = wob(rrect(x, y, w, h, r), amp=1.1, seed=seed)
    if fill is not None:
        ImageDraw.Draw(base).polygon([tuple(p) for p in pts], fill=fill + (255,))
    if stroke is not None and sw > 0:
        ImageDraw.Draw(base).line([tuple(p) for p in pts], fill=stroke + (255,),
                                  width=max(1, int(sw * SS)), joint="curve")


seed = 1
for e in doc["elements"]:
    seed += 7
    t = e["type"]
    if t == "rectangle":
        fill = None if e["backgroundColor"] in ("transparent", "") else hexrgb(e["backgroundColor"])
        stroke = None if e["strokeColor"] in ("transparent", "") else hexrgb(e["strokeColor"])
        r = 16 if e.get("roundness") else 0
        if r == 0:
            ImageDraw.Draw(base).rectangle(
                [e["x"] * SS, e["y"] * SS, (e["x"] + e["width"]) * SS, (e["y"] + e["height"]) * SS],
                fill=fill + (255,) if fill else None, outline=stroke + (255,) if stroke else None,
                width=max(1, int(e["strokeWidth"] * SS)))
        else:
            rrect_draw(e["x"], e["y"], e["width"], e["height"], r, fill, stroke,
                       e["strokeWidth"], seed)
    elif t == "line":
        pts = e.get("points", [[0, 0], [e["width"], e["height"]]])
        xs = [(e["x"] + p[0]) * SS for p in pts]
        ys = [(e["y"] + p[1]) * SS for p in pts]
        ImageDraw.Draw(base).line(list(zip(xs, ys)), fill=hexrgb(e["strokeColor"]) + (255,),
                                  width=max(1, int(e["strokeWidth"] * SS)))
    elif t == "text":
        paste_text(e["x"], e["y"], e["text"], e["fontSize"], hexrgb(e["strokeColor"]),
                   e["fontSize"] >= 18)
    elif t == "image":
        f = doc.get("files", {}).get(e["fileId"])
        if not f:
            continue
        raw = base64.b64decode(f["dataURL"].split(",")[1])
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im = im.resize((int(e["width"] * SS), int(e["height"] * SS)), Image.LANCZOS)
        base.paste(im, (int(e["x"] * SS), int(e["y"] * SS)))

out = base.convert("RGB").resize((W, H), Image.LANCZOS)
out.save(OUT, quality=95)
print("wrote", OUT, out.size)
