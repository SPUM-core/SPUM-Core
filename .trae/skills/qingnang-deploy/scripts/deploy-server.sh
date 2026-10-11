#!/usr/bin/env bash
# qingnang-app · 服务器同步
# 在 Ubuntu 服务器上执行：拉取 + 硬重置 + 重启后端
# 手动: cd /home/ubuntu/qingnang-APP && bash .trae/skills/qingnang-deploy/scripts/deploy-server.sh

set -e
cd /home/ubuntu/qingnang-APP
git fetch && git reset --hard origin/master && sudo systemctl restart qingnang-backend
echo "✅  服务器同步完成 — 版本:" $(git log --oneline -1)
