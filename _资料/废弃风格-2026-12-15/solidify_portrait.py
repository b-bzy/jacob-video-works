#!/usr/bin/env python3
"""线稿人像实心化：rembg 会把"白纸上的线"当背景，人物内部只剩半透明。

做法：把墨线加粗 1px → 从四角 flood fill 标记外部 → 其余全是人物内部 →
内部 + 墨线 = 实心轮廓，alpha 直接给 255。纯白线稿才不会被背景透上来。
"""
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

def solidify(raw_path, out_path, ink_threshold=205, thicken=1):
    raw = Image.open(raw_path).convert("RGB")
    g = np.asarray(raw.convert("L"), dtype=np.uint8)
    W, H = raw.size

    lines = (g < ink_threshold).astype(np.uint8) * 255
    lm = Image.fromarray(lines, "L")
    if thicken:
        lm = lm.filter(ImageFilter.MaxFilter(2 * thicken + 1))

    # 外部标记：把"非线"区域从四角灌成 128
    base = Image.fromarray(255 - np.asarray(lm), "L").copy()
    flood = base.copy()
    for seed in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1),
                 (0, H // 2), (W - 1, H // 2)]:
        ImageDraw.floodfill(flood, seed, 128, thresh=8)

    f = np.asarray(flood)
    sil = f != 128                       # 没被灌成"外部"的 = 人物（内部 + 墨线）
    alpha = Image.fromarray((sil * 255).astype(np.uint8), "L")
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))

    out = raw.convert("RGBA")
    out.putalpha(alpha)
    out.save(out_path)
    cover = float(sil.mean()) * 100
    print(f"{out_path} {out.size} | 实心覆盖率 {cover:.1f}%")

if __name__ == "__main__":
    solidify(sys.argv[1], sys.argv[2])
