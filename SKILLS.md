# Jacob 视频制作 Skill

每个 Skill 在各自的 GitHub 仓库维护。此处集中提供入口，`skills/` 用 Git 子模块固定使用版本，更新时从对应仓库同步。点击下方源码入口可以直接进入对应仓库。

| 制作环节 | Skill 与源码入口 | 用途 | 本仓库入口 |
| --- | --- | --- | --- |
| 剪辑 | [jacob-cut](https://github.com/b-bzy/jacob-cut) | 人像＋看板拆解、完整录屏＋独立线稿，支持三画幅高清导出 | [进入目录](skills/jacob-cut) |
| 封面 | [jacob-cover](https://github.com/b-bzy/jacob-cover) | 制作三画幅封面，管理风格、标题和关系图 | [进入目录](skills/jacob-cover) |
| 白板 | [jacob-excalidraw](https://github.com/b-bzy/jacob-excalidraw) | 将文字或草图整理成可编辑的手绘白板 | [进入目录](skills/jacob-excalidraw) |
| 图文 | [jacob-convert](https://github.com/b-bzy/jacob-convert) | 从视频和素材中生成图文卡片 | [进入目录](skills/jacob-convert) |
| 发布 | [jacob-publish](https://github.com/b-bzy/jacob-publish) | 六平台验收与发布包。GitHub 同步定稿和初始文件，包含原始录屏 | [进入目录](skills/jacob-publish) |

## 同步方法

在独立 Skill 仓库修改、验证并提交后，再更新本仓库的对应版本。

首次下载全部 Skill，在本仓库根目录运行。

```sh
git submodule update --init --recursive
```

在另一台电脑上使用这两个版本。在 Skill Hub 的克隆目录中执行。

```sh
git pull --ff-only
git submodule update --init --recursive -- skills/jacob-cut skills/jacob-publish
```

首次使用发布功能，在该电脑配置自己的 GitHub 作品仓库，并确保 SSH 有写权限。原始录屏放在作品的 `过程文件/05_过程素材/原片/` 顶层，起始稿和原始截图放在 `过程文件/初始文件/`。分镜、试稿、缓存及其他过程文件保存在本地。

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
| jacob-cut | [48cfb77](https://github.com/b-bzy/jacob-cut/commit/48cfb770e67b365d896c94c417187ff7b9bafd27) |
| jacob-cover | [8afdacd](https://github.com/b-bzy/jacob-cover/commit/8afdacd0bfad03dfc7a38c74f0b0b4ad63e87d49) |
| jacob-excalidraw | [2f7da36](https://github.com/b-bzy/jacob-excalidraw/commit/2f7da365c900d0871c572736a99af541cebd854c) |
| jacob-convert | [6a72b97](https://github.com/b-bzy/jacob-convert/commit/6a72b97da896bc388af8240b1d7ab78e13ffd06c) |
| jacob-publish | [fa7015c](https://github.com/b-bzy/jacob-publish/commit/fa7015c637c1a96852b9dc0886fe9cad60d0d60d) |
