# 线稿接口契约（v0.1）

整条链只有一个接口：S5 写、S6/S7/S8/S9 都读。任何人改字段都要同步这四个消费者。

## 1. scene-plan（S4 产物，S5/S9 读）

```json
[{ "sceneId": "scene-01", "tIn": 0.2, "tOut": 31.4,
   "coreIdea": "三类人都在亏钱，钱去哪了",
   "subtitleRange": [1, 12] }]
```

## 2. line-art-script（S5 产物，S6/S7 读）

```json
{ "sceneId": "scene-01",
  "tIn": 0.2, "tOut": 31.4,
  "coreIdea": "三类人都在亏钱，钱去哪了",
  "visualSentence": "三个人各拿一条向下的箭头，右边一只空钱袋漏进洞里",
  "elements": [
    { "id": "losers",  "role": "主体", "order": 1, "count": 3 },
    { "id": "building", "role": "结构", "order": 2 },
    { "id": "bag",     "role": "符号", "order": 3 }
  ],
  "prompt": "……",
  "canvas": { "w": 2048, "h": 1152 },
  "layout": "vertical-whiteboard" }
```

`order` = 字幕叙事顺序（不是画面位置）。这是这套东西和"贴图"最本质的区别。

## 3. prompt 模板（S6 用，硬约束写进 prompt 才有用）

> 极简手绘素描插图，暖米黄旧纸背景 #F5EBD7，深灰针管笔线条，仅少量红/橙/蓝点缀；16:9 横构图，背景干净、大量留白，主体之间留 ≥40px 间隙；纯概念表达，不追求写实。**全画面禁止任何文字、词语、字母、数字、标签、水印、Logo**；禁止摄影感、3D、厚涂、复杂纹理与高饱和配色。
> 画面内容（从左到右）：① … ② … ③ …

## 4. annotation.json（S7 产物，S8/S9 读）

字段见上游 SKILL.md：`canvas` / `sceneDurationMs` / `elements[{id,label,sequence,narrativeRole,subtitle,type,region,reveal,handPath}]`。

硬规则：
- `canvas` = 原图像素宽高；
- `region` 全为画布内整数；
- **无缝**：所有非背景像素都要落在某个 region 里，区域可重叠 10px，但不能留缝；
- `startMs` 跟字幕，不跟画面坐标。

## 5. 已知坑（都是实测踩出来的）

| 坑 | 现象 | 解法 |
|---|---|---|
| 分区留缝 | 连线/边框中间断掉，永远画不出来 | 相邻区域重叠 10px |
| 白板与底片接缝 | 底下录屏残条从缝里露出来 | 用纸色 `0xF5EBD7` 补边到台词带上沿 |
| 边界行照抄 | 换一条片就露残条 | 每片逐行测亮度找"白画布→深底"转折行 |
| 笔杆水印 | 手部素材上有作者名 | `--bare-tip` 不用手 |
| 输出非 16:9 | 默认 1080×600（1.8:1） | `--cap-long-edge 1920` 出 1920×1080 |
