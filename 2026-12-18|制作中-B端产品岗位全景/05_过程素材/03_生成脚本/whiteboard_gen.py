#!/usr/bin/env python3
"""whiteboard_gen.py —— 代码生成线稿/白板动画视频

纯代码管线：PIL 逐帧绘制手绘线条（抖动 + 笔迹推进 + 笔尖光点），
PIL 预渲染手写体文字（逐字抖动/旋转），按时间轴揭示，
rawvideo 管道喂 ffmpeg 出 H.264 MP4。

不依赖任何绘图软件、不依赖 Remotion。

用法：
  python3 whiteboard_gen.py --out out.mp4 [--fps 60] [--w 1920] [--h 1080]
  python3 whiteboard_gen.py --out out.mp4 --poster poster.png
  python3 whiteboard_gen.py --out v9x16.mp4 --w 1080 --h 1920 --layout vertical
"""
import argparse
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PAPER = (250, 249, 245)
INK = (26, 25, 24)
FONT_CANDIDATES = [
    "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc",
    "/System/Library/Fonts/Supplemental/Hannotate.ttc",
]


def find_font():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p, 0
    for p in ["/Library/Fonts/Arial Unicode.ttf"]:
        if os.path.exists(p):
            return p, 0
    raise SystemExit("找不到手写字体，请用 --font 指定 .ttf/.ttc 路径")


# ---------------------------------------------------------------- 手绘线条

def densify(pts, step=2.5):
    pts = np.asarray(pts, dtype=float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.linalg.norm(b - a) / step))
        for t in np.linspace(0, 1, n, endpoint=False)[1:]:
            out.append(a + (b - a) * t)
        out.append(b)
    return np.asarray(out)


def wobble(dense, amp=1.0, seed=0, smooth=27):
    """沿法线方向做低频抖动，模拟手绘不稳定。"""
    rng = np.random.default_rng(seed)
    if len(dense) < 4:
        return dense
    d = np.gradient(dense, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], axis=1)
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = nrm / np.maximum(ln, 1e-9)
    raw = rng.normal(0, 1, len(dense))
    k = np.ones(smooth) / smooth
    sm = np.convolve(raw, k, mode="same")
    m = np.abs(sm).max()
    if m < 1e-9:
        return dense
    return dense + nrm * (sm / m * amp)[:, None]


def make_stroke(pts, amp=1.0, seed=0, step=2.5):
    dp = densify(pts, step)
    dp = wobble(dp, amp=amp, seed=seed)
    seg = np.linalg.norm(np.diff(dp, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    return {"dense": dp, "cum": cum, "len": float(cum[-1])}


def _arc(cx, cy, r, a0, a1, step=6):
    out = []
    for deg in range(a0, a1 + step, step):
        a = math.radians(deg)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def rrect_path(x0, y0, x1, y1, r):
    """顺时针一圈：上边 → 右上弧 → 右边 → 右下弧 → 下边 → 左下弧 → 左边 → 左上弧（收口不画斜线）"""
    pts = [(x0 + r, y0), (x1 - r, y0)]
    pts += _arc(x1 - r, y0 + r, r, -90, 0)
    pts += [(x1, y1 - r)]
    pts += _arc(x1 - r, y1 - r, r, 0, 90)
    pts += [(x0 + r, y1)]
    pts += _arc(x0 + r, y1 - r, r, 90, 180)
    pts += [(x0, y0 + r)]
    pts += _arc(x0 + r, y0 + r, r, 180, 272)
    return pts


def sample(stroke, p):
    """返回 (已画折线, 笔尖点)"""
    p = max(0.0, min(1.0, p))
    target = p * stroke["len"]
    i = int(np.searchsorted(stroke["cum"], target, side="right"))
    i = max(1, min(i, len(stroke["dense"]) - 1))
    a, b = stroke["dense"][i - 1], stroke["dense"][i]
    seg = stroke["cum"][i] - stroke["cum"][i - 1]
    f = 0.0 if seg <= 1e-9 else (target - stroke["cum"][i - 1]) / seg
    tip = a + (b - a) * f
    return stroke["dense"][:i], tuple(tip)


# ---------------------------------------------------------------- 手写文字

def render_text(text, font, rng, jitter=True):
    """每字独立抖动/旋转后拼成一条 RGBA 长图。"""
    pads = 14
    widths = [font.getlength(c) for c in text]
    total = int(sum(widths)) + pads * 2
    h = int(font.size * 1.9)
    img = Image.new("RGBA", (total, h), (0, 0, 0, 0))
    x = pads
    for c, w in zip(text, widths):
        if jitter:
            dy = rng.uniform(-1.6, 1.6)
            ang = rng.uniform(-1.6, 1.6)
        else:
            dy, ang = 0.0, 0.0
        cw = max(8, int(w) + 12)
        ch = h
        cell = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(cell).text((6, ch * 0.28 + dy), c, font=font, fill=INK + (255,))
        if ang:
            cell = cell.rotate(ang, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(cell, (int(x) - 6, 0))
        x += w
    bb = img.getbbox()
    if bb:
        img = img.crop((0, max(0, bb[1] - 5), total, min(h, bb[3] + 5)))
    bounds = [0.0]
    acc = 0.0
    for w in widths:
        acc += w
        bounds.append(min(acc + pads, img.width))
    return img, bounds


# ---------------------------------------------------------------- 场景

def build_scene(layout="horizontal"):
    """返回 (w, h, strokes, texts)。坐标按 1920x1080 设计，vertical 侧重排。"""
    W, H = (1080, 1920) if layout == "vertical" else (1920, 1080)
    strokes, texts = [], []
    if layout == "vertical":
        # 竖版：单列四段，等间距节奏，字号放大
        M, x0, x1 = 46, 100, W - 60
        strokes.append(("frame", rrect_path(M, M, x1, H - M, 26), 1.0))
        texts.append(("市场序列", 540, 140, 66, "center"))
        quad = [
            ("销售(客户关系)", ["KA、BD、SEO", "电销、售后、渠道", "客户成功、客服、顾问"], 300),
            ("售前(技术方案)", ["售前     解决方案", "售前产品     方案"], 707),
            ("市场(品牌、投放)", ["品牌经理  渠道  投放", "GTM  公关"], 1114),
            ("运营(合同、销售)", ["媒体运营  产品运营  销售运营"], 1521),
        ]
        for title, lines, y in quad:
            texts.append((title, x0, y, 52, "left"))
            strokes.append(("ul_" + title, [(x0, y + 64), (x0 + 52 * len(title) * 0.95, y + 64)], 1.0))
            for k, ln in enumerate(lines):
                texts.append((ln, x0, y + 84 + k * 54, 42, "left"))
        return W, H, strokes, texts

    # 横版（对齐手绘图布局）
    strokes.append(("frame", rrect_path(70, 70, 1850, 1010, 30), 1.2))
    texts.append(("市场序列", 960, 150, 70, "center"))

    def q(header, hy, hx, cells):
        texts.append((header, hx, hy, 54, "left"))
        strokes.append(("ul_" + header, [(hx, hy + 67), (hx + 54 * len(header) * 0.95, hy + 67)], 1.0))
        for txt, tx, ty, size in cells:
            texts.append((txt, tx, ty, size, "left"))

    q("销售(客户关系)", 292, 250, [
        ("KA、BD、SEO(网络营销)", 250, 430, 44),
        ("电销、售后、渠道销售", 250, 505, 44),
        ("客户成功、客服、顾问", 250, 580, 44),
    ])
    q("售前(技术方案)", 292, 1060, [
        ("售前", 1080, 430, 44), ("解决方案", 1330, 430, 44),
        ("售前产品", 1080, 505, 44), ("方案", 1330, 505, 44),
    ])
    q("市场(品牌、投放、策展)", 700, 250, [
        ("品牌经理", 250, 838, 44), ("渠道", 500, 838, 44), ("投放", 650, 838, 44),
        ("GTM", 250, 913, 44), ("公关", 430, 913, 44),
    ])
    q("运营(合同、销售管理)", 700, 1060, [
        ("媒体运营", 1080, 838, 44), ("产品运营", 1290, 838, 44), ("销售运营", 1500, 838, 44),
    ])
    return W, H, strokes, texts


# ---------------------------------------------------------------- 时间轴

def build_timeline(n_strokes, n_texts):
    """返回 strokes[i]=(t0,t1), texts[i]=(t0,t1)，整体节奏按象限顺序推进。"""
    st, tx = {}, {}
    t = 0.0
    st["frame"] = (0.0, 1.4)
    t = 1.35
    tx[0] = (t, t + 0.85)          # 标题
    t = 2.35
    seq = []
    # 每个象限：(header 索引, underline 索引, 词条索引列表) 按插入顺序推出
    return st, tx, t


def schedule(strokes, texts):
    """按语义顺序排期：框 → 标题 → 四个象限依次（标题/下划线/词条）。"""
    st, tx = {}, {}
    st[0] = (0.0, 1.5)            # frame
    tx[0] = (1.5, 2.4)            # 主标题
    cursors = [1, 2]              # strokes, texts 下一个待排
    t = 2.5
    # 手写：抬起笔的间隔
    def place_stroke(idx, dur, gap=0.12):
        nonlocal t
        st[idx] = (t, t + dur)
        t += dur + gap

    def place_text(idx, dur, gap=0.12):
        nonlocal t
        tx[idx] = (t, t + dur)
        t += dur + gap

    # 词条按 0.26s/条，标题 0.7s，下划线 0.26s
    # 象限1：1 header + 1 ul + 3 行
    place_text(1, 0.70); place_stroke(1, 0.26)
    place_text(2, 0.55); place_text(3, 0.55); place_text(4, 0.55)
    t += 0.25
    # 象限2：header 5, ul 2, 4 词条 6-9
    place_text(5, 0.70); place_stroke(2, 0.26)
    for i in range(6, 10):
        place_text(i, 0.26)
    t += 0.25
    # 象限3：header 10, ul 3, 5 词条 11-15
    place_text(10, 0.85); place_stroke(3, 0.30)
    for i in range(11, 16):
        place_text(i, 0.24)
    t += 0.25
    # 象限4：header 16, ul 4, 3 词条 17-19
    place_text(16, 0.70); place_stroke(4, 0.26)
    for i in range(17, 20):
        place_text(i, 0.24)
    return st, tx, t


# ---------------------------------------------------------------- 渲染

def draw_frame(t, W, H, strokes, texts, strokes_s, texts_s, font, line_px, pen_r):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    pen = None
    for i, (name, pts, amp) in enumerate(strokes):
        t0, t1 = strokes_s[i]
        if t < t0:
            continue
        p = 1.0 if t >= t1 else (t - t0) / max(t1 - t0, 1e-6)
        stroke = stroke_cache[i]
        poly, tip = sample(stroke, p)
        if len(poly) >= 2:
            d.line([tuple(q) for q in poly], fill=INK, width=line_px, joint="curve")
        if p < 1.0:
            pen = tip
    for i, (txt, x, y, size, anchor) in enumerate(texts):
        if i not in texts_s:
            continue
        t0, t1 = texts_s[i]
        if t < t0:
            continue
        timg, bounds = text_cache[i]
        tw = timg.width
        p = 1.0 if t >= t1 else (t - t0) / max(t1 - t0, 1e-6)
        n = int(p * (len(bounds) - 1))
        reveal = int(bounds[min(n, len(bounds) - 1)])
        if reveal <= 0:
            continue
        ox = x - (tw / 2 if anchor == "center" else 0) - 0
        patch = timg.crop((0, 0, reveal, timg.height))
        img.paste(patch, (int(ox), int(y)), patch)
        if p < 1.0:
            pen = (ox + reveal, y + timg.height * 0.55)
    if pen is not None:
        d.ellipse([pen[0] - pen_r, pen[1] - pen_r, pen[0] + pen_r, pen[1] + pen_r], fill=INK)
    return img


stroke_cache = []
text_cache = []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out.mp4")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--w", type=int, default=0)
    ap.add_argument("--h", type=int, default=0)
    ap.add_argument("--layout", default="horizontal", choices=["horizontal", "vertical"])
    ap.add_argument("--poster", default="")
    ap.add_argument("--font")
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()

    font_path, idx = find_font() if not a.font else (a.font, 0)
    W, H, strokes, texts = build_scene(a.layout)
    if a.w and a.h:
        sx, sy = a.w / W, a.h / H
        W, H = a.w, a.h
        strokes = [(n, [(x * sx, y * sy) for x, y in pts], amp) for n, pts, amp in strokes]
        texts = [(t, x * sx, y * sy, s * min(sx, sy), an) for t, x, y, s, an in texts]

    scale = min(W / 1920, H / 1080) if a.layout == "horizontal" else None
    line_px = max(2, int(round(5 * (W / 1920))))
    pen_r = max(3, int(round(6 * (W / 1920))))

    rng = np.random.default_rng(7)
    for i, (name, pts, amp) in enumerate(strokes):
        stroke_cache.append(make_stroke(pts, amp=amp * (W / 1920), seed=i + 11))
    for i, (txt, x, y, size, anchor) in enumerate(texts):
        f = ImageFont.truetype(font_path, int(size), index=idx)
        text_cache.append(render_text(txt, f, rng))

    strokes_s, texts_s, end_t = schedule(strokes, texts)
    total = end_t + 2.0
    nframes = int(total * a.fps)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    poster_frame = None
    for n in range(nframes):
        t = n / a.fps
        img = draw_frame(t, W, H, strokes, texts, strokes_s, texts_s, None, line_px, pen_r)
        proc.stdin.write(img.tobytes())
        if a.poster and poster_frame is None and t >= end_t - 0.05:
            poster_frame = img
    proc.stdin.close()
    proc.wait()
    if a.poster and poster_frame:
        poster_frame.save(a.poster)
    print(f"OK {a.out}  {W}x{H} {a.fps}fps {total:.2f}s {nframes}f")


if __name__ == "__main__":
    main()
