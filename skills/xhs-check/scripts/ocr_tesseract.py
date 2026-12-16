#!/usr/bin/env python3
"""外部 OCR：tesseract 抽帧识别，产出 --ocr-json / --cover-json 可用的 JSON。

用途：这台机器的 Command Line Tools 自带 Swift 模块冲突（SwiftBridging 在 module.modulemap
和 bridging.modulemap 里重复定义），内置 vision_ocr.swift 编不过。此脚本用 tesseract
（chi_sim+eng）替代，产物结构照 opc_core._run_ocr 的帧格式，可直接喂给：
  python3 scripts/preflight_check.py ... --ocr-json frames.json --cover-json cover.json

用法：
  python3 scripts/ocr_tesseract.py video.mp4 out.json [每几秒抽一帧=3]
  python3 scripts/ocr_tesseract.py cover.png cover.json 999   # 单张图（封面）

局限：
- 不生成 desktop_edges 的边缘标注，CW-XHS-DESKTOP-EDGE 不会被检查（外部 OCR 本就没有边缘特征）。
- 识别质量低于 Apple Vision，域名、小字号图标需要人工复核；不要用它替代人工看关键片段。
"""

import json, subprocess, sys, re, tempfile, pathlib, os

def ocr_image(path, lang="chi_sim+eng", psm=3):
    p = subprocess.run(["tesseract", str(path), "stdout", "-l", lang, "--psm", str(psm), "tsv"],
                       capture_output=True, text=True)
    if p.returncode:
        return None, p.stderr[-200:]
    lines = {}
    for row in p.stdout.splitlines()[1:]:
        parts = row.split("\t")
        if len(parts) != 12:
            continue
        level, page, block, par, ln, word, left, top, width, height, conf, text = parts
        if level != "5" or not text.strip():
            continue
        try:
            conf = float(conf)
        except ValueError:
            continue
        if conf < 0:
            continue
        key = (block, par, ln)
        lines.setdefault(key, []).append((text, conf, int(left), int(top), int(width), int(height)))
    return lines, None

def build(video, out, interval=3.0, width=1080):
    dur = float(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=duration","-of","default=nw=1:nk=1",video], text=True).strip())
    frames = []
    with tempfile.TemporaryDirectory(prefix="tocr-") as d:
        subprocess.run(["ffmpeg","-nostdin","-nostats","-loglevel","error","-i",video,
            "-vf",f"fps=1/{interval},scale='min({width},iw)':-2","-q:v","3",f"{d}/f%07d.jpg"], check=True)
        files = sorted(pathlib.Path(d).glob("f*.jpg"))
        W, H = None, None
        for i, f in enumerate(files):
            t = round(i * interval, 3)
            if W is None:
                from PIL import Image
                with Image.open(f) as im: W, H = im.size
            lines, err = ocr_image(f)
            if err:
                frames.append({"t": t, "error": err, "confidence": [], "lines": [], "weight_s": interval})
                continue
            out_lines, confs = [], []
            for key, words in sorted(lines.items()):
                txt = ""
                for w, c, x, y, ww, hh in words:
                    if re.match(r"[A-Za-z0-9]", w) and txt and re.match(r"[A-Za-z0-9]", txt[-1]):
                        txt += " " + w
                    else:
                        txt += w
                if not txt.strip(): continue
                x0 = min(w[2] for w in words)/W; y0 = min(w[3] for w in words)/H
                x1 = max(w[2]+w[4] for w in words)/W; y1 = max(w[3]+w[5] for w in words)/H
                out_lines.append([txt, [round(x0,4), round(y0,4), round(min(1,x1-x0),4), round(min(1,y1-y0),4)]])
                confs.append(round(sum(w[1] for w in words)/len(words)/100, 4))
            frames.append({"t": t, "error": None, "confidence": confs, "lines": out_lines,
                           "regular": True, "weight_s": interval})
    pathlib.Path(out).write_text(json.dumps(frames, ensure_ascii=False), encoding="utf-8")
    print(f"{video} -> {out}: {len(frames)} frames, {sum(len(f['lines']) for f in frames)} lines, {round(dur,1)}s")

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv)>3 else 3.0)
