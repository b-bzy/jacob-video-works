# Codex 能干什么 · 封面（oil-cover 规范 · 已出图）

对应成片：`作品/CleanShot-2026-11-28-剪辑.mp4`（3.77s / 1676×1080 / 30fps / 深色 Codex 界面 + 左下角人物画中画）
生图后端：本机 SenseTime token plan 的 **SenseNova-U1.6-Lite**（`mode=image`），0 额外采购。

## 产物

| 文件 | 用途 | 尺寸 |
| --- | --- | --- |
| `正式封面_4x3.png` | B站首页主封面 | 1280×960 |
| `正式封面_3x4.png` | 小红书竖版 | 960×1280 |
| `正式封面_16x9.png` | B站个人空间伴随版 | 1280×720 |
| `版式预览_*.png` | 早期本地版式验证稿（对照用，非交付） | — |
| `证据帧-原帧.png` | 成片 1.5s 原始帧 | 1676×1080 |
| `分析记录/` | oil-cover 分析输出的 `analysis.json`、`cover_plan.md`、选中帧 | — |
| `prompts/final-*.md` | 实际投喂给生图模型的提示词（逐字） | — |

## 设计

- **选帧**：oil-cover 本地预筛出 8 个候选（0–3.5s），多模态模型选定 `candidate_01`（最干净、三段证据齐全）。
- **一眼主语**：`你帮我看一下本地的 Claude Code 有没有安装，安装一下` → 11 秒后 `这是截图工具的「Quick Access」设置，不是 DeepSeek 报错。`
- **标题**：`Codex` / `能干什么`；主标题已含品牌名，顶部只放纯 Logo 图标。
- **字体**：第一行粗黑无衬线，第二行高对比中文展示衬线；全标题纯深炭黑 `#111827`。
- **点缀**：仅「干什么」后方一道柔边淡彩底带 + 第二行下方细笔刷下划线。
- **底色**：暖瓷白 `#FAF8F5` + 纸感微肌理 + 极细网格 + 薄雾青瓷／浅烟蓝灰两味抽象水彩雾气。
- **人物**：画中画与摄像头气泡全部剔除，成图无人物。

## 本地 SenseNova 生图接口（实测）

```bash
# 图生图。注意：size 的宽高都必须是 64 的倍数，否则 400
curl -s -X POST https://token.sensetime.com/api/v1/images/edits \
  -H "Authorization: Bearer $SENSITIME_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"sensenova-u1.6-lite","prompt":"...","size":"1280x960",
       "images":[{"image_url":"data:image/png;base64,...."}]}'
```

- `images[].image_url` 传 **字符串**（data URL 或公网 URL），传对象会报 `参数错误：images.image_url`。
- `/images/edits` **不支持 multipart**，只能 JSON。
- 文生图走 `/images/generations`。
- 提示词上限约 4000 字符，超了报 `upstream_invalid_request`。
- 16:9 的 1280×720 不被接受（720 不是 64 的倍数），用 `2048x1152` 生成后降到 1280×720。

## 复跑命令

```bash
export ZENMUX_API_KEY="$SENSITIME_API_KEY"
# 1) 分析 + 出提示词（不花钱在生图上）
python3 skills/oil-cover/scripts/generate_oil_cover.py \
  --video "作品/CleanShot-2026-11-28-剪辑.mp4" \
  --title "Codex 能干什么" --topic "Codex 桌面版第一次上手" \
  --api-base https://token.sensetime.com/api/v1 \
  --analysis-model sensenova-6.8-flash --skip-generate
# 2) 用 prompts/final-*.md + 证据帧 + logo 调 /images/edits（三画幅各一次）
```

## 已知瑕疵（下一轮优先修）

1. `用时 11 秒` 被画到了提问上方，正确顺序应在提问与回复之间。
2. 4:3 与 3:4 的 Codex 窗口下半部留黑偏多。
3. 雾气在左下/边缘略重，接近"烟感"，理想状态应更淡更通透。
4. 提示词里已写明"窗口宽度别把文字裁掉"，16:9 已修正；4:3 提问行贴近右边缘，可再留 40px。

## 验收（oil-cover 三道门禁）

1. 无勾选清单／密麻正文墙／假图标／网址／价格 ✅
2. 标题够大、100% 纯深炭黑、仅 1 个焦点词有淡彩底带、Logo 准确 ✅
3. 画廊纸感浅底 + 微网格 + 抽象雾气，无山水／无 SaaS 光球 ✅
4. 底图无人物 ✅；界面中文字符与证据帧逐字一致 ✅
