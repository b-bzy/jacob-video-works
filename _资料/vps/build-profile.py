#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据 node-info.json 生成 Clash Verge Rev (mihomo) 本地配置。"""
import json
import os
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "node-info.json")
    if not os.path.exists(src):
        print("[x] 找不到 node-info.json，请先成功运行 bootstrap.sh")
        return 1
    with open(src, "r", encoding="utf-8") as f:
        n = json.load(f)
    for k in ("ip", "port", "uuid", "publicKey", "sni", "shortId"):
        if not n.get(k):
            print(f"[x] node-info.json 缺少字段: {k}")
            return 1

    # 可选的 Hysteria2 备用节点（同机 UDP 443，自签证书）
    hy2_block = ""
    hy2_group = ""
    hy2_file = os.path.join(here, "hy2-password.txt")
    if os.path.exists(hy2_file):
        with open(hy2_file, "r", encoding="utf-8") as f:
            hy2_pw = f.read().strip()
        if hy2_pw:
            hy2_block = f"""  - name: "US-VPS-HY2"
    type: hysteria2
    server: {n['ip']}
    port: 443
    password: {hy2_pw}
    sni: {n['sni']}
    skip-cert-verify: true
    up: "50 Mbps"
    down: "100 Mbps"
"""
            hy2_group = "      - US-VPS-HY2\n"

    yml = f"""mixed-port: 7897
allow-lan: false
mode: rule
log-level: info
ipv6: false
unified-delay: true
tcp-concurrent: true
global-client-fingerprint: chrome

dns:
  enable: true
  ipv6: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  nameserver:
    - https://doh.pub/dns-query
    - https://dns.alidns.com/dns-query
  proxy-server-nameserver:
    - 223.5.5.5

proxies:
  - name: "US-VPS"
    type: vless
    server: {n['ip']}
    port: {n['port']}
    uuid: {n['uuid']}
    network: tcp
    udp: true
    tls: true
    flow: xtls-rprx-vision
    servername: {n['sni']}
    client-fingerprint: chrome
    reality-opts:
      public-key: {n['publicKey']}
      short-id: {n['shortId']}
      support-x25519mlkem768: true
{hy2_block}

proxy-groups:
  - name: PROXY
    type: select
    proxies:
{hy2_group}      - US-VPS
      - DIRECT

rules:
  - IP-CIDR,{n['ip']}/32,DIRECT,no-resolve
  - IP-CIDR,127.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,10.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,172.16.0.0/12,DIRECT,no-resolve
  - IP-CIDR,192.168.0.0/16,DIRECT,no-resolve
  - IP-CIDR,100.64.0.0/10,DIRECT,no-resolve
  - IP-CIDR,169.254.0.0/16,DIRECT,no-resolve
  - GEOSITE,cn,DIRECT
  - GEOIP,CN,DIRECT,no-resolve
  - MATCH,PROXY
"""
    out = os.path.join(here, "clash-profile.yaml")
    with open(out, "w", encoding="utf-8") as f:
        f.write(yml)
    try:
        os.chmod(out, 0o600)
    except OSError:
        pass
    print()
    print("================ 配置已生成 ================")
    print(out)
    print("下一步：")
    print("1. 打开 Clash Verge → 配置 → 新建 → 本地文件 → 选择上面这个文件")
    print("2. 点它启用；到 设置 里打开 TUN 模式（堆栈选 mixed）")
    print("============================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
