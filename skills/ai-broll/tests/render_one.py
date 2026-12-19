#!/usr/bin/env python3
"""单场景调试：只渲染一个 beat 的首帧/中帧，秒级出图，改模板时先看这个。

python3 tests/render_one.py <type> [style] [--mid]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

from engine import templates  # noqa: E402
from engine.look import load_pack  # noqa: E402

SPECS = {
    "keyword_card": {"type": "keyword_card", "text": "保留主镜头", "sub": "A-roll 那条主线",
                     "pos": "top-right", "style": "underline"},
    "term_card": {"type": "term_card", "label": "A-roll", "head": "人物主镜头",
                  "rows": [{"name": "人物", "kind": "waveform"}, {"name": "原声", "kind": "bar"}],
                  "pos": "mid-left"},
    "number_badge": {"type": "number_badge", "number": "3×", "label": "信息密度", "pos": "top-left"},
    "step_diagram": {"type": "step_diagram", "title": "自己生挖", "tag": "第二种来源",
                     "steps": [{"label": "遇到共性问题", "desc": "工作中反复踩的坑"},
                               {"label": "把它解决了", "desc": ""},
                               {"label": "分享解决方案", "desc": "IP 感更强"}],
                     "footer": "先解决自己的问题，再拿出来讲"},
    "compare": {"type": "compare", "title": "选题怎么判断", "tag": "三个角度",
                "left": {"head": "痛点窄", "items": ["只有一小圈人在意", "价值感上不去"]},
                "right": {"head": "痛点宽", "items": ["覆盖的人越多", "更容易出爆款"]}},
    "list_board": {"type": "list_board", "title": "选题储备·三个方案", "tag": "第三点",
                   "items": ["Markdown｜AI 原生", "飞书表格｜轻、能抓数据", "数据库｜公司级"]},
    "timeline": {"type": "timeline", "title": "三条轨道", "tag": "时间轴"},
    "big_number": {"type": "big_number", "number": "2-3", "label": "过去做一期后期要", "sub": "天"},
    "quote_board": {"type": "quote_board", "text": "工具不是目的，人的需求才是", "sub": ""},
}


def main():
    kind = sys.argv[1] if len(sys.argv) > 1 else "keyword_card"
    style = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "whiteboard"
    mid = "--mid" in sys.argv
    theme = load_pack(style)
    spec = SPECS.get(kind, SPECS["keyword_card"])
    dur = 5.0
    img = templates.render(spec, theme, 2.5 if mid else 1.2, dur)
    out = f"/tmp/render_one_{kind}_{style}.png"
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
