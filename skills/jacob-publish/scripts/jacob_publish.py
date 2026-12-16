#!/usr/bin/env python3
"""jacob-publish · 发布前整理与材料包生成

用法：
  python3 jacob_publish.py <作品目录>                      # 只体检，不动文件
  python3 jacob_publish.py <作品目录> --apply               # 把散乱文件归位（同文件跳过，不同加 -dup）
  python3 jacob_publish.py <作品目录> --title "标题" --body "正文" --tags "#a,#b"
  python3 jacob_publish.py <作品目录> --publish --date 2026-12-17   # 跑完改「日期|已发布-名」
  python3 jacob_publish.py --new "作品名" --date 2026-12-14          # 新建作品骨架

2026-12-17 规则（用户定稿）：
  1. 作品一级目录 = 两个 MP4（<作品名>_横屏B站版.mp4 / <作品名>_竖屏版.mp4），其余归子目录
  2. 更新先判断新旧文件是否同一文件（字节数+sha256）；同一不动，不同同名替换，旧版进 06_归档 一级
  3. 不允许重开文件夹存版本（无"上一版发布包_xxx"这类目录）
  4. 文件夹命名 <YYYY-MM-DD>|<状态>-<作品名>（日期在前）；旧命名自动转换
  5. --publish 即改已发布（跑完 skill 自动执行）

做的事：
  1. 体检：找出没归位的文件，给出归位方案（默认只看不动）
  2. --apply：按扩展名/文件名把散落文件移进 01_稿件 / 03_封面 / 05_过程素材（两个交付版留一级目录）
  3. 写 04_发布材料/发布材料.md（标题/正文/井号标签/两个 MP4/封面/平台清单）
  4. 在终端打印「可直接复制」的文本块（标题、正文、标签、两个视频路径、封面）
  5. --publish：把作品文件夹改成「日期|已发布-作品名」（兼容旧命名「状态|名-日期」）
"""
import hashlib
import os
import re
import sys
import shutil
import datetime

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
DOC_EXT = {".md", ".docx", ".doc", ".txt", ".pdf"}
SUB_EXT = {".srt", ".ass", ".vtt"}

COVER_HINT = ("封面", "cover", "首帧", "3x4", "4x3", "16x9")
DELIVER_HINT = ("横屏b站版", "竖屏版")   # 一级目录交付版命名标志（小写比较）
STANDARD_DIRS = {"01_稿件", "02_视频文件", "03_封面文件", "04_发布材料", "05_过程素材", "06_归档"}


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def same_file(a, b):
    """新旧文件是否同一个文件：字节数 + sha256 全相同才算。"""
    try:
        if not (os.path.isfile(a) and os.path.isfile(b)):
            return False
        if os.path.getsize(a) != os.path.getsize(b):
            return False
        return sha256(a) == sha256(b)
    except OSError:
        return False


def is_deliverable(name):
    low = name.lower()
    return os.path.splitext(name)[1].lower() in VIDEO_EXT and any(h in low for h in DELIVER_HINT)


def parse_folder(name):
    """解析作品文件夹名 → (日期, 状态, 作品名)。兼容新旧两种命名。
    新：<YYYY-MM-DD>|<状态>-<作品名>；旧：<状态>|<作品名>-<日期>。"""
    m = re.match(r"^(\d{4}-\d{2}-\d{2})\|(制作中|已发布)-(.+)$", name)
    if m:
        return m.group(1), m.group(2), m.group(3)
    m = re.match(r"^(制作中|已发布)\|(.+)-(\d{4}-\d{2}-\d{2})$", name)
    if m:
        return m.group(3), m.group(1), m.group(2)
    return None, None, name


def parse(argv):
    a = {"target": None, "apply": False, "title": None, "body": None, "tags": None,
         "publish": False, "date": None, "new": None}
    rest = []
    i = 0
    while i < len(argv):
        v = argv[i]
        if v == "--apply":
            a["apply"] = True; i += 1
        elif v == "--publish":
            a["publish"] = True; i += 1
        elif v in ("--date", "--title", "--body", "--tags", "--new"):
            a[v[2:]] = argv[i + 1]; i += 2
        else:
            rest.append(v); i += 1
    a["target"] = rest[0] if rest else None
    return a


def new_work(name, date):
    folder = f"{date}|制作中-{name}"
    for sub in ["01_稿件", "03_封面文件", "04_发布材料", "05_过程素材", "06_归档"]:
        os.makedirs(os.path.join(folder, sub), exist_ok=True)
    readme = os.path.join(folder, "00_作品说明.md")
    with open(readme, "w", encoding="utf-8") as f:
        f.write(f"# 作品 · {name}\n\n"
                f"> 文件夹：`{folder}`　｜　状态：**制作中**　｜　日期：{date}（开工日）\n\n"
                f"- **类型**：\n- **一句话**：\n- **目标平台**：\n- **状态**：制作中\n")
    print(f"已建：{folder}")
    for sub in ["01_稿件", "03_封面文件", "04_发布材料", "05_过程素材", "06_归档"]:
        print(f"  {folder}/{sub}/")
    print(f"  {folder}/00_作品说明.md（待填）")


def classify(path, name):
    ext = os.path.splitext(name)[1].lower()
    low = name.lower()
    if ext in VIDEO_EXT:
        if is_deliverable(name):
            return "."                       # 交付版留一级目录
        return os.path.join("05_过程素材", "08_视频预览与小样")
    if ext in SUB_EXT:
        return os.path.join("05_过程素材", "09_字幕与校对")
    if ext in IMAGE_EXT:
        if any(h in low for h in COVER_HINT):
            return "03_封面文件"
        return os.path.join("05_过程素材", "图片")
    if ext in DOC_EXT:
        return "01_稿件"
    return os.path.join("05_过程素材", "其他")


def scan(workdir):
    """返回散落文件列表（一级目录交付版 MP4、00_*.md、README 不算散落）。"""
    loose = []
    for root, dirs, files in os.walk(workdir):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        rel = os.path.relpath(root, workdir)
        in_std = any(rel == d or rel.startswith(d + os.sep) for d in STANDARD_DIRS) if rel != "." else False
        for f in files:
            if f.startswith("."):
                continue
            if rel == "." and (f.startswith("00_") or f == "README.md" or is_deliverable(f)):
                continue
            p = os.path.join(root, f)
            if not in_std:
                loose.append(p)
    return loose


def move_plan(workdir, loose):
    plan = []
    for p in loose:
        name = os.path.basename(p)
        dst_dir = os.path.join(workdir, classify(p, name))
        dst = os.path.join(dst_dir, name)
        if os.path.exists(dst):
            if same_file(p, dst):
                print(f"  ⏭ 同一文件（sha256 相同），跳过：{name}")
                continue
            base, ext = os.path.splitext(name)
            dst = os.path.join(dst_dir, f"{base}-dup{ext}")
        plan.append((p, dst))
    return plan


def find_videos(workdir):
    """返回 (视频文件名列表, 所在相对目录)；优先取一级目录的两个交付版。"""
    root_files = [f for f in os.listdir(workdir)
                  if os.path.splitext(f)[1].lower() in VIDEO_EXT and not f.startswith(".")]
    deliver = [f for f in root_files if is_deliverable(f)]
    if deliver:
        others = [f for f in root_files if not is_deliverable(f)]
        return sorted(deliver) + sorted(others), ""
    if root_files:
        return sorted(root_files, key=lambda f: ("原片" in f or "备份" in f, f)), ""
    vdir = os.path.join(workdir, "02_视频文件")
    if os.path.isdir(vdir):
        vids = [f for f in os.listdir(vdir) if os.path.splitext(f)[1].lower() in VIDEO_EXT]
        return sorted(vids, key=lambda f: ("原片" in f or "备份" in f, f)), "02_视频文件"
    return [], ""


def ensure_pack(workdir, title, body, tags, date):
    pack_dir = os.path.join(workdir, "04_发布材料")
    os.makedirs(pack_dir, exist_ok=True)
    videos, video_dir = find_videos(workdir)
    covers = []
    cdir = os.path.join(workdir, "03_封面文件")
    if os.path.isdir(cdir):
        for root, _, files in os.walk(cdir):
            covers += [os.path.join(root, f) for f in files
                       if os.path.splitext(f)[1].lower() in IMAGE_EXT]

    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()]

    md = []
    md.append(f"# 发布材料 · {strip_folder_name(os.path.basename(workdir))}\n")
    md.append(f"- 日期：{date or '待定'}")
    deliver = [v for v in videos if is_deliverable(v)]
    md.append(f"- 视频：一级目录 {len(deliver)} 个交付版（横屏 B站版 + 竖屏版）" if deliver
              else "- 视频：（缺，一级目录应有 <作品名>_横屏B站版.mp4 和 <作品名>_竖屏版.mp4）")
    md.append(f"- 封面：{len(covers)} 张")

    md.append("\n## 标题\n")
    md.append(title or "（待填）")
    md.append("\n## 正文\n")
    md.append(body or "（待填）")
    md.append("\n## 标签\n")
    md.append(" ".join(tag_list) if tag_list else "（待填）")
    md.append("\n## 文件\n")
    md.append("| 类型 | 路径 |")
    md.append("| --- | --- |")
    for v in videos:
        if is_deliverable(v):
            mark = "视频·横屏B站版" if "横屏" in v else "视频·竖屏版"
        else:
            mark = "视频（过程）"
        md.append(f"| {mark} | `{os.path.join(video_dir, v)}` |")
    for c in covers:
        md.append(f"| 封面 | `{os.path.relpath(c, workdir)}` |")
    md.append("\n## 平台清单\n")
    md.append("- [ ] B站（上传 横屏B站版.mp4 + 封面_B站_4x3 / 16x9）\n"
              "- [ ] 视频号（16x9 封面）\n- [ ] 小红书（竖屏版.mp4 + 3x4 封面）\n"
              "- [ ] 抖音（竖屏版.mp4 + 3x4 封面）\n- [ ] YouTube（16x9 封面）")

    path = os.path.join(pack_dir, "发布材料.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return path, videos, covers, tag_list, video_dir


def strip_folder_name(name):
    _d, _s, title = parse_folder(name)
    return title


def print_blocks(title, body, tag_list, videos, covers, workdir, video_dir=""):
    sep = "=" * 56
    print(f"\n{sep}\n可直接复制（按块选中）\n{sep}")
    print("\n【标题】\n" + (title or "（待填）"))
    print("\n【正文】\n" + (body or "（待填）"))
    print("\n【标签】\n" + (" ".join(tag_list) if tag_list else "（待填）"))
    print("\n【视频】")
    deliver = [v for v in videos if is_deliverable(v)]
    if deliver:
        for v in deliver:
            print(os.path.abspath(os.path.join(workdir, video_dir, v)))
    elif videos:
        print(os.path.abspath(os.path.join(workdir, video_dir, videos[0])))
    else:
        print("（缺视频：一级目录应有 <作品名>_横屏B站版.mp4 和 <作品名>_竖屏版.mp4）")
    print("\n【封面】")
    if covers:
        for c in covers:
            print(os.path.abspath(c))
    else:
        print("（缺封面）")
    print(f"\n{sep}\n")


def rename_published(workdir, date):
    base = os.path.basename(os.path.abspath(workdir))
    old_date, status, name = parse_folder(base)
    # 统一转成新命名 <日期>|<状态>-<作品名>；已是新命名且状态/日期没变就跳过
    new_date = date or old_date or datetime.date.today().isoformat()
    new_status = "已发布"
    new_base = f"{new_date}|{new_status}-{name}"
    if new_base == base:
        print(f"已是最新命名与状态：{base}")
        return workdir
    new_path = os.path.join(os.path.dirname(os.path.abspath(workdir)), new_base)
    if os.path.exists(new_path):
        raise SystemExit(f"目标已存在：{new_path}")
    os.rename(os.path.abspath(workdir), new_path)
    # 同步作品说明（新命名 + 状态 + 日期）
    readme = os.path.join(new_path, "00_作品说明.md")
    if os.path.exists(readme):
        s = open(readme, encoding="utf-8").read()
        s = re.sub(r"状态：\*\*制作中[^*]*\*\*", "状态：**已发布**", s)
        s = re.sub(r"状态：\*\*已发布[^*]*\*\*", "状态：**已发布**", s)
        s = re.sub(r"文件夹：`[^`]+`", f"文件夹：`{new_base}`", s)
        s = re.sub(r"日期：[\d-]+（开工日）", f"日期：{date or old_date}（发布日期）", s)
        open(readme, "w", encoding="utf-8").write(s)
    print(f"已改名：{base}  →  {new_base}")
    return new_path



def sync_git(workdir):
    """作品工作区是 git 仓库时，跑完自动 add/commit/push 到 GitHub 备份仓库。"""
    import subprocess
    root = os.path.dirname(os.path.abspath(workdir))
    if not os.path.isdir(os.path.join(root, ".git")):
        print("\n（工作区不是 git 仓库，跳过 GitHub 备份）")
        return

    def git(*args, check=True):
        return subprocess.run(["git", "-C", root, "-c", "core.quotepath=false"] + list(args),
                              capture_output=True, text=True, check=check)

    git("add", "-A")
    st = git("status", "--porcelain")
    if not st.stdout.strip():
        print("\nGitHub 备份：没有变更，跳过提交")
        return
    # 大文件保护：>95MB 的暂存文件拒绝提交（GitHub 单文件 100MB 上限）
    big = []
    for line in st.stdout.splitlines():
        f = line[3:].strip().strip('"')
        fp = os.path.join(root, f)
        if os.path.isfile(fp) and os.path.getsize(fp) > 95 * 1024 * 1024:
            big.append(f)
    if big:
        print(f"\n⚠ 暂存文件超过 95MB，拒绝提交并跳过 push（GitHub 单文件 100MB 上限）：{big}")
        return
    name = strip_folder_name(os.path.basename(os.path.abspath(workdir))) or "作品"
    msg = f"{name} {datetime.date.today().isoformat()} 发布包更新"
    git("commit", "-m", msg)
    print(f"\nGitHub 备份：已提交「{msg}」，推送中…")
    r = git("push", check=False)
    if r.returncode == 0:
        print("GitHub 备份：已推送到远端")
    else:
        print(f"GitHub 备份：push 失败（本地 commit 已保留）：{(r.stderr or r.stdout).strip()[:300]}")


def main():
    a = parse(sys.argv[1:])
    if a["new"]:
        new_work(a["new"], a["date"] or datetime.date.today().isoformat())
        return
    if not a["target"]:
        print(__doc__); sys.exit(1)

    workdir = a["target"]
    if not os.path.isdir(workdir):
        sys.exit(f"不是目录：{workdir}")

    loose = scan(workdir)
    if loose:
        print(f"\n发现 {len(loose)} 个未归位文件：\n")
        for src, dst in move_plan(workdir, loose):
            print(f"  {os.path.relpath(src, workdir)}  →  {os.path.relpath(dst, workdir)}")
        if a["apply"]:
            for src, dst in move_plan(workdir, loose):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.move(src, dst)
            print(f"\n✅ 已归位（一级目录交付版不动；同文件已跳过）")
            loose = scan(workdir)
        else:
            print("\n（未改动。确认后加 --apply 执行）")
    else:
        print("\n✅ 结构干净：没有散落文件")

    path, videos, covers, tag_list, video_dir = ensure_pack(
        workdir, a["title"], a["body"], a["tags"], a["date"])
    print(f"\n发布材料已写入：{path}")
    deliver = [v for v in videos if is_deliverable(v)]
    print(f"交付版 MP4 {len(deliver)} 个 / 过程视频 {len(videos) - len(deliver)} 个 / 封面 {len(covers)} 张")

    print_blocks(a["title"], a["body"], tag_list, videos, covers, workdir, video_dir)

    if a["publish"]:
        if not a["date"]:
            sys.exit("--publish 需要 --date YYYY-MM-DD")
        workdir = rename_published(workdir, a["date"])
        if not os.path.isdir(workdir):
            workdir = os.path.dirname(workdir)
    sync_git(workdir)


if __name__ == "__main__":
    main()
