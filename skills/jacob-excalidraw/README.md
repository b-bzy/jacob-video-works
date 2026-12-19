# jacob-excalidraw

仓库：https://github.com/b-bzy/jacob-excalidraw（私有）。改 skill 以仓库为准，改完同步回 `Jacob-自媒体/skills/jacob-excalidraw`。

把粗糙的 Excalidraw 初稿重排成手绘白板成品：**纸底 + 小赖手写体 + 彩色进度条/胶囊/便签**，内容一字不丢。

## 快速开始

```bash
# 1. 看初稿里有什么
python3 tools/xdraw.py inspect 初稿.excalidraw

# 2. 写 spec（抄 examples/demo.spec.json），排好坐标

# 3. 出成品 + 预览（自动校验字数）
python3 tools/xdraw.py build spec.json --out 成品.excalidraw --preview 成品.png

# 4. 单独校验
python3 tools/xdraw.py verify 初稿.excalidraw 成品.excalidraw
```

## 目录

```
SKILL.md                     流程、spec 格式、验收清单
references/
  visual-language.md         色板、字阶、元素配方（卡片/荧光笔/胶囊/便签/进度条）
  layout-patterns.md         六个版式配方（竖卡/色带/泳道/便签/两栏/进度条）
  style-variants.md          三种风格方向与混搭规则
  json-cheatsheet.md         Excalidraw 字段、fontFamily 机关、八个坑、校验方法
tools/
  xdraw.py                   inspect / build / preview / verify
examples/
  demo.spec.json             最小可跑示例
```

## 三条底线

1. 文字零丢失（`verify` 必须 True）。
2. 成品 `fontFamily: 5`（中文才会是手写体）。
3. 一屏只讲一个关系，超过 400 字拆两份。

## 依赖

Python 3 + Pillow + numpy（预览渲染用）。Excalidraw 本身不需要联网，只有导出 SVG/PNG 时字体才需要联网加载。
