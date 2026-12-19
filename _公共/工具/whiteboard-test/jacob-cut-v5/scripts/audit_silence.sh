#!/bin/bash
# 长停顿扫描：usage  ./audit_silence.sh <media> [min_dur=0.3] [noise_db=-30]
set -e
F="$1"; D="${2:-0.3}"; N="${3:--30}"
[ -f "$F" ] || { echo "找不到文件: $F"; exit 1; }
echo "== 扫描 $F（阈值 ${D}s / ${N}dB）=="
ffmpeg -hide_banner -i "$F" -af "silencedetect=noise=${N}dB:d=${D}" -f null - 2>&1 \
 | grep -E "silence_(start|end)" | sed 's/^/ /'
echo "== 以上每一对 start/end 之间的间隔如果 > ${D}s，就是该剪的空档 =="
