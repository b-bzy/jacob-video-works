# Jacob 视频制作工具

8 个技能分别在独立仓库维护。作品库用 Git 子模块记录已经验证过的提交。点击源码名称查看开发版本，点击最后一列查看本次固定的版本。部分仓库需要单独的访问权限。

| 环节 | 源码 | 用途 | 作品库版本 |
| --- | --- | --- | --- |
| 开工 | [jacob-start](https://github.com/b-bzy/jacob-start) | 创建作品、收料和维护索引，兼容旧目录 | [查看固定版本](skills/jacob-start) |
| 剪辑 | [jacob-cut](https://github.com/b-bzy/jacob-cut) | 口播、录屏、分镜、字幕和三画幅交付 | [查看固定版本](skills/jacob-cut) |
| 开头 | [jacob-head](https://github.com/b-bzy/jacob-head) | 锁场变焦、锚点和运动曲线测量 | [查看固定版本](skills/jacob-head) |
| 版式 | [jacob-layout](https://github.com/b-bzy/jacob-layout) | 抖音 9:16 与小红书 3:4 的双区排版 | [查看固定版本](skills/jacob-layout) |
| 封面 | [jacob-cover](https://github.com/b-bzy/jacob-cover) | 制作三画幅封面、识别品牌和管理风格 | [查看固定版本](skills/jacob-cover) |
| 白板 | [jacob-excalidraw](https://github.com/b-bzy/jacob-excalidraw) | 制作可编辑的手绘白板 | [查看固定版本](skills/jacob-excalidraw) |
| 图文 | [jacob-convert](https://github.com/b-bzy/jacob-convert) | 将视频和素材转换为图文卡片 | [查看固定版本](skills/jacob-convert) |
| 发布 | [jacob-publish](https://github.com/b-bzy/jacob-publish) | 定稿验收、整理发布包和按授权备份 | [查看固定版本](skills/jacob-publish) |

[三阶段联动说明](skills/Jacob风格库/jacob-pipeline/SKILL.md) · [早期技能归档](https://github.com/b-bzy/jacob-video-works/tree/archive/before-organization-20261220/skills)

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
for skill in start layout cover publish; do
    python3 -B -m unittest discover -s "skills/jacob-$skill/tests" || exit 1
done
```

保留本地的运行配置、缓存、素材原图与参考视频。发布作品和更新技能使用不同的流程。正式备份作品前，按 Publish 的规则核对目标仓库、范围和授权。
