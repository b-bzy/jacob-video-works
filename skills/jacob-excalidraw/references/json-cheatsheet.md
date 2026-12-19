# Excalidraw JSON 速查与坑

## 1. 字体：唯一必须记住的事

| fontFamily | 效果 |
| --- | --- |
| `1` Virgil | 英文手写；**中文回落系统字体**（黑体/苹方），整张图没味道 |
| `5` Excalifont | 英文手写；**中日韩走小赖手写体**（Xiaolai）← 要的就是这个 |
| `2` Helvetica | 全系统字体，干净但不像白板 |

Excalidraw 官方说明：CJK 文本在 Excalifont 下由 Xiaolai 绘制，在 Virgil / Comic Shanns 下始终回落到系统字体。
所以：**成品一律 `fontFamily: 5`**。`xdraw.py build` 默认就是 5。

小赖字体在首次使用时才下载，离线环境下会回落到系统字体（导出 SVG/PNG 前先联网打开一次）。

## 2. 元素最小字段

```json
{
  "id": "随机 20 位", "type": "text|rectangle|line|image",
  "x": 0, "y": 0, "width": 0, "height": 0, "angle": 0,
  "strokeColor": "#1e1e1e", "backgroundColor": "transparent",
  "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid",
  "roughness": 1, "opacity": 100,
  "groupIds": [], "frameId": null,
  "roundness": {"type": 3}, "seed": 1, "version": 1, "versionNonce": 1,
  "isDeleted": false, "boundElements": [], "updated": 0,
  "link": null, "locked": false
}
```

文字额外：

```json
{"text":"…","originalText":"…","fontSize":16,"fontFamily":5,
 "textAlign":"left","verticalAlign":"top","containerId":null,
 "lineHeight":1.25,"baseline":12,"roundness":null}
```

## 3. 坑（按踩过的频率排序）

1. **文字宽度估小**：Excalidraw 会按 width 换行，高度全乱。宽度按「汉字 1em、ASCII 0.55em」估算后 ×1.08 + 6。
2. **竖线没有高度**：`line` 的 `points` 必须是 `[[0,0],[w,h]]`，只给宽度会画成 0 长度。
3. **图片空框**：`image` 元素要 `fileId`，并且顶层 `files` 里要有同 id 的 `{mimeType,dataURL}`。直接从初稿搬运。
4. **圆角**：`roundness: {"type": 3}` 是自适应圆角；不要给胶囊传固定半径（Excalidraw 没有半径参数，靠 type 3 + 高度自然成胶囊）。
5. **旋转**：`angle` 是单个元素的角度，不是组的。要么整块转后逐个算坐标，要么别转。
6. **透明度**：`opacity` 是元素级，`backgroundColor` 没有 alpha。想要「淡底」就选浅色 hex。
7. **分组**：同一张卡的矩形和文字共享一个 `groupIds` 值，拖动时一起走；`xdraw` 里用 spec 的 `"g": "A"`。
8. **导出 SVG/PNG**：字体要联网加载；离线导出的 SVG 会缺字。

## 4. 内容零丢失的校验方法

把两份文件的全部文字拼起来、去掉所有空白，比较**字符多重集**：

```python
Counter(compact(src)) == Counter(compact(dst))
```

- 只去空白，不去标点；换行、缩进、空格对齐可以变。
- 多重集相等 = 没有少字、没有多字、没有重复。
- 拆分文件时：`Counter(A) + Counter(B) == Counter(源)`。

命令行：`python3 tools/xdraw.py verify 初稿.excalidraw 成品.excalidraw`

## 5. 手工改一份成品的步骤

1. `inspect` 初稿，确认文字、字号、颜色分布。
2. 复制一份 spec（`examples/demo.spec.json`），按 `layout-patterns.md` 换坐标。
3. `build` + `--preview` 看图。
4. `verify` 通过再交付。
5. 交给用户前，用 Excalidraw 打开确认中文是手写体。

## 6. 文件去哪

- 成品 `.excalidraw` 放在**原稿同一个目录**（用户就在那儿找）。
- 预览 PNG 放工作区工具目录，别混进作品交付物。
- 别覆盖原稿：新文件名带「-手绘稿 / -排版稿」后缀。
