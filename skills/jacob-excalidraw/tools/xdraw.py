#!/usr/bin/env python3
"""xdraw —— Jacob 的手绘白板稿工具（Excalidraw ↔ spec ↔ 预览）

  python3 xdraw.py inspect 初稿.excalidraw
  python3 xdraw.py build spec.json --out 成品.excalidraw --preview 成品.png
  python3 xdraw.py preview 成品.excalidraw --out 成品.png
  python3 xdraw.py verify 初稿.excalidraw 成品.excalidraw

关键：成品文字一律 fontFamily=5（Excalifont），中日韩会走小赖手写体。
"""
import argparse
import base64
import io
import json
import math
import os
import random
import sys
import time
import uuid
from collections import Counter

INK = "#1e1e1e"
BG = "#faf6ec"
HAND_FONT = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc"
CLEAN_FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"


# ---------------------------------------------------------------- 公用
def compact(s):
    return "".join(s.split())


def load(path):
    return json.load(open(path))


def text_elements(doc):
    return [e for e in doc["elements"] if e["type"] == "text" and e["text"].strip()]


def est_w(s, fs):
    return sum((0.30 if c == " " else 0.55 if ord(c) < 128 else 1.0) for c in s) * fs


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def collect_files(paths):
    files = {}
    for p in paths:
        if not p or not os.path.exists(p):
            continue
        for fid, f in load(p).get("files", {}).items():
            files.setdefault(fid, f)
    return files


# ---------------------------------------------------------------- inspect
def cmd_inspect(a):
    doc = load(a.file)
    els = doc["elements"]
    texts = text_elements(doc)
    total = "".join(t["text"] for t in texts)
    print(f"元素 {len(els)} · 文本块 {len(texts)} · 字符 {len(compact(total))}")
    print("fontFamily", dict(Counter(e.get("fontFamily") for e in texts)))
    print("fontSize  ", dict(Counter(e.get("fontSize") for e in texts)))
    print("颜色      ", dict(Counter(e.get("strokeColor") for e in texts)))
    print("-" * 60)
    for i, t in enumerate(texts):
        body = t["text"].replace("\n", " ⏎ ")
        print(f"{i:02d} fs={t.get('fontSize')} x={t['x']:.0f} y={t['y']:.0f} | {body}")
    if doc.get("files"):
        print("-" * 60)
        for fid, f in doc["files"].items():
            print("image", fid, f.get("mimeType"), len(f.get("dataURL", "")), "bytes")


# ---------------------------------------------------------------- build
def element_base(kind, x, y, w, h, fill, stroke, sw, group, r):
    now = int(time.time() * 1000)
    return {
        "id": uuid.uuid4().hex[:20], "type": kind,
        "x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1),
        "angle": 0, "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": 1, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": {"type": 3} if r else None,
        "seed": random.randint(1, 2147483000), "version": 1,
        "versionNonce": random.randint(1, 2147483000), "isDeleted": False,
        "boundElements": [], "updated": now, "link": None, "locked": False,
    }


def build_elements(spec, files):
    out = []
    family = spec.get("font_family", 5)
    for p in spec["elements"]:
        t = p["t"]
        if t in ("card", "rect", "shadow", "hl", "chip"):
            fill = p.get("fill", "transparent")
            stroke = p.get("stroke", INK if t != "shadow" else "transparent")
            sw = p.get("sw", 0 if t in ("shadow", "hl") else 1.2)
            r = p.get("r", 16)
            e = element_base("rectangle", p["x"], p["y"], p["w"], p["h"],
                             fill, stroke, sw, p.get("g"), r > 0)
            out.append(e)
            if t == "chip":
                size = p.get("fs", 12.5)
                out.append(make_text(p["x"] + p.get("pad", 14), p["y"] + size * 0.55,
                                     p["s"], size, p.get("color", INK), p.get("g"), family))
        elif t == "text":
            out.append(make_text(p["x"], p["y"], p["s"], p.get("fs", 16),
                                 p.get("color", INK), p.get("g"), family,
                                 p.get("align", "left")))
        elif t == "line":
            e = element_base("line", p["x"], p["y"], p.get("w", 0), p.get("h", 0),
                             "transparent", p.get("color", INK), p.get("sw", 1.2),
                             p.get("g"), False)
            e["points"] = [[0, 0], [round(p.get("w", 0), 1), round(p.get("h", 0), 1)]]
            e["lastCommittedPoint"] = None
            e["startBinding"] = e["endBinding"] = None
            e["startArrowhead"] = e["endArrowhead"] = None
            out.append(e)
        elif t == "image":
            fid = p["file"]
            f = files.get(fid)
            if not f:
                print(f"  ! image {fid} 缺 dataURL，跳过", file=sys.stderr)
                continue
            e = element_base("image", p["x"], p["y"], p["w"], p["h"],
                             "transparent", "transparent", 0, p.get("g"), False)
            e.update({"fileId": fid, "status": "saved", "scale": [1, 1], "crop": None})
            out.append(e)
    return out


def make_text(x, y, s, fs, color, group, family, align="left"):
    w = max(30, est_w(s, fs) * 1.08 + 6)
    if align == "center":
        x -= est_w(s, fs) / 2
    e = element_base("text", x, y, w, fs * 1.25, "transparent", color, 1, group, False)
    e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": family,
              "textAlign": "left", "verticalAlign": "top", "containerId": None,
              "lineHeight": 1.25, "baseline": round(fs * 0.75), "roundness": None})
    return e


def cmd_build(a):
    spec = load(a.spec)
    files = collect_files([spec.get("files_from"), spec.get("verify_against"), a.files_from])
    els = build_elements(spec, files)
    canvas = spec.get("canvas", {})
    doc = {
        "type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
        "elements": els,
        "appState": {"gridSize": None, "viewBackgroundColor": canvas.get("bg", BG)},
        "files": files,
    }
    json.dump(doc, open(a.out, "w"), ensure_ascii=False, indent=1)
    chars = len(compact("".join(e["text"] for e in els if e["type"] == "text")))
    print(f"wrote {a.out} · {len(els)} elements · {chars} chars")

    if spec.get("verify_against") and not a.no_verify:
        ok = do_verify(spec["verify_against"], a.out)
        if not ok:
            sys.exit(1)
    if a.preview:
        render_preview(a.out, a.preview, a.font)


# ---------------------------------------------------------------- export
def cmd_export(a):
    """把一份 .excalidraw 反导出成 spec.json，方便改坐标/改样式"""
    doc = load(a.file)
    els = doc["elements"]
    W = int(max(e["x"] + e["width"] for e in els) + 80)
    H = int(max(e["y"] + e["height"] for e in els) + 70)
    spec = {
        "canvas": {"w": W, "h": H, "bg": doc.get("appState", {}).get("viewBackgroundColor", BG)},
        "font_family": 5,
        "elements": [],
    }
    for e in els:
        t = e["type"]
        g = e.get("groupIds") or [None]
        grp = g[0] if g else None
        if t == "rectangle":
            spec["elements"].append({
                "t": "card", "x": e["x"], "y": e["y"], "w": e["width"], "h": e["height"],
                "fill": e["backgroundColor"], "stroke": e["strokeColor"],
                "sw": e["strokeWidth"], "r": 16 if e.get("roundness") else 0,
                **({"g": grp} if grp else {}),
            })
        elif t == "text":
            spec["elements"].append({
                "t": "text", "x": e["x"], "y": e["y"], "s": e["text"],
                "fs": e["fontSize"], "color": e["strokeColor"],
                **({"g": grp} if grp else {}),
            })
        elif t == "line":
            spec["elements"].append({
                "t": "line", "x": e["x"], "y": e["y"], "w": e["width"], "h": e["height"],
                "color": e["strokeColor"], "sw": e["strokeWidth"],
                **({"g": grp} if grp else {}),
            })
        elif t == "image":
            spec["elements"].append({
                "t": "image", "x": e["x"], "y": e["y"], "w": e["width"], "h": e["height"],
                "file": e["fileId"],
            })
    json.dump(spec, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"wrote {a.out} · {len(spec['elements'])} elements")


# ---------------------------------------------------------------- verify
def do_verify(src, dst):
    a = compact("".join(e["text"] for e in text_elements(load(src))))
    b = compact("".join(e["text"] for e in text_elements(load(dst))))
    ca, cb = Counter(a), Counter(b)
    missing, extra = ca - cb, cb - ca
    ok = not missing and not extra
    print(f"verify: src {len(a)} chars / dst {len(b)} chars · equal: {ok}")
    if not ok:
        print("  MISSING:", "".join(list(missing.elements())[:80]))
        print("  EXTRA  :", "".join(list(extra.elements())[:80]))
    return ok


def cmd_verify(a):
    if not do_verify(a.src, a.dst):
        sys.exit(1)


# ---------------------------------------------------------------- preview
def render_preview(src, out, font="hand", ss=2):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    doc = load(src)
    els = doc["elements"]
    W = int(max(e["x"] + e["width"] for e in els) + 80)
    H = int(max(e["y"] + e["height"] for e in els) + 70)
    bg = hexrgb(doc.get("appState", {}).get("viewBackgroundColor", BG))
    img = Image.new("RGBA", (W * ss, H * ss), bg + (255,))
    font_path = HAND_FONT if font == "hand" else CLEAN_FONT
    if not os.path.exists(font_path):
        font_path = CLEAN_FONT

    def wob(pts, amp=1.2, seed=0):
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
        return pts + n * (np.interp(xs, np.arange(k), rng.normal(0, 1, k)) * amp)[:, None]

    def rrect(x, y, w, h, r):
        x, y, w, h, r = x * ss, y * ss, w * ss, h * ss, min(r * ss, w / 2, h / 2)
        p = [(x + r, y), (x + w - r, y)]

        def arc(cx, cy, a0, a1, nn=8):
            return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
                    for a in np.linspace(a0, a1, nn)]
        p += arc(x + w - r, y + r, -90, 0) + [(x + w, y + h - r)] + arc(x + w - r, y + h - r, 0, 90)
        p += [(x + r, y + h)] + arc(x + r, y + h - r, 90, 180) + [(x, y + r)] + arc(x + r, y + r, 180, 270)
        p.append(p[0])
        return p

    seed = 1
    for e in els:
        seed += 7
        t = e["type"]
        if t == "rectangle":
            fill = None if e["backgroundColor"] in ("transparent", "") else hexrgb(e["backgroundColor"])
            stroke = None if e["strokeColor"] in ("transparent", "") else hexrgb(e["strokeColor"])
            if e.get("roundness"):
                pts = wob(rrect(e["x"], e["y"], e["width"], e["height"], 16), 1.0, seed)
                if fill:
                    ImageDraw.Draw(img).polygon([tuple(q) for q in pts], fill=fill + (255,))
                if stroke and e["strokeWidth"] > 0:
                    ImageDraw.Draw(img).line([tuple(q) for q in pts], fill=stroke + (255,),
                                             width=max(1, int(e["strokeWidth"] * ss)), joint="curve")
            else:
                d = ImageDraw.Draw(img)
                box = [e["x"] * ss, e["y"] * ss, (e["x"] + e["width"]) * ss, (e["y"] + e["height"]) * ss]
                d.rectangle(box, fill=fill + (255,) if fill else None,
                            outline=stroke + (255,) if stroke else None,
                            width=max(1, int(e["strokeWidth"] * ss)))
        elif t == "line":
            pts = e.get("points", [[0, 0], [e["width"], e["height"]]])
            xs = [(e["x"] + p[0]) * ss for p in pts]
            ys = [(e["y"] + p[1]) * ss for p in pts]
            ImageDraw.Draw(img).line(list(zip(xs, ys)), fill=hexrgb(e["strokeColor"]) + (255,),
                                     width=max(1, int(e["strokeWidth"] * ss)))
        elif t == "text":
            fs = e["fontSize"]
            f = ImageFont.truetype(font_path, int(fs * ss), index=2 if fs >= 18 else 0)
            ImageDraw.Draw(img).text((e["x"] * ss, (e["y"] - fs * 0.06) * ss), e["text"],
                                     font=f, fill=hexrgb(e["strokeColor"]) + (255,))
        elif t == "image":
            f = doc.get("files", {}).get(e["fileId"])
            if not f:
                continue
            raw = base64.b64decode(f["dataURL"].split(",")[1])
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            im = im.resize((int(e["width"] * ss), int(e["height"] * ss)), Image.LANCZOS)
            img.paste(im, (int(e["x"] * ss), int(e["y"] * ss)))

    from PIL import Image as I2
    out_img = img.convert("RGB").resize((W, H), I2.LANCZOS)
    out_img.save(out, quality=95)
    print("preview", out, out_img.size)


def cmd_preview(a):
    render_preview(a.file, a.out, a.font)


# ---------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(prog="xdraw")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("inspect")
    p1.add_argument("file")
    p1.set_defaults(func=cmd_inspect)

    p2 = sub.add_parser("build")
    p2.add_argument("spec")
    p2.add_argument("--out", required=True)
    p2.add_argument("--preview")
    p2.add_argument("--font", default="hand", choices=["hand", "clean"])
    p2.add_argument("--files-from")
    p2.add_argument("--no-verify", action="store_true")
    p2.set_defaults(func=cmd_build)

    p3 = sub.add_parser("preview")
    p3.add_argument("file")
    p3.add_argument("--out", required=True)
    p3.add_argument("--font", default="hand", choices=["hand", "clean"])
    p3.set_defaults(func=cmd_preview)

    p5 = sub.add_parser("export")
    p5.add_argument("file")
    p5.add_argument("--out", required=True)
    p5.set_defaults(func=cmd_export)

    p4 = sub.add_parser("verify")
    p4.add_argument("src")
    p4.add_argument("dst")
    p4.set_defaults(func=cmd_verify)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
