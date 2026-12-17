#!/usr/bin/env python3
"""小绿书卡片渲染器 v2：画面优先（抽帧 / 截图 / 表格 / 示意图 + 小字说明）。

用法：
    python3 cards.py <卡片内容.json> <输出目录>

设计基线（沿用工作区视觉）：
- 奶黄纸 #F8F5EE + 48px 细网格，砖红 #B4552F，墨色 #221E19，LXGW WenKai
- 每张卡 = 一张主图（圆角母版框 + 轻投影）+ 一行标题 + 需要时一行小注
- 图是主角，文字只做注释；不把段落往卡上放
输出 1080×1440（3:4），内部 3 倍超采样再缩。
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PAPER = (248, 245, 238)
GRID = (237, 230, 217)
INK = (34, 30, 25)
INK2 = (86, 78, 68)
MUTED = (140, 130, 114)
CARD = (255, 252, 246)
CARD_LINE = (228, 218, 199)
ACCENT = (180, 85, 47)
ACCENT_SOFT = (196, 118, 74)

W, H = 1080, 1440
M = 92
S = 3


def find_root(start: Path) -> Path:
    """先按脚本位置找，再按当前目录找（装到 ~/.agents 后仍可用）。"""
    marker = Path("skills/jacob-cover/styles/ghibli/font.ttf")
    for base in (start, Path.cwd()):
        for p in [base, *base.parents]:
            if (p / marker).exists():
                return p
    raise SystemExit("找不到 skills/jacob-cover/styles/ghibli/font.ttf（先 cd 到 Jacob-自媒体 再跑）")


ROOT = find_root(Path(__file__).resolve())
FONT_PATH = ROOT / "skills" / "jacob-cover" / "styles" / "ghibli" / "font.ttf"


class Sheet:
    def __init__(self):
        self.im = Image.new("RGBA", (W * S, H * S), PAPER + (255,))
        self.d = ImageDraw.Draw(self.im)
        self._grid()

    def u(self, v):
        return int(round(v * S))

    def font(self, size):
        return ImageFont.truetype(str(FONT_PATH), self.u(size))

    def _grid(self):
        step = 48
        for x in range(0, W + step, step):
            self.d.line([(self.u(x), 0), (self.u(x), H * S)], fill=GRID + (255,), width=max(1, self.u(1)))
        for y in range(0, H + step, step):
            self.d.line([(0, self.u(y)), (W * S, self.u(y))], fill=GRID + (255,), width=max(1, self.u(1)))

    def txt(self, x, y, s, size, color=INK, tracking=0):
        f = self.font(size)
        if tracking:
            pen = self.u(x)
            for ch in s:
                self.d.text((pen, self.u(y)), ch, font=f, fill=color, anchor="lt")
                pen += self.d.textlength(ch, font=f) + self.u(tracking)
            return pen / S
        self.d.text((self.u(x), self.u(y)), s, font=f, fill=color, anchor="lt")
        return x + self.d.textlength(s, font=f) / S

    def width(self, s, size, tracking=0):
        f = self.font(size)
        if tracking:
            return (sum(self.d.textlength(c, font=f) for c in s) + self.u(tracking) * max(0, len(s) - 1)) / S
        return self.d.textlength(s, font=f) / S

    def fit(self, s, maxw, start):
        size = start
        while size > 16 and self.width(s, size) > maxw:
            size -= 2
        return size

    def shadow_round(self, box, r, fill, outline=None, ow=1.5, dy=10, blur=18, alpha=30):
        sh = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        d2 = ImageDraw.Draw(sh)
        d2.rounded_rectangle([self.u(box[0]), self.u(box[1] + dy), self.u(box[2]), self.u(box[3] + dy)],
                             radius=self.u(r), fill=(70, 55, 40, alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(self.u(blur)))
        self.im.alpha_composite(sh)
        self.d = ImageDraw.Draw(self.im)
        self.d.rounded_rectangle([self.u(box[0]), self.u(box[1]), self.u(box[2]), self.u(box[3])],
                                 radius=self.u(r), fill=fill, outline=outline, width=max(1, self.u(ow)))

    def photo(self, src, crop, box, r=24, border=True, fit="cover"):
        """把一张图按 crop(像素框, None=自动居中裁) 裁好，cover 填进 box。"""
        img = Image.open(src).convert("RGB")
        bw, bh = int((box[2] - box[0]) * S), int((box[3] - box[1]) * S)
        if crop:
            img = img.crop(tuple(int(v) for v in crop))
        if fit == "contain":
            w0, h0 = img.size
            k = min(bw / w0, bh / h0)
            nw, nh = int(w0 * k), int(h0 * k)
            img = img.resize((nw, nh), Image.LANCZOS)
            ox = box[0] + ((box[2] - box[0]) - nw / S) / 2
            oy = box[1] + ((box[3] - box[1]) - nh / S) / 2
            mask = Image.new("L", (nw, nh), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, nw - 1, nh - 1], radius=int(r * S), fill=255)
            sh = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle(
                [self.u(ox), self.u(oy + 10), self.u(ox + nw / S), self.u(oy + nh / S + 10)],
                radius=int(r * S), fill=(70, 55, 40, 32))
            sh = sh.filter(ImageFilter.GaussianBlur(self.u(16)))
            self.im.alpha_composite(sh)
            self.im.paste(img, (self.u(ox), self.u(oy)), mask)
            self.d = ImageDraw.Draw(self.im)
            if border:
                self.d.rounded_rectangle([self.u(ox), self.u(oy), self.u(ox + nw / S), self.u(oy + nh / S)],
                                         radius=int(r * S), outline=CARD_LINE + (255,), width=max(1, self.u(1.2)))
            return
        # cover 裁剪到目标比例
        ar = bw / bh
        w, h = img.size
        if w / h > ar:
            nw = int(h * ar)
            img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / ar)
            top = int((h - nh) * 0.42)
            img = img.crop((0, top, w, top + nh))
        img = img.resize((bw, bh), Image.LANCZOS)
        # 圆角遮罩
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=int(r * S), fill=255)
        # 投影
        sh = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [self.u(box[0]), self.u(box[1] + 10), self.u(box[2]), self.u(box[3] + 10)],
            radius=int(r * S), fill=(70, 55, 40, 32))
        sh = sh.filter(ImageFilter.GaussianBlur(self.u(16)))
        self.im.alpha_composite(sh)
        self.im.paste(img, (self.u(box[0]), self.u(box[1])), mask)
        self.d = ImageDraw.Draw(self.im)
        if border:
            self.d.rounded_rectangle([self.u(box[0]), self.u(box[1]), self.u(box[2]), self.u(box[3])],
                                     radius=int(r * S), outline=CARD_LINE + (255,), width=max(1, self.u(1.2)))

    def annotate(self, box, label, color=ACCENT, frac=True):
        """在图上画一个高亮框 + 小标签（加工截图用）。"""
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle([self.u(x0), self.u(y0), self.u(x1), self.u(y1)], radius=self.u(10),
                                 outline=color + (235,), width=max(2, self.u(3)))
        if label:
            tw = self.width(label, 20)
            bx = x0
            by = max(y0 - 30, 0)
            self.d.rounded_rectangle([self.u(bx), self.u(by), self.u(bx + tw + 20), self.u(by + 30)],
                                     radius=self.u(8), fill=color + (245,))
            self.txt(bx + 10, by + 4, label, 20, (255, 252, 246))

    def arrow(self, x1, y1, x2, y2, color=INK2, w=2, head=10, dashed=False):
        if dashed:
            ln = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            seg, i = 14, 0
            while i * seg * 2 < ln:
                t0 = min(1, i * seg * 2 / ln)
                t1 = min(1, (i * seg * 2 + seg) / ln)
                self.d.line([(self.u(x1 + (x2 - x1) * t0), self.u(y1 + (y2 - y1) * t0)),
                             (self.u(x1 + (x2 - x1) * t1), self.u(y1 + (y2 - y1) * t1))],
                            fill=color, width=max(1, self.u(w)))
                i += 1
        else:
            self.d.line([(self.u(x1), self.u(y1)), (self.u(x2), self.u(y2))],
                        fill=color, width=max(1, self.u(w)))
        ang = math.atan2(y2 - y1, x2 - x1)
        p2 = (x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
        p3 = (x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
        self.d.polygon([(self.u(x2), self.u(y2)), (self.u(p2[0]), self.u(p2[1])),
                        (self.u(p3[0]), self.u(p3[1]))], fill=color)

    def badge(self, box, text, pos="tl"):
        """在图片角上压一枚奶白小标，标明这张图从哪来（抽帧时间 / 截图）。"""
        w = self.width(text, 22) + 30
        x = box[0] + 16 if pos in ("tl", "bl") else box[2] - 16 - w
        y = box[1] + 16 if pos in ("tl", "tr") else box[3] - 56
        h = 40
        self.d.rounded_rectangle([self.u(x), self.u(y), self.u(x + w), self.u(y + h)],
                                 radius=self.u(10), fill=(255, 252, 246, 242))
        self.d.rounded_rectangle([self.u(x), self.u(y), self.u(x + w), self.u(y + h)],
                                 radius=self.u(10), outline=CARD_LINE + (255,), width=max(1, self.u(1)))
        self.txt(x + 15, y + 8, text, 22, INK2)

    def save(self, path):
        self.im.convert("RGB").resize((W, H), Image.LANCZOS).save(path, "PNG", optimize=True)


def meta(s, idx, total, label):
    y = 62
    s.d.rectangle([s.u(M), s.u(y + 4), s.u(M + 9), s.u(y + 13)], fill=ACCENT)
    s.txt(M + 20, y, label, 25, MUTED, tracking=1.2)
    right = f"{idx:02d} / {total:02d}"
    s.txt(W - M - s.width(right, 24), y + 1, right, 24, MUTED)


def footer(s, idx, total, sig):
    y = H - 92
    s.d.line([(s.u(M), s.u(y - 26)), (s.u(W - M), s.u(y - 26))], fill=CARD_LINE, width=max(1, s.u(1)))
    gap = 26
    for i in range(total):
        cx = M + 7 + i * gap
        s.d.ellipse([s.u(cx - 5), s.u(y - 5), s.u(cx + 5), s.u(y + 5)],
                    fill=ACCENT if i < idx else (222, 212, 196))


def caption(s, headline, note, top, size=54, color=INK):
    y = top
    for line in headline:
        fs = s.fit(line, W - 2 * M, size)
        s.txt(M, y, line, fs, color)
        y += fs * 1.34
    if note:
        s.txt(M, y + 12, note, 27, MUTED)


# ---------------- 卡片类型 ----------------

def head_h(size, lines):
    return size * 1.34 * len(lines)


def place(total):
    """把整块内容在版心内垂直居中。"""
    return max(128, (H - total) / 2 - 24)


def card_shot(s, c, idx, total, label, sig):
    meta(s, idx, total, label)
    h = c.get("h", 720)
    size = c.get("size", 54)
    note_h = 40 if c.get("note") else 0
    total_h = h + 50 + head_h(size, c["headline"]) + note_h
    y0 = place(total_h)
    box = [M, y0, W - M, y0 + h]
    s.photo(c["image"], c.get("crop"), box, fit=c.get("fit", "cover"))
    if c.get("badge"):
        s.badge(box, c["badge"], c.get("badge_pos", "tl"))
    for a in c.get("marks", []):
        s.annotate(a["box"], a.get("label", ""))
    caption(s, c["headline"], c.get("note"), box[3] + 50, size)
    footer(s, idx, total, sig)


def card_cover(s, c, idx, total, label, sig):
    meta(s, idx, total, label)
    h = c.get("h", 820)
    size = c.get("size", 62)
    note_h = 40 if c.get("note") else 0
    total_h = h + 52 + head_h(size, c["headline"]) + note_h
    y0 = place(total_h)
    box = [M, y0, W - M, y0 + h]
    s.photo(c["image"], c.get("crop"), box, fit=c.get("fit", "cover"))
    if c.get("badge"):
        s.badge(box, c["badge"], c.get("badge_pos", "tl"))
    caption(s, c["headline"], c.get("note"), box[3] + 52, size)
    footer(s, idx, total, sig)


def card_pair(s, c, idx, total, label, sig):
    meta(s, idx, total, label)
    gap = 26
    cw = (W - 2 * M - gap) / 2
    h = c.get("h", 700)
    size = c.get("size", 52)
    note_h = 40 if c.get("note") else 0
    total_h = h + 50 + head_h(size, c["headline"]) + note_h
    y0 = place(total_h)
    for i, im in enumerate(c["images"][:2]):
        x = M + i * (cw + gap)
        s.photo(im["image"], im.get("crop"), [x, y0, x + cw, y0 + h], r=20)
        if im.get("badge"):
            s.badge([x, y0, x + cw, y0 + h], im["badge"], im.get("badge_pos", "tl"))
        if im.get("tag"):
            tw = s.width(im["tag"], 22) + 26
            s.d.rounded_rectangle([s.u(x + 14), s.u(y0 + 14), s.u(x + 14 + tw), s.u(y0 + 46)],
                                  radius=s.u(8), fill=(255, 252, 246, 240))
            s.txt(x + 27, y0 + 18, im["tag"], 22, INK)
    caption(s, c["headline"], c.get("note"), y0 + h + 50, size)
    footer(s, idx, total, sig)


def card_table(s, c, idx, total, label, sig):
    """数据表：用真实数字重画一张干净表格（不是截图）。"""
    meta(s, idx, total, label)
    cols, rows = c["cols"], c["rows"]
    size = c.get("size", 56)
    rowh = c.get("rowh", 150)
    tab_h = 76 + rowh * len(rows) + 20
    head_h_ = head_h(size, c["headline"]) + 46 if c.get("headline_top") else 0
    note_h = 44 if c.get("note") else 0
    stat_h = 150 if c.get("stat_line") else 0
    total_h = head_h_ + tab_h + 52 + note_h + stat_h
    top = place(total_h)
    if c.get("headline_top"):
        caption(s, c["headline"], None, top, size)
        top += head_h_
    xw = W - 2 * M
    s.shadow_round([M, top, W - M, top + tab_h], 24, CARD + (255,), CARD_LINE + (255,))
    s.d.rectangle([s.u(M + 1), s.u(top + 1), s.u(W - M - 1), s.u(top + 60)], fill=(250, 244, 232))
    cw = xw / len(cols)
    for i, col in enumerate(cols):
        s.txt(M + cw * i + (30 if i == 0 else 0), top + 18, col, 26, MUTED)
    for r, row in enumerate(rows):
        ry = top + 76 + r * rowh
        if r:
            s.d.line([(s.u(M + 20), s.u(ry - 12)), (s.u(W - M - 20), s.u(ry - 12))],
                     fill=CARD_LINE, width=max(1, s.u(1)))
        for i, val in enumerate(row):
            big = i == 0 or i == c.get("emph", 1)
            fs = 52 if big else 30
            col = INK if i == 0 else (ACCENT if i == c.get("emph", 1) else INK2)
            s.txt(M + cw * i + (30 if i == 0 else 0), ry + (8 if big else 20), str(val), fs, col)
    y = top + tab_h + 46
    if c.get("note"):
        s.txt(M, y, c["note"], 27, MUTED)
        y += 44
    if c.get("stat_line"):
        s.txt(M, y + 24, c["stat_line"], 96, ACCENT)
    footer(s, idx, total, sig)


def card_loop(s, c, idx, total, label, sig):
    """闭环示意：上排 3 个 + 下排 2 个（蛇形），没做到的那几段画浅色。"""
    meta(s, idx, total, label)
    size = c.get("size", 58)
    nodes, done = c["nodes"], c.get("done", len(c["nodes"]))
    bw, bh, vgap = 244, 110, 320
    note_h = 60 if c.get("note") else 0
    total_h = head_h(size, c["headline"]) + 90 + bh + vgap + note_h
    top = place(total_h)
    caption(s, c["headline"], None, top, size)
    top = top + head_h(size, c["headline"]) + 90
    gap = (W - 2 * M - 3 * bw) / 2
    xs = [M + i * (bw + gap) for i in range(3)]
    y1, y2 = top, top + vgap
    positions = [(xs[0], y1), (xs[1], y1), (xs[2], y1), (xs[2], y2), (xs[1], y2)]
    for i, (name, (x, y)) in enumerate(zip(nodes, positions)):
        ok = i < done
        s.d.rounded_rectangle([s.u(x), s.u(y), s.u(x + bw), s.u(y + bh)], radius=s.u(18),
                              fill=CARD + (255,) if ok else (247, 241, 230, 255),
                              outline=(ACCENT if ok else CARD_LINE) + (255,),
                              width=max(1, s.u(2 if ok else 1)))
        fs = s.fit(name, bw - 24, 30)
        s.txt(x + (bw - s.width(name, fs)) / 2, y + (bh - fs) / 2 - 2, name, fs, INK if ok else MUTED)
    for i in range(2):
        s.arrow(xs[i] + bw + 6, y1 + bh / 2, xs[i + 1] - 6, y1 + bh / 2,
                ACCENT if (i + 1) < done else (222, 212, 196), 2, 9)
    s.arrow(xs[2] + bw / 2, y1 + bh + 6, xs[2] + bw / 2, y2 - 6,
            ACCENT if 3 < done else (222, 212, 196), 2, 9)
    s.arrow(xs[2] - 6, y2 + bh / 2, xs[1] + bw + 6, y2 + bh / 2,
            ACCENT if 4 < done else (222, 212, 196), 2, 9)
    if c.get("note"):
        s.txt(M, y2 + bh + 40, c["note"], 27, MUTED)
    footer(s, idx, total, sig)


TYPES = {"shot": card_shot, "cover": card_cover, "pair": card_pair,
         "table": card_table, "loop": card_loop}


def main():
    if len(sys.argv) < 3:
        raise SystemExit("用法：cards.py <卡片内容.json> <输出目录>")
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    spec_path = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cards = spec["cards"]
    total = len(cards)
    label, sig = spec.get("label", ""), spec.get("signature", "")
    for i, c in enumerate(cards, 1):
        if c.get("image"):
            c["image"] = str((spec_path.parent / c["image"]).resolve()) if not Path(c["image"]).is_absolute() else c["image"]
        for im in c.get("images", []):
            if not Path(im["image"]).is_absolute():
                im["image"] = str((spec_path.parent / im["image"]).resolve())
        s = Sheet()
        TYPES[c["type"]](s, c, i, total, label, sig)
        s.save(out / f"{i:02d}_{c.get('name') or c['type']}.png")
    print(f"输出 {len(cards)} 张 -> {out}")


if __name__ == "__main__":
    main()
