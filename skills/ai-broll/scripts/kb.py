#!/usr/bin/env python3
"""B-roll 决策知识库：给我一句话，告诉我配不配画面、出哪张方案卡。

库在 <工作区>/_公共/B-roll设计库/kb.json

  python3 scripts/kb.py match "我们会推荐三个方案，第一种是 markdown"
  python3 scripts/kb.py match "我们把它解决了再分享出来" --visual pip
  python3 scripts/kb.py card P03
  python3 scripts/kb.py positions
  python3 scripts/kb.py matrix

--visual: face(纯真人) / pip(真人+画中画) / screen(纯录屏) / packaged(已有字幕进度条) / vertical(竖屏源)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VISUALS = ["face", "pip", "screen", "packaged", "vertical"]

# 触发词强度：越能说明"这句有结构"，分越高
STRONG = {
    "第一步": 4, "第二步": 3, "首先": 4, "接下来": 1, "接着": 3, "然后": 3, "最后": 2,
    "流程": 3, "步骤": 3, "做法": 2,
    "叫做": 4, "指的是": 4, "也就是": 3, "所谓": 3, "这叫": 4, "定义为": 4,
    "三个": 3, "三种": 3, "几种": 3, "包括": 1, "分为": 1, "方案": 1, "盘点": 3,
    "相比": 3, "对比": 3, "而不是": 3, "两种": 3, "区别": 2,
    "以为": 4, "其实": 3, "误区": 4, "反而不": 4,
    "本质": 4, "所以": 2, "关键": 3, "记住": 3, "才是": 2, "道理": 2,
    "倍": 3, "降到": 3, "提升到": 3, "只有": 2,
    "轨道": 4, "分工": 3, "流水线": 3, "顺序": 2, "并行": 3,
    "今天讲": 3, "几类": 3, "几条": 2, "这一期": 2,
    "其中": 2, "尤其是": 2, "重点是": 3,
}


def find_root() -> str:
    root = HERE
    while root != "/" and not os.path.isdir(os.path.join(root, "skills", "ai-broll")):
        root = os.path.dirname(root)
    return root


def load() -> tuple[str, dict]:
    lib = os.path.join(find_root(), "_公共", "B-roll设计库")
    with open(os.path.join(lib, "kb.json"), encoding="utf-8") as f:
        return lib, json.load(f)


def norm(text: str) -> str:
    """去掉标点空格，做匹配用（「好，那接下来」= 「好那接下来」）。"""
    return re.sub(r"[\s\u3000，,。.！!？?；;：:、\"\"''（）()]", "", text)


def gate_check(text: str, kb: dict) -> list[str]:
    text = norm(text)
    hits = []
    for rule in kb["gate"]["skip"]:
        for p in rule["patterns"]:
            if norm(p) in text:
                hits.append(f"{rule['signal']}（「{p}」）— {rule['reason']}")
                break
    return hits


def score(text: str, kb: dict) -> list[tuple[int, dict]]:
    out = []
    t = norm(text)
    has_digit = bool(re.search(r"\d", text))
    for pb in kb["playbooks"]:
        s = 0
        why = []
        for p in pb["triggers"]:
            if p in t:
                s += STRONG.get(p, 1)
                why.append(p)
        if has_digit and pb["id"] in ("P06", "P07"):
            s += 2
            why.append("含阿拉伯数字")
        out.append((s, {**pb, "why": why}))
    out.sort(key=lambda x: -x[0])
    return out


def classify(text: str) -> str:
    """粗判这句话的形态：结构 / 词 / 数 / 结论。"""
    if any(k in text for k in ("第一步", "然后", "接着", "首先", "最后")):
        return "结构·流程"
    if any(k in text for k in ("三个", "几种", "包括", "分为")):
        return "结构·并列"
    if any(k in text for k in ("相比", "而不是", "以为", "其实")):
        return "结构·对比"
    if re.search(r"\d", text):
        return "数字"
    if any(k in text for k in ("本质", "所以", "关键", "记住")):
        return "结论"
    return "词/态度"


def visual_note(kb: dict, visual: str, pb: dict | None = None) -> str:
    rule = kb["visual_rules"].get(visual)
    if not rule:
        return ""
    if pb and pb["class"] == "overlay":
        return f"位置：{rule['overlay_pos']}；{rule['note']}"
    if pb and pb["class"] == "footage":
        return "这条要实拍：进拍摄清单，ai-broll 渲染不了"
    return f"全屏预算：{rule['fullscreen']}；{rule['note']}"


def cmd_match(args):
    _, kb = load()
    text = args.text.strip()
    gates = gate_check(text, kb)
    kinds = classify(text)
    ranked = score(text, kb)
    best = [r for r in ranked if r[0] > 0][:3]
    est = len(norm(text)) / 6.4

    print(f"输入：{text}")
    print(f"形态：{kinds}｜时长 {len(text)} 字（参考语速 6.4 字/秒 ≈ {len(text) / 6.4:.1f} 秒）\n")

    strong = best and best[0][0] >= 4
    if gates and not strong:
        print("判定：不配画面")
        for g in gates:
            print(f"  · {g}")
        print("  例外：如果它在故事转折位（以为→其实），可以升级成对比卡。")
        return

    if not best:
        print("判定：配，但只配花字（P09）")
        pb = next(p for p in kb["playbooks"] if p["id"] == "P09")
        print(f"  {pb['name']}｜{pb['duration'][0]}-{pb['duration'][1]} 秒")
        print(f"  文案：{pb['copy']}")
        print(f"  避坑：{pb['anti']}")
        print(f"  叙事位：{', '.join(pb['narrative'])}")
        if args.visual:
            print(f"  {visual_note(kb, args.visual, pb)}")
        return

    print("判定：配画面")
    if gates:
        print("  注意：这句话里有过渡/情绪词，画出画面时只取后半句的信息。")
    print()
    for i, (s, pb) in enumerate(best, 1):
        cls = {"fullscreen": "全屏", "overlay": "叠加（人物保留）", "footage": "实拍 · 需拍摄"}.get(
            pb["class"], pb["class"])
        print(f"{i}. {pb['id']} · {pb['name']}（{cls}）分数 {s}")
        if pb["why"]:
            print(f"   命中：{'、'.join(pb['why'])}")
        print(f"   时长：{pb['duration'][0]}-{pb['duration'][1]} 秒")
        print(f"   文案：{pb['copy']}")
        print(f"   叙事位：{', '.join(pb['narrative'])}")
        print(f"   避坑：{pb['anti']}")
        if est < pb["duration"][0] * 0.7:
            print(f"   ⚠ 这句只有约 {est:.1f} 秒，撑不满 {pb['duration'][0]}-{pb['duration'][1]} 秒：把下一句并进来，或降级成花字")
        elif est > pb["duration"][1] * 1.6:
            print(f"   ⚠ 这句约 {est:.1f} 秒，比卡片上限长：卡只覆盖前半句，或拆成两拍")
        if args.visual:
            print(f"   {visual_note(kb, args.visual, pb)}")
        print(f"   预览：{pb['preview']}")
        print()

    b = kb["budget"]
    print("预算底线：一分钟 4-6 个节拍；全屏 ≤45%（目标 18-25%）；不要连续两个全屏。")


def cmd_card(args):
    _, kb = load()
    key = args.id.upper()
    for pb in kb["playbooks"]:
        if pb["id"] == key:
            print(f"# {pb['id']} · {pb['name']}\n")
            kind = {"fullscreen": "全屏", "overlay": "叠加", "footage": "实拍"}.get(pb["class"], pb["class"])
            print(f"零件：{pb['type']}（{kind}，{'盖人' if pb['covers_person'] else '不盖人'}）")
            print(f"触发词：{'、'.join(pb['triggers']) or '（无固定词，看语义）'}")
            print(f"语义：{pb['semantic']}")
            print(f"叙事位：{', '.join(pb['narrative'])}")
            print(f"时长：{pb['duration'][0]}-{pb['duration'][1]} 秒")
            print("\n字段：")
            for k, v in pb["fields"].items():
                print(f"  {k:10s} {v}")
            print(f"\n文案模板：{pb['copy']}")
            print(f"预览：{pb['preview']}")
            print(f"避坑：{pb['anti']}")
            print(f"全文：{pb['doc']}")
            return
    raise SystemExit(f"没有这张卡：{args.id}（P01-P12）")


def cmd_positions(_args):
    _, kb = load()
    print("# 故事七站\n")
    for p in kb["narrative_positions"]:
        cards = "、".join(p["cards"])
        rule = f"｜规则：{p['rule']}" if p.get("rule") else ""
        print(f"- {p['name']}（{p['id']}）：{p['job']} → {cards}{rule}")


def cmd_matrix(_args):
    _, kb = load()
    print("# 决策矩阵速查\n")
    print(f"{'卡':4s}{'触发':28s}{'形态':10s}{'叙事位'}")
    for pb in kb["playbooks"]:
        trig = "、".join(pb["triggers"][:3]) or "（语义）"
        kind = {"fullscreen": "全屏", "overlay": "叠加", "footage": "实拍"}.get(pb["class"], pb["class"])
        print(f"{pb['id']:4s}{trig[:26]:28s}{kind:10s}{','.join(pb['narrative'])}")
    b = kb["budget"]
    print(f"\n预算：{b['beats_per_minute'][0]}-{b['beats_per_minute'][1]} 个/分钟｜全屏 ≤{int(b['fullscreen_ratio_max']*100)}%｜首画面 ≤{b['first_beat_by_second']}s")


def main():
    ap = argparse.ArgumentParser(prog="kb")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("match", help="一句台词 → 判定 + 方案卡")
    p.add_argument("text")
    p.add_argument("--visual", choices=VISUALS, default=None)
    p.set_defaults(func=cmd_match)
    p = sub.add_parser("card")
    p.add_argument("id")
    p.set_defaults(func=cmd_card)
    sub.add_parser("positions").set_defaults(func=cmd_positions)
    sub.add_parser("matrix").set_defaults(func=cmd_matrix)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
