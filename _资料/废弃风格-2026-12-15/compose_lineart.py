#!/usr/bin/env python3
"""线稿风格的分工：模型只出纸纹，线由代码画（几何必须可控）。

用法：
  python3 tools/compose_lineart.py --paper /tmp/lineart-paper-3x4.png \
      --aspect 3x4 --out styles/lineart/bg-3x4.png
"""
import argparse, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

INK = (44, 58, 72)
LW_F = 0.00125


def layer(size, rgb):
    return Image.new("RGBA", size, tuple(rgb) + (0,))


def blur(l, r):
    return l.filter(ImageFilter.GaussianBlur(max(0.01, r)))


def catmull(pts, n=26):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(P) - 3):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            x = 0.5 * (2*p1[0] + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5 * (2*p1[1] + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x, y))
    return out


def compose(paper_path, aspect, out_path, seed=5):
    im = Image.open(paper_path).convert("RGB")
    W, H = im.size
    S = 3
    lay = layer((W * S, H * S), INK)
    d = ImageDraw.Draw(lay)
    LW = max(2, int(W * LW_F)) * S

    # 一条贯穿画宽的底线，贴页脚，不碰标题区（上半张干净）
    horizon = catmull([(-0.04*W*S, 0.930*H*S), (0.22*W*S, 0.916*H*S),
                       (0.46*W*S, 0.938*H*S), (0.70*W*S, 0.918*H*S),
                       (1.04*W*S, 0.932*H*S)], 40)
    d.line(horizon, fill=INK + (108,), width=LW, joint="curve")
    for fx in (0.30, 0.64):
        d.line([(fx*W*S, 0.902*H*S), (fx*W*S, 0.958*H*S)], fill=INK + (70,),
               width=int(LW * 0.85))

    # 四角裁切标
    m = 0.030 * W * S; L = 0.05 * W * S
    for cx, cy, sx, sy in [(m, m, 1, 1), (W*S-m, m, -1, 1),
                           (m, H*S-m, 1, -1), (W*S-m, H*S-m, -1, -1)]:
        d.line([(cx, cy), (cx + sx*L, cy)], fill=INK + (62,), width=int(LW * 0.8))
        d.line([(cx, cy), (cx, cy + sy*L)], fill=INK + (62,), width=int(LW * 0.8))

    # 线上三颗点
    for fx, fy, fr in [(0.618, 0.918, 0.0072), (0.752, 0.936, 0.0050), (0.918, 0.912, 0.0086)]:
        r = fr * W * S
        d.ellipse([fx*W*S-r, fy*H*S-r, fx*W*S+r, fy*H*S+r], fill=INK + (132,))

    # 右侧淡出：人像站在这里，线不要从人身上穿过去
    import numpy as np
    arr = np.asarray(lay.resize((W, H), Image.LANCZOS)).astype(np.float32)
    ramp = np.ones((H, 1), dtype=np.float32)
    x0, x1 = int(W * 0.52), int(W * 0.78)
    t = np.linspace(0, 1, max(1, x1 - x0))
    ramp_row = np.ones(W, dtype=np.float32)
    ramp_row[x0:x1] = 1 - t
    ramp_row[x1:] = 0.0
    arr[..., 3] *= ramp_row[None, :]
    lay = Image.fromarray(arr.astype("uint8"), "RGBA")
    im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    print(f"合成 -> {out_path} {im.size}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", required=True)
    ap.add_argument("--aspect", default="3x4")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    compose(a.paper, a.aspect, a.out)
