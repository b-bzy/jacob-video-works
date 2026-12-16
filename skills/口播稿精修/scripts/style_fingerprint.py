#!/usr/bin/env python3
"""口播稿风格指纹：量化「这一版还像不像作者本人」。

用法：
    python3 style_fingerprint.py <稿.md> [对照稿.md] [--body]

--body  只统计正文（自动在「## 附」或「## 附录」处截断），附录里的表格不参与。

输出：每份稿的指纹指标；给了对照稿时输出差值 + 风格偏移判定。
"""
import re
import sys
import statistics

COLLOQUIAL = ["说白了", "其实", "你看", "就是说", "对吧", "嘛", "呢", "啊",
              "特别", "反正", "挺", "蛮", "咋", "搞", "弄"]
CONNECTORS = ["然后", "所以", "但是", "因为", "而且", "不过", "其实", "于是"]
METAPHOR = ["像", "好比", "就好比", "相当于", "跟…一样", "就像"]
HEDGES = ["我觉得", "我判断", "我估计", "大概", "可能", "差不多"]


def body_only(text: str) -> str:
    # 有「## 正文」就先从正文起算，避免把版本头/变更说明算进字数
    if "\n## 正文" in text:
        text = text.split("\n## 正文", 1)[1]
    for marker in ("\n## 附", "\n## 附录", "\n## 素材备注"):
        idx = text.find(marker)
        if idx != -1:
            text = text[:idx]
    return text


def clean(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^#+.*$", " ", text, flags=re.M)
    text = re.sub(r"\|.*?\|", " ", text)
    return text


def sentences(text: str):
    parts = re.split(r"[。！？!?\n]+", text)
    return [p.strip() for p in parts if len(p.strip()) >= 2]


def fingerprint(text: str) -> dict:
    t = clean(text)
    sents = sentences(t)
    chars = len(re.sub(r"\s", "", t))
    lens = [len(re.sub(r"\s", "", s)) for s in sents]
    q = t.count("?") + t.count("？")
    first_person = len(re.findall(r"我", t))
    digits = len(re.findall(r"[0-9０-９]", t))
    col = sum(t.count(w) for w in COLLOQUIAL)
    con = sum(t.count(w) for w in CONNECTORS)
    meta = sum(t.count(w) for w in METAPHOR)
    hedge = sum(t.count(w) for w in HEDGES)
    symmetry = sum(len(re.findall(pat, t)) for pat in (
        r"不是[^。]{1,12}[，,]是", r"一边[^。]{1,15}一边", r"不叫[^。]{1,10}叫"))
    short = sum(1 for l in lens if l < 8)
    long_ = sum(1 for l in lens if l > 35)
    asides = len(re.findall(r"（[^）]{2,40}）", t))
    per_k = lambda n: round(n / chars * 1000, 2) if chars else 0
    return {
        "字数": chars,
        "句数": len(sents),
        "平均句长": round(statistics.mean(lens), 1) if lens else 0,
        "句长中位数": round(statistics.median(lens), 1) if lens else 0,
        "最长句": max(lens) if lens else 0,
        "问句占比%": round(q / len(sents) * 100, 1) if sents else 0,
        "我/千字": per_k(first_person),
        "口语词/千字": per_k(col),
        "连接词/千字": per_k(con),
        "比喻词/千字": per_k(meta),
        "模糊限定/千字": per_k(hedge),
        "数字/千字": per_k(digits),
        "对仗句": symmetry,
        "短句<8": short,
        "长句>35": long_,
        "插话": asides,
        "其实/千字": per_k(t.count("其实")),
        "呢/千字": per_k(t.count("呢")),
    }


def judge(a: dict, b: dict, mode: str = "published", lenient: bool = False, shortform: bool = False):
    """mode:
    published — a 是作者已发布稿（同文体），判「像不像本人」
    prev      — a 是上一版，判「这一版改动幅度」
    raw       — a 是原始转写，不做风格判定，只给信息压缩率
    """
    def rel(k):
        if a[k] == 0:
            return 0
        return (b[k] - a[k]) / a[k] * 100

    if mode == "raw":
        ratio = round(b["字数"] / a["字数"] * 100, 1) if a["字数"] else 0
        return ("不判定", f"原始转写含口头填充，不能作风格基线；信息保留率 {ratio}%（字数 {a['字数']} → {b['字数']}）")

    MIN_CHARS = 2500  # 小样本保护：字数不足时，频次类指标方差过大，不参与判定
    keys = [("平均句长", 15, 30), ("我/千字", 20, 40), ("连接词/千字", 20, 40)]
    small = b["字数"] < MIN_CHARS
    if shortform:  # 单集口播（3-6 分钟）天然句子更短，句长带宽放宽
        keys = [("平均句长", 30, 45) if k[0] == "平均句长" else k for k in keys]
    if small:
        keys = [k for k in keys if k[0] != "我/千字" and k[0] != "连接词/千字"]
    if lenient:
        # 文体降级：基线文体不同（如拿书面稿对比口播稿）时，句长不参与扣分，只记录
        keys = [k for k in keys if k[0] != "平均句长"]
    if mode == "prev":
        keys += [("口语词/千字", 25, 50), ("数字/千字", 25, 50)]

    score, notes = 0, []
    for k, t1, t2 in keys:
        d = rel(k)
        if abs(d) > t2:
            score += 2
            notes.append(f"{k} {d:+.0f}%")
        elif abs(d) > t1:
            score += 1
            notes.append(f"{k} {d:+.0f}%")

    soft = []
    for k in ("口语词/千字", "数字/千字", "比喻词/千字"):
        if k not in [x[0] for x in keys]:
            d = rel(k)
            if abs(d) > 50:
                soft.append(f"{k} {d:+.0f}%（题材相关，仅提示）")

    if mode == "published":
        level = "低（风格保真）" if score == 0 else "中（有几处不像）" if score <= 2 else "高（读起来不像本人）"
        label = "风格偏移判定"
    else:
        level = "低（改动克制）" if score == 0 else "中（有实质改动）" if score <= 2 else "高（大幅改写）"
        label = "改动幅度判定"

    detail = "；".join(notes) if notes else "核心指标均在阈值内"
    if small:
        detail += f"｜字数 {b['字数']} < {MIN_CHARS}，频次类指标（我/连接词）样本太小，已排除判定，需人工朗读复核"
    if shortform:
        detail += "｜单集模式：句长阈值放宽至 ±30%"
    if lenient:
        detail += "｜句长已按「文体降级」排除计分（基线文体不同，仅作参考）"
    if soft:
        detail += "｜" + "；".join(soft)
    return (f"{label}：{level}", detail)


def show(name: str, fp: dict):
    print(f"\n=== {name} ===")
    for k, v in fp.items():
        print(f"  {k:<12}{v}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    body = "--body" in sys.argv
    mode = "published"
    lenient = "--lenient" in sys.argv
    shortform = "--shortform" in sys.argv
    for i, a in enumerate(sys.argv):
        if a == "--baseline" and i + 1 < len(sys.argv):
            mode = sys.argv[i + 1]

    fps = []
    for p in args[:2]:
        raw = open(p, encoding="utf-8", errors="ignore").read()
        if body:
            raw = body_only(raw)
        fp = fingerprint(raw)
        fps.append(fp)
        show(p.split("/")[-1], fp)

    if len(fps) == 2:
        print("\n=== 对照 ===")
        for k in fps[0]:
            d = fps[1][k] - fps[0][k]
            print(f"  {k:<12}{fps[0][k]:>10} → {fps[1][k]:>10}   ({d:+.1f})")
        level, detail = judge(fps[0], fps[1], mode, lenient, shortform)
        print(f"\n  {level}")
        print(f"  依据：{detail}")


if __name__ == "__main__":
    main()
