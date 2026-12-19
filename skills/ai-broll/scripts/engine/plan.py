"""分镜规划：把口播的词流切成"节拍"（beats）。

规则只负责三件事：找到值得配画面的时间点、判断该用哪种画面、给出草稿文案。
文案质量由 agent 在 `beats.json` 里重写（参考 SKILL.md「改文案」一节）。

注意：默认不剪原声，只做包装，所以 beat 的时间点必须落在原片的时间轴上。
"""
from __future__ import annotations

import re
from collections import Counter

PUNCT = "。！？!?；;，,、…—：:"

# 说话时的连接词/口癖，用来切分句块、并作为"这句话没内容"的信号
DISCOURSE = ("然后", "接着", "因为", "所以", "但是", "但其实", "其实", "比如说", "比如",
             "就是", "另外", "首先", "最后", "第二点", "第一点", "第三点", "第二个", "第一个",
             "第三个", "第一种", "第二种", "第三种", "那", "那么", "这样一来", "你看")
LEADS = ("那", "那么", "其实", "所以", "但是", "然后", "因为", "如果", "我们", "你", "你们",
         "大家", "这里", "这个", "这一", "就是说", "可以看到", "注意", "比方说", "比如",
         "我觉得", "我认为", "其实呢", "就是说呢", "好", "OK")
TAILS = ("了", "的", "啊", "呢", "吧", "哈", "嘛", "呀", "的话", "对不对", "是吧", "对不对",
         "你知道", "对吧")

STEP_MARK = ("第一步", "第二步", "第三步", "第四步", "首先", "其次", "最后", "再", "接着",
             "第一个", "第二个", "第三个", "第一种", "第二种", "第三种")
COMPARE_MARK = ("相比", "对比", "而不是", "比起", "以前", "原来", "现在", "传统", "新")
LIST_MARK = ("三个", "三种", "几个", "包括", "一是", "二是", "分为", "分成")
DEF_MARK = ("叫做", "指的是", "也就是", "所谓", "意思是", "定义为", "这叫")
Q_MARK = ("为什么", "怎么", "怎样", "什么", "如何", "吗", "呢")
NUM_RE = re.compile(r"(\d+(?:\.\d+)?)(%|％|万|亿|千|百|倍|秒|分钟|天|年|块|元|个|条|种)?")

STOP_CHARS = set("的了是我我们你们他们就很也都要会能可以这个那个一些一个然后所以因为但是"
                 "如果就是没有还有不是这样那样什么怎么呢吧啊吗嗯呃哈对呀")


def clauses(words: list[dict], max_len: int = 20, min_gap: float = 0.35) -> list[dict]:
    """按停顿和连接词把词流切成"短句块"，这是配画面的最小单位。"""
    out: list[list[dict]] = []
    cur: list[dict] = []

    def flush():
        nonlocal cur
        if cur:
            out.append(cur)
            cur = []

    prev_text = ""
    for w in words:
        txt = str(w.get("text", "")).strip()
        if not txt:
            continue
        if cur:
            gap = w["start"] - cur[-1]["end"]
            joined = "".join(str(x["text"]) for x in cur)
            if gap > min_gap or joined[-1:] in PUNCT:
                flush()
            elif len(joined) >= max_len and any(txt.startswith(d) for d in DISCOURSE):
                flush()
        # 连接词出现在词边界：让它成为下一块的开头
        if cur and any(txt.startswith(d) for d in DISCOURSE) and len("".join(x["text"] for x in cur)) >= 6:
            flush()
        cur.append(w)
    flush()

    res = []
    for seg in out:
        txt = "".join(str(x["text"]) for x in seg).strip()
        txt = txt.strip("".join(PUNCT))
        if not txt:
            continue
        res.append({"start": float(seg[0]["start"]), "end": float(seg[-1]["end"]),
                    "text": txt, "words": seg})
    return res


def _bigrams(text: str) -> list[str]:
    return [text[i:i + 2] for i in range(len(text) - 1)]


def topic_terms(clause_list: list[dict], top: int = 24) -> set[str]:
    """全篇高频 2-3 字词，用来判断哪块在讲"主题"而不是在过渡。"""
    c = Counter()
    for seg in clause_list:
        t = seg["text"]
        for n in (2, 3):
            for i in range(len(t) - n + 1):
                g = t[i:i + n]
                if any(ch in STOP_CHARS for ch in g):
                    continue
                if len(set(g)) == 1:
                    continue
                c[g] += 1
    return {g for g, n in c.most_common(top * 3) if n >= 2}


def key_phrase(text: str, limit: int = 10) -> str:
    """从句块里抠一个能上屏的词/短语（去掉句首连接词、句尾语气词）。"""
    t = text.strip("".join(PUNCT) + " \u3000")
    changed = True
    while changed:
        changed = False
        for lead in ("了", "的", "那", "就", "也", "都", "还", "又", "而", "并") + LEADS:
            if t.startswith(lead) and len(t) > len(lead) + 2:
                t = t[len(lead):]
                changed = True
        for tail in TAILS:
            if t.endswith(tail) and len(t) > len(tail) + 2:
                t = t[: -len(tail)]
                changed = True
    t = re.split(r"[\s，,、；;：:]", t)[0]
    t = t.strip("".join(PUNCT))
    # "X的Y" → 优先保留 Y（名词核心）
    if "的" in t:
        parts = t.split("的")
        if len(parts[-1]) >= 2:
            t = parts[-1]
    return t[:limit]


def _nums(text: str) -> list[tuple[str, str]]:
    return [(m.group(1), m.group(2) or "") for m in NUM_RE.finditer(text)]


def _score(seg: dict, terms: set[str]) -> float:
    t = seg["text"]
    dur = seg["end"] - seg["start"]
    s = 0.0
    if _nums(t):
        s += 2.0
    if len(t) >= 6:
        s += 1.0
    if len(t) >= 16:
        s += 0.4
    if any(t.startswith(d) for d in DISCOURSE) and len(t) <= 8:
        s -= 1.2
    if any(ch.isdigit() for ch in t):
        s += 0.6
    hit = sum(1 for i in range(len(t) - 1) if t[i:i + 2] in terms)
    s += min(hit * 0.45, 2.2)
    if dur >= 4:
        s += 0.5
    if _has(t, DEF_MARK):
        s += 1.0
    if _has(t, Q_MARK):
        s += 0.6
    if _has(t, COMPARE_MARK):
        s += 0.8
    return s


def _has(text: str, words) -> bool:
    return any(w in text for w in words)


def _kind(seg: dict, dur_total: float) -> str:
    t = seg["text"]
    if _has(t, ("第一步", "第二步", "第三步", "第一个", "第二个", "第三个", "首先", "其次")):
        return "step_diagram"
    if _has(t, LIST_MARK):
        return "list_board"
    if _has(t, COMPARE_MARK):
        return "compare"
    if _has(t, DEF_MARK):
        return "term_card"
    if _has(t, ("为什么", "怎么", "什么问题", "如何")):
        return "quote_board"
    n = [x for x in _nums(t) if len(x[0]) >= 2 or x[1]]
    if n:
        return "big_number" if len(t) <= 18 else "number_badge"
    if _has(t, ("为什么", "怎么", "什么是", "如何", "吗")):
        return "quote_board"
    # 默认都是花字：人物保留，信息密度更稳；整屏留给标记句
    return "keyword_card"


def _split_items(text: str, max_items: int = 4) -> list[str]:
    parts = re.split(r"[，,、；;]|一是|二是|三是|包括|还有", text)
    items = [key_phrase(p, 12) for p in parts if len(p.strip()) >= 3]
    return items[:max_items] or [key_phrase(text, 12)]


def _steps(text: str, nxt: str = "") -> list[dict]:
    parts = re.split(r"[，,、；;]|然后|接着|最后|再就是|之后", text)
    parts = [key_phrase(p, 10) for p in parts if len(p.strip()) >= 3]
    if len(parts) < 2:
        return []
    return [{"label": p, "desc": ""} for p in parts[:4]]


def plan(words: list[dict], total_duration: float, style: str = "whiteboard",
         density: str = "normal", max_full_ratio: float = 0.42,
         seed: int = 0) -> dict:
    segs = clauses(words)
    terms = topic_terms(segs)
    cands = []
    for s in segs:
        sc = _score(s, terms)
        if sc < 1.4:
            continue
        cands.append({**s, "score": sc})

    dens = {"sparse": 16.0, "normal": 10.0, "dense": 7.0}.get(density, 10.0)
    max_beats = max(3, int(round(total_duration / dens)))
    cands.sort(key=lambda c: (-c["score"], -c["end"]))
    is_full = lambda k: k not in ("keyword_card", "term_card", "number_badge")

    chosen, full_used = [], 0.0
    budget = total_duration * max_full_ratio
    for c in cands:
        if len(chosen) >= max_beats:
            break
        if any(not (c["end"] < o["start"] - 1.2 or c["start"] > o["end"] + 1.2) for o in chosen):
            continue
        kind = _kind(c, total_duration)
        d = c["end"] - c["start"]
        if is_full(kind):
            if full_used + d > budget:
                # 覆盖预算满了就退成花字
                kind = "keyword_card"
            else:
                full_used += d
        chosen.append({**c, "kind": kind})
    chosen.sort(key=lambda c: c["start"])

    beats = []
    for i, c in enumerate(chosen):
        kind = c["kind"]
        dur = c["end"] - c["start"]
        spec = {"type": kind, "sfx": "whoosh" if is_full(kind) else "pop",
                "source": c["text"]}
        kp = key_phrase(c["text"], 10)
        if kind == "step_diagram":
            spec.update(tag="步骤", title=kp or "流程", steps=_steps(c["text"]))
        elif kind == "list_board":
            spec.update(tag="清单", title=kp or "清单", items=_split_items(c["text"]))
        elif kind == "compare":
            left, right = _compare(c["text"])
            spec.update(tag="对比", title=kp or "对比", left=left, right=right)
        elif kind == "term_card":
            spec.update(label="术语", head=kp, rows=[])
            spec["pos"] = "auto"
        elif kind == "quote_board":
            spec.update(text=c["text"][:24], sub="")
        elif kind == "big_number":
            n = _nums(c["text"])[0]
            spec.update(number=n[0], label=kp, sub=n[0] + n[1])
        elif kind == "number_badge":
            n = _nums(c["text"])[0]
            spec.update(number=n[0] + n[1], label=kp)
            spec["pos"] = "auto"
        else:
            spec.update(text=kp or c["text"][:10], sub="")
            spec["pos"] = "auto"
            spec["style"] = "underline" if i % 2 == 0 else "highlight"
        beats.append({"id": f"b{i + 1:02d}", "start": round(c["start"], 2),
                      "end": round(c["end"], 2), "type": kind, "spec": spec})

    return {"style": style, "total": round(total_duration, 2), "beats": beats,
            "stats": {"count": len(beats), "fullscreen": round(full_used, 1),
                      "coverage": round(full_used / max(total_duration, 0.1), 3)}}


def _compare(text: str) -> tuple[dict, dict]:
    for sep in ("而不是", "对比", "相比", "比起"):
        if sep in text:
            a, b = text.split(sep, 1)
            return ({"head": key_phrase(a, 8) or "原来", "items": _split_items(a, 2)},
                    {"head": key_phrase(b, 8) or "现在", "items": _split_items(b, 2)})
    items = _split_items(text, 3)
    half = max(1, len(items) // 2)
    return ({"head": "原来的做法", "items": items[:half]},
            {"head": "现在的做法", "items": items[half:]})


TYPE_LABEL = {
    "keyword_card": "花字（人物保留）",
    "term_card": "术语卡（人物保留）",
    "number_badge": "数字强调（人物保留）",
    "step_diagram": "全屏·步骤图",
    "compare": "全屏·对比",
    "list_board": "全屏·清单",
    "timeline": "全屏·时间轴",
    "big_number": "全屏·大数字",
    "quote_board": "全屏·金句/疑问",
}


def _mmss(t: float) -> str:
    m = int(t // 60)
    s = t - m * 60
    return f"{m:02d}:{s:05.2f}"


def to_markdown(plan: dict) -> str:
    rows = []
    for b in plan["beats"]:
        content = (b["spec"].get("text") or b["spec"].get("title")
                   or b["spec"].get("head") or b["spec"].get("number") or "")
        rows.append(f"| {b['id']} | {_mmss(b['start'])}–{_mmss(b['end'])} | "
                    f"{TYPE_LABEL.get(b['type'], b['type'])} | {content} | "
                    f"{b['spec'].get('sfx', '')} |")
    stat = plan.get("stats")
    if not stat:
        full = sum(b["end"] - b["start"] for b in plan["beats"]
                   if b["type"] not in ("keyword_card", "term_card", "number_badge"))
        total = plan.get("total") or (plan["beats"][-1]["end"] if plan["beats"] else 1)
        stat = {"count": len(plan["beats"]), "fullscreen": round(full, 1),
                "coverage": round(full / max(total, 0.1), 3)}
    return (f"# 特效表格 · {plan['style']}\n\n"
            f"共 {stat.get('count', 0)} 个节拍；全屏 B-roll 覆盖 {stat.get('fullscreen', 0)} 秒"
            f"（{int(stat.get('coverage', 0) * 100)}%，建议 ≤45%）。\n"
            f"「画面文字」是规则给的草稿，**渲染前请按 SKILL.md「改文案」重写成上屏文案**。\n\n"
            "| # | 时间 | 类型 | 画面文字 | 音效 |\n|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n")
