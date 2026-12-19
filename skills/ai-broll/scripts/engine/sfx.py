"""音效：本地合成，不依赖素材库。

只做三件小事——上屏的"啵"、切换的"whoosh"、点击的"哒"。
"""
from __future__ import annotations

import math
import struct
import wave

import numpy as np

SR = 48000


def _write(path: str, samples: np.ndarray):
    samples = np.clip(samples, -1.0, 1.0)
    data = (samples * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def pop(path: str, freq: float = 620.0, dur: float = 0.12):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 28)
    tone = np.sin(2 * math.pi * freq * t) * 0.7 + np.sin(2 * math.pi * freq * 2 * t) * 0.2
    click = np.exp(-t * 90) * np.sin(2 * math.pi * 1800 * t) * 0.25
    _write(path, (tone * env + click) * 0.55)


def whoosh(path: str, dur: float = 0.42):
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = np.random.default_rng(5).normal(0, 1, n)
    # 简单一阶低通，频率随时间下降
    out = np.zeros(n)
    a = 0.02
    for i in range(n):
        a = 0.02 + 0.5 * (1 - i / n)
        out[i] = a * noise[i] + (1 - a) * (out[i - 1] if i else 0)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4
    _write(path, out * env * 0.7)


def click(path: str, dur: float = 0.05):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 120)
    tone = np.sin(2 * math.pi * 2400 * t) * 0.5
    _write(path, tone * env * 0.6)


KINDS = {"pop": pop, "whoosh": whoosh, "click": click, "none": None}


def ensure(name: str, out_dir: str) -> str | None:
    """生成（或复用）一个音效文件，返回 wav 路径。"""
    fn = KINDS.get(name)
    if fn is None:
        return None
    path = f"{out_dir}/sfx_{name}.wav"
    fn(path)
    return path
