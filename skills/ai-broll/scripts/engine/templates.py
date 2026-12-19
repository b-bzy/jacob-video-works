"""场景模板：把一条 beat 画成逐帧画面。

分两类：
- 全屏（B-roll 盖住人物）：step_diagram / compare / list_board / timeline / big_number / quote_board
- 叠加（人物还在，只加花字卡片）：keyword_card / term_card / number_badge

每个 render_* 函数签名统一： (spec, theme, t, dur, W, H) -> RGBA Image
t 是从本场景开始算的秒数。
"""
from __future__ import annotations

import math
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from . import draw as D
from .look import Theme, hex2rgba

_TRANSPARENT = False


def C(theme: Theme, color, alpha: int = 255):
    """全屏场景返回预混色的不透明色；叠加场景保留真 alpha。"""
    if _TRANSPARENT:
        return hex2rgba(color, alpha)
    return theme.solid(color, alpha)

FULLSCREEN = {
    "step_diagram", "compare", "list_board", "timeline", "big_number", "quote_board",
}
OVERLAY = {"keyword_card", "term_card", "number_badge"}


# ------------------------------------------------------------ 通用小工具 ----
def _in_out(theme: Theme, t: float, dur: float) -> tuple[float, float, bool]:
    """返回 (进入进度, 退出进度, 是否整帧处于淡出)。"""
    in_s = float(theme.raw.get("motion", {}).get("in_ms", 340)) / 1000
    out_s = float(theme.raw.get("motion", {}).get("out_ms", 220)) / 1000
    pin = D.clamp(t / in_s) if in_s > 0 else 1.0
    pout = 1.0
    if dur - t < out_s and out_s > 0:
        pout = D.clamp((dur - t) / out_s)
    return D.ease_out(pin), D.ease_in_out(pout), (dur - t) < out_s


def _fade(img: Image.Image, p: float) -> Image.Image:
    if p >= 0.999:
        return img
    if p <= 0.001:
        return Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: int(v * p))
    out = img.copy()
    out.putalpha(a)
    return out


def _fit_lines(d: ImageDraw.ImageDraw, text: str, theme: Theme, max_w: float,
               start: int, min_size: int, max_lines: int, bold=True):
    size = start
    while size > min_size:
        f = theme.head_font(size) if bold else theme.body_font(size)
        lines = D.wrap_cjk(d, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 4
    f = theme.head_font(min_size) if bold else theme.body_font(min_size)
    return f, D.wrap_cjk(d, text, f, max_w)[:max_lines]


def _safe(spec: dict, key: str, default=""):
    v = spec.get(key, default)
    return default if v is None else v


def _stage(theme: Theme, W: int, H: int, transparent: bool) -> Image.Image:
    if transparent:
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img = D.background(theme, (W, H))
    if theme.raw.get("texture", True):
        img = D.paper_texture(img, strength=int(theme.raw.get("texture_strength", 9)))
    return img


def _footer(d: ImageDraw.ImageDraw, theme: Theme, text: str, W: int, H: int, y: int = None):
    if not text:
        return
    # 有字幕时把页脚整体上移，别和底部字幕打架
    base_y = H - 186 if theme.raw.get("caption_on") else H - 74
    y = y if y is not None else base_y
    d.line([(96, y - 22), (W - 96, y - 22)], fill=C(theme, theme.muted, 90), width=2)
    f = theme.body_font(30)
    d.text((96, y), text, font=f, fill=C(theme, theme.muted, 230), anchor="la")


def _tag(d: ImageDraw.ImageDraw, theme: Theme, text: str, xy=(96, 78)):
    if not text:
        return 0
    f = theme.body_font(26)
    tw = d.textlength(text, font=f)
    x, y = xy
    d.rounded_rectangle([x, y, x + tw + 28, y + 44], radius=8, fill=C(theme, theme.accent, 26),
                        outline=C(theme, theme.accent, 160), width=2)
    d.text((x + 14, y + 22), text, font=f, fill=C(theme, theme.accent), anchor="lm")
    return tw + 28


def _title_block(base, theme: Theme, title: str, W: int, tag: str = "", y: int = 150) -> int:
    d = ImageDraw.Draw(base)
    x = 96
    if tag:
        w = _tag(d, theme, tag, (96, 80))
        x = 96 + w + 24
    f, lines = _fit_lines(d, title, theme, W - 96 - x, 78, 46, 2)
    for i, ln in enumerate(lines):
        d.text((x, y + i * (f.size + 10)), ln, font=f, fill=C(theme, theme.ink), anchor="la")
    # 副标题下的一条短横线，给标题一个落点
    yy = y + len(lines) * (f.size + 10) + 22
    d.rounded_rectangle([x, yy, x + 120, yy + 8], radius=4, fill=C(theme, theme.accent))
    return yy


# -------------------------------------------------------------- 全屏：步骤 ----
def render_step_diagram(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    _title_block(base, theme, _safe(spec, "title", "怎么做"), W, _safe(spec, "tag", "B-roll"))
    steps = spec.get("steps") or []
    if not steps:
        steps = ["第一步", "第二步", "第三步"]
    n = len(steps)
    inner_w = W - 192
    if n <= 4:
        cols, rows = n, 1
        cw = min(inner_w / max(cols, 1), 420)
        top = 560 if rows == 1 else 470
    else:
        cols, rows = 3, 2
        cw = 380
        top = 440
    total_w = cols * cw
    x_start = (W - total_w) / 2
    # 一条很淡的虚线导轨，把几步连起来，画面不至于散
    if rows == 1 and n > 1:
        rail_y = top
        x_from = x_start + cw / 2
        x_to = x_start + (cols - 1) * cw + cw / 2
        x = x_from
        while x < x_to - 6:
            d.line([(x, rail_y), (min(x + 16, x_to), rail_y)],
                   fill=C(theme, theme.muted, 70), width=2)
            x += 34
    stagger = 0.10
    active = spec.get("active")
    # 每一行自己居中：5 个步骤第二行只有 2 个时别挤在左边
    row_counts = [min(cols, n - r * cols) for r in range(rows)]
    for i, s in enumerate(steps):
        if isinstance(s, dict):
            label = s.get("label", "")
            desc = s.get("desc", "")
        else:
            label, desc = str(s), ""
        col, row = i % cols, i // cols
        row_w = row_counts[row] * cw
        row_x0 = (W - row_w) / 2
        cx = row_x0 + col * cw + cw / 2
        cy = top + row * 250
        p = D.clamp((t - i * stagger) / 0.5)
        if p <= 0:
            continue
        e = D.ease_back(p)
        off = (1 - e) * 28
        is_active = (active is not None and i == active)
        r = 40
        ring = C(theme, theme.accent) if is_active else C(theme, theme.ink, 40)
        d.ellipse([cx - r, cy - r + off, cx + r, cy + r + off], fill=ring)
        fnum = theme.head_font(40)
        d.text((cx, cy + off), str(i + 1), font=fnum,
               fill=hex2rgba("#FFFFFF") if is_active else C(theme, theme.ink), anchor="mm")
        # 标签
        f_lab, lines = _fit_lines(d, label, theme, cw - 40, 34, 26, 2)
        ly = cy + r + 26 + off
        for k, ln in enumerate(lines):
            d.text((cx, ly + k * (f_lab.size + 8)), ln, font=f_lab, fill=C(theme, theme.ink), anchor="ma")
        if desc:
            f_d = theme.body_font(24)
            dl = D.wrap_cjk(d, desc, f_d, cw - 60)[:2]
            dy = ly + len(lines) * (f_lab.size + 8) + 4
            for k, ln in enumerate(dl):
                d.text((cx, dy + k * (f_d.size + 6)), ln, font=f_d,
                       fill=C(theme, theme.muted), anchor="ma")
        # 连接箭头
        if col < cols - 1 and i < n - 1:
            D.chevron(d, cx + cw / 2 - 26, cy + off, 22, C(theme, theme.muted, 150), 4)
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 全屏：对比 ----
def render_compare(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    _title_block(base, theme, _safe(spec, "title", "对比"), W, _safe(spec, "tag", "对比"))
    left = spec.get("left") or {"head": "原来", "items": []}
    right = spec.get("right") or {"head": "现在", "items": []}
    gap, side = 70, 96
    pw = (W - side * 2 - gap) / 2
    max_items = max(len(left.get("items") or []), len(right.get("items") or []), 1)
    ph = 120 + max_items * 72
    ph = min(ph, H - 330)
    top = int(380 + max(0, (H - 380 - 120 - ph)) / 2)
    bottom = top + ph
    for idx, (panel, tint) in enumerate([(left, False), (right, True)]):
        p = D.clamp((t - idx * 0.14) / 0.55)
        if p <= 0:
            continue
        e = D.ease_out(p)
        x0 = side + idx * (pw + gap)
        box = (x0, top + (1 - e) * 24, x0 + pw, bottom + (1 - e) * 24)
        base = D.shadow_panel(base, box, theme.radius, theme,
                              fill=theme.panel, border=theme.border, border_width=3)
        d = ImageDraw.Draw(base)
        head = panel.get("head", "")
        f = theme.head_font(40)
        d.text((x0 + 34, top + 34), head, font=f, fill=hex2rgba(theme.accent if tint else theme.ink))
        items = panel.get("items") or []
        y = top + 100
        f_body = theme.body_font(30)
        for j, it in enumerate(items):
            pp = D.clamp((t - idx * 0.14 - 0.1 - j * 0.09) / 0.35)
            if pp <= 0:
                break
            D.check_icon(d, x0 + 44, y + 18, 14, theme.accent if tint else theme.ink, 4)
            lines = D.wrap_cjk(d, str(it), f_body, pw - 110)[:2]
            for k, ln in enumerate(lines):
                d.text((x0 + 70, y + k * (f_body.size + 6)), ln, font=f_body,
                       fill=C(theme, theme.ink), anchor="la")
            y += len(lines) * (f_body.size + 6) + 26
    # 中间 vs
    pv = D.clamp((t - 0.2) / 0.4)
    if pv > 0:
        cx, cy = W / 2, (top + bottom) / 2
        r = 34 * D.ease_back(pv)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C(theme, theme.accent))
        d.text((cx, cy), "VS", font=theme.head_font(28), fill=hex2rgba("#FFFFFF"), anchor="mm")
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 全屏：清单 ----
def render_list_board(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    _title_block(base, theme, _safe(spec, "title", "清单"), W, _safe(spec, "tag", "清单"))
    items = spec.get("items") or []
    row_h = min(104, (H - 480) / max(len(items), 1))
    top = int(340 + (H - 340 - 130 - row_h * len(items)) / 2)
    for i, it in enumerate(items):
        p = D.clamp((t - i * 0.10) / 0.45)
        if p <= 0:
            continue
        e = D.ease_out(p)
        y = top + i * row_h + (1 - e) * 22
        x = 150 - (1 - e) * 30
        d.ellipse([x, y + 6, x + 38, y + 44], fill=hex2rgba(theme.accent, int(255 * e)))
        d.text((x + 19, y + 25), str(i + 1), font=theme.head_font(26),
               fill=hex2rgba("#FFFFFF", int(255 * e)), anchor="mm")
        f = theme.head_font(38)
        d.text((x + 62, y + 1), str(it), font=f, fill=hex2rgba(theme.ink, int(255 * e)), anchor="la")
        d.line([(x, y + 72), (W - 150, y + 72)], fill=hex2rgba(theme.muted, int(50 * e)), width=1)
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 全屏：时间轴 ----
def render_timeline(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    _title_block(base, theme, _safe(spec, "title", "时间轴"), W, _safe(spec, "tag", "时间轴"))
    tracks = spec.get("tracks") or [
        {"label": "A-roll 原声", "bars": [[0.05, 0.55], [0.6, 0.9]], "color": "accent2"},
        {"label": "B-roll 画面", "bars": [[0.18, 0.34], [0.62, 0.78]], "color": "accent"},
        {"label": "字幕", "bars": [[0.1, 0.5], [0.55, 0.85]], "color": "ink"},
    ]
    x0, x1 = 300, W - 120
    top = 400
    row_h = 120
    frac = D.clamp(t / max(dur, 0.01))
    for i, tr in enumerate(tracks):
        y = top + i * row_h
        f = theme.body_font(28)
        d.text((96, y + 18), tr.get("label", ""), font=f, fill=C(theme, theme.ink), anchor="la")
        d.line([(x0, y + 26), (x1, y + 26)], fill=C(theme, theme.muted, 40), width=2)
        col = {"accent": theme.accent, "accent2": theme.accent2, "ink": theme.muted,
               "muted": theme.muted}.get(tr.get("color", "accent"), theme.accent)
        for j, (a, b) in enumerate(tr.get("bars") or []):
            pp = D.clamp((t - 0.15 - j * 0.12) / 0.45)
            if pp <= 0:
                continue
            e = D.ease_out(pp)
            bx0 = x0 + (x1 - x0) * a
            bx1 = bx0 + (x1 - x0) * (b - a) * e
            D.timeline_bar(d, (bx0, y + 40, bx1, y + 92), col, radius=10,
                           alpha=int(255 * (0.85 + 0.15 * e)))
    # 播放头
    px = x0 + (x1 - x0) * frac
    d.line([(px, top - 30), (px, top + len(tracks) * row_h)],
           fill=C(theme, theme.accent), width=4)
    d.polygon([(px - 10, top - 44), (px + 10, top - 44), (px, top - 28)],
              fill=C(theme, theme.accent))
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 全屏：大数字 ----
def render_big_number(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    p = D.clamp(t / 0.6)
    e = D.ease_back(p)
    number = str(spec.get("number", "100"))
    label = _safe(spec, "label", "")
    sub = _safe(spec, "sub", "")
    if label:
        f_l = theme.body_font(34)
        tw = d.textlength(label, font=f_l)
        d.text(((W - tw) / 2, 300), label, font=f_l, fill=C(theme, theme.muted), anchor="la")
    f_num = theme.head_font(260)
    tw = d.textlength(number, font=f_num)
    scale = min(1.0, (W - 300) / max(tw, 1))
    if scale < 1:
        f_num = theme.head_font(int(260 * scale))
        tw = d.textlength(number, font=f_num)
    alpha = int(255 * min(1, p * 1.4))
    d.text((W / 2, 470 + (1 - e) * 30), number, font=f_num, fill=hex2rgba(theme.accent, alpha),
           anchor="mm")
    if sub:
        p2 = D.clamp((t - 0.35) / 0.5)
        f_s = theme.head_font(40)
        tw2 = d.textlength(sub, font=f_s)
        d.text((W / 2, 700), sub, font=f_s, fill=hex2rgba(theme.ink, int(255 * p2)), anchor="mm")
        uw = min(max(tw2 + 40, 120), 560)
        d.rounded_rectangle([(W - uw) / 2, 772, (W + uw) / 2, 782],
                            radius=5, fill=hex2rgba(theme.accent, int(200 * p2)))
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 全屏：引言 ----
def render_quote_board(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    base = _stage(theme, W, H, transparent=False)
    d = ImageDraw.Draw(base)
    text = _safe(spec, "text", "")
    sub = _safe(spec, "sub", "")
    f, lines = _fit_lines(d, text, theme, W - 460, 76, 50, 3)
    total_h = len(lines) * (f.size + 22)
    y = (H - total_h) / 2 - 20
    p = D.clamp(t / 0.55)
    for i, ln in enumerate(lines):
        pp = D.clamp((t - i * 0.10) / 0.45)
        e = D.ease_out(pp)
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + i * (f.size + 22) + (1 - e) * 18), ln, font=f,
               fill=hex2rgba(theme.ink, int(255 * e)), anchor="la")
    # 引号
    f_q = theme.head_font(120)
    d.text((190, y - 70), "“", font=f_q, fill=hex2rgba(theme.accent, int(200 * p)))
    if sub:
        ps = D.clamp((t - 0.4) / 0.5)
        f_s = theme.body_font(32)
        d.text((W / 2, y + total_h + 60), sub, font=f_s, fill=hex2rgba(theme.muted, int(255 * ps)),
               anchor="ma")
    _footer(d, theme, _safe(spec, "footer", ""), W, H)
    pin, pout, _ = _in_out(theme, t, dur)
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 叠加：花字 ----
POSITIONS = {
    "top-right": (0.66, 0.10),
    "top-left": (0.09, 0.11),
    "mid-right": (0.62, 0.30),
    "mid-left": (0.09, 0.34),
    "bottom-left": (0.10, 0.66),
    "bottom-right": (0.60, 0.66),
}


def render_keyword_card(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    text = _safe(spec, "text", "重点")
    sub = _safe(spec, "sub", "")
    pos = POSITIONS.get(_safe(spec, "pos", "top-right"), POSITIONS["top-right"])
    pin, pout, _ = _in_out(theme, t, dur)
    e = D.ease_back(pin)
    x = W * pos[0]
    y = H * pos[1] + (1 - D.ease_out(pin)) * 24
    # 字号自适应
    f, lines = _fit_lines(d, text, theme, W * 0.34, 88, 56, 2)
    style = _safe(spec, "style", "highlight")  # highlight | underline | plain
    pad = 22
    block_w = max(d.textlength(ln, font=f) for ln in lines)
    block_h = len(lines) * (f.size + 12)
    # 右对齐的位置不能顶出安全边距
    if x + block_w > W - 96:
        x = W - 96 - block_w
    x = max(96, x)
    # 背景高亮块
    if style == "highlight":
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f)
            bx = x - pad * 0.5
            by = y + i * (f.size + 12) - pad * 0.4 + 8
            a = int(230 * e)
            d.rounded_rectangle([bx, by, bx + tw + pad, by + f.size + pad * 0.8],
                                radius=6, fill=hex2rgba(theme.accent, a))
    for i, ln in enumerate(lines):
        col = "#FFFFFF" if style == "highlight" else theme.ink
        d.text((x, y + i * (f.size + 12)), ln, font=f,
               fill=hex2rgba(col, int(255 * pin)), anchor="la")
    if style == "underline":
        uw = block_w * D.clamp(t / 0.35)
        D.underline(d, x, y + block_h + 10, uw, 10, theme.accent)
    if sub:
        ps = D.clamp((t - 0.18) / 0.4)
        f_s = theme.body_font(30)
        d.text((x, y + block_h + 24), sub, font=f_s,
               fill=hex2rgba(theme.ink, int(220 * ps)), anchor="la")
    return _fade(img, min(pin, pout))


# -------------------------------------------------------------- 叠加：术语卡 ----
def render_term_card(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pin, pout, _ = _in_out(theme, t, dur)
    e = D.ease_out(pin)
    pos = POSITIONS.get(_safe(spec, "pos", "mid-left"), POSITIONS["mid-left"])
    label = _safe(spec, "label", "A-roll")
    head = _safe(spec, "head", "")
    rows = spec.get("rows") or []
    card_w = int(W * 0.34)
    x0 = int(W * pos[0])
    y0 = int(H * pos[1] + (1 - e) * 30)
    inner = card_w - 64
    # 预排版求高度
    d0 = ImageDraw.Draw(img)
    f_head, head_lines = _fit_lines(d0, head, theme, inner, 52, 34, 2)
    row_h = 62
    card_h = 140 + len(head_lines) * (f_head.size + 8) + len(rows) * row_h
    base = img
    base = D.shadow_panel(base, (x0, y0, x0 + card_w, y0 + card_h), theme.radius, theme,
                          fill=theme.panel, border=theme.border, border_width=3)
    d = ImageDraw.Draw(base)
    # 标签 pill
    if label:
        f_l = theme.body_font(24)
        tw = d.textlength(label, font=f_l)
        d.rounded_rectangle([x0 + 30, y0 + 28, x0 + 30 + tw + 30, y0 + 74], radius=8,
                            fill=C(theme, theme.accent, 24), outline=C(theme, theme.accent, 150), width=2)
        d.text((x0 + 45, y0 + 51), label, font=f_l, fill=C(theme, theme.accent), anchor="lm")
    # 标题
    y = y0 + 96
    for ln in head_lines:
        d.text((x0 + 32, y), ln, font=f_head, fill=C(theme, theme.ink), anchor="la")
        y += f_head.size + 8
    y += 16
    f_row = theme.body_font(28)
    for i, r in enumerate(rows):
        if isinstance(r, dict):
            name = r.get("name", "")
            kind = r.get("kind", "bar")
            color = r.get("color")
        else:
            name, kind, color = str(r), "bar", None
        pp = D.clamp((t - 0.2 - i * 0.1) / 0.35)
        if pp <= 0:
            break
        col = {"accent": theme.accent, "accent2": theme.accent2}.get(color, theme.muted)
        d.text((x0 + 32, y + 6), name, font=f_row, fill=C(theme, theme.ink), anchor="la")
        bar_x0 = x0 + 32 + max(d.textlength(name, font=f_row) + 22, 110)
        bar_x1 = x0 + card_w - 34
        bar_w = max(20, bar_x1 - bar_x0)
        if kind == "waveform":
            D.waveform(d, (bar_x0, y + 6, bar_x1, y + 40), col, bars=18, seed=i, going=t)
        else:
            d.rounded_rectangle([bar_x0, y + 18, bar_x0 + bar_w * min(1.0, pp), y + 30],
                                radius=6, fill=hex2rgba(col, 210))
        y += row_h
    return _fade(base, min(pin, pout))


# -------------------------------------------------------------- 叠加：数字 ----
def render_number_badge(spec, theme: Theme, t: float, dur: float, W: int, H: int):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pin, pout, _ = _in_out(theme, t, dur)
    e = D.ease_back(pin)
    number = str(spec.get("number", "1"))
    label = _safe(spec, "label", "")
    pos = POSITIONS.get(_safe(spec, "pos", "top-left"), POSITIONS["top-left"])
    x = W * pos[0]
    y = H * pos[1] + (1 - D.ease_out(pin)) * 20
    f_num = theme.head_font(int(120 * (0.9 + 0.1 * e)))
    d = ImageDraw.Draw(img)
    tw = d.textlength(number, font=f_num)
    d.text((x, y), number, font=f_num, fill=hex2rgba(theme.accent, int(255 * pin)), anchor="la")
    uc = D.clamp(t / 0.4)
    D.underline(d, x, y + f_num.size * 0.95, max(tw, 90) * uc, 8, theme.accent)
    if label:
        ps = D.clamp((t - 0.15) / 0.4)
        f_l = theme.body_font(30)
        d.text((x, y + f_num.size * 1.02), label, font=f_l,
               fill=hex2rgba(theme.ink, int(235 * ps)), anchor="la")
    return _fade(img, min(pin, pout))


RENDERERS = {
    "step_diagram": render_step_diagram,
    "compare": render_compare,
    "list_board": render_list_board,
    "timeline": render_timeline,
    "big_number": render_big_number,
    "quote_board": render_quote_board,
    "keyword_card": render_keyword_card,
    "term_card": render_term_card,
    "number_badge": render_number_badge,
}


def render(spec: dict, theme: Theme, t: float, dur: float, W: int = 1920, H: int = 1080) -> Image.Image:
    global _TRANSPARENT
    kind = spec.get("type", "keyword_card")
    _TRANSPARENT = kind in OVERLAY
    fn = RENDERERS.get(kind, render_keyword_card)
    return fn(spec, theme, t, dur, W, H)


def is_overlay(kind: str) -> bool:
    return kind in OVERLAY
