# draft2board · 底稿 → 成品关系图（原型 v0）

一句话：**结构归代码，质感归手绘。** 把你画好的底稿（Excalidraw / 纸绘照片 / 截图）
翻译成一份 JSON spec，再用代码渲染成成品图，一份 spec 出 16:9 / 9:16 / 4:3。

## 为什么不是"直接图生图"

AI 图生图（Nano Banana / GPT Image / 即梦）擅长**风格**，不擅长**结构**：

| 硬伤 | 后果 |
| --- | --- |
| 中文长标签 | 错字、糊字、缺笔画，视频里被截图放大就是事故 |
| 连线拓扑 | 箭头自己发挥，A→B 画成 A→C，改不了 |
| 多画幅 | 一张裁三份必切边，得重抽三张卡 |
| 改一个字 | 整张重抽卡，前面满意的版式没了 |

所以：**节点 ≤ 6、总字数 ≤ 30** 的装饰性插图可以纯 AI 出；
要逐条念的信息图（岗位表、流程链、漏斗），走本仓库这条结构化路线。

## 用法

```bash
python3 draft2board.py spec.json --ratio 16x9 --out out/x.png
# ratio: 16x9 | 9x16 | 4x3 | 3x4
```

## spec 格式

```json
{
  "kind": "grid",              // grid 表格/四象限 | chain 链状流程 | list 并列清单
  "title": "市场序列",
  "subtitle": "四个方向，九类岗位，一条线索",
  "tint": "ochre",             // 主色：terracotta/ochre/sage/blue/plum/grey
  "takeaway": "同一条线索，四种说法。",
  "footer": "四个方向都能进，但一条片子只切一个方向。",
  "cells": [                   // kind=grid
    {"head": "销售", "tag": "客户关系", "tint": "terracotta",
     "items": ["KA", "BD", "SEO"], "note": "谁把单签下来"}
  ]
}
```

`kind=chain` 用 `steps`：

```json
{"steps": [{"label": "选题", "sub": ["痛点 + 热点", "一次收 30 条"], "out": "交付：30 条选题池"}]}
```

四种版式：

| kind | 用途 | 例子 |
| --- | --- | --- |
| `grid` | 表格 / 四象限 / 数字看板（cell 支持 `big` 大数字） | 市场序列、第一周复盘 |
| `chain` | 链状流程 / 步骤 | 内容流水线 |
| `bars` | 横向条形对比（`max` + `unit`） | 四篇耗时、SKILL 完成度 |
| `pair` | 问题 → 动作 对照 | 下周改进 |

## 已经验证的边界

- 1920×1080 / 1080×1920 / 1440×1080 三档排版会自动重排，不是缩放裁切。
- 中文全部走 Hannotate SC（手写体），逐字抖动，不会出现 AI 错字。
- 卡片高度是写死的，条目太少会留白（v1 应按内容算高度）。
- 目前只有 grid / chain / list 三种形态；漏斗、分叉、回环、天平还没做。

## 下一步

1. 接 `whiteboard_gen.py`：同一份 spec 直接驱动"逐笔写字"动画 B-roll。
2. 接 Excalidraw JSON：解析 elements 的 x/y/text/arrow，自动生成 spec。
3. 质感层升级：纸纹/叠色/彩铅颗粒，或 AI 出底图 + 代码叠字（混合路线）。
