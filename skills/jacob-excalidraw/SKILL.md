---
name: jacob-excalidraw
description: 把粗糙的 Excalidraw 初稿（或一段文字）重排成「手绘白板感」的成品：纸底 + 小赖手写体 + 彩色进度条/胶囊/便签，文字一字不丢。适用于周复盘、岗位/职能地图、流程与关系图、一页纸资料。触发词：润色 excalidraw、手绘稿、白板稿、把这张草稿弄好看、排版 excalidraw、jacob-excalidraw。
---

# jacob-excalidraw

初稿是给自己看的，成品是给别人看的。这个 skill 只做一件事：
**内容一个字符都不动，把版式、字体、颜色、留白全部重做一遍，让草图能直接进视频/长图。**

## 两条铁律

1. **文字零丢失**：原文每一段都要出现，删字/改字/合并都算违约。允许改的只有换行、缩进、空格对齐（`build` 会自动做字符多重集校验）。
2. **手写体靠 fontFamily 5，不是 1**。Excalidraw 里 `fontFamily: 5`（Excalifont）会把中日韩字交给「小赖字体」渲染；`1`（Virgil）的中文会掉回系统字体，看起来像 PPT。这是整件事的机关，见 `references/json-cheatsheet.md`。

## 标准流程（5 步）

1. **盘点**：把初稿里的文字全部列出来，先看清有几块内容、什么关系。
   ```bash
   python3 tools/xdraw.py inspect "初稿.excalidraw"
   ```
2. **判形态**：一屏只讲一个关系。关系 = 分层 / 流向 / 对比 / 并列。挑 `references/layout-patterns.md` 里的一个配方（竖卡 / 色带 / 泳道表 / 便签墙 / 两栏复盘 / 进度条）。
3. **写 spec**：JSON，一块内容一段，坐标自己排。格式见下，例子在 `examples/`。
4. **出文件 + 预览**：
   ```bash
   python3 tools/xdraw.py build spec.json --out 成品.excalidraw --preview 成品.png
   ```
   预览是给对话里看效果的，不是交付物；交付的是 `.excalidraw`。
5. **验收**：字符多重集比对 + 人工看一眼预览。
   ```bash
   python3 tools/xdraw.py verify 初稿.excalidraw 成品.excalidraw
   ```

`build` 也可以在 spec 里写 `"verify_against": "初稿.excalidraw"`，出完自动校验。

## spec 格式

```json
{
  "canvas": {"w": 1800, "h": 1120, "bg": "#faf6ec"},
  "font_family": 5,
  "verify_against": "初稿.excalidraw",
  "elements": [
    {"t": "shadow", "x": 80, "y": 90, "w": 600, "h": 300},
    {"t": "card",   "x": 80, "y": 84, "w": 600, "h": 300,
     "fill": "#fffdf8", "stroke": "#d6cbb6", "r": 16},
    {"t": "hl",     "x": 96, "y": 118, "w": 220, "h": 34, "fill": "#f9dcb6"},
    {"t": "text",   "x": 110, "y": 122, "s": "第一周总结:", "fs": 30},
    {"t": "text",   "x": 300, "y": 300, "s": "居中标题", "fs": 22, "align": "center"},
    {"t": "line",   "x": 110, "y": 160, "w": 240, "h": 0, "sw": 1.2},
    {"t": "image",  "x": 700, "y": 100, "w": 280, "h": 198, "file": "<fileId>"}
  ]
}
```

- `t`：`card` / `rect`（同 card，不给 roundness 用 `"r": 0`）/ `shadow` / `hl`（荧光笔，画在字下面）/ `text` / `line` / `image`。
- 坐标单位就是 Excalidraw 的画布像素，左上原点。
- `text` 支持 `align: "center"`（按估算字宽居中）、`color`、`bold` 无意义（Excalidraw 没有粗体，靠字号和颜色分层）。
- `line` 的 `h` 必须给：横线 `h=0`、竖线 `w=0`。**这是最容易踩的坑**。
- `image` 的 `file` 填初稿里的 fileId；`build` 会从 `verify_against` 或 `"files_from"` 指定的初稿里把内嵌图片搬过来。

## 字号与间距（这套数值是调过的）

| 用途 | 字号 | 行距 |
| --- | --- | --- |
| 页标题 | 30 | 40 |
| 分区标题 | 24–26 | 34 |
| 分组标题（带下划线） | 16–18 | 下划线在标题下 27px |
| 正文/岗位词条 | 16 | 22 |
| 小注解/说明 | 14.5 | 20 |
| 胶囊内文字 | 12.5–15 | 胶囊高 = 字号的 1.75 倍 |

- 卡片内边距 24–30，卡片间距 16–24，大区块之间 40–60。
- 段与段之间宁可多留白：白板感来自「空」，不是「满」。

## 色板

```json
纸底  #faf6ec    卡片  #fffdf8    描边  #d6cbb6
墨色  #1e1e1e    次级  #6d665c
陶土  #c4643f（淡底 #f8e4da）  蓝 #5e7c93（#e4edf2）
灰绿  #6e8b6a（#e6efe1）       赭 #c08a2e（#fdf1cc）
梅紫  #8e5f75（#f0e4ea）       便签黄 #fdf1cc
```

规则：**一个分区一个主色**，主色只出现在标题、进度条、胶囊描边、下划线；正文永远墨色。超过 5 个主色就花。

## 六个版式配方

详细坐标和适用场景在 `references/layout-patterns.md`，速查：

| 配方 | 一句话 | 适合 |
| --- | --- | --- |
| 三竖卡 | 上下三张圆角卡，卡内子组带下划线 | 层级清晰的一张地图（岗位/职能） |
| 彩色色带 | 全宽卡片 + 彩色标题带 + 岗位胶囊 | 颜色最足，视频里一页看懂 |
| 泳道表 | 左团队 / 右岗位，横向对齐 | 团队 × 岗位对不齐时 |
| 便签墙 | 歪着贴的便签 + 胶带 | 过程感、随手记、B-roll |
| 两栏复盘 | 左数据右产能，条 + 胶囊 | 周复盘/月复盘 |
| 进度条页 | 标题 + 一列横条 + 一句便签 | 完成度、耗时、占比 |

## 常见坑（都踩过）

- fontFamily 用 1 → 中文变系统字体，整张图“没味道”。
- 文字宽度按 1.0 倍估 → Excalidraw 会换行，高度全乱。`build` 默认按 1.08 倍 + 6px。
- 竖线忘了 `h` → 渲染成 0 长度，连接线消失。
- 卡片里塞太多：一屏只讲一个关系，装不下就拆第二张。
- 便签旋转：元素 `angle` 是各自的，不是一个组；要么整块合并成图，要么别转。
- 图片元素必须带 `files` 里的 dataURL，否则打开是空框。

## 验收清单

- [ ] `verify` 报 `equal: True`（字符多重集一致）
- [ ] 预览里没有文字压边、压线、压框
- [ ] 每个分区只有一个主色，正文全是墨色
- [ ] 标题字号 ≥ 正文 1.5 倍，分组标题有下划线或荧光笔
- [ ] 画布四周留白 ≥ 60px
- [ ] 打开 Excalidraw 中文是手写体（不是方块/黑体）

## 工具

| 文件 | 作用 |
| --- | --- |
| `tools/xdraw.py inspect` | 把初稿的文字、颜色、字号全部列出来 |
| `tools/xdraw.py build` | spec → `.excalidraw` + 预览 PNG，可选自动校验 |
| `tools/xdraw.py preview` | 已有 `.excalidraw` → 预览 PNG（手写体近似） |
| `tools/xdraw.py verify` | 两份文件的文字字符多重集比对 |

预览用 Hannotate 近似小赖，只用于对话里看版式；真实效果以 Excalidraw 打开为准。
