# VPS 自建梯子 · 执行清单（Mac + Clash Verge）

> 长期执行手册见 [RUNBOOK.md](RUNBOOK.md)；当前阶段见 [STATE.json](STATE.json)。恢复上下文先读这两个。

## 现状（2026-12-19 检查）
- macOS 15.7.4 (arm64)
- 已装 Clash Verge 2.4.7（无需再装），TUN 当前未开
- 本地脚本已写好并通过语法 + mihomo 配置校验

## 只需你做的两步

### 1. 买 VPS（我不能代付）
- 黑五 1GB 链接（试试是否还是 $15.98/年 ≈ ¥114）：
  https://my.racknerd.com/cart.php?a=add&pid=968
- 官方特价 1GB（$21.99/年 ≈ ¥157）：
  https://my.racknerd.com/cart.php?a=add&pid=952
- 选：Los Angeles DC03（或 San Jose / Seattle）、Debian 12 64bit、年付、支付宝

### 2. 付完后，在「终端」里跑一条命令
```bash
bash "/Users/jacob/Desktop/Jacob-自媒体/_资料/vps/bootstrap.sh" 你的VPS的IP
```
- 会提示输入 VPS 的 root 密码（输入时屏幕不显示，属于正常）
- 自动完成：装 Xray → 生成密钥 → 起服务 → 生成本地 `clash-profile.yaml`

## 之后
- 打开 Clash Verge → 配置 → 新建 → 本地文件 → 选 `_资料/vps/clash-profile.yaml`
- 启用它，设置里打开 TUN（堆栈 mixed）
- 用 https://ip.net.coffee/ 或 ipinfo 验证出口是 VPS IP

## 文件
- `deploy-vps.sh`：在 VPS 上执行（Xray 官方内核 + VLESS Reality Vision）
- `bootstrap.sh`：Mac 上执行，ssh 部署并生成配置
- `build-profile.py`：由 `node-info.json` 生成 Clash 配置

## 注意
- `node-info.json` / `clash-profile.yaml` / `deploy-output.txt` 含节点凭据，已在 .gitignore 中排除，勿发人
- 想换节点/重装：重新跑 bootstrap 前先删掉旧 `node-info.json`
