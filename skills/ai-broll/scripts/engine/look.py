"""风格包（style pack）与字体解析。

一个风格包就是一份 JSON：颜色、字体、圆角、阴影、动效节奏、字幕样式、竖屏背景板。
换风格 = 换一份 JSON，场景模板不用改。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Optional

from PIL import ImageFont

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 本机可用的中文字体（路径: (索引, 描述)）。找不到就用下一个。
FONT_CANDIDATES = {
    "hiragino": [
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2, "W6"),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0, "W3"),
    ],
    "heiti": [
        ("/System/Library/Fonts/STHeiti Medium.ttc", 1, "SC Medium"),
        ("/System/Library/Fonts/STHeiti Light.ttc", 1, "SC Light"),
    ],
    "arial": [
        ("/Library/Fonts/Arial Unicode.ttf", 0, "Arial Unicode"),
        ("/System/Library/Fonts/Helvetica.ttc", 0, "Helvetica"),
    ],
}
FONT_FALLBACK = "hiragino"


def _resolve(family: str, index: Optional[int]) -> tuple[str, int]:
    cands = FONT_CANDIDATES.get(family) or FONT_CANDIDATES[FONT_FALLBACK]
    if index is not None:
        for path, idx, _ in cands:
            if idx == index and os.path.exists(path):
                return path, idx
    for path, idx, _ in cands:
        if os.path.exists(path):
            return path, idx
    # 最后兜底：系统里任意一个能用的
    for fam in FONT_CANDIDATES.values():
        for path, idx, _ in fam:
            if os.path.exists(path):
                return path, idx
    raise RuntimeError("找不到可用字体，请在有中文字体的机器上运行")


def hex2rgb(value: str) -> tuple[int, int, int]:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def hex2rgba(value, alpha: int = 255) -> tuple[int, int, int, int]:
    if isinstance(value, (tuple, list)):
        if len(value) == 4:
            return tuple(int(v) for v in value)
        r, g, b = (int(v) for v in value[:3])
    else:
        r, g, b = hex2rgb(value)
    return (r, g, b, max(0, min(255, int(alpha))))


@dataclass
class Shadow:
    color: str = "#000000"
    alpha: int = 26
    blur: int = 16
    dy: int = 10

    @classmethod
    def from_dict(cls, d: dict | None) -> "Shadow":
        d = d or {}
        return cls(
            color=d.get("color", "#000000"),
            alpha=int(d.get("alpha", 26)),
            blur=int(d.get("blur", 16)),
            dy=int(d.get("dy", 10)),
        )


@dataclass
class CaptionStyle:
    color: str = "#FFFFFF"
    stroke: str = "#101010"
    stroke_width: int = 7
    size: int = 44
    # 字幕基线位置：相对成片框高度的比例
    y: float = 0.875
    bg: Optional[str] = None
    bg_alpha: int = 90
    max_chars: int = 20
    bold_index: int = 2

    @classmethod
    def from_dict(cls, d: dict | None) -> "CaptionStyle":
        d = d or {}
        return cls(
            color=d.get("color", "#FFFFFF"),
            stroke=d.get("stroke", "#101010"),
            stroke_width=int(d.get("stroke_width", 7)),
            size=int(d.get("size", 44)),
            y=float(d.get("y", 0.875)),
            bg=d.get("bg"),
            bg_alpha=int(d.get("bg_alpha", 90)),
            max_chars=int(d.get("max_chars", 20)),
            bold_index=int(d.get("bold_index", 2)),
        )


@dataclass
class Theme:
    name: str
    label: str
    bg: str
    ink: str
    muted: str
    accent: str
    accent2: str
    panel: str
    border: str
    grid: Optional[str] = None
    grid_step: int = 48
    radius: int = 18
    shadow: Shadow = field(default_factory=Shadow)
    font_family: str = "hiragino"
    head_index: int = 2
    body_index: int = 0
    caption: CaptionStyle = field(default_factory=CaptionStyle)
    vertical_board: str = "#F4F0E6"
    vertical_grid: Optional[str] = None
    draft: bool = False
    raw: dict = field(default_factory=dict)

    # ---- 字体 -------------------------------------------------------
    def head_font(self, size: int) -> ImageFont.FreeTypeFont:
        path, idx = _resolve(self.font_family, self.head_index)
        return ImageFont.truetype(path, size, index=idx)

    def body_font(self, size: int) -> ImageFont.FreeTypeFont:
        path, idx = _resolve(self.font_family, self.body_index)
        return ImageFont.truetype(path, size, index=idx)

    def solid(self, color, alpha: int = 255):
        """把半透明色预先混到背景色上，得到不透明色。

        全屏场景必须是 100% 不透明的，否则 PIL 的 ImageDraw 会把 alpha
        直接写进画布（而不是叠加），底下的视频就会从字缝里漏出来。
        """
        r, g, b = hex2rgb(color) if not isinstance(color, (tuple, list)) else tuple(color[:3])
        br, bg_, bb = hex2rgb(self.bg)
        a = max(0.0, min(1.0, alpha / 255.0))
        return (int(r * a + br * (1 - a)), int(g * a + bg_ * (1 - a)),
                int(b * a + bb * (1 - a)), 255)

    def caption_font(self, size: int) -> ImageFont.FreeTypeFont:
        path, idx = _resolve(self.font_family, self.caption.bold_index)
        return ImageFont.truetype(path, size, index=idx)


def load_pack(name_or_path: str) -> Theme:
    """按名字找 stylepacks/<name>.json，或直接给 json 路径。"""
    path = name_or_path
    if not path.endswith(".json"):
        path = os.path.join(SKILL_DIR, "stylepacks", f"{name_or_path}.json")
        if not os.path.exists(path):
            raise FileNotFoundError(f"没有这个风格包：{name_or_path}（看 stylepacks/ 目录）")
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    vert = d.get("vertical") or {}
    return Theme(
        name=d.get("name", os.path.basename(path).replace(".json", "")),
        label=d.get("label", d.get("name", "")),
        bg=d.get("bg", "#F4F0E6"),
        ink=d.get("ink", "#1F1F1F"),
        muted=d.get("muted", "#6A655C"),
        accent=d.get("accent", "#E2542B"),
        accent2=d.get("accent2", "#1F6F5C"),
        panel=d.get("panel", "#FFFDF7"),
        border=d.get("border", d.get("ink", "#1F1F1F")),
        grid=d.get("grid"),
        grid_step=int(d.get("grid_step", 48)),
        radius=int(d.get("radius", 18)),
        shadow=Shadow.from_dict(d.get("shadow")),
        font_family=d.get("font_family", "hiragino"),
        head_index=int(d.get("head_index", 2)),
        body_index=int(d.get("body_index", 0)),
        caption=CaptionStyle.from_dict(d.get("caption")),
        vertical_board=vert.get("board", d.get("bg", "#F4F0E6")),
        vertical_grid=vert.get("grid"),
        draft=False,
        raw=d,
    )


def list_packs() -> list[tuple[str, str]]:
    out = []
    base = os.path.join(SKILL_DIR, "stylepacks")
    for fn in sorted(os.listdir(base)):
        if fn.endswith(".json"):
            try:
                with open(os.path.join(base, fn), encoding="utf-8") as f:
                    d = json.load(f)
                out.append((fn[:-5], d.get("label", d.get("name", fn))))
            except Exception:
                out.append((fn[:-5], fn))
    return out
