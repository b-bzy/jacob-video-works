#!/usr/bin/env python3
"""jacob-convert 取图工具：抽帧候选表 / 定点抓帧 / 坐标网格。

    python3 extract.py sheet <video> [--step 8] [--cols 5] [--out /tmp/sheet.png]
    python3 extract.py grab  <video> --at 72 [--crop 140,545,555,840] --out f.png
    python3 extract.py grid  <image> [--step 100] --out /tmp/grid.png

sheet：每隔 step 秒抽一帧拼成联络表，帧上标时间码，用来挑故事节点对应的画面。
grab ：按秒抓单帧，可同时裁剪；crop 用源视频/图片的真实像素。
grid ：给图叠 100px 坐标网格（标签是真像素），照着读数写 crop，别靠肉眼估。
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")


def probe_duration(src: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(src)], capture_output=True, text=True)
    return float(out.stdout.strip())


def grab_frame(src: Path, t: float, work: Path) -> Path:
    p = work / f"f_{t:04.0f}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(src),
                    "-frames:v", "1", "-y", str(p)], check=True)
    return p


def cmd_sheet(a):
    src = Path(a.video)
    dur = probe_duration(src)
    work = Path(a.work or "/tmp/jacob-convert")
    work.mkdir(parents=True, exist_ok=True)
    ts = list(range(0, int(dur), a.step))
    cols, tw = a.cols, a.width
    rows = math.ceil(len(ts) / cols)
    pad, head = 10, 40
    W, H = cols * tw + pad * (cols + 1), rows * 0 + 0
    probes = []
    for t in ts:
        f = grab_frame(src, t, work)
        im = Image.open(f).convert("RGB")
        h = int(im.height * tw / im.width)
        probes.append((t, im.resize((tw, h), Image.LANCZOS), h))
    th = max(p[2] for p in probes)
    H = rows * (th + pad) + pad + head
    im = Image.new("RGB", (W, H), (245, 242, 235))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), 18)
    d.text((pad, 10), f"{src.name} · 每 {a.step}s 一帧 · 共 {len(ts)} 帧", font=f, fill=(30, 26, 22))
    for i, (t, img, h) in enumerate(probes):
        c, r = i % cols, i // cols
        x, y = pad + c * (tw + pad), head + pad + r * (th + pad)
        im.paste(img, (x, y))
        d.rectangle([x, y, x + tw - 1, y + h - 1], outline=(200, 190, 175))
        d.text((x + 4, y + 4), f"{t}s", font=f, fill=(200, 55, 35))
    out = Path(a.out or (work / "sheet.png"))
    im.save(out)
    print(f"{out}  {im.size[0]}x{im.size[1]}  {len(ts)} 帧")


def cmd_grab(a):
    src = Path(a.video)
    work = Path("/tmp/jacob-convert")
    work.mkdir(parents=True, exist_ok=True)
    f = grab_frame(src, a.at, work)
    im = Image.open(f)
    if a.crop:
        box = tuple(int(v) for v in a.crop.split(","))
        im = im.crop(box)
    out = Path(a.out or (work / f"grab_{a.at}.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(f"{out}  {im.size[0]}x{im.size[1]}")


def cmd_grid(a):
    im = Image.open(a.image).convert("RGB")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), max(12, im.width // 90))
    W, H = im.size
    for x in range(0, W, a.step):
        d.line([(x, 0), (x, H)], fill=(255, 45, 45), width=1)
        d.text((x + 2, 2), str(x), font=f, fill=(255, 45, 45))
    for y in range(0, H, a.step):
        d.line([(0, y), (W, y)], fill=(0, 110, 245), width=1)
        d.text((2, y + 1), str(y), font=f, fill=(0, 110, 245))
    out = Path(a.out or "/tmp/jacob-convert/grid.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(f"{out}  {W}x{H}  每格 {a.step}px")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sheet"); s.add_argument("video")
    s.add_argument("--step", type=int, default=8); s.add_argument("--cols", type=int, default=5)
    s.add_argument("--width", type=int, default=380); s.add_argument("--out")
    s.add_argument("--work"); s.set_defaults(func=cmd_sheet)

    g = sub.add_parser("grab"); g.add_argument("video")
    g.add_argument("--at", type=float, required=True); g.add_argument("--crop")
    g.add_argument("--out"); g.set_defaults(func=cmd_grab)

    gr = sub.add_parser("grid"); gr.add_argument("image")
    gr.add_argument("--step", type=int, default=100); gr.add_argument("--out")
    gr.set_defaults(func=cmd_grid)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
