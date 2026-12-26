# 多平台自动化发布 Skill 开源啦

oil欧呦 · 2026-07-17 · 小红书视频，约 6 分 05 秒

- [小红书原帖](https://xhslink.com/o/3dWVrNUeXFz) · [笔记直达](https://www.xiaohongshu.com/explore/6a5a440f0000000010025fcf)
- [作者同日图文详解及操作截图](https://www.oiloil.org/articles/video-publisher-skill)
- [GitHub 源码](https://github.com/oil-oil/video-publisher-skill) · [内容包格式](https://github.com/oil-oil/video-publisher-skill/blob/main/video-publisher/references/content-package.md) · [实际验收记录](https://github.com/oil-oil/video-publisher-skill/blob/main/video-publisher/references/acceptance-history.md)

## 对 jacob-publish 的参考价值

原帖页面可核对作者、标题和日期。操作流程依据作者同日图文和仓库整理，未逐帧核对视频。

作者演示了小红书、抖音、B 站和视频号同时上传，随后逐个平台填表、验证话题与封面，最后由本人检查并点击发布。仓库还支持 YouTube 草稿。READY 只表示页面已通过检查。

建议从 [Jacob 的上传规格](../skills/jacob-publish/references/平台发布格式.md) 和每期上传清单读取定稿，按实际视频路径分组。小红书和视频号用 3:4，抖音用 9:16，B 站和 YouTube 用 16:9。自定义封面按各平台所需比例分别传入，正文显式写入各平台字段。只在获得发布回执后登记对应平台。

小红书已公告治理 AI 托管代发。建议保留本人审核及提交环节，手动点击也不能保证免于平台风控。[薯管家公告转载](https://www.thepaper.cn/newsDetail_forward_32741496)

## Jacob 接入结果

2026-12-26 已将平台范围确定为抖音、视频号、B 站、YouTube 和 X。小红书只保留本地材料，全程由本人操作。前四个平台通过 Ego Lite 准备草稿，X 使用官方草稿接口。五个平台都由创作者亲自提交。

- [本地治理 PRD](../skills/jacob-publish/references/五平台草稿治理PRD.md) · [GitHub 固定版本](https://github.com/b-bzy/jacob-publish/blob/a5dc4873c47a32313a8af95de595eefeb4d35458/references/五平台草稿治理PRD.md)
- [平台文案示例](../skills/jacob-publish/references/平台文案.example.json) · [按平台查看素材组合](../skills/jacob-publish/references/架构图.html)

本次离线测试通过，未上传真实作品，线上草稿验收仍需完成。


## 账号与定时执行

通过[账号登录与检查](../skills/jacob-publish/账号登录与检查.command)由本人登录，工具只读核对后台身份。网页会话与 X 的 API 授权分开。账号绑定、任务状态和备份设置仅留本机。

治理 PRD 第七节说明备份范围和账号检查，第八节收录 Codex 定时执行方案与示例指令。定时检查、上传草稿与最终提交分别控制。配置方案不创建定时任务。
