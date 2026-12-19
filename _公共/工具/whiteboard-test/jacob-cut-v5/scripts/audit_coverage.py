#!/usr/bin/env python3
"""B-roll 覆盖率体检：从特效表算覆盖率、最长静态、互斥违规数。

特效表格式（JSON 数组，字段可省）：
[{"in":12.4,"out":18.9,"kind":"A","id":"scene-01"},
 {"in":31.0,"out":34.0,"kind":"C","id":"card-01"}]
usage: python audit_coverage.py --table fx.json --duration 229.6 [--static 2.4,5.0,...]
"""
import argparse, json, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--static", default="", help="逗号分隔的静态区间长度(秒)，用于最长静态判定")
    a = ap.parse_args()
    rows = json.load(open(a.table, encoding="utf-8"))

    # 合并区间（同轨互斥前提下不该有重叠；有重叠即为违规）
    iv = sorted([(float(r["in"]), float(r["out"]), r.get("kind", "?")) for r in rows])
    overlap = 0
    prev_out = -1
    total = 0.0
    for s, e, k in iv:
        if s < prev_out:
            overlap += 1
        total += max(0.0, e - max(s, prev_out if prev_out > 0 else s))
        prev_out = max(prev_out, e)
    cov = total / a.duration * 100 if a.duration else 0

    full = sum(max(0, e - s) for s, e, k in iv if str(k).upper() == "A")
    full_pct = full / a.duration * 100 if a.duration else 0
    statics = [float(x) for x in a.static.split(",") if x.strip()]
    longest = max(statics) if statics else None

    print(f"总时长        {a.duration:.1f}s")
    print(f"B-roll 段数   {len(iv)}")
    print(f"覆盖率        {cov:.1f}%   {'✅' if cov >= 65 else '❌ 需 ≥65%，回 04 补'}")
    print(f"全屏切走占比  {full_pct:.1f}%   {'✅' if full_pct <= 25 else '❌ 需 ≤25%，回 04 降级'}")
    print(f"重叠违规      {overlap} 处   {'✅' if overlap == 0 else '❌ 单轨互斥：同屏只能 1 个 B-roll'}")
    if longest is not None:
        print(f"最长静态      {longest:.1f}s   {'✅' if longest < 3 else '❌ 需 <3s，回 04 拆节拍'}")
    ok = cov >= 65 and full_pct <= 25 and overlap == 0 and (longest is None or longest < 3)
    print("结论          " + ("通过" if ok else "打回"))
    sys.exit(0 if ok else 2)

if __name__ == "__main__":
    main()
