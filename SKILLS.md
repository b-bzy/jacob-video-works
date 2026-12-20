# Jacob 视频制作 Skill

每个 Skill 在各自的 GitHub 仓库维护。此处集中提供入口，`skills/` 用 Git 子模块固定使用版本，更新时从对应仓库同步。点击下方源码入口可以直接进入对应仓库。

| 制作环节 | Skill 与源码入口 | 用途 | 本仓库入口 |
| --- | --- | --- | --- |
| 开工 | [jacob-start](https://github.com/b-bzy/jacob-start) | 建立作品目录，收集来料，维护素材索引 | [进入目录](skills/jacob-start) |
| 剪辑 | [jacob-cut](https://github.com/b-bzy/jacob-cut) | 口播剪辑、音频、字幕、B-roll、白板和成片验收 | [进入目录](skills/jacob-cut) |
| 封面 | [jacob-cover](https://github.com/b-bzy/jacob-cover) | 制作三画幅封面，管理风格、标题和关系图 | [进入目录](skills/jacob-cover) |
| 白板 | [jacob-excalidraw](https://github.com/b-bzy/jacob-excalidraw) | 将文字或草图整理成可编辑的手绘白板 | [进入目录](skills/jacob-excalidraw) |
| 图文 | [jacob-convert](https://github.com/b-bzy/jacob-convert) | 从视频和素材中生成图文卡片 | [进入目录](skills/jacob-convert) |
| 发布 | [jacob-publish](https://github.com/b-bzy/jacob-publish) | 整理发布包、标题正文标签、作品状态和 GitHub 备份 | [进入目录](skills/jacob-publish) |

## 同步方法

在独立 Skill 仓库修改、验证并提交后，再更新本仓库的对应版本。

首次下载全部 Skill，在本仓库根目录运行。

```sh
git submodule update --init --recursive
```

从独立仓库更新某个 Skill，再提交版本记录。

```sh
git submodule update --init --remote skills/jacob-cut
git add skills/jacob-cut
git commit -m "更新 jacob-cut"
```

## 旧版本与历史参考

旧的 `ai-broll`、`oil-cover`、`oil-cover-sensenova`、`xhs-check`、`小红书防封` 和三项口播 Skill 不再列入当前维护入口。已有作品中的评测、截图、稿件和制作记录继续随作品保存。历史 Skill 副本保留在 [整理前的归档分支](https://github.com/b-bzy/jacob-video-works/tree/archive/before-organization-20261220/skills)。旧工具测试与公共素材也可从该分支查阅。

`jacob-cut` 作为独立仓库加入中转目录。白板 Skill 的实际仓库名为 `jacob-excalidraw`。

## 本次同步版本

以下版本来自各独立仓库的默认分支，未混入本机尚未提交的改动。

| Skill | 提交版本 |
| --- | --- |
| jacob-start | [a2bfa21](https://github.com/b-bzy/jacob-start/commit/a2bfa21aa62a50e351ce2fbc4a48d6b4beef461f) |
| jacob-cut | [6a599e0](https://github.com/b-bzy/jacob-cut/commit/6a599e06ca3ffdbe8c17f3cc92b3073c9101696e) |
| jacob-cover | [8afdacd](https://github.com/b-bzy/jacob-cover/commit/8afdacd0bfad03dfc7a38c74f0b0b4ad63e87d49) |
| jacob-excalidraw | [2f7da36](https://github.com/b-bzy/jacob-excalidraw/commit/2f7da365c900d0871c572736a99af541cebd854c) |
| jacob-convert | [6a72b97](https://github.com/b-bzy/jacob-convert/commit/6a72b97da896bc388af8240b1d7ab78e13ffd06c) |
| jacob-publish | [ebfbbf5](https://github.com/b-bzy/jacob-publish/commit/ebfbbf5da2b8f869fb7949577ee85b463cf2464e) |
