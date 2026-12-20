# Context Vocabulary · 字幕校正词库

版本：v1 · 2026-12-13
用途：口播转写后的专有名词/术语比对与校正；也可作为支持热词/提示词的 ASR 上下文。
范围：通用词（跨项目稳定）+ 项目词（当前片子）。每次剪辑前后读写同一份，自进化。

---

## 0. 使用协议（每次字幕校正必走）

### 校正前
1. 读本词库 + 当前项目 brief/大纲。
2. 用“标准写法 / 常见误写”两张表扫一遍转写稿，标出命中项。
3. 对每个命中项核对：音频实际发音、画面文字、官方拼写、用户确认。
4. 只改字幕显示，不改音频；专名不确定时保留 ASR 原文并标 `待确认`。

### 校正后
1. 新增词、误写、语境、来源、置信度追加到对应表。
2. 合并重复项；同一词只保留一条标准写法。
3. 更新 `last_seen` 和版本号；不删除旧词，标 `deprecated` 并写原因。
4. 跨 2 个以上项目出现、或属于稳定品牌/产品/人名 → 提升到“通用词”。
5. 只属于当前片子的人名/事件/项目术语 → 留在“项目词”，不污染通用表。
6. 用 `edit_asset` 更新同一份词库资产，带 `expectedRevision`，避免覆盖别人改动。

### 置信度
- `confirmed`：官方拼写、画面文字、用户明确确认
- `likely`：上下文/发音高度吻合，但无官方来源
- `unconfirmed`：不确定，保留原文，交付前问用户

### 冲突
- 标准写法优先于 ASR；但“疑罪从无”，没有证据不要硬改。
- 同一人名/品牌出现两种写法时，以官方/本人/用户确认的为准，另一种记入“常见误写”。

---

## 1. 通用词（跨项目稳定）

### 1.1 软件 / 平台

| 标准写法 | 常见误写 / ASR | 语境 | 置信度 |
|---|---|---|---|
| ChatCut | ChatCAT、Chatcat、Chat Cut | AI 剪辑工作台 | confirmed |
| Harness | Harness、harness | Agent 工作流框架 | confirmed |
| 飞书 | 飞书、Feishu | 协作平台 | confirmed |
| 飞书多维表格 | 飞书多维表、飞书表格 | 表格/轻数据库 | confirmed |
| 微信 | 微信、WeChat | 私域/社群 | confirmed |
| Telegram | Telegram、电报 | 社群/频道 | confirmed |
| 小红书 | 小红书、RedNote、RED | 内容种草平台 | confirmed |
| RedNote | RedNote、Red Note | 小红书英文名 | confirmed |
| YouTube | YouTube、Youtube | 长视频平台 | confirmed |
| X | X、Twitter | 社交平台 | confirmed |
| Obsidian | Obsidian、obsidian | 本地 Markdown 笔记 | confirmed |
| Markdown | Markdown、mark down | 轻量标记语言 | confirmed |
| MCN | mcn、MCN | 多频道网络机构 | confirmed |
| AIGC | AIGC、AIGC | AI 生成内容 | confirmed |

### 1.2 框架 / 术语

| 标准写法 | 常见误写 / ASR | 语境 | 置信度 |
|---|---|---|---|
| PEEL 模型 | PO 模型、PEEL | Point / Evidence / Explanation / Link | confirmed |
| Point | point | PEEL 第一段：观点 | confirmed |
| Evidence | evidence | PEEL 第二段：证据 | confirmed |
| Explanation | explanation | PEEL 第三段：解释 | confirmed |
| Link | link | PEEL 第四段：链接/建联 | confirmed |
| one person company | OnePerson Company、one-person company | 一人公司 | confirmed |
| B端 / C端 | B 端、C 端、b端、c端 | 业务类型 | confirmed |
| 自媒体工作台 | 自媒体工作台 | 产品概念 | confirmed |
| 私域 / 公域 | 私域、公域 | 流量/社群 | likely |
| 完播率 | 完播率 | 指标 | confirmed |
| 点击率 | 点击率 | 指标 | confirmed |
| 互动率 | 互动率 | 指标 | confirmed |
| 流量来源 | 流量来源 | 指标 | confirmed |
| 气口 | 气口 | 剪辑术语 | confirmed |
| 景别 | 景别 | 拍摄术语 | confirmed |
| 全景 / 中景 / 特写 | 全景、中景、特写 | 景别 | confirmed |
| 提词器 | 提词器 | 拍摄工具 | confirmed |
| 违禁词 / 敏感词 / 违规引流 | 违禁词、敏感词、违规引流 | 平台规则 | confirmed |

---

## 2. 项目词（只属于当前片子）

| 标准写法 | 常见误写 / ASR | 语境 | 置信度 |
|---|---|---|---|
| 梁杰财 | 梁杰才、梁杰财、华人主持 | 华人厨师，纽约地铁事件 | confirmed |
| 马斯克 | 马斯克 | 捐款人 | confirmed |
| 黄仁勋 | 黄仁勋 | 捐款人 | confirmed |
| 纽约 | 纽约 | 事件地点 | confirmed |
| 选题储存 | 选题的储存 | 章节名 | confirmed |
| 选题筛选 | 选题的筛选 | 章节名 | confirmed |
| 脚本审核 | 脚本审核 | 章节名 | confirmed |
| 拍摄三要素 | 拍摄三要素 | 章节名 | confirmed |
| 成品三块 | 成品三块 | 章节名 | confirmed |
| 复盘指标 | 复盘指标 | 章节名 | confirmed |

---

## 3. 易错清单（优先扫）

- 人名同音/近音：梁杰财 / 梁杰才；马斯克 / 马思克；黄仁勋 / 黄仁动
- 产品名大小写：ChatCut 不是 ChatCAT；YouTube 不是 Youtube；Telegram 不是 telegram
- 框架名：PEEL 不是 PO；Point / Evidence / Explanation / Link 拼写
- 平台名：小红书 / RedNote / RED 不要混写；X 不要写成 Twitter（除非语境需要）
- 术语：气口、景别、提词器、完播率、违禁词
- 数字/年份/金额：ASR 常把“10 次”听成“十次”，按字幕风格统一

---

## 4. 进化日志

| 日期 | 项目 | 新增/修正 | 来源 | 置信度 |
|---|---|---|---|---|
| 2026-12-13 | 本片 | 梁杰财（原“梁杰才/华人主持”） | 新闻确认 + 用户 | confirmed |
| 2026-12-13 | 本片 | ChatCut（原“ChatCAT”） | 产品名 | confirmed |
| 2026-12-13 | 本片 | PEEL 模型（原“PO 模型”） | 口播/字幕 | confirmed |
| 2026-12-13 | 本片 | MCN / AIGC / RedNote | 口播 | confirmed |

---

## 5. 维护备注

- 每次校正后 bump 版本：v1 → v1.1 → v1.2；大改升 v2。
- 通用词和项目词分表，避免把某条片子的人名/事件带进无关项目。
- 词库是“校正参考”，不是“强制替换表”；没有证据的改动一律标 `unconfirmed`。
- 如果 ASR 支持热词/提示词，把“标准写法”列作为上下文注入；不支持时只用于转写后比对。
