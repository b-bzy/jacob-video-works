#!/usr/bin/env python3
"""拆分方案计算器：把一份长稿的「节」映射到「集」，算出每集该补多少、该砍多少。

用法：
  python3 plan_split.py <长稿.md> --episodes 3 --map "1-3,4-6,7-11" [--cpm 280] [--band 10]

  --map   节号分配，逗号分隔每集，用 - 表示区间（如 1-3,4-6,7-11）
  --cpm   口播语速，默认 280 字/分钟
  --band  每集允许的时长带宽（%），默认 ±10

输出：节清单（含字数）、每集预算与缺口（该补/该砍多少字）、全文净差。
"""
import re
import sys


def parse_args(argv):
    a = {"file": None, "episodes": 3, "map": None, "cpm": 280, "band": 10,
         "per_min": None, "durations": None}
    positional = []
    i = 0
    while i < len(argv):
        if argv[i] == "--episodes":
            a["episodes"] = int(argv[i + 1]); i += 2
        elif argv[i] == "--map":
            a["map"] = argv[i + 1]; i += 2
        elif argv[i] == "--cpm":
            a["cpm"] = int(argv[i + 1]); i += 2
        elif argv[i] == "--band":
            a["band"] = int(argv[i + 1]); i += 2
        elif argv[i] == "--per-min":
            a["per_min"] = float(argv[i + 1]); i += 2
        elif argv[i] == "--durations":
            a["durations"] = [float(x) for x in argv[i + 1].split(",")]; i += 2
        else:
            positional.append(argv[i]); i += 1
    if positional:
        a["file"] = positional[0]
    return a


def cn_len(text):
    return len(re.sub(r"[#*>`|\-—\s]", "", text))


def sections(path):
    raw = open(path, encoding="utf-8", errors="ignore").read()
    if "## 正文" in raw:
        raw = raw.split("## 正文", 1)[1]
    for m in ("\n## 附", "\n## 附录"):
        if m in raw:
            raw = raw.split(m, 1)[0]
    parts = re.split(r"\n### ", raw)
    out = []
    for p in parts[1:]:
        title = p.split("\n")[0].strip()
        out.append((title, cn_len(p)))
    return out


def parse_map(spec, n_sections):
    eps = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if "-" in chunk:
            s, e = chunk.split("-", 1)
            eps.append(list(range(int(s), int(e) + 1)))
        else:
            eps.append([int(chunk)])
    bad = [x for ep in eps for x in ep if x < 1 or x > n_sections]
    if bad:
        raise SystemExit(f"节号越界：{bad}（本稿共 {n_sections} 节）")
    return eps


def main():
    a = parse_args(sys.argv[1:])
    if not a["file"] or not a["map"]:
        print(__doc__)
        sys.exit(1)

    secs = sections(a["file"])
    total = sum(n for _, n in secs)
    print(f"\n原稿正文：{total} 字 ≈ {total / a['cpm']:.1f} 分钟（{a['cpm']} 字/分）")
    print(f"节数：{len(secs)}\n")

    print(f"{'#':>2}  {'字数':>6}  {'占比':>6}  标题")
    for idx, (title, n) in enumerate(secs, 1):
        print(f"{idx:>2}  {n:>6}  {n / total * 100:>5.1f}%  {title[:40]}")

    eps = parse_map(a["map"], len(secs))
    if len(eps) != a["episodes"]:
        print(f"\n⚠️ --map 给了 {len(eps)} 集，--episodes 是 {a['episodes']}，按 map 为准")

    print("\n" + "=" * 62)
    grand_budget = 0
    for i, sec_ids in enumerate(eps, 1):
        avail = sum(secs[x - 1][1] for x in sec_ids)
        if a["durations"] and i <= len(a["durations"]):
            target_min = a["durations"][i - 1]
        elif a["per_min"]:
            target_min = a["per_min"]
        else:
            target_min = avail / a["cpm"]   # 未指定目标时，按现有篇幅算（差额恒为 0，仅看占比）
        budget = int(target_min * a["cpm"])
        lo, hi = int(budget * (1 - a["band"] / 100)), int(budget * (1 + a["band"] / 100))
        grand_budget += budget
        diff = budget - avail
        tag = f"需补 {diff} 字" if diff > 60 else (f"需砍 {-diff} 字" if diff < -60 else "刚好")
        print(f"E{i}  节 {sec_ids}")
        print(f"   现有 {avail} 字 ≈ {avail / a['cpm']:.1f} 分钟")
        print(f"   目标 {target_min:.1f} 分钟 = {budget} 字（带宽 {lo}–{hi}）")
        print(f"   差额 {diff:+d} 字 → {tag}")
        print()

    print("=" * 62)
    print(f"合计可用 {total} 字 ≈ {total / a['cpm']:.1f} 分钟")
    print(f"合计预算 {grand_budget} 字 ≈ {grand_budget / a['cpm']:.1f} 分钟")
    net = grand_budget - total
    print(f"全文净差 {net:+d} 字 → " + ("拆分必须净删 %.1f%%" % (-net / total * 100) if net < 0 else "拆分后要净增 %.1f%%（补场景/补钩子）" % (net / total * 100)))
    print("\n提示：补的部分优先补「人」和「场景」，砍的部分优先砍「数字」和「枝节」。")


if __name__ == "__main__":
    main()
