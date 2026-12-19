# ai-broll 使用与测试

口播原片 → 自动 B-roll 包装 → 横屏 + 竖屏两条成片。做法说明见 `SKILL.md`。

## 依赖

| 依赖 | 用途 | 检查 |
|---|---|---|
| Python 3.11+ / Pillow / numpy | 逐帧画画面 | `python3 -c "import PIL, numpy"` |
| ffmpeg（含 libx264） | 合成、转码 | `ffmpeg -version` |
| mlx_whisper | 本地转写（词级时间戳） | `which mlx_whisper` |
| tesseract + chi_sim | 检测原片是否已有字幕 | `tesseract --list-langs` |

这台机器的 ffmpeg **没有 libass/drawtext**，所以字幕和文字全部由 Pillow 画，不依赖 ffmpeg 字体。

## 三步跑通

```bash
cd ~/Desktop/Jacob-自媒体/skills/ai-broll

# 1) 出分镜草稿 + 特效表格
python3 scripts/ai_broll.py plan --video <原片>.mp4 --work /tmp/abtest --style whiteboard

# 2) 改 beats.json（文案、时间、类型），这是质量关键

# 3) 渲染 + 合成
python3 scripts/ai_broll.py run --video <原片>.mp4 --work /tmp/abtest \
  --style whiteboard --name 我的作品 --out /tmp/out --yes
```

## 5 分钟冒烟测试（不碰你的作品目录）

```bash
# 截 25 秒原片
ffmpeg -y -ss 5 -t 25 -i "<原片>.mp4" -c:v libx264 -crf 20 -c:a aac /tmp/smoke.mp4

cd ~/Desktop/Jacob-自媒体/skills/ai-broll
python3 scripts/ai_broll.py plan --video /tmp/smoke.mp4 --work /tmp/ab_smoke --style whiteboard
# 手改 /tmp/ab_smoke/beats.json 成 2 个节拍（1 花字 + 1 整屏）
python3 scripts/ai_broll.py run --video /tmp/smoke.mp4 --work /tmp/ab_smoke \
  --style whiteboard --name 冒烟测试 --out /tmp/ab_smoke_out --yes
```

验收：两条 MP4 存在、时长等于 25 秒、横屏 1920×1080 / 竖屏 1080×1920、30fps；
抽帧看花字没压脸、整屏段字幕清楚、竖屏上下板对齐。

## 单场景调试

改模板时不要全量跑：

```bash
python3 tests/render_one.py step_diagram whiteboard
python3 tests/render_one.py keyword_card flythrough --mid
# 输出 /tmp/render_one_<type>_<style>.png
```

## 目录

```
ai-broll/
├─ SKILL.md                  agent 执行手册（流程 + 硬规则）
├─ aliases.json              触发词
├─ references/
│  ├─ effect-library.md      9 种画面的字段与文案写法
│  ├─ style-packs.md         风格包字段与新增方法
│  └─ qc.md                  出片自检清单
├─ stylepacks/               白板讲解 / 桌面穿梭 / 便当卡片 / 淡紫渐变
├─ scripts/
│  ├─ ai_broll.py            CLI：packs / plan / run
│  ├─ library.py             B-roll 设计库查询（list/show/search/suggest）
│  ├─ kb.py                  决策知识库检索（match/card/positions/matrix）
│  └─ engine/
│     ├─ look.py             风格包 → Theme，字体解析
│     ├─ draw.py             绘制原语
│     ├─ templates.py        9 种场景模板
│     ├─ plan.py             分镜规划（规则草稿）
│     ├─ captions.py         字幕 → 透明 PNG
│     ├─ compose.py          渲染序列 + ffmpeg 合成 + 竖屏包装
│     ├─ asr.py              本地转写
│     ├─ detect.py           原片是否已有字幕
│     └─ sfx.py              音效合成
└─ tests/render_one.py       单场景出图
```

## 实测记录（2026-12-19）

用 `已发布|OPC工作台-2026-12-13/02_视频文件/原片_无封面首帧.mp4`（5 分 33 秒，1080p）跑通全片：

- 转写 5:33 → 21 个节拍（手写文案），9 个整屏 + 12 个花字/卡片，全屏占比 18%
- 全片渲染 + 合成约 12 分钟（4 并发）
- `--captions fill` 给整屏段补 30 条字幕；横屏 50MB、竖屏 26MB，时长与母版一致
- 产物在同目录 `05_过程素材/08_视频预览与小样/ai-broll/`

暴露出来的两个真实问题：

1. **原片已经有字幕、又被整屏盖住**：`fill` 补出来的字幕是 ASR 原文，有错字（"国内厂用的建议"），交付前必须校对。
2. **风格和片子本身打架**：白板讲解的米黄+橙红，压在他紫蓝色调的讲解稿上像"另一个人贴的"。为此新增 `lilac`（淡紫）包，同段重渲后观感明显更一体。

## 已知限制

- 自动分镜的**文案**是规则抠出来的碎片，只当骨架用；上屏文案必须由 agent/人重写（`SKILL.md` 第 2 步）。
- 模板是"平面编排"，不是 lemo 那种 3D/插画级动画；要更强画面就换风格包或加新模板。
- 不做音频剪辑：口误、重复、语速归 `口播稿精修`。
- 5 分钟素材全量渲染约 8-12 分钟（7 个场景、1080p30）。
