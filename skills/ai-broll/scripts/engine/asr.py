"""转写：本地 mlx_whisper（带词级时间戳），失败时给出明确出路。"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys

DEFAULT_MODEL = "mlx-community/whisper-large-v3-turbo"
HERE = os.path.dirname(os.path.abspath(__file__))


def _have(binary: str) -> bool:
    return shutil.which(binary) is not None


def extract_audio(video: str, out_wav: str) -> str:
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", out_wav]
    subprocess.run(cmd, check=True)
    return out_wav


def transcribe(video: str, work_dir: str, model: str = DEFAULT_MODEL,
               language: str = "zh") -> dict:
    """返回 {'segments': [...], 'text': str}；词级时间戳在同一文件里。"""
    os.makedirs(work_dir, exist_ok=True)
    wav = os.path.join(work_dir, "audio16k.wav")
    if not os.path.exists(wav):
        extract_audio(video, wav)
    if not _have("mlx_whisper"):
        raise RuntimeError(
            "没有 mlx_whisper。装：pipx install mlx-whisper（或在有网机器上跑一次）"
        )
    if os.environ.get("AI_BROLL_HF"):
        cache = os.environ["AI_BROLL_HF"]
    else:
        root = HERE
        while root != "/" and not os.path.isdir(os.path.join(root, "skills", "ai-broll")):
            root = os.path.dirname(root)
        cache = os.path.join(root, "_公共", "工具", "ai-broll", ".cache", "hf")
    os.makedirs(cache, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("HF_HOME", cache)
    if os.environ.get("HF_ENDPOINT"):
        env["HF_ENDPOINT"] = os.environ["HF_ENDPOINT"]
    out_name = "asr"
    cmd = ["mlx_whisper", wav, "--model", model, "--language", language,
           "--output-format", "json", "--output-dir", work_dir,
           "--output-name", out_name, "--word-timestamps", "True"]
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-800:]
        raise RuntimeError(f"mlx_whisper 失败：{tail}")
    path = os.path.join(work_dir, f"{out_name}.json")
    if not os.path.exists(path):
        cands = [p for p in glob.glob(os.path.join(work_dir, "*.json"))
                 if not p.endswith("beats.json")]
        if cands:
            path = max(cands, key=os.path.getmtime)
        else:
            raise RuntimeError(
                "mlx_whisper 没有产出 json。通常是模型没下下来：\n"
                f"  export HF_ENDPOINT=https://hf-mirror.com  # 然后重跑\n"
                f"  原始输出：{(proc.stdout or '')[-400:]}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["text"] = data.get("text", "").strip()
    return data


def load_words(asr: dict) -> list[dict]:
    """把 whisper 的 segments/words 摊平成词流，统一成 {start,end,text}。"""
    words = []
    for seg in asr.get("segments", []):
        ws = seg.get("words")
        if ws:
            for w in ws:
                words.append({"start": float(w["start"]), "end": float(w["end"]),
                              "text": str(w.get("word", w.get("text", "")))})
        else:
            text = str(seg.get("text", ""))
            words.append({"start": float(seg["start"]), "end": float(seg["end"]), "text": text})
    return words
