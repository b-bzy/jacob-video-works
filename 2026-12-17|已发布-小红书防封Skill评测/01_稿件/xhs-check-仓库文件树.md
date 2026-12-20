# xhs-check 仓库文件树与各文件作用

> 来源 https://github.com/oil-oil/xhs-check（v0.11.0）
> 本地两份：`skills/xhs-check/`（源）与 `~/.agents/skills/xhs-check/`（Agent 目录）
> 统计：**23 个文件 · 7,227 行 · 346 KB**。原仓库 21 个文件，多出的 2 个是本机补丁（`ocr_tesseract.py`、`local-ocr-fallback.md`）。

## 文件树

```
xhs-check/
│
├─ SKILL.md                            147 行 · 16.8 KB
├─ README.md                           104 行 ·  8.8 KB
├─ LICENSE                              21 行 ·  1.1 KB
├─ .gitignore                            4 行 ·   39 B
│
├─ rules/
│   └─ rules.json                    1,314 行 · 44.8 KB
│
├─ scripts/
│   ├─ preflight_check.py              355 行 · 21.5 KB
│   ├─ opc_core.py                   1,288 行 · 58.5 KB
│   ├─ record_outcome.py               824 行 · 46.4 KB
│   ├─ diagnose_throttle.py            180 行 ·  9.7 KB
│   ├─ setup.py                        142 行 ·  6.7 KB
│   ├─ desktop_edges.py                 92 行 ·  3.8 KB
│   ├─ vision_ocr.swift                 35 行 ·  1.9 KB
│   ├─ ocr_tesseract.py                 80 行 ·  4.1 KB   ← 本机补丁
│
├─ references/
│   ├─ principles.md                    26 行 ·  3.3 KB
│   ├─ semantic-review-rubric.md        53 行 ·  6.1 KB
│   ├─ report-template.md               19 行 ·  1.2 KB
│   ├─ preflight-result.schema.json    497 行 · 10.6 KB
│   ├─ publication-event.schema.json   637 行 · 14.2 KB
│   └─ local-ocr-fallback.md            48 行 ·  2.0 KB   ← 本机补丁
│
├─ tests/
│   ├─ test_preflight.py             1,142 行 · 70.4 KB
│   └─ test_diagnose.py                127 行 ·  6.7 KB
│
└─ assets/
    └─ readme/
        ├─ hero.svg                     48 行 ·  3.9 KB
        └─ workflow.svg                 44 行 ·  3.5 KB
```

按体量看：**脚本 3,996 行 · 规则 1,314 行 · 测试 1,269 行 · 文档/参考 648 行**。接近一半的代码在测试里，规则是纯数据。

## 每个文件干什么

### 入口（2 个）

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | Agent 读的说明书：数据放哪、首次配置问哪 3 个问题、发前取证必须传 `--video`、发后限流诊断口径、报告怎么写。规则细节都指向 `references/`，不塞进正文。 |
| `README.md` | 给人看的介绍：为什么"反过度敏感"、商单/硬拉新边界、快速开始、低播排查、退出码含义。 |

### 规则包（1 个，但是核心）

| 文件 | 作用 |
| --- | --- |
| `rules/rules.json` | **28 条规则全在这里，代码里没有硬编码规则**。每条带 `layer`（hard_block 4 / high_risk_empirical 2 / context_warn 12 / hypothesis 4 / falsified_whitelist 6）、`scope`（title/desc/tags/subtitle/ocr/cover）、`detector`（regex / signal_combo / opening / screen_product…）、`thresholds`、`evidence_level`（平台明文 / 平台审核回执 / 作者单账号观察 / 待验证假设 / 内部约定）、`counterexamples`（反例）、`action_hint`。另有 `throttle_diagnosis` 阈值段（观察 2h、疑似 6h、10% / 50% 分界、最少 3 样本）。 |

### 引擎（7 个）

| 文件 | 作用 |
| --- | --- |
| `scripts/preflight_check.py` | CLI 主入口 `发前预检`。装配参数 → 读字幕/OCR/封面 → 跑规则 → 输出 md/json（PASS/WARN/BLOCK + 退出码 0/10/20）。`--ocr-json`/`--cover-json` 是外部 OCR 的回灌口。 |
| `scripts/opc_core.py` | 引擎本体 1,288 行：字幕解析、抽帧与 OCR、封面 OCR、规则匹配（含跨通道同窗组合）、持久文本检测（常驻 UI/章节条）、同源测量、报告数据结构。所有"怎么判"的算法都在这。 |
| `scripts/record_outcome.py` | 发后回灌：`add` 登记一条发布（审核/分发/内容三轴 + 快照）、`import-snapshot` 从平台数据表批量导入、`recalibrate` 用你的数据校准规则、`propose-rule` 生成脱敏规则提案。 |
| `scripts/diagnose_throttle.py` | 限流诊断：给播放数 + 发布时长，对比同账号历史（中位数优先，也报均值），输出"继续观察 / 高度疑似静默限流"，可联动 `--video --srt` 复查成片。只读，不登记、不删稿。 |
| `scripts/setup.py` | 首次配置：`doctor` 报本机能做哪些检查；`init` 建 `profile.json`（平台、自家品牌/域名、禁止外链平台、基线字幕目录），支持 `--dry-run` 预览。 |
| `scripts/desktop_edges.py` | 画面边缘的固定位置色块采样，提示"疑似常驻 Dock / 任务栏图标"；识别不了具体 App，只做复核提示（WARN）。 |
| `scripts/vision_ocr.swift` | macOS Apple Vision OCR，35 行。输入帧清单，输出每帧文字 + 置信度 + 归一化坐标；并发识别、顺序不乱。**本机编不过**（CLT 模块冲突），已用 `ocr_tesseract.py` 替代。 |

### 参考与标尺（5 个）

| 文件 | 作用 |
| --- | --- |
| `references/principles.md` | 方法论与证据强度：不搞玄学敏感词、只看"行动+对象+去向"、审核/分发/内容三轴分开、独立选题少于 3 个就冻结规则变更。 |
| `references/semantic-review-rubric.md` | AI 复核标尺：先盲评再核对；三个判断轴（交易引导 / 无人值守批量分发 / 成绩语境）；置信度只用固定档 85 / 70 / 50 / 40 / 25 / 15%，不插值；商单、硬广、站外拉新的边界。 |
| `references/report-template.md` | 报告骨架：一句话建议 → 按优先级的最少必改项（时间码 + 看到什么 + 为什么 + 最小改法）→ 已排雷清单。 |
| `references/preflight-result.schema.json` | 预检输出 JSON 的结构（verdict / findings / coverage / missing_channels / timings…），497 行，给自动化和回灌用。 |
| `references/publication-event.schema.json` | 发后登记事件的结构（637 行）：审核状态、分发状态、内容表现、快照、同源、封面 SHA… |

### 测试（2 个）

| 文件 | 作用 |
| --- | --- |
| `tests/test_preflight.py` | 1,142 行，逐条验证规则命中/不命中与阈值边界，等于把 `rules.json` 的语义写成可执行断言。 |
| `tests/test_diagnose.py` | 127 行，验证限流诊断的分档、基线换算和边界。 |

### 其它

`assets/readme/hero.svg`、`workflow.svg` 是 README 的两张配图；`LICENSE` MIT；`.gitignore`。

## 这个 skill 的结构是怎么做的

1. **规则 = 数据，引擎 = 代码**。28 条规则、阈值、反例、证据等级全在 `rules.json`，改判断不用改 Python；测试直接对着规则写断言。这是最值得抄的一点。
2. **脚本只取证，判定留给人/AI**。`preflight_check.py` 输出 PASS/WARN/BLOCK 只是"现在材料触发了哪些条件"，`SKILL.md` 明确要求 AI 再按 `semantic-review-rubric.md` 复核、给置信度。
3. **证据分级写进数据**。每条规则标 `evidence_level`：平台明文 / 审核回执 / 作者单账号观察 / 待验证假设 / 内部约定。作者观察类规则校准前封顶 50%，避免把经验包装成平台铁律。
4. **个人数据空间与引擎分离**。`~/.xhs-check/` 存 profile、cases、corpus、calibration、proposals；引擎目录只读。升级 skill 不丢你的数据。
5. **发前 + 发后闭环**。发前 `preflight_check`，发后 `record_outcome`（登记）→ `diagnose_throttle`（诊断）→ `recalibrate`（用你的数据校准规则置信度）。
6. **反过度敏感是设计目标**。白名单（模型名、GitHub/localhost、平台名、自媒体经历）单独成层 `falsified_whitelist`；组合类规则要求两类信号同窗（90 秒内、跨字幕与画面），单词命中不报警。

## 和我们的用法

- 发前：`preflight_check.py --platform xhs --title --desc --tags --srt --ocr-json --cover-json`（本机用 `ocr_tesseract.py` 生成 OCR）。
- 发后：`diagnose_throttle.py --views --elapsed-hours --history-views`，基线从主页数据来。
- 想让规则更准：`setup.py init` 导入 5–10 条历史字幕，再 `record_outcome.py recalibrate`。
