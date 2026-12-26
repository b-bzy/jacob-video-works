---
name: jacob-pipeline
description: 当用户明确委托 Jacob 剪辑、封面和发布材料联动时，衔接三个阶段的本地交付。单项请求由对应技能处理。
---

# Jacob 三阶段联动

仅在用户明确委托多阶段制作时启用。以本文件所在真实目录的上两级作为技能根目录。只要求初案、样片或过稿时，按指定阶段停下。安装本配置不会启动任何任务。

1. **建项与收料**。沿用现有作品。新建时在作品库根目录运行 [Publish](../../jacob-publish/SKILL.md) 的 `python3 skills/jacob-publish/scripts/jacob_publish.py --new "作品名" --root .`，建立 `日期|制作中-作品名/过程文件/`。记录本期稿件、片源、标题、平台和交付画幅。已建项目不重复创建。
2. **剪辑**。按 [Cut](../../jacob-cut/SKILL.md) 处理时间轴、字幕与分镜。使用工作区实际可用、符合本期要求的 ChatCut 预设，缺少专用预设时按 Cut 的基础流程执行。画面允许时按 [Head](../../jacob-head/SKILL.md) 处理开头，白板使用 [Excalidraw](../../jacob-excalidraw/SKILL.md)，竖版按 [Layout](../../jacob-layout/SKILL.md) 单独布局。记录审核人和验收结果，不能将自动检查写成用户确认。
3. **封面**。按 [Cover](../../jacob-cover/SKILL.md) 核对标题、品牌和原片证据。联动时将 `video` 设为同一可读原片路径，使用 `style=random` 按原片内容复用同款。用户指定的风格优先。独立制作沿用 `auto`。标题未定稿时保留草稿标识。
4. **只读交接**。完整三版走 [Cut 的封面与交付说明](../../jacob-cut/references/25-delivery.md)。按本期工程目录运行交接检查，确认原片、三版已复核母版、标题与三张正式 PNG 对应。缺项只记录，预览和审看小样不能当作定稿。已有老工程遵守原版本锁。
5. **交付**。由 [Publish](../../jacob-publish/SKILL.md) 在标题和封面确定后处理首帧、命名和平台映射。核对 16:9、9:16、3:4 视频与 16:9、4:3、3:4 定稿封面。只做本地交付用 `--local-only`，只更新清单用 `--manifest-only`。备份到外部、发布到平台、登记已发布分别按用户授权执行。
6. **图文**。用户另有图文需求时，从已选素材进入 [Convert](../../jacob-convert/SKILL.md)。
