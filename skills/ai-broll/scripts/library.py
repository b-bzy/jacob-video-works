#!/usr/bin/env python3
"""B-roll 设计库查询：list / show / search / suggest / patterns。

库在 <工作区>/_公共/B-roll设计库/，机器索引是 index.json。

用法：
  python3 scripts/library.py list
  python3 scripts/library.py show compare
  python3 scripts/library.py search 对比
  python3 scripts/library.py suggest "这段在讲三个方案，哪个更轻"
  python3 scripts/library.py patterns
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_library() -> str:
    """从 skill 目录往上找到工作区，再进 _公共/B-roll设计库。"""
    root = HERE
    while root != "/" and not os.path.isdir(os.path.join(root, "skills", "ai-broll")):
        root = os.path.dirname(root)
    path = os.path.join(root, "_公共", "B-roll设计库")
    if not os.path.exists(path):
        raise SystemExit(f"没找到素材库：{path}")
    return path


def load() -> tuple[str, dict]:
    lib = find_library()
    with open(os.path.join(lib, "index.json"), encoding="utf-8") as f:
        return lib, json.load(f)


KEYWORDS = {
    "list_board": ["三个", "三种", "几个", "方案", "包括", "盘点", "清单", "分为", "哪几种"],
    "compare": ["对比", "而不是", "以前", "现在", "误区", "区别", "哪个好", "相比"],
    "step_diagram": ["第一步", "首先", "然后", "接着", "流程", "步骤", "怎么做", "做法"],
    "term_card": ["叫做", "指的是", "模型", "概念", "定义", "这叫", "是什么"],
    "big_number": ["倍", "分钟", "小时", "天", "年", "从", "降到", "提升到"],
    "number_badge": ["次", "条", "个", "%", "百分"],
    "quote_board": ["本质", "关键", "不是", "才是", "所以", "一句话", "记住"],
}


def guess_types(text: str) -> list[str]:
    hits = []
    for t, kws in KEYWORDS.items():
        score = sum(1 for k in kws if k in text)
        if score:
            hits.append((score, t))
    hits.sort(reverse=True)
    return [t for _, t in hits] or ["keyword_card"]


def cmd_list(args):
    lib, idx = load()
    print(f"# {idx['name']}  ({idx['updated']})\n")
    print("## 零件")
    for t in idx["types"]:
        cover = "盖人" if t["covers_person"] else "不盖"
        d = f"{t['duration'][0]}-{t['duration'][1]}s"
        print(f"  {t['id']:16s} {t['name']:8s} {cover:4s} {d:7s} {'/'.join(t['when'])}")
    print("\n## 皮肤")
    for s in idx["styles"]:
        print(f"  {s['id']:12s} {s['name']:8s} {s['palette']:22s} {s['use']}")
    print("\n## 整套方案")
    for p in idx["patterns"]:
        print(f"  {p['id']} {p['name']:6s} {p['for']:18s} {' → '.join(p['sequence'])}")
    print(f"\n详情：{lib}/00-索引.md")


def cmd_show(args):
    _, idx = load()
    key = args.id
    for t in idx["types"]:
        if t["id"] == key or t["name"] == key:
            print(f"# {t['id']} · {t['name']}（{'全屏' if t['covers_person'] else '叠加'}）\n")
            print(f"用在：{'；'.join(t['when'])}")
            print(f"时长：{t['duration'][0]}-{t['duration'][1]} 秒")
            print("\n字段：")
            for k, v in t["fields"].items():
                print(f"  {k:8s} {v}")
            print(f"\n例句：{t['example']}")
            print("预览：")
            for p in t["preview"]:
                print(f"  {p}")
            return
    for p in idx["patterns"]:
        if p["id"].lower() == key.lower() or p["name"] == key:
            print(f"# 方案 {p['id']} · {p['name']}（{p['for']}）\n")
            for i, step in enumerate(p["sequence"], 1):
                print(f"  {i}. {step}")
            print(f"\n全屏占比建议：{p['fullscreen_ratio'][0] * 100:.0f}-{p['fullscreen_ratio'][1] * 100:.0f}%")
            return
    raise SystemExit(f"没有这个零件/方案：{key}（试试 list）")


def cmd_search(args):
    _, idx = load()
    q = args.query
    hits = []
    for t in idx["types"]:
        blob = " ".join([t["id"], t["name"], " ".join(t["when"]), t["example"]])
        if q in blob:
            hits.append(f"  零件  {t['id']:16s} {t['name']}  {t['example']}")
    for s in idx["styles"]:
        if q in s["name"] + s["use"] + s["id"]:
            hits.append(f"  皮肤  {s['id']:12s} {s['name']}  {s['use']}")
    for p in idx["patterns"]:
        if q in p["name"] + p["for"]:
            hits.append(f"  方案  {p['id']} {p['name']}  {p['for']}")
    for f in idx["copy_formulas"]:
        if q in f["name"] + f["shape"]:
            hits.append(f"  句式  {f['id']} {f['name']}  {f['shape']}")
    print(f"搜「{q}」：{len(hits)} 条")
    print("\n".join(hits) if hits else "  没有匹配")


def cmd_patterns(args):
    _, idx = load()
    for p in idx["patterns"]:
        print(f"\n## 方案 {p['id']} · {p['name']}（{p['for']}）")
        for i, step in enumerate(p["sequence"], 1):
            print(f"  {i}. {step}")
        lo, hi = p["fullscreen_ratio"]
        print(f"  全屏占比 {lo*100:.0f}-{hi*100:.0f}%")


def cmd_suggest(args):
    _, idx = load()
    text = args.text
    guessed = guess_types(text)
    print(f"输入：{text}\n建议零件：{', '.join(guessed)}\n")
    by_id = {t["id"]: t for t in idx["types"]}
    for i, g in enumerate(guessed[:3]):
        t = by_id[g]
        print(f"{i + 1}. {t['name']}（{g}）{t['duration'][0]}-{t['duration'][1]} 秒")
        print(f"   用在：{'；'.join(t['when'])}")
        print(f"   例句：{t['example']}")
        for f in idx["copy_formulas"]:
            if g in f["types"]:
                print(f"   句式：{f['shape']}")
        print()
    print("节奏底线：")
    r = idx["rules"]
    print(f"  · 一分钟 {r['beats_per_minute'][0]}-{r['beats_per_minute'][1]} 个节拍")
    print(f"  · 全屏 ≤ {int(r['fullscreen_ratio_max'] * 100)}%（实操 18-25%）")
    print(f"  · 开场 {r['first_beat_by_second']} 秒内给第一个画面")
    print(f"  · 不要连续两个全屏；不要抄口播原句")


def main():
    ap = argparse.ArgumentParser(prog="library")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(func=cmd_list)
    p = sub.add_parser("show", help="看一个零件或方案")
    p.add_argument("id")
    p.set_defaults(func=cmd_show)
    p = sub.add_parser("search")
    p.add_argument("query")
    p.set_defaults(func=cmd_search)
    p = sub.add_parser("patterns")
    p.set_defaults(func=cmd_patterns)
    p = sub.add_parser("suggest")
    p.add_argument("text")
    p.set_defaults(func=cmd_suggest)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
