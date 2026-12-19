# 风格包与新增风格

风格包 = 一份 JSON，决定"这片长什么样"。模板不变，只换皮。

## 现有三个

| 包 | 背景 | 重点色 | 观感 | 适合 |
|---|---|---|---|---|
| `whiteboard` | `#F3EEE2` 米黄纸 + 网格 | `#E2542B` 橙红 | 白板讲解、方法论 | 教程、拆解、知识类（默认） |
| `flythrough` | `#14161F` 深色 | `#8B7CF6` 紫 + `#3DD3C0` 青 | 卡片浮起、演示感 | 产品、AI 工具、发布 |
| `bento` | `#FAF6EC` 奶油 | `#2E7D5B` 绿 + `#F0A33C` 橙 | 大圆角、轻 | 生活方式、轻松口播 |

```bash
python3 scripts/ai_broll.py packs
```

## 字段

```json
{
  "name": "whiteboard",          // 文件名一致，命令行 --style 用它
  "label": "白板讲解",            // 表格里给人看的名字
  "bg": "#F3EEE2",               // 画面底色
  "ink": "#1D1C1A",              // 正文/标题
  "muted": "#6E675C",            // 次要文字
  "accent": "#E2542B",           // 重点色（数字、下划线、高亮块）
  "accent2": "#1F6F5C",          // 第二重点色（对比、第二组数据）
  "panel": "#FFFDF6",            // 卡片底
  "border": "#1D1C1A",           // 卡片描边
  "grid": "#E2D9C6",             // 网格线；null = 不要网格
  "grid_step": 48,               // 网格间距（px）
  "radius": 16,                  // 卡片圆角
  "shadow": {"color":"#000000","alpha":26,"blur":16,"dy":10},
  "texture": true,               // 纸纹噪点；深色底建议 false
  "texture_strength": 9,
  "font_family": "hiragino",     // hiragino / heiti / arial
  "head_index": 2,               // 标题字重（2 = W6 粗）
  "body_index": 0,               // 正文字重（0 = W3 细）
  "motion": {"in_ms":340,"out_ms":220,"stagger_ms":90},
  "caption": {                    // 字幕样式（ASS 用）
    "color":"#FFFFFF","stroke":"#121110","stroke_width":6,"size":46,
    "y":0.885,"bg":null,"bg_alpha":90,"max_chars":20,"bold_index":2
  },
  "vertical": {"board":"#F3EEE2","grid":"#E2D9C6"}  // 竖屏上下背景板
}
```

## 新增一个

```bash
cp stylepacks/whiteboard.json stylepacks/我的风格.json
# 改 name / label / 颜色 / 圆角 / font_family
python3 scripts/ai_broll.py packs   # 出现了就能用
python3 scripts/ai_broll.py run ... --style 我的风格 --yes
```

三条经验：

1. **别只改色相**：圆角、字重、阴影、字号层次一起调，才有"另一个风格"的感觉。
2. **深色底要改字幕**：白字黑边看不出层次，给 `caption.bg` 一个半透明深色，或加粗描边。
3. **重点色只有一个**：`accent` 用在最关键的那个数字/词上；全都强调 = 没有强调。

## 换风格 = 重渲染，不重排

`beats.json` 是按时间写的，和风格无关。同一份分镜可以出同一时长的多个版本：

```bash
python3 scripts/ai_broll.py run ... --style flythrough --name 作品名_暗色 --out /tmp/试版 --yes
```

对比两个成片再定。渲染一次 2-4 分钟（80 秒素材），别为一个颜色反复全量跑——先 `--end 20` 出 20 秒样片看感觉。
