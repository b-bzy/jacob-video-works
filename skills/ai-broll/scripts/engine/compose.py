"""渲染 + 合成：把 beats 变成 PNG 序列，再用 ffmpeg 盖到原片上，出横屏/竖屏成片。"""
from __future__ import annotations

import os
import subprocess
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

from . import templates
from .look import Theme, hex2rgba

FPS = 30
W, H = 1920, 1080


# ------------------------------------------------------------------ 渲染 ----
def render_beat(beat: dict, theme: Theme, out_dir: str, fps: int = FPS,
                width: int = W, height: int = H) -> dict:
    """把一个 beat 渲染成 PNG 序列（RGBA，叠加类背景透明）。"""
    dur = float(beat["end"]) - float(beat["start"])
    n = max(2, int(round(dur * fps)))
    scene_dir = os.path.join(out_dir, beat["id"])
    os.makedirs(scene_dir, exist_ok=True)
    spec = beat["spec"]
    for i in range(n):
        img = templates.render(spec, theme, i / fps, dur, width, height)
        img.save(os.path.join(scene_dir, f"f_{i + 1:04d}.png"))
    return {"id": beat["id"], "dir": scene_dir, "count": n,
            "start": float(beat["start"]), "end": float(beat["end"]),
            "type": beat["type"]}


def _render_one(args) -> dict:
    beat, theme, out_dir = args
    return render_beat(beat, theme, out_dir)


def render_all(beats: list[dict], theme: Theme, out_dir: str, jobs: int = 4,
               only: list[str] | None = None) -> list[dict]:
    os.makedirs(out_dir, exist_ok=True)
    targets = [b for b in beats if not only or b["id"] in only]
    if jobs <= 1 or len(targets) <= 1:
        return [render_beat(b, theme, out_dir) for b in targets]
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        return list(ex.map(_render_one, [(b, theme, out_dir) for b in targets]))


# ------------------------------------------------------------- 竖屏背景板 ----
def make_board(theme: Theme, out_path: str, width: int = 1080, height: int = 1920) -> str:
    from PIL import ImageFilter

    img = Image.new("RGBA", (width, height), hex2rgba(theme.vertical_board))
    if theme.vertical_grid:
        d = ImageDraw.Draw(img)
        step = int(theme.raw.get("grid_step", 48) * 1.4)
        for x in range(0, width, step):
            d.line([(x, 0), (x, height)], fill=hex2rgba(theme.vertical_grid, 110), width=1)
        for y in range(0, height, step):
            d.line([(0, y), (width, y)], fill=hex2rgba(theme.vertical_grid, 110), width=1)

    # 成片框的位置：满宽、上下居中；给它一层浅阴影 + 细边，让"框感"出来
    fh = int(width * 9 / 16)
    top = (height - fh) // 2
    sh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rectangle([0, top - 10, width, top + fh + 10], fill=hex2rgba("#000000", 34))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    d.rectangle([0, top, width, top + fh], outline=hex2rgba(theme.ink, 40), width=2)
    img.convert("RGB").save(out_path)
    return out_path


# ------------------------------------------------------------------ 合成 ----
def _t(t: float) -> str:
    return f"{max(float(t), 0):.3f}"


def _esc(path: str) -> str:
    return path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def build_master(video: str, scenes: list[dict], sfx: list[dict], out_path: str,
                 captions: list[dict] | None = None, start: float = 0.0,
                 end: float | None = None, crf: int = 18, fps: int = FPS) -> str:
    """横屏母版：原片 + B-roll 覆盖 + 花字叠加 + 字幕 + 音效，响度 -16 LUFS。"""
    span = None if end is None else max(0.5, end - start)
    inputs: list[str] = []
    if start > 0:
        inputs += ["-ss", _t(start)]
    if span:
        inputs += ["-t", _t(span)]
    inputs += ["-i", video]

    scene_index, sfx_index = [], []
    nxt = 1
    for s in scenes:
        inputs += ["-framerate", str(fps), "-start_number", "1",
                   "-i", os.path.join(s["dir"], "f_%04d.png")]
        scene_index.append((nxt, s))
        nxt += 1
    cap_index = []
    for c in (captions or []):
        dur = max(0.2, c["end"] - c["start"])
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", c["path"]]
        cap_index.append((nxt, c))
        nxt += 1
    for s in sfx:
        inputs += ["-i", s["path"]]
        sfx_index.append((nxt, s))
        nxt += 1

    chain = [
        f"[0:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,"
        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1[base]"
    ]
    prev = "base"
    for k, (vi, s) in enumerate(scene_index):
        st = max(0.0, s["start"] - start)
        en = max(0.0, s["end"] - start)
        if en <= st:
            continue
        lab = f"s{k}"
        chain.append(f"[{vi}:v]setpts=PTS-STARTPTS+{_t(st)}/TB[{lab}]")
        out = f"v{k}"
        chain.append(f"[{prev}][{lab}]overlay=enable='between(t,{_t(st)},{_t(en)})'[{out}]")
        prev = out

    for k, (ci, c) in enumerate(cap_index):
        st = max(0.0, c["start"])
        en = max(st + 0.1, c["end"])
        lab = f"c{k}"
        chain.append(f"[{ci}:v]fps={fps},setpts=PTS-STARTPTS+{_t(st)}/TB[{lab}]")
        out = f"vc{k}"
        chain.append(f"[{prev}][{lab}]overlay=enable='between(t,{_t(st)},{_t(en)})'[{out}]")
        prev = out

    # 音频
    parts = ["[0:a]"]
    for k, (ai, s) in enumerate(sfx_index):
        at = int(max(0.0, s["start"] - start) * 1000)
        lab = f"a{k}"
        chain.append(f"[{ai}:a]adelay={at}|{at},volume=0.5[{lab}]")
        parts.append(f"[{lab}]")
    if len(parts) > 1:
        chain.append("".join(parts) + f"amix=inputs={len(parts)}:duration=first:normalize=0[am]")
        chain.append("[am]loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    else:
        chain.append("[0:a]loudnorm=I=-16:TP=-1.5:LRA=11[aout]")

    fc = "; ".join(chain)
    cmd = (["ffmpeg", "-y", "-v", "error", "-stats"] + inputs
           + ["-filter_complex", fc, "-map", f"[{prev}]", "-map", "[aout]",
              "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
              "-shortest", out_path])
    _run(cmd, "横屏母版")
    return out_path


def build_vertical(master: str, board_png: str, out_path: str, crf: int = 18,
                   mode: str = "board", fps: int = FPS) -> str:
    """横屏母版 → 竖屏：board = 满宽 + 上下背景板；crop = 居中裁 9:16。"""
    if mode == "crop":
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", master,
               "-vf", "scale=-2:1920,crop=1080:1920:(iw-1080)/2:0",
               "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
               "-pix_fmt", "yuv420p", "-c:a", "copy", out_path]
    else:
        fc = "[0:v]scale=1080:-2[fg];[1:v][fg]overlay=0:(H-h)/2:shortest=1[vout]"
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", master, "-loop", "1", "-i", board_png,
               "-filter_complex", fc, "-map", "[vout]", "-map", "0:a",
               "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
               "-pix_fmt", "yuv420p", "-c:a", "copy", out_path]
    _run(cmd, "竖屏版")
    return out_path


def _run(cmd: list[str], what: str):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = (proc.stderr or "")[-1200:]
        raise RuntimeError(f"{what} 合成失败：{tail}")
