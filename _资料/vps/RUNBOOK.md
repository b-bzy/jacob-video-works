# VPS 自建梯子 · 长期执行手册（RUNBOOK）

> **恢复上下文时，按顺序读：本文件 → `_资料/vps/STATE.json` → 只做 STATE 里 `next` 的事。**
> 不要重新调研、不要重跑已完成步骤、不要改无关文件。
> 最后更新：2026-12-19

---

## 0. 目标与约束

- **目标**：在 Jacob 的 Mac 上用自己买的 VPS 搭一个稳定梯子，最终取代「万达云」成为唯一活动代理（万达云保留作备用）。
- **用户条件**：个人自用；**不用域名**；预算约 **100 元/年**（可接受略超）；**不使用 Claude 账号**，教程里注册/支付/养号部分不复刻。
- **本机**：macOS 15.7.4（arm64）；已装 **Clash Verge 2.4.7**（`/Applications/Clash Verge.app`，内核 `verge-mihomo v1.19.21`）；TUN 默认关；系统代理当前指向 `127.0.0.1:7892`（万达云）。
- **服务端方案**：Xray 官方内核 + **VLESS + REALITY + Vision**，监听 `443/tcp`，伪装站默认 `www.microsoft.com`（SNI 可改）。工作目录 `_资料/vps/`。
- **节点命名**：`US-VPS`；代理组 `PROXY`。

## 1. 教程来源（已核对，不再重复查）

- 视频：《如何长期稳定使用 Claude 订阅｜原理 + 实操教学》技术爬爬虾，2026-10-20，8:19 —— https://www.youtube.com/watch?v=8lNWd7PvvCU
- 文字版笔记（视频打不开时用这个）：https://yudady.github.io/001-TODO/Claude 订阅长期稳定使用 - 风控原理与实操教学/
- 配套检测/指南：https://ip.net.coffee/claude/ 、https://ip.net.coffee/claude/claudecode.html 、https://ip.net.coffee/claude/site.html
- **提炼结论**：真正要复刻的是「维度一：独享 VPS + 强制 TUN」和「维度二：指纹对齐（关 IPv6、DNS 走代理、时区/语言）」。维度三～五（注册、支付、养号）与用户无关，跳过。
- 教程没点名具体一键脚本 → 我方用官方安装脚本 + 手写配置（更透明，避免供应链风险）。

## 2. 当前进度

- [x] 本机环境检查（Clash Verge 已装、万达云在运行、系统代理 7892）
- [x] 脚本准备：`deploy-vps.sh` / `bootstrap.sh` / `build-profile.py`，语法 + mihomo 配置校验通过
- [x] 采购信息核对（2026-12-19）
- [x] **购买 VPS**：RackNerd 1 GB KVM VPS Special（$21.99/年），Los Angeles DC03，Debian 12，IP `198.44.63.111`
- [x] 远程部署（bootstrap）：Xray 26.11.9 + VLESS REALITY Vision + BBR + swap，SSH key 已安装
- [x] 导入 Clash Verge + 开 TUN（升级到 Clash Verge 2.6.0 / mihomo 1.19.35）
- [x] 退出万达云 + 关其开机自启（登录项移除）+ 清理系统代理，并把 Clash Verge 加入登录项
- [x] 验收：出口 IP `198.44.63.111`，Google/YouTube/GitHub/百度均正常，TUN 生效，ipv6 关闭
- [x] 固化与加固：轮换 UUID/REALITY 密钥/shortId、root 密码，伪装站改为 www.apple.com

> **当前状态：已上线可用。** 详情看 `STATE.json`。后续只做维护与可选优化。

## 3. 采购（2026-12-19 官网核对）

| 选项 | 价格 | 链接 | 说明 |
|---|---|---|---|
| 黑五 1GB（可能还有效） | $15.98/年 ≈ ¥114 | https://my.racknerd.com/cart.php?a=add&pid=968 | 黑五页面已跳回特价页，不确定是否还生效；下单页显示 $15.98 才买 |
| 官方特价 1GB（确定） | $21.99/年 ≈ ¥157 | https://my.racknerd.com/cart.php?a=add&pid=952 | 1 核 / 1GB / 20GB SSD / 3TB 月流量 / 1Gbps |

下单参数：机房 **Los Angeles DC03**（没有就 San Jose / Seattle）；系统 **Debian 12 64bit**；周期 **年付**；支付 **支付宝**。以后台/订单页显示金额为准。

> 付款只能由用户本人完成（注册、支付、验证码）。**不要尝试代付。**

## 4. 文件清单

| 文件 | 用途 | 是否含凭据 |
|---|---|---|
| `RUNBOOK.md` | 本手册（长期） | 否 |
| `STATE.json` | 阶段状态，恢复上下文先看它 | 否 |
| `README.md` | 简短操作说明 | 否 |
| `deploy-vps.sh` | 在 VPS 上执行：装 Xray/Reality/BBR/防火墙，输出节点 JSON | 否 |
| `bootstrap.sh` | Mac 上执行：`bash bootstrap.sh <IP>`，ssh 远程部署并生成配置 | 否 |
| `build-profile.py` | 由 `node-info.json` 生成 Clash 配置 | 否 |
| `node-info.json` | 运行后生成：IP/UUID/公钥/shortId | **是，gitignore** |
| `clash-profile.yaml` | 运行后生成：可直接导入 Clash Verge | **是，gitignore** |
| `deploy-output.txt` | bootstrap 的终端输出（含节点 JSON） | **是，gitignore** |

`.gitignore` 已包含三个凭据文件，勿把其内容发到聊天或仓库。

## 5. VPS 到手后的执行步骤

### 阶段 A：取得节点信息

1. 用户付款后拿到 **VPS IP** 和 **root 密码**。
2. **推荐**：用户在「终端」运行（密码只在本地输入，不进入聊天）：
   ```bash
   bash "/Users/jacob/Desktop/Jacob-自媒体/_资料/vps/bootstrap.sh" <VPS_IP>
   ```
   成功后会生成 `_资料/vps/node-info.json` 和 `_资料/vps/clash-profile.yaml`。
3. 备选：用户把 IP 和 root 密码发给 Agent，Agent 自己 ssh（不推荐，密码会留在聊天记录）。Agent 本机无法替用户付款。
4. 校验生成物：
   ```bash
   cd "/Users/jacob/Desktop/Jacob-自媒体/_资料/vps"
   python3 -c "import json;d=json.load(open('node-info.json'));print({k:(v[:6]+'…' if len(v)>10 else v) for k,v in d.items()})"
   "/Applications/Clash Verge.app/Contents/MacOS/verge-mihomo" -t -f clash-profile.yaml
   ```

### 阶段 B：切换（顺序很重要）

1. **先**在 Clash Verge 里导入配置（配置 → 新建 → 本地文件 → 选 `clash-profile.yaml`），先别启用。
2. **完全退出万达云**：菜单栏图标 → 退出（不是关窗口）。确认：
   ```bash
   lsof -nP -iTCP:7892 -sTCP:LISTEN     # 应无输出
   pgrep -fl wandacloudCore             # 应无输出
   ```
3. 关掉万达云开机自启：系统设置 → 通用 → 登录项与扩展 → 关闭 万达云。它配置里写着 autoLaunch=true / silentLaunch=true / autoRun=true，不关的话重启后会抢系统代理。
4. 启用新配置 `clash-profile.yaml`，等几秒。
5. 设置里打开 **TUN 模式**（堆栈选 **mixed**）和系统代理开关。确认：
   ```bash
   scutil --proxy | grep -E 'HTTPPort|HTTPProxy'      # 应指向 127.0.0.1:7897
   lsof -nP -iTCP:7897 -sTCP:LISTEN                    # 应有 mihomo/clash 内核在听
   ifconfig | grep '^utun'                             # 多出 utun 接口（TUN 生效）
   ```
6. 若退出万达云后系统代理仍指 7892 且无人监听（会断网）：在 Clash Verge 关一下再开「系统代理」即可覆盖；或
   ```bash
   networksetup -listallnetworkservices
   networksetup -setwebproxystate "Wi-Fi" off
   networksetup -setsecurewebproxystate "Wi-Fi" off
   networksetup -setsocksfirewallproxystate "Wi-Fi" off
   ```
   （把 "Wi-Fi" 换成实际在用网卡名。）

### 阶段 C：验收

```bash
# 1) 经 Clash 的出口是不是 VPS IP
curl -x http://127.0.0.1:7897 -s --max-time 15 https://ipinfo.io/json
# 2) 关掉系统代理开关测试 TUN 是否真的接管（应仍通，而且出口是 VPS IP）
curl -s --max-time 15 https://ipinfo.io/json
```

浏览器打开（开 TUN 时）：https://ip.net.coffee/ip/  与 https://ip.net.coffee/claude/ （后者只用来顺便看出口属性/信任分，不注册 Claude）

验收标准：
- 出口 IP = VPS IP（ipinfo 的 ip 字段）
- 位置 = 美国（LA）
- DNS 不显示国内运营商（https://ip.net.coffee/dns/）
- WebRTC 不暴露国内 IP（https://ip.net.coffee/webrtc/）
- 关闭 Clash Verge 的「系统代理」只留 TUN，网站仍可打开（证明 TUN 生效）
- 能打开 youtube.com / google.com，国内网（baidu）也正常（规则里 GEOSITE cn / GEOIP CN 直连）

### 阶段 D：固化与维护

- 节点信息/配置已存在 `_资料/vps/`（gitignore），**别把 UUID/公钥截图发人**。
- 日常：只开 Clash Verge；万达云保持退出（作备用）。需要万达云时，先关 Clash Verge 的 TUN 和系统代理，再开万达云。
- 每月检查：`ssh root@IP 'systemctl is-active xray'`；升级 Xray：重跑 `deploy-vps.sh` 里的官方安装命令（`bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install`）。
- 流量看商家面板，3TB/月 用不完。
- 不要分享节点、不要转卖；合规风险自担。

## 6. 服务端配置要点（复核用）

- 配置路径：`/usr/local/etc/xray/config.json`
- 关键字段：`protocol: vless`；`flow: xtls-rprx-vision`；`security: reality`；`dest` 和 `serverNames` 必须同域；`shortIds` 十六进制 16 位；`port 443`。
- 生成：`xray uuid`、`xray x25519`（要 **Public key** 给客户端）、`openssl rand -hex 8`。
- 伪装站必须是真实大站且支持 TLS1.3+H2（微软/苹果/bing/nvidia）。**不要用自己的域名。**
- 服务端自检：`xray -test -config /usr/local/etc/xray/config.json`；`systemctl status xray`；`ss -lntp | grep :443`。

## 7. 本机关键事实

| 项 | 值 |
|---|---|
| Clash Verge 数据目录 | `~/Library/Application Support/io.github.clash-verge-rev.clash-verge-rev/` |
| Clash Verge 混合端口 | 7897（`verge.yaml: verge_mixed_port: 7897`） |
| 监听内核 | `/Applications/Clash Verge.app/Contents/MacOS/verge-mihomo` |
| 系统代理现状 | `127.0.0.1:7892`（万达云） |
| 万达云 | `/Applications/万达云.app` v3.2.0, `com.wandacloud`；核心 `wandacloudCore` 监听 7892；autoLaunch=true、silentLaunch=true；系统代理开、TUN 关、IPv6 开、自动设 DNS |
| 万达云数据 | `~/Library/Application Support/com.wandacloud/`，内含订阅/账号配置（**不要外传、不要打印**） |
| 其他 | 有 `world.letsgo.booster` 助手（未确认是否相关，暂不处理） |

## 8. 故障排查

| 现象 | 判断 | 处理 |
|---|---|---|
| ssh 超时 | IP 被墙或端口不对 | 换 IP（商家后台）/ 换端口 / 先确认 ping |
| 部署脚本报 xray 起不来 | 配置/端口占用 | `journalctl -u xray -n 50`；`ss -lntp \| grep :443` |
| 客户端全不通 | 防火墙/安全组 | VPS 上 `ufw status`；商家 ctrl 面板防火墙放行 443 |
| Clash 显示已连但浏览器打不开 | TUN/系统代理没交接 | 看 `scutil --proxy`、检查万达云是否还在跑、`lsof -iTCP:7897` |
| 出口 IP 还是万达云的 | 系统代理被 7892 抢走 | 完全退出万达云；确认 7892 无监听 |
| 出口是 VPS 但打不开国内网 | 分流规则未生效 | 检查 profile 的 GEOSITE/GEOIP 规则、geodata 是否加载 |
| DNS 泄漏 | profile 的 dns 没生效 | 确认 `dns.enable: true`、`fake-ip`、Clash Verge 的「DNS 覆盖」未抢占 |
| TUN 开不起来 | macOS 权限/服务 | Clash Verge 设置里开服务模式/允许系统扩展；看日志 |
| 重启后又被万达云接管 | 其开机自启没关 | 系统设置→登录项与扩展 关掉；或重新走阶段 B |

## 9. 安全与合规

- root 密码只在用户本机 ssh 提示中输入，尽量不进聊天记录。
- `node-info.json`、`clash-profile.yaml`、`deploy-output.txt` 是凭据，已在 `.gitignore`。
- 境内未经批准自建跨境信道有合规风险；仅个人使用，不经营、不传播、不转卖。

## 10. 恢复会话协议（给未来的 Agent）

1. 先读 `_资料/vps/STATE.json` 的 `stage` / `next`。
2. 若 `stage == "waiting_for_vps_purchase"`：只提醒用户买 VPS（给第 3 节链接），**不要**重复讲教程、不要重写脚本。
3. 用户给 IP 后：按第 5 节阶段 A→B→C→D 执行，每完成一个阶段更新 `STATE.json` 与本文件勾选框。
4. 不打印 `~/Library/Application Support/com.wandacloud` 或 `node-info.json` 的密钥内容。
5. 用户说「继续 / 到哪了 / 接着做」时，先读本文件和 STATE，再只做下一步。

## 11. 2026-12-19 实施记录（踩过的坑，重要）

1. **最终可用的版本组合**：服务端 Xray 26.11.9 + 客户端 mihomo 1.19.35（Clash Verge Rev 2.6.0）。
2. **坑 1：mihomo 报 `REALITY authentication failed`，Xray 服务端日志 `processed invalid connection ... authentication failed or validation criteria not met`。**
   - 原因：Xray 从 v26.9.8 起要求 REALITY ClientHello 带 X25519MLKEM768 key share，而 mihomo 1.19.x + 默认指纹不行。
   - 修复：在客户端 profile 的 `reality-opts` 里加上 `support-x25519mlkem768: true`（`client-fingerprint` 用 `chrome`）。`build-profile.py` 已包含。
   - 对照：用 Xray 官方客户端同参数可通，说明服务端正常。
3. **坑 2：Clash Verge 2.4.7 太旧**（mihomo 1.19.21，2026-03）。已升级到 2.6.0（mihomo 1.19.35）；安装包下载走代理、dmg 挂载后替换 `/Applications/Clash Verge.app`；首次启动会自动重装系统服务（服务模式，供 TUN 使用），之后需等几秒。旧版备份在 `/tmp/Clash Verge 2.4.7.app`。
4. **坑 3：TUN 开启后 SSH 经隧道回环，node 失效时会表现为 “Connection closed by remote host”**。已在 profile 规则顶部加 `IP-CIDR,198.44.63.111/32,DIRECT,no-resolve`，SSH 直连自己的 VPS。
5. **DNS**：mihomo profile 的 `nameserver` 改为国内 DoH（doh.pub / alidns），避免 1.1.1.1 在国内解析失败；fake-ip 下代理流量由服务端解析。
6. **TUN / IPv6 设置**：改 Clash Verge 的 `config.yaml`（`ipv6: false`、`tun.stack: mixed`）与 `verge.yaml`（`enable_tun_mode: true`）；TUN 在服务模式下运行。
7. **伪装站**：Xray 26.x 提示 `www.microsoft.com` 作 target 增加被墙概率，已改 `www.apple.com`（TLS1.3 + H2 已验证），并轮换全部凭据。
8. **万达云**：运行中占 7892 并会把系统代理抢到 7892；已退出 + 从登录项删除。`LetsVPN` 也在登录项里，已一并移除（应用保留）。Clash Verge 已加入登录项，开机自动启动。
9. **root 密码**：聊天里出现过旧密码，已轮换；新密码在 `_资料/vps/root-password.txt`（gitignore）。本机 SSH key 免密可用。
10. **Clash Verge 本地 profile 注入方式**：`profiles.yaml current=USVPSA27F06`，副本文件在 `~/Library/Application Support/io.github.clash-verge-rev.clash-verge-rev/profiles/USVPSA27F06.yaml`；修改后重启 App 生效（不要用 `UID` 做变量名，bash 里是只读变量）。
11. **旧 tntv2 订阅已过期（401）**，Clash Verge 仍会定时刷新并打日志；`US-VPS` 是当前配置。需要静音可在订阅页删除旧卡。
12. **延迟与加速（2026-12-19 17:30 实测）**：到 VPS 的 ICMP RTT 约 180–215ms（普通美西线路）；VLESS 下载约 1.4–1.8 MB/s、Google TLS 0.97s / TTFB 1.39s。已加装 **Hysteria2**（UDP/443，自签证书，`/etc/hysteria/config.yaml`，密码在 `hy2-password.txt`），同条件下下载 **4.5–5.3 MB/s**、Google TLS 0.53–0.62s / TTFB 0.75–0.83s。Clash 组里新增 `US-VPS-HY2` 并设为默认，`US-VPS`（VLESS）保留作备用。服务：`systemctl status hysteria-server`；需 `ufw allow 443/udp`。
13. **Hysteria2 配置要点**：服务端 `bandwidth: up 100 mbps / down 50 mbps`；客户端 up 50 / down 100；自签证书 CN=www.apple.com，客户端 `skip-cert-verify: true`；证书目录 `/etc/hysteria` 需归 `hysteria:hysteria`（否则 unit 启动报 permission denied）。
14. **延迟优化结论**：本机到洛杉矶的物理距离决定 RTT 下限 ~180ms，配置/协议只能提升吞吐、抗丢包，不能显著降低 RTT。要进一步降到 30–90ms 只能换香港/日本/新加坡节点（CN2 GIA 或三网优化线路），或美西 CN2 GIA/9929/CMIN2 优化线路（RTT ~150–170ms、晚高峰稳），价格约几百元/年。升级内存不降延迟；CDN 对降延迟无益。

## 12. 流量统计（2026-12-19 加装）
- VPS 已安装 `vnstat`（Debian 包），监控 `eth0` 收发合计；系统时区改为 UTC，方便对齐 RackNerd 的「每月 1 日 00:00 UTC 重置」。服务：`systemctl status vnstat`。
- 注意：vnstat 从安装时刻（约 2026-12-19 18:10 北京时间）才开始记账；当天早些时候 RackNerd 面板显示已用约 1.7 GB 未计入，`traffic.py` 已在 2026-12 这个月补了 1.7 GB 的 baseline。
- Mac 上查看（不需要登录网站）：
  - 双击桌面 `查看VPS流量.command`；或
  - 终端运行 `vps-traffic`（软链到 `_资料/vps/traffic.py`）；或
  - `python3 _资料/vps/traffic.py`
- 脚本通过 SSH 读取 `vnstat -i eth0 --json`，显示：配额 3000 GB、本月已用、百分比、剩余、今日（UTC）、进度条。
- RackNerd 面板口径已核对：eth0 接收+发送合计 ≈ 面板用量；面板每 5 分钟更新，vnstat 默认也是约 5 分钟写入。
- Clash Verge 首页自带的「流量统计」只累计本次 App 启动后的用量，重启会清零，不能当月度配额用。
15. **万达云已卸载（2026-12-19 18:28）**：app 与数据（Application Support / Caches / WebKit / Preferences）移到 `~/.Trash/万达云-卸载-20261219-182814/`，登录项已删除。之后唯一代理客户端是 Clash Verge；确认不再需要后可在废纸篓里彻底清倒。卸载后验证：出口仍为 198.44.63.111，系统代理 7897 正常。
