"""字幕：逐句渲染成透明 PNG，再交给 ffmpeg 叠加。

这台机器的 ffmpeg 没有 libass / drawtext（没编 freetype），所以字幕也走 PIL。
好处是能精确控制描边、圆角底、安全区，坏处是每条字幕一张 1920×1080 的 PNG。
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFilter

from .look import Theme, hex2rgba

PUNCT_END = "。！？!?；;"


@dataclass
class Word:
    start: float
    end: float
    text: str


def group_lines(words: list[Word], max_chars: int = 18, gap: float = 0.32,
                max_dur: float = 6.5) -> list[tuple[float, float, str]]:
    """把词流切成一行行字幕：按停顿、标点、长度、时长切。"""
    lines: list[tuple[float, float, str]] = []
    cur: list[Word] = []

    def flush():
        nonlocal cur
        if cur:
            text = "".join(w.text for w in cur).strip()
            if text:
                lines.append((cur[0].start, cur[-1].end, text))
        cur = []

    for w in words:
        if not w.text.strip():
            continue
        if cur and w.start - cur[-1].end > gap:
            flush()
        cur.append(w)
        txt = "".join(x.text for x in cur)
        dur = cur[-1].end - cur[0].start
        if len(txt) >= max_chars or dur >= max_dur or (txt[-1:] in PUNCT_END and len(txt) >= 8):
            flush()
    flush()
    return lines


def lines_from_asr(segments: list[dict], max_chars: int = 18) -> list[tuple[float, float, str]]:
    words: list[Word] = []
    for seg in segments:
        ws = seg.get("words") or []
        if ws:
            for w in ws:
                words.append(Word(float(w["start"]), float(w["end"]),
                                  str(w.get("word") or w.get("text") or "")))
        else:
            words.append(Word(float(seg["start"]), float(seg["end"]), str(seg.get("text", ""))))
    return group_lines(words, max_chars=max_chars)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: float) -> list[str]:
    from .draw import wrap_cjk
    return wrap_cjk(draw, text, font, max_w)


def render_caption_png(text: str, theme: Theme, path: str, width: int = 1920,
                       height: int = 1080, y_ratio: float | None = None) -> str:
    """一条字幕一张透明 PNG（含描边 + 可选圆角底）。"""
    cs = theme.caption
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    font = theme.caption_font(cs.size)
    d = ImageDraw.Draw(img)
    max_w = width * 0.62
    lines = wrap(d, text, font, max_w)[:2]
    line_h = int(cs.size * 1.32)
    block_h = line_h * len(lines)
    cy = int(height * (y_ratio if y_ratio is not None else cs.y))

    # 底
    if cs.bg:
        tw = max(d.textlength(ln, font=font) for ln in lines)
        pad_x, pad_y = 26, 12
        bx0 = (width - tw) / 2 - pad_x
        bx1 = (width + tw) / 2 + pad_x
        by0 = cy - block_h - pad_y + 6
        by1 = cy + pad_y
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([bx0, by0, bx1, by1], radius=14,
                             fill=hex2rgba(cs.bg, cs.bg_alpha))
        img = Image.alpha_composite(img, layer)
        d = ImageDraw.Draw(img)

    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=font)
        x = (width - tw) / 2
        y = cy - block_h + i * line_h
        d.text((x, y), ln, font=font, fill=hex2rgba(cs.color),
               stroke_width=cs.stroke_width, stroke_fill=hex2rgba(cs.stroke))
    img.save(path)
    return path


def build_caption_pngs(segments: list[dict], theme: Theme, out_dir: str,
                       width: int = 1920, height: int = 1080,
                       max_chars: int = 18, y_ratio: float | None = None,
                       shift: float = 0.0) -> list[dict]:
    """返回 [{path,start,end,text}]，时间已减去 shift。"""
    os.makedirs(out_dir, exist_ok=True)
    lines = lines_from_asr(segments, max_chars=max_chars)
    cues = []
    for i, (s, e, text) in enumerate(lines):
        s2, e2 = s - shift, e - shift
        if e2 <= 0:
            continue
        path = os.path.join(out_dir, f"c_{i:04d}.png")
        render_caption_png(text, theme, path, width, height, y_ratio)
        cues.append({"path": path, "start": round(max(0.0, s2), 3),
                     "end": round(e2, 3), "text": text})
    return cues
