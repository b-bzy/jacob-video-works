#!/usr/bin/env python3
"""小绿书（公众号图片消息）卡片渲染器。

用法：
    python3 render.py <卡片内容.json> <输出目录>

风格沿用工作区现有视觉：奶黄纸 #F8F5EE + 48px 细网格、墨色 #221E19、
砖红强调 #B4552F、LXGW WenKai（和 jacob-cover 封面同一套字）。
输出 1080×1440（3:4），内部 3 倍超采样后缩小，边缘干净。
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------- 基础 ----------
PAPER = (248, 245, 238)
GRID = (237, 230, 217)
INK = (34, 30, 25)
INK2 = (86, 78, 68)
MUTED = (140, 130, 114)
CARD = (255, 252, 246)
CARD_LINE = (228, 218, 199)
ACCENT = (180, 85, 47)
ACCENT_SOFT = (196, 118, 74)
SLATE = (108, 120, 128)

W, H = 1080, 1440
M = 92                 # 左右边距
S = 3                  # 超采样倍数


def find_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "skills" / "jacob-cover" / "styles" / "ghibli" / "font.ttf").exists():
            return p
    raise SystemExit("找不到工作区根目录（skills/jacob-cover/...）")


ROOT = find_root(Path(__file__).resolve())
FONT_PATH = ROOT / "skills" / "jacob-cover" / "styles" / "ghibli" / "font.ttf"
FONT_SANS = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")


class Sheet:
    def __init__(self):
        self.im = Image.new("RGBA", (W * S, H * S), PAPER + (255,))
        self.d = ImageDraw.Draw(self.im)
        self._grid()

    # 单位换算：设计稿坐标 -> 实际像素
    def u(self, v):
        return int(round(v * S))

    def font(self, size, sans=False, weight=0):
        path = FONT_SANS if (sans and FONT_SANS.exists()) else FONT_PATH
        return ImageFont.truetype(str(path), self.u(size))

    def _grid(self):
        step = 48
        for x in range(0, W + step, step):
            self.d.line([(self.u(x), 0), (self.u(x), H * S)], fill=GRID + (255,), width=max(1, self.u(1)))
        for y in range(0, H + step, step):
            self.d.line([(0, self.u(y)), (W * S, self.u(y))], fill=GRID + (255,), width=max(1, self.u(1)))

    # ---------- 绘图原语 ----------
    def txt(self, x, y, s, size, color=INK, tracking=0, sans=False):
        """y = 该行 em 框顶部。"""
        f = self.font(size, sans)
        if tracking:
            pen = self.u(x)
            for ch in s:
                self.d.text((pen, self.u(y)), ch, font=f, fill=color, anchor="lt",
                            stroke_width=0)
                pen += self.d.textlength(ch, font=f) + self.u(tracking)
            return pen / S
        self.d.text((self.u(x), self.u(y)), s, font=f, fill=color, anchor="lt")
        return x + self.d.textlength(s, font=f) / S

    def width(self, s, size, sans=False, tracking=0):
        f = self.font(size, sans)
        if tracking:
            return (sum(self.d.textlength(c, font=f) for c in s) + self.u(tracking) * max(0, len(s) - 1)) / S
        return self.d.textlength(s, font=f) / S

    def fit_size(self, s, maxw, start, sans=False):
        size = start
        while size > 18 and self.width(s, size, sans) > maxw:
            size -= 2
        return size

    def shadow_round(self, box, r, fill, outline=None, ow=1.5, dy=8, blur=16, alpha=26):
        sh = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d2 = ImageDraw.Draw(sh)
        d2.rounded_rectangle([self.u(box[0]), self.u(box[1] + dy), self.u(box[2]), self.u(box[3] + dy)],
                             radius=self.u(r), fill=(70, 55, 40, alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(self.u(blur)))
        self.im.alpha_composite(sh)
        self.d = ImageDraw.Draw(self.im)
        self.d.rounded_rectangle([self.u(box[0]), self.u(box[1]), self.u(box[2]), self.u(box[3])],
                                 radius=self.u(r), fill=fill,
                                 outline=outline, width=max(1, self.u(ow)))

    def arrow(self, x1, y1, x2, y2, color=INK2, w=2.5, head=11, dashed=False):
        if dashed:
            seg = 14
            ln = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            n = int(ln // (seg * 2)) + 1
            for i in range(n):
                t0 = (2 * i * seg) / ln
                t1 = min(1, (2 * i * seg + seg) / ln)
                self.d.line([(self.u(x1 + (x2 - x1) * t0), self.u(y1 + (y2 - y1) * t0)),
                             (self.u(x1 + (x2 - x1) * t1), self.u(y1 + (y2 - y1) * t1))],
                            fill=color, width=max(1, self.u(w)))
        else:
            self.d.line([(self.u(x1), self.u(y1)), (self.u(x2), self.u(y2))],
                        fill=color, width=max(1, self.u(w)))
        # 箭头三角
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        p1 = (x2, y2)
        p2 = (x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
        p3 = (x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
        self.d.polygon([(self.u(p1[0]), self.u(p1[1])), (self.u(p2[0]), self.u(p2[1])),
                        (self.u(p3[0]), self.u(p3[1]))], fill=color)

    def check(self, cx, cy, r, color, cross=False):
        if cross:
            self.d.line([(self.u(cx - r * .55), self.u(cy - r * .55)), (self.u(cx + r * .55), self.u(cy + r * .55))],
                        fill=color, width=max(2, self.u(2.6)))
            self.d.line([(self.u(cx + r * .55), self.u(cy - r * .55)), (self.u(cx - r * .55), self.u(cy + r * .55))],
                        fill=color, width=max(2, self.u(2.6)))
        else:
            self.d.line([(self.u(cx - r * .55), self.u(cy)), (self.u(cx - r * .12), self.u(cy + r * .45)),
                         (self.u(cx + r * .58), self.u(cy - r * .48))], fill=color, width=max(2, self.u(2.6)))

    def save(self, path):
        im = self.im.convert("RGB").resize((W, H), Image.LANCZOS)
        im.save(path, "PNG", optimize=True)


# ---------- 公共零件 ----------
def meta_row(s, idx, total, label):
    """顶部：左边标签 + 右边页码。"""
    y = 64
    s.d.rectangle([s.u(M), s.u(y + 6), s.u(M + 9), s.u(y + 15)], fill=ACCENT)
    s.txt(M + 20, y, label, 25, MUTED, tracking=1.2)
    right = f"{idx:02d} / {total:02d}"
    s.txt(W - M - s.width(right, 24, sans=False), y + 1, right, 24, MUTED)


def footer(s, idx, total, signature):
    y = H - 96
    s.d.line([(s.u(M), s.u(y - 26)), (s.u(W - M), s.u(y - 26))], fill=CARD_LINE, width=max(1, s.u(1)))
    dots = total
    gap = 26
    for i in range(dots):
        cx = M + 7 + i * gap
        col = ACCENT if i < idx else (222, 212, 196)
        s.d.ellipse([s.u(cx - 5), s.u(y - 5), s.u(cx + 5), s.u(y + 5)], fill=col)
    s.txt(W - M - s.width(signature, 21, sans=False), y - 11, signature, 21, MUTED)


def head(s, kicker, title, top, title_size=84, maxw=None):
    maxw = maxw or (W - 2 * M)
    y = top
    if kicker:
        s.txt(M, y, kicker, 26, ACCENT, tracking=2.0)
        y += 52
    fs = title_size
    for line in title:
        fs = min(fs, s.fit_size(line, maxw, title_size))
    lh = fs * 1.30
    for line in title:
        s.txt(M, y, line, fs, INK)
        y += lh
    y += 14
    s.d.rectangle([s.u(M), s.u(y), s.u(M + 58), s.u(y + 5)], fill=ACCENT)
    return y + 5


def body(s, lines, top, size=40, lh=76, color=INK2):
    y = top
    for ln in lines:
        fs = s.fit_size(ln, W - 2 * M, size)
        s.txt(M, y, ln, fs, color)
        y += lh
    return y


def ensure(s, idx, total, label, signature):
    meta_row(s, idx, total, label)
    footer(s, idx, total, signature)


# ---------- 卡片类型 ----------
def card_cover(s, c, idx, total, label, signature):
    meta_row(s, idx, total, label)
    top = 208
    fs = 96
    for line in c["title"]:
        fs = min(fs, s.fit_size(line, W - 2 * M, 96))
    y = top
    for line in c["title"]:
        s.txt(M, y, line, fs, INK)
        y += fs * 1.28
    y += 26
    if c.get("sub"):
        s.txt(M, y, c["sub"], 32, INK2)
        y += 40
    v = c.get("visual")
    if v:
        draw_visual(s, v, 812, 344 if v.get("type") == "bars" else 248)
    footer(s, idx, total, signature)


def draw_visual(s, v, y0, h=344):
    """封面中段的可视块：对比条 / 流水线。"""
    cw = W - 2 * M
    s.shadow_round([M, y0, W - M, y0 + h], 26, CARD + (255,), CARD_LINE + (255,))
    kind = v.get("type")
    if kind == "bars":
        rows = v["rows"]
        mx = max(r["value"] for r in rows) or 1
        bar_x = M + 196
        bar_max = cw - 196 - 210
        for i, r in enumerate(rows):
            ry = y0 + 96 + i * 96
            s.txt(M + 44, ry - 8, r["label"], 32, INK2)
            s.d.rounded_rectangle([s.u(bar_x), s.u(ry + 6), s.u(bar_x + bar_max), s.u(ry + 36)],
                                  radius=s.u(15), fill=(240, 233, 218))
            bw = max(26, bar_max * r["value"] / mx)
            s.d.rounded_rectangle([s.u(bar_x), s.u(ry + 6), s.u(bar_x + bw), s.u(ry + 36)],
                                  radius=s.u(15), fill=ACCENT if i == 0 else ACCENT_SOFT)
            val = str(r["value"])
            s.txt(M + cw - 44 - s.width(val, 62), ry - 16, val, 62, ACCENT if i == 0 else INK)
        if v.get("caption"):
            s.txt(M + 44, y0 + h - 58, v["caption"], 24, MUTED)
    elif kind == "pipeline":
        nodes = v["nodes"]
        n = len(nodes)
        pad = 40
        gap = 46
        nw = (cw - 2 * pad - gap * (n - 1)) / n
        ny = y0 + 52
        for i, name in enumerate(nodes):
            nx = M + pad + i * (nw + gap)
            s.d.rounded_rectangle([s.u(nx), s.u(ny), s.u(nx + nw), s.u(ny + 78)],
                                  radius=s.u(18), fill=(246, 240, 228), outline=CARD_LINE, width=max(1, s.u(1.5)))
            fs = s.fit_size(name, nw - 28, 30)
            s.txt(nx + (nw - s.width(name, fs)) / 2, ny + (78 - fs) / 2 - 2, name, fs, INK)
            if i < n - 1:
                s.arrow(nx + nw + 8, ny + 39, nx + nw + gap - 6, ny + 39, MUTED, 2, 9)
        if v.get("caption"):
            s.txt(M + cw / 2 - s.width(v["caption"], 24) / 2, y0 + h - 62, v["caption"], 24, MUTED)


def card_text(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    h = 0
    if c.get("kicker"):
        h += 52
    fs = 84
    for line in c["title"]:
        fs = min(fs, s.fit_size(line, W - 2 * M, 84))
    h += fs * 1.30 * len(c["title"]) + 20
    h += 60 + 82 * len(c["lines"])
    top = max(150, (H - h) / 2 - 20)
    y = head(s, c.get("kicker"), c["title"], top)
    body(s, c["lines"], y + 62, 42, 82)
    if c.get("note"):
        s.txt(M, H - 176, c["note"], 26, MUTED)


def card_list(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    items = c["items"]
    h = 52 + 84 * 1.30 * len(c["title"]) + 20 + 50 + 132 * len(items)
    top = max(150, (H - h) / 2 - 10)
    y = head(s, c.get("kicker"), c["title"], top)
    y += 54
    for it in items:
        mark = it.get("mark", "")
        color = ACCENT if mark == "✓" else MUTED
        if mark in ("✓", "✗"):
            s.d.ellipse([s.u(M), s.u(y + 4), s.u(M + 46), s.u(y + 50)], outline=color,
                        width=max(1, s.u(2)))
            s.check(M + 23, y + 27, 20, color, cross=(mark == "✗"))
        else:
            s.txt(M + 2, y + 2, mark, 40, ACCENT)
        bx = M + 76
        for ln in it["text"]:
            fs = s.fit_size(ln, W - M - bx, 38)
            s.txt(bx, y + 8, ln, fs, INK2)
            y += 52
        y += 80
    if c.get("note"):
        s.txt(M, H - 176, c["note"], 26, MUTED)


def card_steps(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    steps = c["steps"]
    h = 52 + 84 * 1.30 * len(c["title"]) + 20 + 40 + 104 * len(steps)
    top = max(150, (H - h) / 2 - 30)
    y = head(s, c.get("kicker"), c["title"], top)
    y += 46
    x = M + 18
    for i, st in enumerate(steps):
        last = i == len(steps) - 1
        done = i < c.get("done", len(steps))
        s.d.ellipse([s.u(x - 12), s.u(y + 6), s.u(x + 12), s.u(y + 30)],
                    fill=ACCENT if done else (255, 252, 246),
                    outline=ACCENT if done else CARD_LINE, width=max(1, s.u(1.5)))
        if not last:
            s.d.line([(s.u(x), s.u(y + 30)), (s.u(x), s.u(y + 110))],
                     fill=ACCENT if (i + 1) < c.get("done", len(steps)) else (222, 212, 196),
                     width=max(1, s.u(2)))
        s.txt(x + 44, y - 4, st, 40, INK if done else INK2)
        y += 104
    if c.get("note"):
        s.txt(M, H - 176, c["note"], 26, MUTED)


def card_split(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    h = 52 + 84 * 1.30 * len(c["title"]) + 40 + 224
    top = max(150, (H - h) / 2 + 10)
    y = head(s, c.get("kicker"), c["title"], top)
    y += 56
    gap = 34
    cw = (W - 2 * M - gap) / 2
    for i, blk in enumerate(c["blocks"]):
        x = M + i * (cw + gap)
        s.shadow_round([x, y, x + cw, y + 224], 22, CARD + (255,), CARD_LINE + (255,))
        s.d.rectangle([s.u(x + 28), s.u(y + 34), s.u(x + 28 + 44), s.u(y + 38)], fill=ACCENT)
        s.txt(x + 28, y + 56, blk["head"], 34, INK)
        ly = y + 122
        for ln in blk["body"]:
            fs = s.fit_size(ln, cw - 56, 30)
            s.txt(x + 28, ly, ln, fs, INK2)
            ly += 44
    if c.get("note"):
        s.txt(M, y + 268, c["note"], 26, MUTED)


def card_stat(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    h = 52 + 84 * 1.30 * len(c["title"]) + 30 + 210 + 50 + 76 * len(c["lines"])
    top = max(140, (H - h) / 2 - 20)
    y = head(s, c.get("kicker"), c["title"], top)
    y += 40
    big = c["big"]
    fs = 190
    fs = min(fs, s.fit_size(big, W - 2 * M, 190))
    s.txt(M, y, big, fs, ACCENT)
    y += fs * 1.10
    s.txt(M, y, c["caption"], 30, MUTED)
    y += 56
    body(s, c["lines"], y + 10, 38, 70)


def card_end(s, c, idx, total, label, signature):
    ensure(s, idx, total, label, signature)
    h = 52 + 84 * 1.30 * len(c["title"]) + 30 + 72 * len(c["lines"]) + 150
    top = max(150, (H - h) / 2 - 40)
    y = head(s, c.get("kicker"), c["title"], top)
    y += 44
    y = body(s, c["lines"], y, 40, 74)
    cta = c.get("cta")
    if cta:
        bh = 100
        top_box = H - 300 - bh
        s.shadow_round([M, top_box, W - M, top_box + bh], 24, (252, 246, 236, 255),
                       (232, 210, 190, 255), 2)
        s.txt(M + 40, top_box + (bh - 32) / 2 - 2, cta, 30, ACCENT)


TYPES = {
    "cover": card_cover,
    "text": card_text,
    "list": card_list,
    "steps": card_steps,
    "split": card_split,
    "stat": card_stat,
    "end": card_end,
}


def render(spec, outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    cards = spec["cards"]
    total = len(cards)
    label = spec.get("label", "")
    sig = spec.get("signature", "")
    made = []
    for i, c in enumerate(cards, 1):
        s = Sheet()
        TYPES[c["type"]](s, c, i, total, label, sig)
        name = f"{i:02d}_{c.get('name') or c['type']}.png"
        s.save(outdir / name)
        made.append(name)
    return made


def main():
    if len(sys.argv) < 3:
        raise SystemExit("用法：render.py <卡片内容.json> <输出目录>")
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    made = render(spec, out)
    print(f"输出 {len(made)} 张 -> {out}")
    for m in made:
        print("  ", m)


if __name__ == "__main__":
    main()
