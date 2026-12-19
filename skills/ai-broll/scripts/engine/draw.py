"""绘制原语：面板、文字、箭头、波形、圆点轨迹、网格。

全部基于 PIL；不做花哨效果，只保证在 1920×1080 上一眼看得出是"设计过的"。
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .look import Theme, hex2rgba, hex2rgb


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 3 * t ** 2 - 2 * t ** 3


def ease_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------- 背景 ----
def background(theme: Theme, size: tuple[int, int], alpha: int = 255) -> Image.Image:
    img = Image.new("RGBA", size, hex2rgba(theme.bg, alpha))
    if theme.grid:
        d = ImageDraw.Draw(img)
        step = theme.grid_step
        grid_col = theme.solid(theme.grid, 210)
        for x in range(0, size[0], step):
            d.line([(x, 0), (x, size[1])], fill=grid_col, width=1)
        for y in range(0, size[1], step):
            d.line([(0, y), (size[0], y)], fill=grid_col, width=1)
    return img


def paper_texture(img: Image.Image, strength: int = 10, seed: int = 7) -> Image.Image:
    """很轻的纸纹/噪点，避免大色块死板。"""
    import random
    rnd = random.Random(seed)
    noise = Image.new("L", (img.width // 3, img.height // 3))
    noise.putdata([128 + rnd.randint(-strength, strength) for _ in range(noise.width * noise.height)])
    noise = noise.resize(img.size, Image.BILINEAR)
    grain = Image.new("RGBA", img.size, (0, 0, 0, 0))
    grain.putalpha(noise.point(lambda v: abs(v - 128) * 2))
    return Image.alpha_composite(img, grain)


# ---------------------------------------------------------------- 面板 ----
def shadow_panel(
    base: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    theme: Theme,
    fill: str | None = None,
    border: str | None = None,
    border_width: int = 3,
    shadow: bool = True,
    shadow_scale: float = 1.0,
    rotation: float = 0.0,
) -> Image.Image:
    """带柔和阴影的圆角面板，返回新图（不原地改 base）。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return base
    pad = 60
    layer = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius,
                        fill=hex2rgba(fill or theme.panel),
                        outline=hex2rgba(border) if border else None,
                        width=border_width if border else 0)
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        off = int(theme.shadow.dy * shadow_scale)
        sd.rounded_rectangle([pad + 2, pad + off, pad + w + 2, pad + h + off],
                             radius=radius, fill=hex2rgba(theme.shadow.color, theme.shadow.alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(theme.shadow.blur * shadow_scale))
        layer = Image.alpha_composite(sh, layer)
    if rotation:
        layer = layer.rotate(rotation, resample=Image.BICUBIC, expand=False,
                             fillcolor=(0, 0, 0, 0))
    out = base.copy()
    out.alpha_composite(layer, (x0 - pad, y0 - pad))
    return out


def pill(draw: ImageDraw.ImageDraw, box, radius, fill, text, font, color, pad_x=18, pad_y=8):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=hex2rgba(fill))
    tw = draw.textlength(text, font=font)
    draw.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2), text, font=font,
              fill=hex2rgba(color), anchor="lm")


# ---------------------------------------------------------------- 文字 ----
def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> float:
    return draw.textlength(text, font=font)


def wrap_cjk(draw: ImageDraw.ImageDraw, text: str, font, max_width: float) -> list[str]:
    """中英混排换行：中文按字断，英文按词断。"""
    lines, cur = [], ""
    tokens: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isascii() and ch.isalpha():
            j = i
            while j < len(text) and text[j].isascii() and (text[j].isalpha() or text[j] in "-'"):
                j += 1
            tokens.append(text[i:j])
            i = j
        else:
            tokens.append(ch)
            i += 1
    for tok in tokens:
        cand = cur + tok
        if draw.textlength(cand, font=font) <= max_width or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = tok.lstrip()
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, xy, text, font, fill, anchor="la", stroke_width=0, stroke_fill=None,
              spacing=10, align="left"):
    draw.multiline_text(xy, text, font=font, fill=hex2rgba(fill) if isinstance(fill, str) else fill,
                        anchor=anchor, stroke_width=stroke_width,
                        stroke_fill=hex2rgba(stroke_fill) if isinstance(stroke_fill, str) else stroke_fill,
                        spacing=spacing, align=align)


def headline_block(draw, box, text, font, color, max_width, line_gap=8,
                   stroke_width=0, stroke_color=None, max_lines=3):
    lines = wrap_cjk(draw, text, font, max_width)[:max_lines]
    line_h = font.size + line_gap
    for i, ln in enumerate(lines):
        draw.text((box[0], box[1] + i * line_h), ln, font=font, fill=hex2rgba(color),
                  anchor="la", stroke_width=stroke_width,
                  stroke_fill=hex2rgba(stroke_color) if stroke_color else None)
    return len(lines) * line_h


# ---------------------------------------------------------------- 图形 ----
def underline(draw, x, y, w, thickness, color, radius=4):
    draw.rounded_rectangle([x, y, x + w, y + thickness], radius=radius, fill=hex2rgba(color))


def arrow(draw, p0, p1, color, width=6, head=18, dash=None):
    x0, y0 = p0
    x1, y1 = p1
    ang = math.atan2(y1 - y0, x1 - x0)
    draw.line([p0, (x1 - math.cos(ang) * head * 0.9, y1 - math.sin(ang) * head * 0.9)],
              fill=hex2rgba(color), width=width)
    pts = [
        (x1, y1),
        (x1 - head * math.cos(ang - 0.42), y1 - head * math.sin(ang - 0.42)),
        (x1 - head * math.cos(ang + 0.42), y1 - head * math.sin(ang + 0.42)),
    ]
    draw.polygon(pts, fill=hex2rgba(color))


def chevron(draw, x, y, size, color, width=5, direction="right"):
    if direction == "right":
        draw.line([(x, y - size), (x + size * 0.7, y), (x, y + size)], fill=hex2rgba(color),
                  width=width, joint="curve")
    else:
        draw.line([(x + size * 0.7, y - size), (x, y), (x + size * 0.7, y + size)],
                  fill=hex2rgba(color), width=width, joint="curve")


def dots_path(draw, points: Sequence[tuple[float, float]], color, r=5, gap=26, progress=1.0):
    """沿折线撒圆点，progress 控制画到哪。"""
    total = 0.0
    segs = []
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        d = math.hypot(x1 - x0, y1 - y0)
        segs.append((x0, y0, x1, y1, d))
        total += d
    if total == 0:
        return
    limit = total * clamp(progress)
    walked = 0.0
    for x0, y0, x1, y1, d in segs:
        if walked >= limit:
            break
        n = int(d / gap)
        for k in range(n + 1):
            s = k * gap
            if walked + s > limit:
                break
            t = s / d if d else 0
            draw.ellipse([x0 + (x1 - x0) * t - r, y0 + (y1 - y0) * t - r,
                          x0 + (x1 - x0) * t + r, y0 + (y1 - y0) * t + r],
                         fill=hex2rgba(color))
        walked += d


def waveform(draw, box, color, bars=28, seed=3, alpha=210, going=0.0):
    """A-roll 卡片里的音频波形条。"""
    import random
    x0, y0, x1, y1 = box
    h = y1 - y0
    rnd = random.Random(seed)
    w = (x1 - x0) / bars
    for i in range(bars):
        hh = (0.25 + rnd.random() * 0.75) * h
        if going:
            hh *= 0.55 + 0.45 * abs(math.sin((i * 0.35) + going * 6))
        cx = x0 + i * w + w * 0.5
        draw.rounded_rectangle([cx - w * 0.28, (y0 + y1) / 2 - hh / 2,
                                cx + w * 0.28, (y0 + y1) / 2 + hh / 2],
                               radius=w * 0.28, fill=hex2rgba(color, alpha))


def timeline_bar(draw, box, color, radius=8, alpha=255):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=hex2rgba(color, alpha))


def check_icon(draw, cx, cy, size, color, width=5):
    draw.line([(cx - size * 0.5, cy), (cx - size * 0.1, cy + size * 0.45), (cx + size * 0.55, cy - size * 0.45)],
              fill=hex2rgba(color), width=width, joint="curve")


def cross_icon(draw, cx, cy, size, color, width=5):
    draw.line([(cx - size, cy - size), (cx + size, cy + size)], fill=hex2rgba(color), width=width)
    draw.line([(cx + size, cy - size), (cx - size, cy + size)], fill=hex2rgba(color), width=width)


def numbered_badge(base, cx, cy, r, num, theme, font, fill=None, fg=None):
    d = ImageDraw.Draw(base)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hex2rgba(fill or theme.accent))
    d.text((cx, cy), str(num), font=font, fill=hex2rgba(fg or "#FFFFFF"), anchor="mm")


def noise_overlay(img, alpha=6):
    import random
    rnd = random.Random(11)
    small = Image.new("L", (img.width // 4, img.height // 4))
    small.putdata([rnd.randint(0, 255) for _ in range(small.width * small.height)])
    small = small.resize(img.size, Image.BILINEAR).point(lambda v: int(alpha * v / 255))
    lay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    lay.putalpha(small)
    return Image.alpha_composite(img, lay)
