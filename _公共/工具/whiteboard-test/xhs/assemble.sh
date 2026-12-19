#!/bin/bash
set -e
cd "$(dirname "$0")"
BASE="/Users/jacob/Desktop/Jacob-自媒体/已发布|2026-12-17-小红书防封skill/05_过程素材/08_视频预览与小数/底片_无字幕无进度条_小红书防封skill.mp4"
[ -f "$BASE" ] || BASE="/Users/jacob/Desktop/Jacob-自媒体/已发布|2026-12-17-小红书防封skill/05_过程素材/08_视频预览与小样/底片_无字幕无进度条_小红书防封skill.mp4"
D=229.6

# 1) 7 幕拼成一条白板轨（1080x608）
ls scene-0*-wb.mp4 | sort > boards.txt
ffmpeg -y -f concat -safe 0 -i boards.txt -filter_complex \
  "concat=n=7:v=1:a=0,scale=1080:608,fps=30" -c:v libx264 -crf 18 -pix_fmt yuv420p board_all.mp4 -loglevel error

# 2) 进度条填充条（1080x88 底部 8px 高亮）
ffmpeg -y -f lavfi -i "color=c=0xC4B26E:s=1080x10:d=1" -frames:v 1 bar_fill.png -loglevel error

# 3) 合成
ffmpeg -y \
 -f lavfi -i "color=c=0xF5EBD7:s=1080x1920:r=30:d=$D" \
 -i "$BASE" -i board_all.mp4 -i bar_labels.png -i bar_fill.png \
 -framerate 12 -i subs/f%04d.png \
 -filter_complex "\
 [1:v]crop=1080:642:0:134,fps=30,setsar=1[ar];\
 [2:v]setsar=1[bd];\
 [3:v]format=rgba[bl];\
 [4:v]format=rgba[bf];\
 [5:v]fps=30,format=rgba[sub];\
 [0:v][ar]overlay=0:104[v1];\
 [v1][bd]overlay=0:762[v2];\
 [v2][bl]overlay=0:0[v3];\
 [v3][bf]overlay=x='-1080+1080*t/$D':y=78[v4];\
 [v4][sub]overlay=0:1386[vout]" \
 -map "[vout]" -map 1:a? -t $D \
 -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -r 30 \
 -c:a aac -b:a 192k -movflags +faststart \
 out_xhs_vertical.mp4 -loglevel error
ls -la out_xhs_vertical.mp4
ffprobe -v error -show_entries format=duration:stream=width,height,codec_type -of default=nw=1 out_xhs_vertical.mp4
