#!/usr/bin/env bash
# ============================================================
# 在 Mac 上执行：把 deploy-vps.sh 传到 VPS 跑完，并生成本地 Clash 配置
# 用法：bash bootstrap.sh <VPS_IP>
# 过程中会提示输入 VPS 的 root 密码（输入时屏幕不显示，正常）
# ============================================================
set -euo pipefail

IP="${1:-}"
if [ -z "$IP" ]; then
  echo "用法: bash bootstrap.sh <VPS_IP>"
  exit 1
fi

DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/deploy-output.txt"

echo "-> 连接 root@${IP} （约 1~2 分钟，中途会要输入一次部署密码）"
set +e
ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=20 "root@${IP}" 'bash -s' < "$DIR/deploy-vps.sh" | tee "$OUT"
STATUS="${PIPESTATUS[0]}"
set -e
if [ "$STATUS" -ne 0 ]; then
  echo
  echo "[x] 远程部署没有成功（退出码 ${STATUS}）。把上面的输出发给我，我来判断。"
  exit "$STATUS"
fi

NODE_JSON="$(sed -n '/===VPS_NODE_INFO===/,/===END_VPS_NODE_INFO===/p' "$OUT" | sed '1d;$d' | tr -d '\n')"
if [ -z "$NODE_JSON" ]; then
  echo "[x] 没拿到节点信息，请把上面输出发给我"
  exit 1
fi
printf '%s\n' "$NODE_JSON" > "$DIR/node-info.json"
chmod 600 "$DIR/node-info.json"

python3 "$DIR/build-profile.py"
