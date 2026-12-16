#!/usr/bin/env python3
"""漏斗版白板：按画幅分别绘制，画布比例与封面白板一致（避免居中裁切丢内容）。"""
import sys, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = "/Users/jacob/Desktop/Jacob-自媒体/skills/jacob-cover/styles/ghibli/font.ttf"
INK = (38, 33, 27); INK2 = (112, 102, 90); LINE = (152, 140, 122)
PAPER = (255, 252, 246); TINT = (247, 241, 230); DASH = (150, 138, 120)
BARFILL = (250, 246, 238); BORDER = (224, 214, 198)


def chrome(im, header="钱去哪了 · 一张图"):
    """画回窗口栏：横条 + 三个圆点 + 标题，参数照列表版 board_face。"""
    W, H = im.size
    d = ImageDraw.Draw(im)
    bar = int(H * 0.135)
    r = int(W * 0.022)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=r, outline=BORDER, width=max(2, W // 420))
    d.rounded_rectangle([0, 0, W - 1, bar], radius=r, fill=BARFILL)
    d.rectangle([0, bar - int(bar * 0.45), W - 1, bar], fill=BARFILL)
    d.line([(0, bar), (W - 1, bar)], fill=BORDER, width=max(1, W // 700))
    for i, c in enumerate([(238, 120, 108), (240, 190, 96), (140, 196, 140)]):
        cx = int(W * 0.024) + i * int(W * 0.021)
        cy = int(bar * 0.50); rr = max(3, int(W * 0.0042))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
    f_bar = ImageFont.truetype(FONT, max(10, int(bar * 0.44)))
    d.text((int(W * 0.095), int(bar * 0.30)), header, font=f_bar, fill=(78, 70, 60))
    return im


def draw_bw(bw, bh, fs=1.0):
    im = Image.new("RGB", (bw, bh), PAPER)
    d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype(FONT, max(9, int(s * fs)))
    W, H = bw, bh

    def chip(x, y, w, h, txt, size, fill=TINT, border=2):
        d.rounded_rectangle([x, y, x + w, y + h], radius=int(h * 0.30), fill=fill,
                            outline=LINE, width=border)
        d.text((x + w / 2, y + h / 2), txt, font=f(size), fill=INK, anchor="mm")

    def arrow(x1, y1, x2, y2, wid, color=INK):
        d.line([x1, y1, x2, y2], fill=color, width=wid)
        a = math.atan2(y2 - y1, x2 - x1); L = wid * 4
        d.polygon([(x2, y2),
                   (x2 - L * math.cos(a - 0.45), y2 - L * math.sin(a - 0.45)),
                   (x2 - L * math.cos(a + 0.45), y2 - L * math.sin(a + 0.45))], fill=color)

    def dots(x1, x2, y, r, gap):
        x = x1
        while x < x2:
            d.ellipse([x, y - r, x + 2 * r, y + r], fill=DASH); x += gap

    # —— 顶部两个入口
    cw, ch = 0.195 * W, 0.135 * H
    chip(0.245 * W, 0.030 * H, cw, ch, "C端用户", 0.056 * bh)
    chip(0.560 * W, 0.030 * H, cw, ch, "B端企业", 0.056 * bh)
    arrow(0.245 * W + cw * 0.5, 0.030 * H + ch, 0.40 * W, 0.215 * H, max(2, int(0.008 * bh)))
    arrow(0.560 * W + cw * 0.5, 0.030 * H + ch, 0.60 * W, 0.215 * H, max(2, int(0.008 * bh)))

    # —— 漏斗
    my, ty = 0.215 * H, 0.660 * H
    mx1, mx2 = 0.115 * W, 0.885 * W
    tx1, tx2 = 0.405 * W, 0.595 * W
    d.polygon([(mx1, my), (mx2, my), (tx2, ty), (tx1, ty)], fill=TINT)
    d.line([(mx1, my), (mx2, my), (tx2, ty), (tx1, ty), (mx1, my)], fill=LINE, width=max(2, int(0.006 * bh)))

    bands = [(0.300, "模型厂商", 0.070), (0.435, "GPU / 卡", 0.064), (0.570, "芯片 · 半导体", 0.058)]
    for yf, txt, sz in bands:
        y = yf * H
        t = (y - my) / (ty - my)
        xl = mx1 + (tx1 - mx1) * t; xr = mx2 + (tx2 - mx2) * t
        if yf > 0.30:
            d.line([(xl, y - 0.062 * H), (xr, y - 0.062 * H)], fill=(206, 196, 180), width=2)
        d.text((0.5 * W, y - 0.020 * H), txt, font=f(sz * bh), fill=INK, anchor="mm")

    # —— 漏到海外（虚线）
    ly = 0.600 * H
    hw, hh = 0.190 * W, 0.150 * H
    hx = 0.790 * W
    dots(0.610 * W, hx - 0.010 * W, ly, max(2, int(0.006 * bh)), max(8, int(0.020 * W)))
    arrow(0.606 * W, ly, hx - 0.004 * W, ly, max(2, int(0.007 * bh)))
    chip(hx, ly - hh * 0.5, hw, hh, "海外 · 三家", 0.055 * bh)
    d.text((hx + hw * 0.5, ly + hh * 0.5 + 0.035 * H), "OpenAI·Anthropic｜英伟达·台积电",
           font=f(0.036 * bh), fill=INK2, anchor="ma")

    # —— 算法工程师（少数人）
    aw, ah = 0.195 * W, 0.135 * H
    ay = 0.415 * H
    arrow(0.415 * W, ay + ah * 0.5, 0.230 * W, ay + ah * 0.5, max(2, int(0.007 * bh)))
    chip(0.035 * W, ay, aw, ah, "算法工程师", 0.050 * bh)
    d.text((0.035 * W + aw * 0.5, ay + ah + 0.035 * H), "少数人", font=f(0.040 * bh), fill=INK2, anchor="ma")

    # —— 钱停在账上
    zy = 0.760 * H
    arrow(0.415 * W, 0.705 * H, 0.230 * W, zy + 0.06 * H, max(2, int(0.007 * bh)))
    chip(0.035 * W, zy, aw, ah, "账上 · 转不动", 0.046 * bh)
    d.text((0.035 * W + aw * 0.5, zy + ah + 0.035 * H), "不投·不花·外流", font=f(0.038 * bh), fill=INK2, anchor="ma")

    # —— 结论
    d.text((0.945 * W, 0.930 * H), "钱没少，是漏了 + 停了", font=f(0.048 * bh), fill=INK, anchor="ra")
    return im


if __name__ == "__main__":
    sizes = {"4x3": (1024, 379, 1.00), "3x4": (845, 429, 1.06), "16x9": (1638, 507, 1.10)}
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/funnel_boards")
    out.mkdir(parents=True, exist_ok=True)
    for k, (w, h, fs) in sizes.items():
        bar = int(h * 0.135)
        body = draw_bw(w, h - bar, fs)          # 内容画在标题栏以下
        im = Image.new("RGB", (w, h), PAPER)
        im.paste(body, (0, bar))
        im = chrome(im)
        im.save(out / f"funnel_{k}.png")
        print("saved", out / f"funnel_{k}.png", (w, h))
