#!/usr/bin/env python3
"""Jacob-Animation 四轨布局计算器。

输入 A-roll 源尺寸（每条片不一样），输出该片两版画布的四轨坐标 + ffmpeg 滤镜串。
四轨：① 进度条(顶) ② A-roll ③ 线稿白板 ④ 台词(底，且必须在平台安全区之上)。

用法：
  python layout_plan.py --aroll 1080x1920            # 两版都算
  python layout_plan.py --aroll 1440x1080 --canvas vertical
输出 JSON，可直接喂给合成脚本/特效表。
"""
import argparse, json

VERT = (1080, 1920)
HORZ = (1920, 1080)
BOARD_AR = 16/9          # 线稿画幅
SAFE_BOTTOM_RATIO = 0.20 # 竖屏底部平台 UI 遮挡区（1/4~1/5，取 20%）
BAR_H = 88               # 竖屏进度条高
BAR_H_H = 72             # 横屏进度条高
SUB_H = 150              # 竖屏台词带高
SUB_H_H = 120            # 横屏台词带高
AROLL_MIN = 560          # A-roll 最小可读高度
BOARD_MAX = 608          # 线稿白板首选高（1080 宽 16:9）
GAP = 16
FACE_ANCHOR = 0.28       # 裁切时从上方 28% 处取窗（人脸在上三分之一）


def vert(ar):
    W, H = VERT
    safe = round(H * SAFE_BOTTOM_RATIO)
    sub_y = H - safe - SUB_H
    board_w = W
    board_h = round(board_w / BOARD_AR)
    board_y = sub_y - GAP - board_h
    aroll_y = BAR_H + GAP
    aroll_h = board_y - GAP - aroll_y
    # 若 A-roll 被压得太矮，缩白板补给它
    if aroll_h < AROLL_MIN:
        aroll_h = AROLL_MIN
        board_h = max(round(board_w / BOARD_AR) - (AROLL_MIN - (board_y - GAP - aroll_y)), 420)
        board_y = sub_y - GAP - board_h
        aroll_h = board_y - GAP - aroll_y
    crop = crop_window(ar, board_w if False else W, aroll_h)
    return {
        "canvas": "1080x1920",
        "progress_bar": {"x": 0, "y": 0, "w": W, "h": BAR_H},
        "aroll":     {"x": 0, "y": aroll_y, "w": W, "h": aroll_h, **crop},
        "board":     {"x": 0, "y": board_y, "w": board_w, "h": board_h},
        "subtitle":  {"x": 40, "y": sub_y, "w": W - 80, "h": SUB_H},
        "safe_bottom": {"y": H - safe, "h": safe},
        "layout": "vertical", "stack": "top_to_bottom",
        "order": ["progress_bar", "aroll", "board", "subtitle"],
    }


def horz(ar):
    W, H = HORZ
    sub_y = H - BAR_H_H - GAP - SUB_H_H
    safe_bottom = H - (sub_y + SUB_H_H)   # 台词带下方留白
    left_w = 960
    aroll_h = sub_y - BAR_H_H
    right_x = left_w
    right_w = W - left_w
    board_w = right_w
    board_h = round(board_w / BOARD_AR)
    board_y = BAR_H_H + (aroll_h - board_h) // 2
    crop = crop_window(ar, left_w, aroll_h)
    return {
        "canvas": "1920x1080",
        "progress_bar": {"x": 0, "y": 0, "w": W, "h": BAR_H_H},
        "aroll":     {"x": 0, "y": BAR_H_H, "w": left_w, "h": aroll_h, **crop},
        "board":     {"x": right_x, "y": board_y, "w": board_w, "h": board_h},
        "subtitle":  {"x": 60, "y": sub_y, "w": W - 120, "h": SUB_H_H},
        "safe_bottom": {"y": sub_y + SUB_H_H, "h": safe_bottom},
        "layout": "horizontal", "stack": "left_to_right",
        "order": ["progress_bar", "aroll", "board", "subtitle"],
    }


def crop_window(ar, tw, th):
    """把源画面裁成 tw:th 的窗口（等比裁、不拉伸），人脸偏上。"""
    aw, ah = ar
    scale = max(tw / aw, th / ah)          # cover
    cw, ch = tw / scale, th / scale        # 源上的裁切窗口
    cx = (aw - cw) / 2
    top = (ah - ch) * FACE_ANCHOR
    return {"crop_src": [round(cx), round(top), round(cw), round(ch)],
            "scale": round(scale, 4)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--aroll", required=True, help="A-roll 源尺寸，如 1080x1920")
    p.add_argument("--canvas", choices=["vertical", "horizontal", "both"], default="both")
    a = p.parse_args()
    ar = tuple(int(x) for x in a.aroll.lower().split("x"))
    out = {}
    if a.canvas in ("vertical", "both"):   out["vertical"] = vert(ar)
    if a.canvas in ("horizontal", "both"): out["horizontal"] = horz(ar)
    print(json.dumps(out, ensure_ascii=False, indent=2))
