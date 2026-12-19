#!/usr/bin/env python3
"""口播 A-roll + 白板 B-roll 竖屏拼接（v1 录屏版 / v2 真人版）。

用法：
  python compose_whiteboard.py --aroll A.mp4 --board B.mp4 --out C.mp4 --layout v1 --at 3.0
  v1: 白板 1080x608 @ (0,912)     v2: 白板 960x540 @ (60,990)
音频只取 A-roll；白板静音。--at 是白板入点（秒），时长取白板长度。
"""
import argparse, subprocess, sys

PAPER = "0xF5EBD7"  # 暖米黄纸色，与线稿底一致

# zone_h = 覆盖区高度（含用纸色补边的部分），board_h 为真实白板高
LAYOUTS = {
    "v1": {"w": 1080, "h": 608, "x": 0, "y": 912, "zone_h": 646},
    "v2": {"w": 960, "h": 540, "x": 60, "y": 990, "zone_h": 540},
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--aroll", required=True)
    p.add_argument("--board", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--layout", default="v1", choices=LAYOUTS)
    p.add_argument("--at", type=float, default=0.0, help="白板入点（秒）")
    a = p.parse_args()
    L = LAYOUTS[a.layout]
    # 白板时长
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", a.board], capture_output=True, text=True).stdout.strip())
    pad = L["zone_h"] - L["h"]
    fc = (f"[1:v]scale={L['w']}:{L['h']},setsar=1,"
          f"pad={L['w']}:{L['zone_h']}:0:0:color={PAPER}[bd];"
          f"[0:v][bd]overlay=x={L['x']}:y={L['y']}:enable='between(t,{a.at},{a.at+dur})'[v]")
    cmd = ["ffmpeg", "-y", "-i", a.aroll, "-i", a.board,
           "-filter_complex", fc, "-map", "[v]", "-map", "0:a?",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out]
    print("白板 %s: %dx%d @ (%d,%d), 入点 %.2fs, 时长 %.2fs" % (a.layout, L["w"], L["h"], L["x"], L["y"], a.at, dur))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); sys.exit(1)
    print("OK ->", a.out)

if __name__ == "__main__":
    main()
