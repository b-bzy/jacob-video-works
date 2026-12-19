#!/usr/bin/env python3
"""draft2board.py —— 底稿 → 成品关系图（单文件渲染器，不依赖付费模型）

    python3 draft2board.py spec.json --ratio 16x9 --out out.png

结构由代码保证（框、线、箭头、文字位置 100% 可控），质感由手工模拟
（纸纹、墨迹抖动、荧光笔、贴纸色板）。一份 spec 出 16:9 / 9:16 / 4:3。

kind: grid（表格/四象限）| chain（链状流程）| list（并列清单）
"""
import argparse
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_PATH = "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/8dc7805506cc9f233dcc19aabf593196842a47ae.asset/AssetData/Hannotate.ttc"
INK = (38, 30, 23)
PAPER = (250, 246, 236)
GREY = (104, 95, 83)
SCALE = 2

TINTS = {
    "terracotta": (196, 100, 63),
    "ochre": (201, 152, 60),
    "sage": (110, 139, 106),
    "blue": (94, 124, 147),
    "plum": (146, 104, 122),
    "grey": (120, 112, 100),
}


# ---------------------------------------------------------------- 笔触
def densify(pts, step=3.0):
    pts = np.asarray(pts, dtype=float)
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.linalg.norm(b - a) / step))
        for t in np.linspace(0, 1, n, endpoint=False)[1:]:
            out.append(a + (b - a) * t)
        out.append(b)
    return np.asarray(out)


def wobble(dense, amp=1.0, seed=0, smooth=31):
    if len(dense) < 4:
        return dense
    rng = np.random.default_rng(seed)
    d = np.gradient(dense, axis=0)
    norm = np.stack([-d[:, 1], d[:, 0]], axis=1)
    ln = np.linalg.norm(norm, axis=1)
    ln[ln < 1e-6] = 1.0
    norm /= ln[:, None]
    k = max(3, int(len(dense) / smooth))
    noise = rng.normal(0, 1, k + 2)
    xs = np.linspace(0, k - 1, len(dense))
    base = np.interp(xs, np.arange(k), noise[:k])
    base += 0.35 * np.interp(xs, np.arange(k + 1), noise[: k + 1])
    return dense + norm * (base * amp)[:, None]


def line1x(layer, pts, width=2.0, color=INK, amp=1.2, seed=0, alpha=255, smooth=31):
    """在 1x 坐标系里画一条带抖动的线（内部自动 ×SCALE）。"""
    dense = wobble(densify(np.array(pts) * SCALE, step=5.0), amp=amp * SCALE,
                   seed=seed, smooth=smooth)
    ImageDraw.Draw(layer).line([tuple(p) for p in dense], fill=color + (alpha,),
                               width=max(1, int(round(width * SCALE))), joint="curve")
    return dense


def rrect_pts(x0, y0, x1, y1, r):
    def arc(cx, cy, rr, a0, a1, n=10):
        return [(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))
                for a in np.linspace(a0, a1, n)]
    pts = [(x0 + r, y0), (x1 - r, y0)]
    pts += arc(x1 - r, y0 + r, r, -90, 0)
    pts += [(x1, y1 - r)]
    pts += arc(x1 - r, y1 - r, r, 0, 90)
    pts += [(x0 + r, y1)]
    pts += arc(x0 + r, y1 - r, r, 90, 180)
    pts += [(x0, y0 + r)]
    pts += arc(x0 + r, y0 + r, r, 180, 272)
    pts.append(pts[0])
    return pts


def bezier(p0, p1, p2, n=30):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)


# ---------------------------------------------------------------- 字
_fonts = {}


def font(size_px, bold=True):
    key = (int(round(size_px)), bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT_PATH, key[0], index=2 if bold else 0)
    return _fonts[key]


def text_block(text, size, fill, bold=True, jitter=1.0, seed=0):
    """逐字轻微抖动的手写文字块（size 为 1x 字号）。"""
    rng = random.Random(seed)
    px = size * SCALE
    f = font(px, bold)
    total = int(sum(f.getlength(c) for c in text)) + 40 * SCALE
    h = int(size * 1.75 * SCALE) + 16 * SCALE
    img = Image.new("RGBA", (total, h), (0, 0, 0, 0))
    x = 20 * SCALE
    for c in text:
        w = f.getlength(c)
        if c.strip():
            dy = rng.uniform(-1.4, 1.4) * jitter * SCALE / 2
            ang = rng.uniform(-1.4, 1.4) * jitter
            cw = max(10, int(w) + 16 * SCALE)
            cell = Image.new("RGBA", (cw, h), (0, 0, 0, 0))
            ImageDraw.Draw(cell).text((8 * SCALE, h * 0.22 + dy), c, font=f, fill=fill + (255,))
            if abs(ang) > 0.05:
                cell = cell.rotate(ang, resample=Image.BICUBIC, expand=False)
            img.alpha_composite(cell, (int(x) - 8 * SCALE, 0))
        x += w
    bb = img.getbbox()
    if bb:
        img = img.crop((0, max(0, bb[1] - 4 * SCALE), img.width, min(h, bb[3] + 6 * SCALE)))
    return img


def tw(text, size):
    return font(size * SCALE, True).getlength(text) / SCALE


def paste_text(base, x, y, text, size, fill=INK, bold=True, align="left", jitter=1.0, seed=0):
    img = text_block(text, size, fill, bold=bold, jitter=jitter, seed=seed)
    if align == "center":
        x -= img.width / (2 * SCALE)
    elif align == "right":
        x -= img.width / SCALE
    base.alpha_composite(img, (int(x * SCALE), int(y * SCALE)))
    return img.width / SCALE


# ---------------------------------------------------------------- 纸
def paper_bg(w, h, seed=7):
    rng = np.random.default_rng(seed)
    arr = np.ones((h // 10 + 2, w // 10 + 2), dtype=np.float32)
    mot = Image.fromarray(((rng.normal(0, 1, arr.shape) * 26) + 128).astype(np.uint8))
    mot = mot.resize((w, h), Image.BICUBIC)
    m = np.array(mot).astype(np.float32) / 128.0 - 1.0

    base = np.zeros((h, w, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = PAPER
    base += m[..., None] * 5.0
    base += rng.normal(0, 2.4, (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    vig = np.clip(1.0 - 0.06 * np.maximum(0, d - 0.55) ** 1.5, 0, 1)
    base = base * vig[..., None] + np.array(PAPER) * (1 - vig[..., None]) * 0.4
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def highlighter(layer, x0, x1, y, h, color, alpha=62, seed=0):
    x0, x1, y, h = (v * SCALE for v in (x0, x1, y, h))
    top = wobble(densify([(x0 + 14, y), (x1 - 10, y)], 6), amp=2.2, seed=seed)
    bot = wobble(densify([(x0, y + h), (x1 - 4, y + h)], 6), amp=2.2, seed=seed + 1)
    poly = [tuple(p) for p in top] + [tuple(p) for p in bot[::-1]]
    hl = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).polygon(poly, fill=color + (alpha,))
    hl = hl.filter(ImageFilter.GaussianBlur(1.4 * SCALE))
    layer.alpha_composite(hl)


def draw_card(base, x, y, w, h, tint, seed, rot=0.0, num=None):
    cw, ch = int(w * SCALE), int(h * SCALE)
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=18 * SCALE, fill=(253, 250, 241, 232))
    # 左侧色条
    d.rounded_rectangle([10 * SCALE, 11 * SCALE, 23 * SCALE, ch - 11 * SCALE],
                        radius=6 * SCALE, fill=tint + (215,))
    # 墨线框
    line1x(card, rrect_pts(4, 4, w - 4, h - 4, 15), width=2.4, amp=1.2, seed=seed)
    # 角标
    if num:
        r = 15
        d.ellipse([(w - 20 - 2 * r) * SCALE, 12 * SCALE, (w - 20) * SCALE, (12 + 2 * r) * SCALE],
                  fill=tint + (238,))
        f = font((r * 1.05) * SCALE, True)
        label = str(num)
        d.text(((w - 20 - r) * SCALE - f.getlength(label) / 2, 12 * SCALE + r * SCALE * 0.42),
               label, font=f, fill=(255, 255, 255, 255))
    if abs(rot) > 0.05:
        card = card.rotate(rot, resample=Image.BICUBIC, expand=False, center=(cw / 2, ch / 2))
    base.alpha_composite(card, (int(x * SCALE), int(y * SCALE)))


def chip(layer, x, y, text, size, tint, seed):
    """词条胶囊，返回 (w, h) 1x。"""
    f = font(size * SCALE, False)
    tw_ = f.getlength(text) / SCALE
    pad_x, pad_y = 15, 7
    w, h = tw_ + pad_x * 2, size * 1.46 + pad_y * 2
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE],
                        radius=h / 2 * SCALE, fill=(255, 252, 246, 255))
    line1x(layer, rrect_pts(x + 1.5, y + 1.5, x + w - 1.5, y + h - 1.5, h / 2 - 1.5),
           width=1.5, color=tint, amp=0.7, seed=seed, alpha=215, smooth=16)
    d.text((x * SCALE + pad_x * SCALE, (y + pad_y - 1) * SCALE), text,
           font=font(size * SCALE, False), fill=INK + (255,))
    return w, h


# ---------------------------------------------------------------- 版式
def render_grid(spec, base, unit, seed=1):
    W, H = base.size[0] // SCALE, base.size[1] // SCALE
    M = 0.055 * W
    title_y = 0.115 * H
    tsize = 58 * unit
    tw_ = tw(spec["title"], tsize)
    if spec.get("accent", True):
        highlighter(base, W / 2 - tw_ / 2 - 22, W / 2 + tw_ / 2 + 26,
                    title_y + tsize * 0.56, tsize * 0.40,
                    TINTS[spec.get("tint", "ochre")], alpha=88, seed=seed + 9)
    paste_text(base, W / 2, title_y, spec["title"], size=tsize, align="center", seed=seed)
    if spec.get("subtitle"):
        paste_text(base, W / 2, title_y + 72 * unit, spec["subtitle"], size=20 * unit,
                   fill=GREY, bold=False, align="center", jitter=0.7, seed=seed + 1)

    cells = spec["cells"]
    vertical = H > W
    us = unit * (1.16 if vertical else 1.0)   # 竖版字号放大
    top = 0.235 * H if vertical else 0.315 * H
    narrow = (not vertical) and W / H < 1.6
    bottom = 0.73 * H if vertical else (0.74 * H if narrow else 0.695 * H)
    gap = 0.017 * W if vertical else 0.024 * W
    cols, rows = (1, len(cells)) if vertical else (2, 2)
    cw = (W - 2 * M - gap * (cols - 1)) / cols
    chh = (bottom - top - gap * (rows - 1)) / rows

    for i, c in enumerate(cells):
        col, row = (0, i) if vertical else (i % 2, i // 2)
        cx = M + col * (cw + gap)
        cy = top + row * (chh + gap)
        tint = TINTS[c.get("tint", "grey")]
        draw_card(base, cx, cy, cw, chh, tint, seed=seed + 10 * i,
                  num=i + 1, rot=(-0.3 if i % 2 == 0 else 0.28))

        pad = 30
        ty = cy + 22
        if c.get("big"):
            bsize = 50 * us
            head_w = tw(c["big"], bsize)
            paste_text(base, cx + pad, ty - 4 * us, c["big"], size=bsize, seed=seed + i)
            if c.get("tag"):
                paste_text(base, cx + pad + head_w + 14, ty + 26 * us, c["tag"],
                           size=16 * us, fill=GREY, bold=False, jitter=0.5, seed=seed + 40 + i)
            chip_y_off = 74 * us
        else:
            paste_text(base, cx + pad, ty, c["head"], size=29 * us, seed=seed + i)
            if c.get("tag"):
                paste_text(base, cx + pad + tw(c["head"], 29 * us) + 12, ty + 12 * us,
                           c["tag"], size=15 * us, fill=GREY, bold=False, jitter=0.5,
                           seed=seed + 40 + i)
            line1x(base, [(cx + pad, ty + 42 * us),
                          (cx + pad + tw(c["head"], 29 * us) + 6, ty + 42 * us)],
                   width=2.0, color=tint, amp=0.9, seed=seed + 60 + i)
            chip_y_off = 56 * us

        x = cx + pad
        y = ty + chip_y_off
        row_h = 0
        for j, item in enumerate(c["items"]):
            w_, h_ = chip(base, x, y, item, 16 * us, tint, seed + 100 + i * 25 + j)
            row_h = max(row_h, h_)
            x += w_ + 9 * us
            if x + 55 * us > cx + cw - pad:
                x = cx + pad
                y += row_h + 8 * us
                row_h = 0
        if c.get("note") and y + row_h < cy + chh - 44 * us:
            paste_text(base, cx + pad, cy + chh - 38 * us, c["note"], size=14.5 * us,
                       fill=(125, 114, 100), bold=False, jitter=0.6, seed=seed + 300 + i)

    if spec.get("takeaway"):
        takeaway(base, M + 20, (0.757 if vertical else (0.762 if narrow else 0.725)) * H,
                 W - 2 * M - 90,
                 (0.062 if vertical else 0.094) * H,
                 spec["takeaway"], TINTS[spec.get("tint", "ochre")], unit, seed + 1200)

    if spec.get("footer"):
        paste_text(base, M, 0.915 * H, spec["footer"], size=19.5 * unit, fill=(78, 69, 58),
                   bold=False, jitter=0.6, seed=seed + 777)


def render_chain(spec, base, unit, seed=1):
    W, H = base.size[0] // SCALE, base.size[1] // SCALE
    M = 0.065 * W
    vertical = H > W
    paste_text(base, M, 0.115 * H, spec["title"], size=46 * unit, seed=seed)
    if spec.get("subtitle"):
        paste_text(base, M + 4, 0.115 * H + 64 * unit, spec["subtitle"], size=18 * unit,
                   fill=GREY, bold=False, jitter=0.6, seed=seed + 1)

    steps = spec["steps"]
    n = len(steps)
    tint = TINTS[spec.get("tint", "sage")]
    gapx = 54 * unit
    bh = 190 * unit if not vertical else 124 * unit

    if vertical:
        left, right = M, W - M
        step_gap = 24 * unit
        bw = right - left
        top = 0.245 * H
    else:
        left, right = M, W - M
        bw = (right - left - (n - 1) * gapx) / n
        top = 0.385 * H

    for i, s in enumerate(steps):
        bx = left if vertical else left + i * (bw + gapx)
        by = top + i * (bh + 24 * unit) if vertical else top
        draw_card(base, bx, by, bw, bh, tint, seed=seed + 7 * i,
                  rot=(-0.35 if i % 2 == 0 else 0.3), num=i + 1)
        paste_text(base, bx + bw / 2, by + (20 if not vertical else 14) * unit, s["label"],
                   size=(26 if not vertical else 24) * unit, align="center", seed=seed + i)
        sub = s.get("sub", [])
        sub = sub if isinstance(sub, list) else [sub]
        for k, ln in enumerate(sub):
            paste_text(base, bx + bw / 2, by + (64 if not vertical else 44) * unit + k * 22 * unit, ln,
                       size=(14.5 if not vertical else 13) * unit, align="center", bold=False,
                       fill=(92, 84, 73),
                       jitter=0.55, seed=seed + 30 + i * 5 + k)
        if s.get("out"):
            line1x(base, [(bx + 22, by + bh - (60 if not vertical else 40) * unit),
                          (bx + bw - 22, by + bh - (60 if not vertical else 40) * unit)],
                   width=1.2, color=tint, amp=0.6, seed=seed + 400 + i, alpha=150)
            paste_text(base, bx + bw / 2, by + bh - (47 if not vertical else 26) * unit,
                       s["out"], size=(13 if not vertical else 11.5) * unit,
                       align="center", bold=False, fill=tint, jitter=0.4, seed=seed + 500 + i)

        if i < n - 1:
            if vertical:
                p0 = (bx + bw / 2, by + bh + 4)
                p2 = (bx + bw / 2, by + bh + 19 * unit)
                p1 = (bx + bw / 2 + 9, (p0[1] + p2[1]) / 2)
            else:
                p0 = (bx + bw + 4, by + bh / 2)
                p2 = (bx + bw + gapx - 6, by + bh / 2)
                p1 = ((p0[0] + p2[0]) / 2, by + bh / 2 - 7)
            line1x(base, bezier(p0, p1, p2, 26), width=2.4, amp=0.7, seed=seed + 200 + i, smooth=14)
            ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
            L, Wd = 12, 7.5
            b1 = (p2[0] - L * math.cos(ang) + Wd * math.sin(ang),
                  p2[1] - L * math.sin(ang) - Wd * math.cos(ang))
            b2 = (p2[0] - L * math.cos(ang) - Wd * math.sin(ang),
                  p2[1] - L * math.sin(ang) + Wd * math.cos(ang))
            ImageDraw.Draw(base).polygon([tuple(np.array(p) * SCALE) for p in (p2, b1, b2)],
                                         fill=INK + (255,))

    if spec.get("takeaway"):
        takeaway(base, M + 20, 0.715 * H, W - 2 * M - 90, 0.094 * H,
                 spec["takeaway"], tint, unit, seed + 1200)

    if spec.get("footer"):
        paste_text(base, M, 0.915 * H, spec["footer"], size=19.5 * unit, fill=(78, 69, 58),
                   bold=False, jitter=0.6, seed=seed + 999)


def render_list(spec, base, unit, seed=1):
    W, H = base.size[0] // SCALE, base.size[1] // SCALE
    M = 0.07 * W
    paste_text(base, M, 0.14 * H, spec["title"], size=44 * unit, seed=seed)
    items = spec["items"]
    tint = TINTS[spec.get("tint", "blue")]
    y = 0.34 * H
    for i, it in enumerate(items):
        d = ImageDraw.Draw(base)
        r = 7 * unit
        d.ellipse([(M + 4) * SCALE, (y + 10 * unit) * SCALE,
                   (M + 4 + 2 * r) * SCALE, (y + 10 * unit + 2 * r) * SCALE], fill=tint + (235,))
        paste_text(base, M + 4 + 3.4 * r, y, it, size=23 * unit, seed=seed + i)
        y += 58 * unit
    if spec.get("footer"):
        paste_text(base, M, 0.9 * H, spec["footer"], size=19 * unit, fill=(78, 69, 58),
                   bold=False, jitter=0.6, seed=seed + 99)


def takeaway(base, x, y, w, h, text, tint, unit, seed):
    """底部“结论便签”：手绘圆角框 + 淡色铺底 + 一点胶带，微微歪。"""
    tsize = 19 * unit
    need = tw(text, tsize) + 96 * unit
    w = min(w, max(need, 470 * unit))
    PAD = 26
    lw, lh = int(w * SCALE + 2 * PAD * SCALE), int(h * SCALE + 2 * PAD * SCALE)
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([PAD * SCALE, PAD * SCALE, (PAD + w) * SCALE, (PAD + h) * SCALE],
                        radius=(h / 2) * SCALE, fill=tint + (48,))
    line1x(layer, rrect_pts(PAD, PAD, PAD + w, PAD + h, h / 2), width=2.2, color=tint,
           amp=1.3, seed=seed, alpha=242)
    layer = layer.rotate(-1.2, resample=Image.BICUBIC, expand=False, center=(lw / 2, lh / 2))
    base.alpha_composite(layer, (int((x - PAD) * SCALE), int((y - PAD) * SCALE)))
    paste_text(base, x + w / 2, y + h / 2 - tsize * 0.66, text, size=tsize,
               fill=(52, 44, 36), align="center", jitter=0.6, seed=seed + 4)


# ---------------------------------------------------------------- 条形对比
def render_bars(spec, base, unit, seed=1):
    W, H = base.size[0] // SCALE, base.size[1] // SCALE
    M = 0.065 * W
    vertical = H > W
    paste_text(base, M, 0.105 * H, spec["title"], size=(40 if vertical else 44) * unit, seed=seed)
    if spec.get("subtitle"):
        paste_text(base, M + 4, 0.105 * H + 62 * unit, spec["subtitle"], size=18 * unit,
                   fill=GREY, bold=False, jitter=0.6, seed=seed + 1)

    rows = spec["rows"]
    n = len(rows)
    mx = spec.get("max", 100)
    suffix = spec.get("unit", "")
    tint = TINTS[spec.get("tint", "blue")]
    top = 0.27 * H if not vertical else 0.24 * H
    bottom = 0.855 * H
    step = (bottom - top) / n

    for i, r in enumerate(rows):
        cy = top + i * step
        val = r["value"]
        frac = max(0.004, min(1.0, val / mx))
        color = TINTS[r["tint"]] if r.get("tint") else tint
        if vertical:
            paste_text(base, M + 6, cy + 8 * unit, r["label"], size=19 * unit, seed=seed + i)
            paste_text(base, W - M - 6, cy + 8 * unit, f'{val:g}{suffix}', size=19 * unit,
                       align="right", seed=seed + 50 + i)
            tx0, tx1 = M + 6, W - M - 6
            ty = cy + 52 * unit
            th = 28 * unit
        else:
            tx0, tx1 = 0.44 * W, W - M - 96 * unit
            ty = cy + step * 0.44
            th = 30 * unit
            paste_text(base, M + 8, ty - 2 * unit, r["label"], size=19 * unit, seed=seed + i)
            paste_text(base, tx1 + 18 * unit, ty - 2 * unit, f'{val:g}{suffix}', size=19 * unit,
                       seed=seed + 50 + i)

        # 轨道 + 填充（画在透明层再合成，alpha 才会真的半透明）
        fx1 = tx0 + (tx1 - tx0) * frac
        bar = Image.new("RGBA", base.size, (0, 0, 0, 0))
        db = ImageDraw.Draw(bar)
        db.rounded_rectangle([tx0 * SCALE, ty * SCALE, tx1 * SCALE, (ty + th) * SCALE],
                             radius=(th / 2) * SCALE, fill=color + (52,))
        if val > 0:
            db.rounded_rectangle([tx0 * SCALE, ty * SCALE, fx1 * SCALE, (ty + th) * SCALE],
                                 radius=(th / 2) * SCALE, fill=color + (232,))
        # 笔触高光
        hl = Image.new("RGBA", base.size, (0, 0, 0, 0))
        if val > 0 and fx1 - tx0 > 40:
            ImageDraw.Draw(hl).rectangle([(tx0 + 6) * SCALE, (ty + th * 0.26) * SCALE,
                                          max(tx0 + 6, fx1 - 6) * SCALE, (ty + th * 0.44) * SCALE],
                                         fill=(255, 255, 255, 70))
        bar = Image.alpha_composite(bar, hl)
        base.alpha_composite(bar)
        line1x(base, rrect_pts(tx0 + 1, ty + 1, tx1 - 1, ty + th - 1, th / 2 - 1),
               width=1.6, color=color, amp=0.7, seed=seed + 90 + i, alpha=255, smooth=18)

    if spec.get("takeaway"):
        takeaway(base, M + 20, 0.885 * H if not vertical else 0.905 * H, W - 2 * M - 90,
                 0.075 * H, spec["takeaway"], tint, unit, seed + 1200)


# ---------------------------------------------------------------- 问题 → 动作
def wrap_text(text, size, max_w):
    lines, cur = [], ""
    for ch in text:
        if tw(cur + ch, size) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def render_pair(spec, base, unit, seed=1):
    W, H = base.size[0] // SCALE, base.size[1] // SCALE
    M = 0.065 * W
    vertical = H > W
    tint = TINTS[spec.get("tint", "plum")]
    paste_text(base, M, 0.10 * H, spec["title"], size=42 * unit, seed=seed)
    if spec.get("subtitle"):
        paste_text(base, M + 4, 0.10 * H + 62 * unit, spec["subtitle"], size=18 * unit,
                   fill=GREY, bold=False, jitter=0.6, seed=seed + 1)

    rows = spec["rows"]
    n = len(rows)
    top = 0.27 * H if vertical else 0.315 * H
    bottom = 0.755 * H
    step = (bottom - top) / n
    col = 0.40 * W if not vertical else W
    if spec.get("headers") and not vertical:
        paste_text(base, M + 8, 0.255 * H, spec["headers"][0], size=16 * unit, fill=tint,
                   bold=True, jitter=0.3, seed=seed + 3)
        paste_text(base, col + 2, 0.255 * H, spec["headers"][1], size=16 * unit, fill=tint,
                   bold=True, jitter=0.3, seed=seed + 4)

    for i, r in enumerate(rows):
        cy = top + i * step
        if vertical:
            ch_ = 168 * unit
            draw_card(base, M, cy, W - 2 * M, ch_, tint, seed=seed + 5 * i,
                      num=i + 1, rot=(-0.25 if i % 2 == 0 else 0.2))
            paste_text(base, M + 30, cy + 20 * unit, r["left"], size=22 * unit, seed=seed + i)
            lines = wrap_text(r["right"], 16.5 * unit, W - 2 * M - 80)
            for k, ln in enumerate(lines[:3]):
                paste_text(base, M + 30, cy + 74 * unit + k * 34 * unit,
                           ("→ " if k == 0 else "   ") + ln, size=16.5 * unit,
                           fill=(88, 80, 70), bold=False, jitter=0.5,
                           seed=seed + 40 + i * 4 + k)
            continue
        # 左侧问题
        paste_text(base, M + 8, cy + step * 0.20, r["left"], size=22 * unit, seed=seed + i)
        if False:
            ax0 = M + 8 + tw(r["left"], 22 * unit) + 26
            line1x(base, [(ax0, cy + step * 0.36), (col - 30, cy + step * 0.36)],
                   width=2.0, color=tint, amp=0.7, seed=seed + 70 + i, alpha=200)
            ang = 0.0
            tip = (col - 22, cy + step * 0.36)
            b1 = (tip[0] - 11, tip[1] - 6)
            b2 = (tip[0] - 11, tip[1] + 6)
            ImageDraw.Draw(base).polygon([tuple(np.array(p) * SCALE) for p in (tip, b1, b2)],
                                         fill=tint + (240,))
            paste_text(base, col, cy + step * 0.20, r["right"], size=18 * unit,
                       fill=(70, 63, 54), bold=False, jitter=0.55, seed=seed + 40 + i)

    if spec.get("takeaway"):
        takeaway(base, M + 20, 0.845 * H, W - 2 * M - 90, 0.078 * H,
                 spec["takeaway"], tint, unit, seed + 1200)
    if spec.get("footer"):
        paste_text(base, M, 0.955 * H, spec["footer"], size=17 * unit, fill=(78, 69, 58),
                   bold=False, jitter=0.55, seed=seed + 999)


RATIOS = {"16x9": (1920, 1080), "9x16": (1080, 1920), "4x3": (1440, 1080), "3x4": (1080, 1440)}


def render(spec, ratio="16x9", seed=1):
    W, H = RATIOS[ratio]
    unit = min(W, H) / 1080
    base = paper_bg(W * SCALE, H * SCALE, seed=seed)
    kind = spec.get("kind", "grid")
    if kind == "grid":
        render_grid(spec, base, unit, seed=seed)
    elif kind == "chain":
        render_chain(spec, base, unit, seed=seed)
    elif kind == "bars":
        render_bars(spec, base, unit, seed=seed)
    elif kind == "pair":
        render_pair(spec, base, unit, seed=seed)
    else:
        render_list(spec, base, unit, seed=seed)
    return base.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--ratio", default="16x9", choices=list(RATIOS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    img = render(spec, a.ratio, a.seed)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
    img.save(a.out, quality=95)
    print("wrote", a.out, img.size)


if __name__ == "__main__":
    main()

