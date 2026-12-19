"""小检测：原片里是不是已经有烧死的字幕。

有字幕再叠一层 = 双层字幕，宁可先关掉。
用 tesseract（本机已装 chi_sim）抽几帧看底部带状区域，慢但便宜。
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile

CJK_RANGE = [(0x4E00, 0x9FFF)]

# 花字可用的位置 → 取样框（相对画面，x, y, w, h）
POS_REGIONS = {
    "top-left": (0.05, 0.08, 0.34, 0.24),
    "top-right": (0.61, 0.08, 0.34, 0.24),
    "mid-left": (0.05, 0.30, 0.34, 0.26),
    "mid-right": (0.61, 0.30, 0.34, 0.26),
    "bottom-left": (0.06, 0.62, 0.34, 0.22),
    "bottom-right": (0.60, 0.62, 0.34, 0.22),
}


def _has_cjk(text: str) -> bool:
    return any(0x4E00 <= ord(ch) <= 0x9FFF for ch in text)


def has_burned_subtitles(video: str, samples: int = 6, band: tuple[float, float] = (0.74, 0.94)) -> bool | None:
    """True/False；没有 tesseract 就返回 None（未知）。"""
    if shutil.which("tesseract") is None or shutil.which("ffmpeg") is None:
        return None
    tmp = tempfile.mkdtemp(prefix="aibroll_ocr_")
    try:
        dur = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", video],
            capture_output=True, text=True).stdout.strip() or 0)
        if dur <= 0:
            return None
        times = [dur * (i + 1) / (samples + 1) for i in range(samples)]
        hits = 0
        for i, t in enumerate(times):
            png = os.path.join(tmp, f"f{i}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video,
                            "-frames:v", "1", "-vf",
                            f"crop=iw:ih*{band[1] - band[0]:.3f}:0:ih*{band[0]:.3f}",
                            png], check=True)
            out = subprocess.run(["tesseract", png, "stdout", "-l", "chi_sim", "--psm", "6"],
                                 capture_output=True, text=True).stdout
            lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
            if any(_has_cjk(ln) and len([c for c in ln if _has_cjk(c)]) >= 4 for ln in lines):
                hits += 1
        return hits >= max(2, samples // 3)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def region_busy_scores(video: str, t: float) -> dict[str, float]:
    """看这一秒画面哪个区域"最乱"（梯度密度）：花字当然要放在最干净的地方。

    返回 {pos: score}，score 越低越干净。取画面失败就返回空 dict。
    """
    import numpy as np
    if shutil.which("ffmpeg") is None:
        return {}
    tmp = tempfile.mkdtemp(prefix="aibroll_pos_")
    try:
        png = os.path.join(tmp, "f.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.0, t):.3f}",
                        "-i", video, "-frames:v", "1", "-vf", "scale=640:-2", png], check=True)
        from PIL import Image
        img = Image.open(png).convert("L")
        a = np.asarray(img, dtype=np.float32)
        h, w = a.shape
        gy, gx = np.gradient(a)
        mag = np.hypot(gx, gy)
        out = {}
        for pos, (rx, ry, rw, rh) in POS_REGIONS.items():
            x0, y0 = int(rx * w), int(ry * h)
            x1, y1 = int((rx + rw) * w), int((ry + rh) * h)
            patch = mag[y0:min(y1, h), x0:min(x1, w)]
            out[pos] = float(patch.mean()) if patch.size else 999.0
        return out
    except Exception:
        return {}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pick_position(video: str, t: float, avoid_face_cam: bool = True) -> str:
    """挑一个最干净的花字位置；默认避开右上（摄像头/人脸常在那儿）。"""
    scores = region_busy_scores(video, t)
    if not scores:
        return "mid-left"
    order = ["mid-left", "bottom-left", "top-left", "mid-right", "bottom-right", "top-right"]
    if not avoid_face_cam:
        order = list(scores.keys())
    ranked = sorted(order, key=lambda p: scores.get(p, 999))
    return ranked[0]
