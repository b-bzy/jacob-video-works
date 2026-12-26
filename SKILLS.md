# Jacob 视频制作工具

7 个技能分别在独立仓库维护。作品库用 Git 子模块记录已经验证过的提交。点击源码名称查看开发版本，点击最后一列查看本次固定的版本。部分仓库需要单独的访问权限。

| 环节 | 源码 | 用途 | 作品库版本 |
| --- | --- | --- | --- |
| 剪辑 | [jacob-cut](https://github.com/b-bzy/jacob-cut) | 口播、录屏、分镜、字幕和三画幅交付 | [查看固定版本](skills/jacob-cut) |
| 开头 | [jacob-head](https://github.com/b-bzy/jacob-head) | 锁场变焦、锚点和运动曲线测量 | [查看固定版本](skills/jacob-head) |
| 版式 | [jacob-layout](https://github.com/b-bzy/jacob-layout) | 三画幅语义构图、人物窗口和安全区 | [查看固定版本](skills/jacob-layout) |
| 封面 | [jacob-cover](https://github.com/b-bzy/jacob-cover) | 制作三画幅封面、识别品牌和管理风格 | [查看固定版本](skills/jacob-cover) |
| 白板 | [jacob-excalidraw](https://github.com/b-bzy/jacob-excalidraw) | 制作可编辑的手绘白板 | [查看固定版本](skills/jacob-excalidraw) |
| 图文 | [jacob-convert](https://github.com/b-bzy/jacob-convert) | 将视频和素材转换为图文卡片 | [查看固定版本](skills/jacob-convert) |
| 发布 | [jacob-publish](https://github.com/b-bzy/jacob-publish) | 建项、首帧、材料归位和按授权备份 | [查看固定版本](skills/jacob-publish) |

[三阶段联动说明](skills/Jacob风格库/jacob-pipeline/SKILL.md) · [早期技能归档](https://github.com/b-bzy/jacob-video-works/tree/archive/before-organization-20261220/skills)

## 候选剪辑系统

完整剪辑系统包括 Cut、随包的 6 个子技能，以及同级的 Layout、Head、Cover 和 Publish。共 11 个入口，分别来自 5 个仓库。作品库另外两个独立仓库提供可选的白板和图文工具。内部子技能无需再次安装。

需要完整制作时，先由 Publish 建项或复用本期作品，Cut 负责剪辑，Cover 定稿后由 Publish 整理本地交付。候选版 [只读交接](skills/jacob-cut/references/25-delivery.md) 可检查版本、标题、三张封面与三版母版。外部备份、上传和发布分别授权。仅剪辑时不要求装齐交付工具。

在此分支使用下方第一条安装命令固定子模块。不要切换到各仓库 main 或运行自动更新来复现候选版。

## 在新电脑安装

先配置有读取权限的 GitHub SSH 账号。在新克隆的作品库根目录执行以下命令。只复现固定版本时执行第一行即可。长期维护时再切到各自的 main 分支。

```sh
git submodule update --init --recursive
git submodule foreach 'git switch main'
```

全局入口直接链接到仓库目录。已存在的同名目录留在原处，先比较和备份再迁移。

```sh
mkdir -p "$HOME/.agents/skills"
for skill in "$PWD"/skills/jacob-*; do
    dest="$HOME/.agents/skills/${skill##*/}"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
        echo "已有入口，保留 $dest"
    else
        ln -s "$skill" "$dest"
    fi
done
```

## 日常更新

从作品库根目录执行。第一行只检查，第二行仅快进干净、未分叉且来源匹配的 main 分支。工作目录有改动时先检查。Cut、Cover、Publish 仍在调用时单独检查自身。更新工具不提交、不推送。

```sh
python3 skills/jacob-cut/scripts/update_skill.py --workspace skills --check
python3 skills/jacob-cut/scripts/update_skill.py --workspace skills
git diff --submodule=short -- skills
git submodule status
```

子模块状态的加号表示本机与作品库固定的版本不同，减号表示未初始化。先在独立仓库验证、提交并推送改动，确认其他电脑也能获取对应提交，再记录作品库指针。只暂存已核对的子模块路径。以剪辑为例，若剪辑未更新则无需提交。

```sh
git -C skills/jacob-cut status -sb
git add -- skills/jacob-cut
git diff --cached --submodule=short -- skills/jacob-cut
git commit --only -m "更新 Jacob 剪辑版本" -- skills/jacob-cut
git push origin main
```

## 本地验证

```sh
for skill in layout cover publish; do
    python3 -B -m unittest discover -s "skills/jacob-$skill/tests" || exit 1
done
```

保留本地的运行配置、缓存、素材原图与参考视频。发布作品和更新技能使用不同的流程。正式备份作品前，按 Publish 的规则核对目标仓库、范围和授权。
