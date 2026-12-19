---
name: ai-broll
description: 把一条口播原片做成"AI 自动配 B-roll"的成片：转写带时间戳 → 出分镜特效表格 → 用代码逐帧画出花字/术语卡/整屏图解 → 按时间轴盖到原片上 → 直接交横屏 B站版 + 竖屏版两条 MP4。当用户说"给这条口播自动配 B-roll""AI 自动包装""把口播做成带花字图解的成片""复刻 lemo 那套 AI 剪辑""自动出剪辑成片"，或丢来一条口播原片要"加画面"时使用。只做包装，不改口播内容；剪口误/换风格走别的 skill。
---

# ai-broll

复刻「GPT + 风格库自动做后期」那一套，但把"画画面"这一步固化成可重复的本地流水线。

**一句话**：口播原片 → 逐句分镜 → 代码画 B-roll → 盖上时间轴 → 横竖两条成片。

和参考做法的差别只有一个：AI 不再现场写代码画图，而是调用这里的模板库（9 种画面 + 风格包）。
好处是每次出片风格稳定、几分钟出片；代价是画面种类有限，靠风格包和文案补个性。

## 硬规则

1. **只包装，不剪原声**。口误、重复、结巴留给 `口播稿精修`；这条 skill 不动音频，包装盖在原时间轴上。
2. **特效表格先出**。跑 `plan` 出表格 → 改文案 → 用户点头 → 才 `run --yes` 渲染。没有确认的表格不渲染。
3. **全屏 B-roll ≤ 45%**。整屏盖住人物会打断"人"的连接，超了就降级成花字卡。`plan` 会自动控，手改时自己守住。
4. **一分钟 4-6 个节拍**，节拍之间至少隔 ±1.2 秒；宁可少，不要糊满屏。
5. **上屏文字不是口播原文**。花字 4-8 字、标题 ≤14 字、列表 ≤4 条、每条 ≤12 字。整句照搬 = 没做后期。
6. **成片规格**：30fps、响度 -16 LUFS、横屏 1920×1080、竖屏 1080×1920（满宽 + 上下背景板）。命名 `<作品名>_横屏B站版.mp4` / `<作品名>_竖屏版.mp4`。
7. **交付进作品一级目录**；过程文件（asr.json / beats.json / scenes/ / 特效表格.md）进 `05_过程素材/08_视频预览与小样/ai-broll/`，别散在根目录。
8. 竖屏用 `board`（满宽+背景板）默认；只有明确要"裁切构图"才 `--vertical crop`。
9. **原片已有字幕、又要整屏盖住时**用 `--captions fill`：只在整屏 B-roll 的时间段补字幕，其它时候交给原片自己的字幕，不叠两层。补出来的字幕是 ASR 原文，交付前要校对。
10. **花字位置自动避让**：`pos` 写 `auto`（自动规划默认就是 auto）时，`run` 会取这一秒的画面算各区域"乱不乱"，把花字放到最干净的那块（右上有人脸摄像头就不会往右上放）。手写 `pos` 会保留你的选择，`--auto-pos` 可以强制全部重算。
11. **字幕默认自动判断**：`--captions auto` 会先用 tesseract 检查原片底部有没有烧死字幕，有就不叠（避免双层字幕），没有才加。强制开关用 `--captions on|off`。

## 六步流程

### 0. 定位

```bash
cd ~/Desktop/Jacob-自媒体
# 原片一般在作品目录，或 05_过程素材/08_视频预览与小样/
# 没有作品目录先跑 jacob-start 建
```

### 1. 转写（本地、带词级时间戳）

```bash
cd skills/ai-broll
python3 scripts/ai_broll.py plan --video "<原片>.mp4" --work "<作品>/05_过程素材/08_视频预览与小样/ai-broll" --style whiteboard
```

第一次会下模型（约 1.5G，缓存进 `_公共/工具/ai-broll/.cache/hf`，已 gitignore）。国内网络先 `export HF_ENDPOINT=https://hf-mirror.com`。

产出：`asr.json`（词级时间戳）、`beats.json`（分镜草稿）、`特效表格.md`。

### 2. 读稿 + 挑零件 + 写分镜（这步决定成片质量）

先从库里挑零件和整套方案，别每次从零想：

```bash
# 逐句判定：这句配不配画面、配哪张方案卡
python3 scripts/kb.py match "我们会推荐三个方案，第一个是 markdown" --visual pip
python3 scripts/kb.py card P03                  # 一张卡的完整字段
python3 scripts/kb.py positions                 # 故事七站

# 挑零件 / 看风格
python3 scripts/library.py list
python3 scripts/library.py suggest "这段在讲三个方案，哪个更轻"
python3 scripts/library.py show compare
```

库的位置：`~/Desktop/Jacob-自媒体/_公共/B-roll设计库/`
（文档 00-05 + 预览图 + `index.json`；`library.py` 只是它的查询入口）

规则只能给"时间点 + 类型"，文案要人来写。打开 `asr.json` 的 segments 通读一遍，然后手改 `beats.json`：

- **挑节拍**：一句一个信息点才配画面；过渡句、口头语、重复说的不配。
- **选类型**：见下面「9 种画面」；解释性长句才用整屏，短句上花字。
- **写文案**：花字写关键词（"保留主镜头"），不写句子；整屏图解的标题是结论（"后期从 3 天压到 20 分钟"）。
- **对齐**：`start/end` 用原片时间；宁可晚 0.2 秒进、早 0.3 秒出，别压到下一句。

### 3. 确认

把 `特效表格.md` 打给用户看（表格 + 全屏占比）。用户说"行/可以/推进"才继续。

### 4. 渲染 + 合成

```bash
python3 scripts/ai_broll.py run \
  --video "<原片>.mp4" \
  --work "<work目录>" \
  --style whiteboard \
  --name "<作品名>" \
  --out "<作品目录>" \
  --captions auto \
  --yes
```

出两条 MP4。渲染按场景并行（`--jobs 4`），80 秒素材约 2-4 分钟；5 分钟素材约 8-12 分钟。

### 5. 自检（必做，别只看渲染日志）

```bash
# 抽 5 帧看：每个全屏节拍的中点、每个花字节拍的中点、片头片尾
ffmpeg -y -ss <t> -i "<成片>" -frames:v 1 /tmp/qc_<t>.png
```

按 `references/qc.md` 逐条过：字有没有压到人物脸、花字有没有出安全边距、全屏段字幕还看不看得清、竖屏上下板对不对齐、响度是不是 -16。

### 6. 交回 jacob-publish

成片进作品根目录，走 `jacob-publish` 出标题正文标签 + 改名已发布。

## B-roll 设计库（先查库，再动笔）

`_公共/B-roll设计库/` 是这次真片跑出来沉淀的资产，写分镜前先翻：

| 文档 | 内容 | 什么时候看 |
|---|---|---|
| `00-索引.md` | 零件速查 + 五段式结构 | 第一次用 |
| `01-画面类型.md` | 9 种零件：构成/字段/时长/避坑 | 定"这句配什么" |
| `02-文案句式.md` | 7 种上屏句式 + 填空模板 | 填文案 |
| `03-风格包.md` | 4 套皮 + 怎么和片子调性搭 | 定皮肤 |
| `04-节奏与排布.md` | 真片数据 + 3 套整套方案（总览/对比/清单） | 从零排一条 |
| `05-案例-OPC工作台.md` | 21 个节拍原样可抄 | 找参考实例 |
| `10-触发规则.md` | 配不配画面、配哪一类（含 5 种"不配"） | 逐句过稿 |
| `11-画面条件.md` | 源画面类型 → 能放哪、能放多大 | 定位置 |
| `12-叙事位置.md` | 故事七站，每站配什么 | 排故事线 |
| `20-方案卡.md` | 12 张卡 P01-P12：触发/版式/文案/反例 | 落方案 |
| `30-决策矩阵.md` | 文字 × 画面 × 故事位置 → 出哪张卡 | 拿不准时查 |

查询：`python3 scripts/library.py list | show <id> | search <kw> | suggest "<一句话>" | patterns`
决策检索：`python3 scripts/kb.py match "<台词>" --visual pip | card P03 | positions | matrix`

## 9 种画面

| type | 盖不盖人 | 什么时候用 | 必填 |
|---|---|---|---|
| `keyword_card` | 不盖 | 关键词、结论词、名词解释（最常用） | `text`，`pos`，`style` |
| `term_card` | 不盖 | 术语/概念的悬浮卡（A-roll、B-roll 这类） | `label`，`head`，`rows` |
| `number_badge` | 不盖 | 单个数字/倍数强调 | `number`，`label` |
| `step_diagram` | 盖 | 流程、步骤、做法分几步 | `title`，`steps` |
| `compare` | 盖 | 新旧对比、两种做法 | `title`，`left`，`right` |
| `list_board` | 盖 | 清单、几种类型、几个方案 | `title`，`items` |
| `timeline` | 盖 | 讲轨道、时间顺序、剪辑结构 | `title`，`tracks` |
| `big_number` | 盖 | 一个数字就是一句话（2-3 天、10 倍） | `number`，`label`，`sub` |
| `quote_board` | 盖 | 金句、反问、要停一秒让观众读的句子 | `text`，`sub` |

字段细节和文案写法：`references/effect-library.md`。

## beats.json 长这样

```json
{
 "style": "whiteboard",
 "total": 80.0,
 "beats": [
  {"id":"b01","start":8.9,"end":12.4,"type":"keyword_card",
   "spec":{"type":"keyword_card","text":"选题库","pos":"top-right","style":"underline","sfx":"pop","source":"第二点是我们的选题的储存"}},
  {"id":"b02","start":29.9,"end":34.6,"type":"step_diagram",
   "spec":{"type":"step_diagram","title":"三种选题来源","tag":"步骤","sfx":"whoosh",
           "steps":[{"label":"平台热点","desc":"小红书、X"},{"label":"自身共性问题","desc":"解决了就分享"},{"label":"选题库","desc":"持续积累"}]}}
 ]
}
```

- `start/end` 是**原片时间**（秒），不剪不加。
- `spec.source` 只做证据留痕，不上屏。
- 叠加类（花字/术语卡/数字）背景透明；整屏类自动铺满 16:9。

## 风格包

`stylepacks/` 里是"换一层皮"的 JSON：颜色、字体、圆角、阴影、动效、字幕样式、竖屏背景板。

| 包 | 观感 | 适合 |
|---|---|---|
| `whiteboard` | 米黄纸 + 橙红重点 + 网格 | 教程、方法论（默认） |
| `flythrough` | 深色 + 紫/青，卡片浮起来 | 产品、AI 工具、演示 |
| `bento` | 奶油底 + 绿橙、大圆角 | 生活方式、轻松口播 |
| `lilac` | 淡紫底 + 紫/橙、白卡 | 和紫蓝色调的成片（B 站讲解稿）同屏不打架 |

```bash
python3 scripts/ai_broll.py packs
```

改皮不改模板：`references/style-packs.md`。要新风格就复制一个 JSON 改颜色和圆角，名字进 `packs`。

## 常见情况

- **没有 mlx_whisper**：`pipx install mlx-whisper`；或手动给 `--transcript <asr.json>` 复用别人的转写。
- **模型下不动**：`export HF_ENDPOINT=https://hf-mirror.com` 后重跑；缓存留在 work 目录，下次不重下。
- **花字压脸**：调 `spec.pos`（`top-left/top-right/mid-left/mid-right/bottom-*`），或把 `style` 换成 `highlight` 让底色帮读者定位。
- **全屏段太长**：`end` 往前收到 4-6 秒；超过 8 秒的整屏会让人忘记原片还有个人。
- **字幕看不清**：`whiteboard` 的全屏底是浅色，字幕白字黑边够用；深色包把 `caption.bg` 打开。
- **渲染报错**：先看 `work/scenes/<id>/` 有没有 PNG；没有就是模板抛错，跑单场景定位：
  `python3 -c "from engine import templates; ..."`（见 `tests/render_one.py`）。

## 和其他 skill 的边界

- 剪口误 / 去重 / 调语速：`口播稿精修`
- 封面：`jacob-cover`；发布：`jacob-publish`；开工收料：`jacob-start`
- 要"整屏动画电影感"、风格库 99 种：那是 lemo-opuscar 的路子（Claude + 代码逐帧 + 30-60 分钟），这条 skill 走的是快出片。
