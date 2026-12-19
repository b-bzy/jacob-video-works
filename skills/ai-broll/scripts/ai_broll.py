#!/usr/bin/env python3
"""ai-broll —— 口播原片 → 自动 B-roll 包装 → 横屏/竖屏成片。

用法（在 skill 目录下）：
  python3 scripts/ai_broll.py packs
  python3 scripts/ai_broll.py plan  --video 原片.mp4 --work 工作区 --style whiteboard
  python3 scripts/ai_broll.py run   --video 原片.mp4 --work 工作区 --style whiteboard \
                                    --name 作品名 --out 交付目录 --yes
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import asr, captions, compose, detect, plan as planner, sfx as sfxlib
from engine.look import load_pack, list_packs

FPS, W, H = 30, 1920, 1080


def _work(args) -> str:
    os.makedirs(args.work, exist_ok=True)
    return args.work


def _ensure_words(args) -> dict:
    """转写结果缓存到 work/asr.json。"""
    path = os.path.join(args.work, "asr.json")
    if args.transcript:
        with open(args.transcript, encoding="utf-8") as f:
            data = json.load(f)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        return data
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    print(f"→ 转写中：{args.video}")
    data = asr.transcribe(args.video, args.work, model=args.model, language=args.language)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"  转写完成：{path}")
    return data


def cmd_packs(_args):
    for name, label in list_packs():
        print(f"{name}\t{label}")


def cmd_plan(args):
    _work(args)
    data = _ensure_words(args)
    words = asr.load_words(data)
    total = args.duration or (words[-1]["end"] if words else 0)
    p = planner.plan(words, total, style=args.style, density=args.density,
                     max_full_ratio=args.max_full)
    out = os.environ.get("AI_BROLL_PLAN") or os.path.join(args.work, "beats.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=1)
    md = planner.to_markdown(p)
    md_path = os.path.join(args.work, "特效表格.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(md)
    print(f"→ {out}\n→ {md_path}")


def cmd_run(args):
    _work(args)
    if not args.yes:
        print("还没确认特效表格。先跑 `plan` 看表格，确认后加 --yes 再跑。")
        return 1
    data = _ensure_words(args)
    beats_path = args.beats or os.path.join(args.work, "beats.json")
    if os.path.exists(beats_path) and not args.replan:
        with open(beats_path, encoding="utf-8") as f:
            p = json.load(f)
        print(f"→ 用已有分镜：{beats_path}（要重排加 --replan）")
    else:
        words = asr.load_words(data)
        total = args.duration or (words[-1]["end"] if words else 0)
        p = planner.plan(words, total, style=args.style, density=args.density,
                         max_full_ratio=args.max_full)
        with open(beats_path, "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, indent=1)
        print(f"→ 新分镜：{beats_path}")
    theme = load_pack(args.style)

    # 花字/卡片的位置：给了 auto（或缺失）就按这一秒画面哪块最干净来放
    for b in p.get("beats", []):
        spec = b.get("spec", {})
        if b.get("type") in ("keyword_card", "term_card", "number_badge"):
            if args.auto_pos or spec.get("pos") in (None, "", "auto"):
                spec["pos"] = detect.pick_position(args.video, b["start"] + 0.4)
                print(f"   {b['id']} 位置 → {spec['pos']}")

    print(f"→ 渲染 {len(p['beats'])} 个场景")
    scenes = compose.render_all(p["beats"], theme, os.path.join(args.work, "scenes"),
                                jobs=args.jobs)

    scene_dir = os.path.join(args.work, "scenes.json")
    with open(scene_dir, "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=1)

    cap_cues = []
    want_caps = args.captions in ("on", "fill")
    if args.captions == "auto":
        burned = detect.has_burned_subtitles(args.video)
        if burned is None:
            print("→ 字幕：没装 tesseract，默认加（原片可能已有字幕，事后可复查）")
            want_caps = True
        elif burned:
            print("→ 字幕：检测到原片已有烧死字幕，本次不加（要加用 --captions on）")
            want_caps = False
        else:
            print("→ 字幕：原片没有字幕，自动加")
            want_caps = True
    if want_caps:
        cap_cues = captions.build_caption_pngs(
            data.get("segments", []), theme, os.path.join(args.work, "captions"),
            width=W, height=H, max_chars=theme.caption.max_chars, shift=args.start)
        if args.captions == "fill":
            # 只在整屏 B-roll 的时间段里烧字幕：原片本来有字幕，整屏盖住时补回来
            full = [(b["start"] - args.start, b["end"] - args.start)
                    for b in p["beats"] if b["type"] not in
                    ("keyword_card", "term_card", "number_badge")]
            kept = []
            for c in cap_cues:
                for (a, b) in full:
                    s0, s1 = max(c["start"], a), min(c["end"], b)
                    if s1 - s0 > 0.25:
                        kept.append({**c, "start": s0, "end": s1})
            cap_cues = kept
        if cap_cues:
            theme.raw["caption_on"] = True
        print(f"→ 字幕：{len(cap_cues)} 条")

    cues = []
    if not args.no_sfx:
        for b in p["beats"]:
            name = b["spec"].get("sfx", "pop")
            path = sfxlib.ensure(name, args.work)
            if path:
                cues.append({"start": b["start"], "path": path})

    out_dir = args.out or args.work
    os.makedirs(out_dir, exist_ok=True)
    name = args.name or os.path.basename(args.video).rsplit(".", 1)[0]
    master = os.path.join(out_dir, f"{name}_横屏B站版.mp4")
    vertical = os.path.join(out_dir, f"{name}_竖屏版.mp4")
    print("→ 合成横屏母版")
    compose.build_master(args.video, scenes, cues, master, captions=cap_cues,
                         start=args.start, end=args.end, crf=args.crf)
    board = compose.make_board(theme, os.path.join(args.work, "board.png"))
    print("→ 合成竖屏版")
    compose.build_vertical(master, board, vertical, crf=args.crf, mode=args.vertical)
    print(f"\n成片：\n  {master}\n  {vertical}")
    return 0


def main():
    ap = argparse.ArgumentParser(prog="ai_broll")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("packs", help="列出风格包")
    p.set_defaults(func=cmd_packs)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--video", required=True)
    common.add_argument("--work", default="work")
    common.add_argument("--style", default="whiteboard")
    common.add_argument("--density", default="normal", choices=["sparse", "normal", "dense"])
    common.add_argument("--max-full", type=float, default=0.45)
    common.add_argument("--duration", type=float, default=None)
    common.add_argument("--model", default=asr.DEFAULT_MODEL)
    common.add_argument("--language", default="zh")
    common.add_argument("--transcript", default=None, help="复用已有 ASR JSON")

    a = sub.add_parser("plan", parents=[common], help="出特效表格")
    a.set_defaults(func=cmd_plan)

    b = sub.add_parser("run", parents=[common], help="渲染并出成片")
    b.add_argument("--out", default=None)
    b.add_argument("--name", default=None)
    b.add_argument("--yes", action="store_true")
    b.add_argument("--jobs", type=int, default=4)
    b.add_argument("--crf", type=int, default=18)
    b.add_argument("--start", type=float, default=0.0)
    b.add_argument("--beats", default=None, help="指定 beats.json（默认用 work/beats.json）")
    b.add_argument("--replan", action="store_true", help="忽略已有 beats.json 重新规划")
    b.add_argument("--auto-pos", action="store_true", help="花字位置全部自动避让")
    b.add_argument("--end", type=float, default=None)
    b.add_argument("--vertical", default="board", choices=["board", "crop"])
    b.add_argument("--captions", default="auto", choices=["auto", "on", "off", "fill"],
                   help="auto=检测原片字幕；on=全加；off=不加；fill=只在整屏 B-roll 段加")
    b.add_argument("--no-sfx", action="store_true")
    b.set_defaults(func=cmd_run)

    args = ap.parse_args()
    sys.exit(args.func(args) or 0)


if __name__ == "__main__":
    main()
