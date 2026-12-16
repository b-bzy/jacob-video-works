#!/usr/bin/env python3
"""单集质检：拆完之后，逐集检查「像不像一集」「会不会跟别集撞开头」。

用法：
  python3 check_episodes.py <e1.md> <e2.md> ... [--cpm 280] [--digits 12]

检查项：
  1. 字数与估算时长
  2. 数字个数（每集上限 --digits，默认 12）
  3. 单段数字超 2 个的段落数（听觉过载）
  4. 未解释的英文缩写（术语候选，提示人工确认是否要加"就是……"）
  5. 集间开头相似度（防三集开头雷同）
  6. 结尾是否留了承接钩子
"""
import re
import sys


def cn_len(t):
    return len(re.sub(r"[#*>`|\-—\s]", "", t))


def body_of(path):
    raw = open(path, encoding="utf-8", errors="ignore").read()
    if "### " in raw:
        raw = raw[raw.index("### "):]
    for m in ("\n---\n\n## 附", "\n## 附"):
        if m in raw:
            raw = raw.split(m, 1)[0]
    return raw


def first_sents(body, n=2):
    txt = re.sub(r"^###.*$", "", body, flags=re.M).strip()
    sents = [s.strip() for s in re.split(r"[。！？]", txt) if s.strip()]
    return "。".join(sents[:n])


def bigrams(s):
    s = re.sub(r"\s", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def jaccard(a, b):
    A, B = bigrams(a), bigrams(b)
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cpm = 280
    digits_cap = 20   # 数据型单集允许到 20；纯叙事单集建议 12（用 --digits 覆盖）
    for i, a in enumerate(sys.argv):
        if a == "--cpm":
            cpm = int(sys.argv[i + 1])
        if a == "--digits":
            digits_cap = int(sys.argv[i + 1])
    if not args:
        print(__doc__)
        sys.exit(1)

    opens, closes = [], []
    print(f"\n{'集':<28}{'字数':>6}{'时长':>8}{'数字':>6}{'超载段':>7}")
    print("-" * 58)
    for p in args:
        b = body_of(p)
        n = cn_len(b)
        raw_digits = len(re.findall(r"[0-9０-９]+(?:\.[0-9]+)?", b))
        over = 0
        for para in re.split(r"\n\s*\n", b):
            if len(re.findall(r"[0-9０-９]+", para)) > 2:
                over += 1
        name = p.split("/")[-1][:26]
        flag = "⚠️" if raw_digits > digits_cap else "  "
        print(f"{name:<28}{n:>6}{n / cpm:>7.1f}m{raw_digits:>6}{over:>7}  {flag}")
        opens.append(first_sents(b))
        tail = [s.strip() for s in re.split(r"[。！？]", b) if s.strip()]
        closes.append("。".join(tail[-2:]))

    print("\n【集间开头相似度】（>0.25 视为雷同，需换钩子）")
    for i in range(len(opens)):
        for j in range(i + 1, len(opens)):
            sim = jaccard(opens[i], opens[j])
            mark = "⚠️ 雷同" if sim > 0.25 else ""
            print(f"  E{i+1} vs E{j+1}: {sim:.2f} {mark}")

    print("\n【开场句】")
    for i, o in enumerate(opens, 1):
        print(f"  E{i}: {o[:60]}")

    print("\n【结尾句】（非末集要留钩子；末集应收在结论/行动，不需要钩子）")
    hooks = ("下一集", "下集", "接下来", "先说", "答案", "问题")
    for i, c in enumerate(closes, 1):
        c = c.replace("**", "")
        has = any(h in c for h in hooks)
        if i == len(closes):
            print(f"  E{i}: {c[:60]}  {'（末集，不需要钩子）'}")
        else:
            print(f"  E{i}: {c[:60]}  {'✓ 有钩子' if has else '⚠️ 无钩子'}")

    print("\n【数字上限】默认 20（数据型集）；叙事型建议 --digits 12")
    print("\n【术语候选】（英文缩写/大写词，确认是否首次出现即解释）")
    for p in args:
        b = body_of(p)
        terms = sorted(set(re.findall(r"[A-Za-z]{2,}", b)))
        terms = [t for t in terms if t not in ("AI", "GW", "token")]
        if terms:
            print(f"  {p.split('/')[-1][:26]}: {', '.join(terms[:10])}")


if __name__ == "__main__":
    main()
