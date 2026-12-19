#!/bin/bash
set -e
cd "$(dirname "$0")"
render() {
  id=$1
  ../repo/.venv/bin/python ../repo/scripts/render_stream_whiteboard.py \
    "$id.png" "$id.annotation.json" "$id-wb.mp4" ../repo/assets/drawing-hand.png \
    --bare-tip --fps 30 --cap-long-edge 1920 > "$id.render.log" 2>&1
  echo "$id done $(grep -o 'x, 帧率' "$id.render.log" | head -1)"
}
export -f render
printf "%s\n" scene-01 scene-02 scene-03 scene-04 scene-05 scene-06 scene-07 | xargs -P 3 -I{} bash -c 'render {}'
ls -la *-wb.mp4
