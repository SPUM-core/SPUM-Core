---
name: qingnang-deploy
description: Deploy qingnang-app local changes to Git, Android APK, and production server. Use when the user asks to push, deploy, update the app, build APK, sync server repo, or restart backend. Also handles spum-site / spum-node / OpenSPUM 等多仓服务器部署。
---

# SPUM 服务器部署与运维（多仓统一）

## 🔗 交叉引用（桥接兄弟文档）

| 本文件 | 兄弟文档 | 主责任域 | 跳转路径 |
|--------|---------|---------|---------|
| qingnang-deploy | [spum-server-deploy](file:///E:/工作/spum-node/.trae/skills/spum-server-deploy/skill.md) | spum-node 双节点完整运维 | spum-node 仓库内 AI 读 |
| qingnang-deploy | [spum-site-deploy](file:///E:/工作/spum-site/.trae/skills/spum-site-deploy/skill.md) | spum-site 静态站 | spum-site 仓库内 AI 读 |
| qingnang-deploy | [TEAM.md](file:///e:/工作/qingnang-app/docs/TEAM.md) | 团队岗位分工 + 16 条防坑清单 | `docs/TEAM.md` |
| qingnang-deploy | [PITFALLS.md](file:///e:/工作/qingnang-app/docs/PITFALLS.md) | 防坑速查表 + 构建/部署命令抄本 | `docs/PITFALLS.md` |

**本文件不覆盖的内容**：
- spum-node 双节点交叉验证（`hash_crosscheck.py --deep`、B 只读节点 301 跳转 A）→ 读 spum-server-deploy
- spum-node W1 Bearer 鉴权 + nginx rate_limit（mcp_rl / mcp_key 双桶）→ 读 spum-server-deploy
- qingnang-app 防坑清单（generate.py guarded_write bug、adjustPan→adjustNothing、APK build:web vs build:app）→ 读 PITFALLS.md
- qingnang-app 完整岗位分工架构 → 读 TEAM.md

---

> **VPS**：`110.40.143.164`（腾讯云·上海）· Ubuntu 22.04 · `ubuntu@110.40.143.164` · key: `~/.ssh/qingnang.pem`
> **Nginx**：`/etc/nginx/sites-enabled/` · certbot（snap）· `--webroot` 模式自动续期
> **Git 全局**：`url."git@gitee.com:".insteadOf "https://gitee.com/"` —— 所有 Gitee https clone 自动走 SSH
> **SSH config**：`Host gitee.com · IdentityFile ~/.ssh/id_ed25519 · IdentitiesOnly yes`（私有仓必备）
> 
> 🧰 **桥接兄弟 skill**：spum-server-deploy（spum-node 双节点） · spum-site-deploy（静态站）
> 📋 **青囊完整团队规范**：qingnang-app 仓库 `docs/TEAM.md` + `docs/PITFALLS.md`

---

## 0. 服务器拓扑速查

### 双节点（spum-node 交叉验证）

| | 节点 A · 腾讯云 | 节点 B · 火山引擎 |
|---|---|---|
| IP | **`110.40.143.164`**（上海） | `14.103.53.136`（北京） |
| 登录 | `root@110.40.143.164` | `root@14.103.53.136` |
| 角色 | **主节点** · 承载全部域名 + qingnang-app | 备用节点 · 只跑 spum-node |
| SSH key | `spum-vps-deploy`（已加 Gitee 个人 SSH） | 独立 key（本次未触碰） |
| git insteadOf | ✅ 已配 | 未查（各配各的） |
| qingnang-app | ✅ `/var/www/qingnang` | ❌ 没有 qingnang-app |
| spum-site | ✅ `/var/www/spum-site` | ❌ 没有静态站点 |
| 交叉验证 | `hash_crosscheck.py --deep` 三项 PASS，`SPUM_READONLY=1` 代码零分叉 | 同左 |

### 节点 A 域名/端口映射

| 域名 | 端口 | 后端 | 仓库 | vhost 文件 | 目录 |
|------|------|------|------|------------|------|
| `spum.cn` / `www.spum.cn` | 443 (80→301) | 静态站点 | spum-site | `sites-enabled/spum.cn` | `/var/www/spum-site` |
| `mcp.spum.cn` | 443 | Python backend (:8800) | spum-node | `sites-enabled/mcp.spum.cn` | `/var/www/spum-node` |
| `qingnang.conf`（catch-all default_server） | 80 | FastAPI (:8767) | qingnang-app（私有） | `sites-enabled/qingnang.conf` | `/var/www/qingnang` |

**证书**：节点 A 全部 certbot 托管，`/etc/letsencrypt/live/<domain>/`，自动续期。节点 B 未装 certbot。

---

## 1. 本地 → Git（qingnang-app 私有仓）

```powershell
cd "e:\工作\qingnang-app"
git add -A
git commit -m "feat: <改动摘要>"
git push origin main
```

**分支纪律**：已从 master → main（Gitee 组织默认）。私有仓无 GitHub 镜像。

---

## 2. 前端 Build（App 模式）

```powershell
cd "e:\工作\qingnang-app\frontend"
npm run build -- --mode app
# 产出 dist/，7-8s
```

**经验教训**：改了 `tokens.css` 后必须重启 Vite dev server——CSS 变量注入不热更新。

---

## 3. Capacitor Sync（dist → Android 项目）

```powershell
cd "e:\工作\qingnang-app\frontend"
.\node_modules\.bin\cap.cmd sync android
```

---

## 4. Gradle 打包 APK

```powershell
# ⚠️ 路径在 frontend/android/ —— 不是仓库根目录的 android/
cd "e:\工作\qingnang-app\frontend\android"
.\gradlew.bat assembleDebug --no-daemon
# APK: frontend\android\app\build\outputs\apk\debug\app-debug.apk
```

---

## 5. ADB 推送手机

```powershell
adb devices
adb install -r "e:\工作\qingnang-app\frontend\android\app\build\outputs\apk\debug\app-debug.apk"
adb shell am start -n com.qingnang.app/.MainActivity
```

---

## 6. 服务器部署（统一多仓命令）

### 6.1 SSH 登录

```powershell
ssh root@110.40.143.164
```

### 6.2 多仓部署命令（一行搞定）

```bash
# spum-site —— 官网 landing page（public）
cd /var/www/spum-site && git pull && systemctl reload nginx

# qingnang-app —— C 端产品（私有，SSH insteadOf 自动生效）
cd /var/www/qingnang && git pull && systemctl restart qingnang-backend

# spum-node —— MCP 推理节点
cd /var/www/spum-node && git pull && systemctl restart spum-node

# 新仓库首次部署
cd /var/www && git clone https://gitee.com/space-particle-universe-model/<repo>.git
# ↑ insteadOf 自动把 https:// 转成 git@gitee.com: SSH URL
```

### 6.3 SSH 基础设施（已配置，不要动）

```
服务器 SSH key  : /root/.ssh/id_ed25519（公钥已加到 Gitee 个人账户）
Git insteadOf  : git config --global url."git@gitee.com:".insteadOf "https://gitee.com/"
Known hosts    : gitee.com 已加入 /root/.ssh/known_hosts
```

**经验教训**：Gitee 免费组织版**没有"部署公钥"功能**（那是企业版专属），只能加在个人账户 SSH 公钥里。

### 6.4 全新服务器初始化（复制用）

```bash
# 1. SSH key
ssh-keygen -t ed25519 -C "spum-vps-deploy" -f ~/.ssh/id_ed25519 -N ''
cat ~/.ssh/id_ed25519.pub  # 复制到 Gitee 个人设置 → 安全设置 → SSH 公钥
ssh-keyscan gitee.com >> ~/.ssh/known_hosts 2>/dev/null

# 2. Git insteadOf（让所有 https://gitee.com/ 自动走 SSH）
git config --global url."git@gitee.com:".insteadOf "https://gitee.com/"

# 3. certbot
apt install -y certbot python3-certbot-nginx
certbot certonly --webroot -w /var/www/spum-site -d spum.cn -d www.spum.cn --email spum-core@spum.cn --non-interactive --agree-tos

# 4. 各仓 git clone
cd /var/www && git clone https://gitee.com/space-particle-universe-model/spum-site.git
# → insteadOf 自动走 SSH，私有仓不用密码
```

### 6.5 Nginx 配置更新

```bash
# 改完 vhost 后
nginx -t && systemctl reload nginx
# ⚠️ nginx -t 必须过！不然 reload 会把所有站点干掉
```

---

## 7. Nginx vhost 模板（静态站点）

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name spum.cn www.spum.cn;

    location /.well-known/acme-challenge/ {
        root /var/www/spum-site;
    }
    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name spum.cn www.spum.cn;

    server_tokens off;
    ssl_certificate     /etc/letsencrypt/live/spum.cn/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/spum.cn/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    root /var/www/spum-site;
    index index.html;

    location / { try_files $uri $uri/ /index.html; }
}
```

---

## 8. 公网验证命令

```powershell
# Windows PowerShell（用 curl.exe 绕过 Invoke-WebRequest 别名）
curl.exe -sI https://www.spum.cn
curl.exe -sI https://mcp.spum.cn
nslookup www.spum.cn
```

---

## 9. 本地调试（qingnang-app）

```powershell
# 窗口 1 —— FastAPI 后端（8767）
cd "e:\工作\qingnang-app\backend"
python run.py

# 窗口 2 —— Vite 前端（5173）
cd "e:\工作\qingnang-app\frontend"
npm run dev -- --port 5173 --host 0.0.0.0
```

健康检查：`Invoke-WebRequest -Uri "http://localhost:8767/" -TimeoutSec 5`

---

## 10. 常见故障速查

| 症状 | 先试 |
|---|---|
| `git clone` 私有仓要密码 | insteadOf 没配：`git config --global url."git@gitee.com:".insteadOf "https://gitee.com/"` |
| `Host key verification failed` | `ssh-keyscan gitee.com >> ~/.ssh/known_hosts` |
| `nginx: configuration file test failed` | 改了 vhost 有语法错，`nginx -t` 定位行号 |
| 后端挂了 | `systemctl restart qingnang-backend` + `journalctl -u qingnang-backend -n 50 --no-pager` |
| 8767 被占 | `Get-NetTCPConnection -LocalPort 8767` → kill |
| Vite CSS 截断 | style 块内双引号改单引号 |
| `.git` 报 `dubious ownership` | `git config --global --add safe.directory /var/www/<repo>` |
| `certbot` 续期失败 | ACME challenge 目录没对：`ls /var/www/<repo>/.well-known/acme-challenge/` |

---

## 关键路径速查

| 用途 | 路径 |
|------|------|
| Vue 主组件 | `frontend\src\components\QingnangAssistant.vue` |
| API client | `frontend\src\api\client.js` |
| 后端入口 | `backend\app\main.py` |
| 后端启动 | `backend\run.py` |
| Android 工程 | `frontend\android\` |
| APK 输出 | `frontend\android\app\build\outputs\apk\debug\` |
| Nginx vhosts（服务器） | `/etc/nginx/sites-enabled/` |
| Letsencrypt 证书（服务器） | `/etc/letsencrypt/live/` |
| 仓库目录（服务器） | `/var/www/<repo>/` |
