#!/usr/bin/env bash
# ============================================================
# VPS 一键部署：Xray 官方内核 + VLESS + REALITY + Vision
# 适用：Debian 12 / Ubuntu 22.04+（全新 VPS，root 运行）
# 用法：ssh root@你的IP 'bash -s' < deploy-vps.sh
# ============================================================
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "[x] 请用 root 运行"
  exit 1
fi
command -v apt-get >/dev/null 2>&1 || { echo "[x] 仅支持 Debian/Ubuntu"; exit 1; }

export DEBIAN_FRONTEND=noninteractive

echo "[1/6] 安装基础依赖..."
apt-get update -y >/dev/null
apt-get install -y curl ca-certificates openssl ufw >/dev/null

echo "[2/6] 开启 BBR..."
cat > /etc/sysctl.d/99-vps-net.conf <<'EOF'
net.core.default_qdisc=fq
net.ipv4.tcp_congestion_control=bbr
net.ipv4.tcp_fastopen=3
EOF
sysctl --system >/dev/null 2>&1 || true

# 1GB Swap：内存不够时当“后备内存”，防止直接崩（仅兜底，比真内存慢）
if ! swapon --show 2>/dev/null | grep -q '/swapfile'; then
  if [ ! -f /swapfile ]; then
    fallocate -l 1G /swapfile 2>/dev/null || dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none
    chmod 600 /swapfile
    mkswap /swapfile >/dev/null
  fi
  swapon /swapfile 2>/dev/null || true
  grep -q '/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

echo "[3/6] 安装 Xray 官方版..."
if ! command -v xray >/dev/null 2>&1; then
  bash -c "$(curl -fsSL https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install >/dev/null
fi
command -v xray >/dev/null 2>&1 || { echo "[x] Xray 安装失败"; exit 1; }

echo "[4/6] 生成节点参数..."
UUID="$(xray uuid)"
KEY_OUT="$(xray x25519)"
PRIVATE_KEY="$(printf '%s\n' "$KEY_OUT" | awk -F': *' 'tolower($1) ~ /private/ {print $2; exit}')"
PUBLIC_KEY="$(printf '%s\n' "$KEY_OUT" | awk -F': *' 'tolower($1) ~ /public/ {print $2; exit}')"
if [ -z "$PRIVATE_KEY" ] || [ -z "$PUBLIC_KEY" ]; then
  echo "[x] 密钥解析失败，原始输出："
  printf '%s\n' "$KEY_OUT"
  exit 1
fi
SHORT_ID="$(openssl rand -hex 8)"
SNI="${SNI:-www.apple.com}"

# 伪装目标站 TLS1.3 握手检测（只提示，不阻断）
if ! openssl s_client -connect "${SNI}:443" -servername "$SNI" -tls1_3 </dev/null 2>/dev/null | grep -q 'BEGIN CERTIFICATE'; then
  echo "[!] ${SNI} TLS1.3 握手检测未通过，可能影响连接，继续部署..."
fi

echo "[5/6] 写入配置并启动..."
mkdir -p /usr/local/etc/xray
cat > /usr/local/etc/xray/config.json <<EOF
{
  "log": { "loglevel": "warning" },
  "inbounds": [
    {
      "listen": "0.0.0.0",
      "port": 443,
      "protocol": "vless",
      "settings": {
        "clients": [
          { "id": "${UUID}", "flow": "xtls-rprx-vision" }
        ],
        "decryption": "none"
      },
      "streamSettings": {
        "network": "tcp",
        "security": "reality",
        "realitySettings": {
          "show": false,
          "dest": "${SNI}:443",
          "xver": 0,
          "serverNames": ["${SNI}"],
          "privateKey": "${PRIVATE_KEY}",
          "shortIds": ["${SHORT_ID}"]
        }
      },
      "sniffing": { "enabled": true, "destOverride": ["http", "tls", "quic"] }
    }
  ],
  "outbounds": [ { "protocol": "freedom", "tag": "direct" } ]
}
EOF

CONF=/usr/local/etc/xray/config.json
if ! xray -test -config "$CONF" >/tmp/xray-test.log 2>&1; then
  if ! xray run -test -config "$CONF" >/tmp/xray-test.log 2>&1; then
    echo "[x] 配置校验失败："
    cat /tmp/xray-test.log
    exit 1
  fi
fi

ufw allow 22/tcp >/dev/null
ufw allow 443/tcp >/dev/null
ufw --force enable >/dev/null

systemctl enable xray >/dev/null 2>&1 || true
systemctl restart xray
sleep 2
if ! systemctl is-active --quiet xray; then
  echo "[x] xray 未能启动："
  journalctl -u xray -n 40 --no-pager
  exit 1
fi

echo "[6/6] 生成节点信息..."
IP="$(curl -4 -fsS --max-time 10 https://api.ipify.org 2>/dev/null || true)"
if [ -z "$IP" ]; then
  IP="$(hostname -I | awk '{print $1}')"
fi
NODE_JSON="$(printf '{"ip":"%s","port":443,"uuid":"%s","publicKey":"%s","sni":"%s","shortId":"%s"}' \
  "$IP" "$UUID" "$PUBLIC_KEY" "$SNI" "$SHORT_ID")"
printf '%s' "$NODE_JSON" > /root/vps-node.txt
chmod 600 /root/vps-node.txt

echo
echo "================ 部署完成 ================"
echo "BBR    : $(sysctl -n net.ipv4.tcp_congestion_control 2>/dev/null || echo unknown)"
echo "服务   : $(systemctl is-active xray)"
echo "端口   : 443/tcp"
echo "伪装站 : ${SNI}"
echo "机器IP : ${IP}"
echo "=========================================="
echo "===VPS_NODE_INFO==="
echo "$NODE_JSON"
echo "===END_VPS_NODE_INFO==="
