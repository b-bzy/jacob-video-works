# Context Vocabulary 模板与协议

用途：给字幕/ASR 校正提供可比的专有名词与术语表；每次剪辑前后读写，自进化。
结构：**通用词**（跨项目稳定）+ **项目词**（只属于当前片子）。

## 使用协议

### 校正前

1. 读本模板 + 当前项目自己的词库资产（如果存在）。
2. 用“标准写法 / 常见误写”扫转写稿，标出命中项。
3. 核对音频发音、画面文字、官方拼写、用户确认。
4. 只改字幕显示，不改音频；不确定的保留原文并标 `unconfirmed`。

### 校正后

1. 新词、误写、语境、来源、置信度追加到对应表。
2. 合并重复项；同一词只保留一条标准写法。
3. 更新版本；不删除旧词，标 `deprecated` 并写原因。
4. 跨 2 个以上项目出现，或属于稳定品牌/产品/人名 → 提升“通用词”。
5. 只属于当前片子的人名/事件/项目术语 → 留“项目词”。
6. 用 `edit_asset` 更新同一份词库资产，带 `expectedRevision`。

### 置信度

- `confirmed`：官方拼写、画面文字、用户明确确认
- `likely`：上下文/发音高度吻合，但无官方来源
- `unconfirmed`：不确定，保留原文，交付前问用户

## 通用词（可跨项目复用）

| 标准写法 | 常见误写 / ASR | 语境 | 置信度 |
|---|---|---|---|
| ChatCut | ChatCAT、Chatcat、Chat Cut | AI 剪辑工作台 | confirmed |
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
| AIGC | AIGC | AI 生成内容 | confirmed |
| PEEL 模型 | PO 模型、PEEL | Point / Evidence / Explanation / Link | confirmed |
| one person company | OnePerson Company、one-person company | 一人公司 | confirmed |
| B端 / C端 | B 端、C 端、b端、c端 | 业务类型 | confirmed |
| 完播率 / 点击率 / 互动率 | 完播率、点击率、互动率 | 指标 | confirmed |
| 气口 | 气口 | 剪辑术语 | confirmed |
| 景别 / 全景 / 中景 / 特写 | 景别、全景、中景、特写 | 拍摄术语 | confirmed |
| 提词器 | 提词器 | 拍摄工具 | confirmed |
| 违禁词 / 敏感词 / 违规引流 | 违禁词、敏感词、违规引流 | 平台规则 | confirmed |

## 项目词（每次新建/更新）

| 标准写法 | 常见误写 / ASR | 语境 | 置信度 |
|---|---|---|---|
| （当前项目人名/产品/章节名） |  |  |  |

## 易错清单

- 人名同音/近音
- 产品名大小写
- 框架名拼写
- 平台中英文名混写
- 数字/年份/金额
- 行业术语（气口、景别、提词器、完播率、违禁词）

## 进化日志

| 日期 | 项目 | 新增/修正 | 来源 | 置信度 |
|---|---|---|---|---|
|  |  |  |  |  |
