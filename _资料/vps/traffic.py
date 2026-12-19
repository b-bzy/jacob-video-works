#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查看 VPS 本月流量（vnstat，eth0，进出合计），不依赖 RackNerd 控制面板。"""
import datetime
import json
import subprocess
import sys

HOST = "root@198.44.63.111"
IFACE = "eth0"
QUOTA_GB = 3000.0
# vnstat 是 2026-12-19 17:05 之后才装上开始记账的；之前 RackNerd 面板显示已用约 1.7 GB。
# 该月把这段用量补进展示里，之后月份为 0。
BASELINE_GB = {(2026, 12): 1.7}


def fmt_gb(n_bytes):
    return n_bytes / 1_000_000_000.0


def main():
    try:
        out = subprocess.check_output(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", HOST,
             f"vnstat -i {IFACE} --json"],
            text=True, timeout=40)
    except Exception as e:
        print("[x] 无法连接 VPS：", e)
        print("    确认网络/Clash 是否正常，或 Clash Verge 的 代理 里节点是否可用。")
        return 1
    try:
        data = json.loads(out)
        iface = data["interfaces"][0]
        traffic = iface.get("traffic", {})
    except Exception as e:
        print("[x] 解析 vnstat 数据失败：", e)
        return 1

    now = datetime.datetime.now(datetime.timezone.utc)
    months = traffic.get("month") or []
    days = traffic.get("day") or []
    hours = traffic.get("hour") or []

    cur = [m for m in months
           if m["date"]["year"] == now.year and m["date"]["month"] == now.month]
    used_bytes = sum(m.get("rx", 0) + m.get("tx", 0) for m in cur)
    used = fmt_gb(used_bytes)
    base = BASELINE_GB.get((now.year, now.month), 0.0)
    used_display = used + base
    pct = used_display / QUOTA_GB * 100 if QUOTA_GB else 0
    rem = max(0.0, QUOTA_GB - used_display)

    today_bytes = 0
    for d in days:
        if d["date"]["year"] == now.year and d["date"]["month"] == now.month and d["date"]["day"] == now.day:
            today_bytes += d.get("rx", 0) + d.get("tx", 0)
    today = fmt_gb(today_bytes)

    bar_len = 30
    filled = min(bar_len, max(0, int(pct / 100 * bar_len)))
    bar = "#" * filled + "." * (bar_len - filled)

    print()
    print("======= VPS 流量统计（%s，进出合计，vnstat）=======" % IFACE)
    print(" 配额         : %.0f GB / 月（RackNerd 计费；每月 1 日 00:00 UTC 重置≈北京 08:00）" % QUOTA_GB)
    print(" 本月已用     : %.2f GB  (%.2f%%)" % (used_display, pct))
    if base:
        print("                （含 12/19 早期面板已用的约 1.7 GB；vnstat 记账 %.2f GB）" % used)
    print(" 剩余         : %.2f GB" % rem)
    print(" 进度         : [%s]" % bar)
    print(" 今日（UTC）  : %.2f GB" % today)
    print(" 本机时间     : %s" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    print(" 上次统计更新 : %s" % iface.get("updated", {}).get("date", {}))
    print("-" * 58)
    print(" 注：vnstat 是从 2026-12-19 18:10 左右才装好开始记账的；")
    print("     之前（当天早些时候）RackNerd 面板显示已用约 1.7 GB，已补进上面的本月数字。")
    print("     之后各月按 vnstat 记录即可，和面板口径基本一致（eth0 接收+发送）。")
    if cur:
        print(" 本月明细     : 接收 %.2f GB + 发送 %.2f GB" % (
            fmt_gb(sum(m.get("rx", 0) for m in cur)),
            fmt_gb(sum(m.get("tx", 0) for m in cur))))
    print("=================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
