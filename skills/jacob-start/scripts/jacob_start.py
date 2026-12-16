#!/usr/bin/env python3
"""jacob-start · 新建作品骨架 + 边聊边收料 + 素材索引

用法：
  python3 jacob_start.py new "作品名" [--date 2026-12-17] [--root DIR] [--platform 小红书,B站] [--idea "..."]
  python3 jacob_start.py collect "<作品目录>" <文件或URL> [--kind KIND] [--note "..."] [--copy]
  python3 jacob_start.py index "<作品目录>"
  python3 jacob_start.py status "<作品目录>"
  python3 jacob_start.py list [--root DIR]

设计：
  - 只依赖标准库，任何宿主都能跑。
  - 收料默认移动；--copy 复制。同名加 -dup，不覆盖。
  - 每次收料写 05_过程素材/素材索引.json，index 渲染 素材索引.md。
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

STATUS = ("制作中", "已发布")
INDEX_JSON = Path("05_过程素材/素材索引.json")
INDEX_MD = Path("05_过程素材/素材索引.md")
LINKS_MD = Path("05_过程素材/素材链接.md")
SUBDIRS = [
    "01_稿件", "03_封面文件", "04_发布材料",
    "05_过程素材/01_封面迭代", "05_过程素材/02_人像与抠图", "05_过程素材/03_生成脚本",
    "05_过程素材/04_卡通素材", "05_过程素材/05_字体与图标", "05_过程素材/06_证据帧",
    "05_过程素材/07_备选封面", "05_过程素材/08_视频预览与小样", "05_过程素材/09_字幕与校对",
    "05_过程素材/其他", "06_归档",
]
KIND_DIR = {
    "cover": "03_封面文件",
    "cover-iter": "05_过程素材/01_封面迭代",
    "cover-alt": "05_过程素材/07_备选封面",
    "portrait": "05_过程素材/02_人像与抠图",
    "script": "05_过程素材/03_生成脚本",
    "cartoon": "05_过程素材/04_卡通素材",
    "icon": "05_过程素材/05_字体与图标",
    "evidence": "05_过程素材/06_证据帧",
    "video": "05_过程素材/08_视频预览与小样",
    "subtitle": "05_过程素材/09_字幕与校对",
    "doc": "01_稿件",
    "audio": "05_过程素材/其他",
    "other": "05_过程素材/其他",
}
EXT_KIND = {
    ".srt": "subtitle", ".ass": "subtitle", ".vtt": "subtitle",
    ".mp4": "video", ".mov": "video", ".m4v": "video", ".mkv": "video",
    ".wav": "audio", ".mp3": "audio", ".m4a": "audio", ".flac": "audio", ".aac": "audio",
    ".md": "doc", ".docx": "doc", ".txt": "doc", ".pdf": "doc",
    ".py": "script", ".sh": "script", ".json": "script",
}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".bmp"}
FORMAL_COVER = re.compile(r"封面_(小红书抖音|B站|视频号快手YouTube)_(3x4|4x3|16x9)\.(png|jpg|jpeg|webp)$", re.I)
HINTS = [
    ("cartoon", re.compile(r"卡通|插画|草图|sketch|cartoon", re.I)),
    ("portrait", re.compile(r"人像|头像|抠图|portrait|cutout|avatar", re.I)),
    ("evidence", re.compile(r"证据|截图|screenshot|看板|后台|数据|dashboard", re.I)),
    ("icon", re.compile(r"字体|font|logo|icon|图标", re.I)),
    ("video", re.compile(r"预览|preview|小样|sample|帧|frame", re.I)),
    ("cover-iter", re.compile(r"封面|cover|首帧|3x4|4x3|16x9", re.I)),
]


def today():
    return datetime.date.today().isoformat()


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def rel(p, base):
    try:
        return str(Path(p).resolve().relative_to(Path(base).resolve()))
    except Exception:
        return str(p)


def find_work(arg, root=None):
    p = Path(arg).expanduser()
    if p.is_dir():
        return p.resolve()
    base = Path(root or os.getcwd())
    for d in base.iterdir() if base.is_dir() else []:
        if d.is_dir() and any(d.name.startswith(f"{s}|") for s in STATUS) and arg in d.name:
            return d.resolve()
    raise SystemExit(f"找不到作品目录：{arg}")


def load_index(work):
    p = work / INDEX_JSON
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"folder": work.name, "items": []}


def save_index(work, idx):
    (work / INDEX_JSON).parent.mkdir(parents=True, exist_ok=True)
    (work / INDEX_JSON).write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")
    render_index(work, idx)


def render_index(work, idx):
    groups = {}
    for it in idx["items"]:
        groups.setdefault(it.get("dir") or "?", []).append(it)
    lines = [f"# 素材索引 · {idx.get('folder', work.name)}", "",
             f"> 共 {len(idx['items'])} 条　｜　更新 {now()}", ""]
    for d in sorted(groups):
        lines.append(f"## {d}")
        lines.append("")
        lines.append("| 文件 / 链接 | 用途 | 收到 | 来源 |")
        lines.append("| --- | --- | --- | --- |")
        for it in sorted(groups[d], key=lambda x: x.get("added", "")):
            name = it.get("rel") or it.get("url") or it.get("file")
            note = it.get("note") or ("待归类" if it.get("kind") == "other" else "")
            src = it.get("source") or "对话"
            lines.append(f"| `{name}` | {note} | {it.get('added','')} | {src} |")
        lines.append("")
    (work / INDEX_MD).write_text("\n".join(lines), encoding="utf-8")


def write_note(work, name, date, platform, idea):
    text = (f"# 作品 · {name}\n\n"
            f"> 文件夹：`{work.name}`　｜　状态：**制作中**　｜　日期：{date}（开工日）\n\n"
            f"- **类型**：\n- **一句话**：{idea}\n- **目标平台**：{platform}\n"
            f"- **成片规格**：竖屏 1080×1920（横屏另注）\n- **状态**：制作中\n"
            f"- **关联素材**：见 `05_过程素材/素材索引.md`\n")
    (work / "00_作品说明.md").write_text(text, encoding="utf-8")


def cmd_new(a):
    name = a.name.strip()
    if not name or "/" in name or "|" in name:
        raise SystemExit("作品名不能为空，也不能含 / 或 |")
    date = a.date or today()
    root = Path(a.root or os.getcwd()).expanduser()
    work = root / f"制作中|{name}-{date}"
    if work.exists():
        raise SystemExit(f"已存在：{work}")
    work.mkdir(parents=True)
    for sub in SUBDIRS:
        (work / sub).mkdir(parents=True, exist_ok=True)
    write_note(work, name, date, a.platform or "小红书,B站", a.idea or "（待填）")
    idx = {"folder": work.name, "name": name, "date": date, "created": now(), "items": []}
    save_index(work, idx)
    if not (work / LINKS_MD).exists():
        (work / LINKS_MD).write_text("# 素材链接\n\n- YYYY-MM-DD HH:MM　用途　<URL>\n", encoding="utf-8")
    print(f"已建：{work}")
    for d in ["00_作品说明.md"] + SUBDIRS:
        print(f"  {d}/")
    return 0


def classify(path, kind=None):
    if kind:
        return kind
    ext = path.suffix.lower()
    if ext in EXT_KIND:
        return EXT_KIND[ext]
    if ext in IMAGE_EXT:
        if FORMAL_COVER.search(path.name):
            return "cover"
        for k, pat in HINTS:
            if pat.search(path.stem):
                return k
        return "other"
    return "other"


def cmd_collect(a):
    work = find_work(a.work, a.root)
    target = a.target
    if re.match(r"^https?://", target):
        line = f"- {now()}　{a.note or '链接'}　{target}"
        with (work / LINKS_MD).open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        idx = load_index(work)
        idx["items"].append({"kind": "url", "dir": "05_过程素材", "url": target,
                             "note": a.note or "", "source": "对话", "added": now()})
        save_index(work, idx)
        print(f"已登记链接：{work / LINKS_MD}")
        return 0
    src = Path(target).expanduser()
    if not src.is_file():
        raise SystemExit(f"文件不存在：{src}")
    kind = classify(src, a.kind)
    d = KIND_DIR.get(kind, "05_过程素材/其他")
    dest_dir = work / d
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dest.exists():
        base, suf = src.stem, src.suffix
        n = 1
        while True:
            tag = "-dup" if n == 1 else f"-dup{n}"
            dest = dest_dir / f"{base}{tag}{suf}"
            if not dest.exists():
                break
            n += 1
    if a.copy:
        shutil.copy2(src, dest)
    else:
        shutil.move(str(src), str(dest))
    idx = load_index(work)
    idx["items"].append({"kind": kind, "dir": d, "file": src.name,
                         "rel": rel(dest, work), "note": a.note or "",
                         "source": "对话", "added": now(),
                         "original": str(src)})
    save_index(work, idx)
    print(f"已收：{src.name} → {d}/　kind={kind}")
    return 0


def cmd_index(a):
    work = find_work(a.work, a.root)
    idx = load_index(work)
    render_index(work, idx)
    print(f"# 素材索引 · {work.name}\n")
    if not idx["items"]:
        print("（还没有素材）")
        return 0
    groups = {}
    for it in idx["items"]:
        groups.setdefault(it.get("dir"), []).append(it)
    for d in sorted(groups):
        print(f"## {d}（{len(groups[d])}）")
        for it in sorted(groups[d], key=lambda x: x.get("added", "")):
            p = it.get("url") or str(work / it["rel"]) if it.get("rel") else it.get("url")
            print(f"- {it.get('note') or it.get('file') or '链接'}　{it.get('added','')}\n  {p}")
        print()
    return 0


def cmd_status(a):
    work = find_work(a.work, a.root)
    idx = load_index(work)
    print(f"{work.name}")
    for sub in SUBDIRS:
        p = work / sub
        n = len([x for x in p.iterdir() if x.is_file()]) if p.is_dir() else 0
        print(f"  {sub:24} {n:3d}")
    recent = sorted(idx["items"], key=lambda x: x.get("added", ""))[-5:]
    if recent:
        print("最近收到：")
        for it in recent:
            print(f"  {it.get('added','')}  {it.get('note') or it.get('file') or '链接'}")
    return 0


def cmd_list(a):
    root = Path(a.root or os.getcwd())
    for d in sorted(root.iterdir()):
        if d.is_dir() and d.name.startswith("制作中|"):
            print(d.name)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="jacob_start.py", description="jacob-start：新建作品 + 收料 + 索引")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new", help="新建作品骨架")
    p.add_argument("name")
    p.add_argument("--date")
    p.add_argument("--root")
    p.add_argument("--platform", default="小红书,B站")
    p.add_argument("--idea", default="")
    p.set_defaults(func=cmd_new)
    c = sub.add_parser("collect", help="归位一条素材")
    c.add_argument("work")
    c.add_argument("target")
    c.add_argument("--kind", choices=sorted(set(KIND_DIR)))
    c.add_argument("--note", default="")
    c.add_argument("--copy", action="store_true")
    c.add_argument("--root")
    c.set_defaults(func=cmd_collect)
    i = sub.add_parser("index", help="重建并打印素材索引")
    i.add_argument("work")
    i.add_argument("--root")
    i.set_defaults(func=cmd_index)
    s = sub.add_parser("status", help="各目录计数 + 最近 5 条")
    s.add_argument("work")
    s.add_argument("--root")
    s.set_defaults(func=cmd_status)
    l = sub.add_parser("list", help="列出制作中的作品")
    l.add_argument("--root")
    l.set_defaults(func=cmd_list)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
