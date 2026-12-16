# 小红书防封 · 建档说明

> 2026-12-17 建。这个目录是 **skill 本体**，不是作品夹；素材、成片别往这里堆。

## 目录

| 路径 | 放什么 |
| --- | --- |
| `SKILL.md` | 主文件：frontmatter（name + description 带触发词）+ 硬规则 + 流程 + 常见坑。**格式照 `skills/jacob-publish/SKILL.md`** |
| `aliases.json` | 触发别名，格式同 jacob-publish |
| `references/` | 蒸馏后的规则与词库，给 agent 读；一份文件管一件事 |
| `scripts/` | 能跑的检查器；默认只读，写操作要显式 `--apply` |
| `素材/收件/` | **原始素材收件箱**：截图、PDF、竞品 skill、别人给的词表，先丢这里，蒸馏后再进 `references/` |

## 格式要求（照 jacob-publish）

1. **frontmatter** 只有 `name` 和 `description` 两项；description 必须写清「什么时候用 / 什么时候不用 / 触发词」——这是它能不能被自动触发的关键。
2. **正文顺序**：一句话定位 → 管什么/不管什么 → 硬规则 → 分节流程 → 命令 → 常见坑。
3. **references/** 一份文件一个主题，文件名中文、能一眼认；正文里用相对路径引用。
4. **scripts/** 默认只体检不动文件；改动前先把方案打出来。
5. 写完装一份到 `~/.agents/skills/`，否则新窗口的 skill 目录里看不到。

## 和作品夹的边界

- 这个 skill 自己做出来的东西（体检结论、改写稿）是**过程材料**，放进对应作品的 `05_过程素材/`。
- 视频成片放进作品夹一级目录，走 `jacob-publish`，不进 `skills/`。

## 建档进度

- [x] 目录、SKILL.md 骨架、aliases.json、references/ 和 scripts/ 占位
- [ ] 词库与平台规则
- [ ] 检查脚本
- [ ] 真实笔记跑通一遍
- [ ] 装到 `~/.agents/skills/` 并在 `00_目录说明.md` 登记
