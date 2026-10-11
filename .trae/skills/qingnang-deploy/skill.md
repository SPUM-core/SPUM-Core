---
name: qingnang-deploy
description: Deploy qingnang-app local changes to Git, Android APK, and production server. Use when the user asks to push, deploy, update the app, build APK, sync server repo, or restart backend.
---

# 青囊管家 · 部署与运维

本项目是 Vue 3 + Capacitor Android + FastAPI 后端，Windows 开发。
所有命令 **PowerShell 兼容**，路径用反斜杠。

---

## 1. 本地 → Git

```powershell
cd "e:\工作\qingnang-APP"
git add -A
git commit -m "feat: <你的改动摘要>"
# Gitee（国内主用，GitHub 常网络不通）
git push origin master
# GitHub（可选）
git push github master
```

**经验教训**：GitHub push 报 `fatal: unable to connect` 时不阻塞——Gitee 是服务器 pull 的主源。

---

## 2. 前端 Build（App 模式）

```powershell
cd "e:\工作\qingnang-APP\frontend"
npm run build -- --mode app
# 产出 dist/，7-8s
```

**经验教训**：改了 `tokens.css` 后必须重启 Vite dev server——CSS 变量注入不热更新。

---

## 3. Capacitor Sync（dist → Android 项目）

```powershell
cd "e:\工作\qingnang-APP\frontend"
.\node_modules\.bin\cap.cmd sync android
# 自动把 dist/ 复制到 android\app\src\main\assets\public\
```

---

## 4. Gradle 打包 APK

```powershell
# ⚠️ 路径在 frontend/android/ —— 不是仓库根目录的 android/
cd "e:\工作\qingnang-APP\frontend\android"
.\gradlew.bat assembleDebug --no-daemon
# 成功: "BUILD SUCCESSFUL in 15s"
# APK 路径:
# frontend\android\app\build\outputs\apk\debug\app-debug.apk
```

**经验教训**：曾找错路径跑到根目录 `android/` 下——那是旧位置，Capacitor 项目结构是 `frontend/android/`。

---

## 5. ADB 推送手机

```powershell
# 设备检测
adb devices
# 期望输出: 4HDVB22826006924 device

# 安装（-r = 覆盖安装，不丢数据）
adb install -r "e:\工作\qingnang-APP\frontend\android\app\build\outputs\apk\debug\app-debug.apk"

# 启动 App 验证
adb shell am start -n com.qingnang.app/.MainActivity

# 截图验证
adb shell screencap -p /sdcard/qingnang-check.png
adb pull /sdcard/qingnang-check.png "e:\工作\screenshot-check.png"
```

**经验教训**：`no devices/emulators found` = 手机 USB 断了。插线后等 2-3s 再 `adb devices` 确认。

---

## 6. 服务器同步（Ubuntu）

SSH 登录后一行搞定：

```bash
cd /home/ubuntu/qingnang-APP && git fetch && git reset --hard origin/master && sudo systemctl restart qingnang-backend
```

**注意**：服务器 pull 的是 Gitee `origin/master`。

---

## 7. 本地调试命令

### 7.1 前端 dev server
```powershell
cd "e:\工作\qingnang-APP\frontend"
npm run dev -- --port 5173 --host 0.0.0.0
```
Vite proxy 配置（vite.config.js）：
- `/api` → `http://localhost:8767`
- `/health` → `http://localhost:8767`

### 7.2 后端 FastAPI
```powershell
cd "e:\工作\qingnang-APP\backend"
python run.py
# uvicorn.run("app.main:app", host="0.0.0.0", port=8767)
```
启动后看终端最后的 "🚀 启动完成"。

### 7.3 健康检查
```powershell
# 根路由（不调 qingmeng-engine，永远能通）
Invoke-WebRequest -Uri "http://localhost:8767/" -TimeoutSec 5 | % {$_.Content}

# ⚠️ 2026-09-23 qingmeng-engine 随 spum-engine 迁出，以下 health 端点不再生效
# health 端点（同步调 qingmeng-engine，若 qingmeng 挂会超时）
Invoke-WebRequest -Uri "http://localhost:8767/health" -TimeoutSec 5 | % {$_.Content}
# health = degraded 时不阻塞主功能（前端靠 deepseek 兜底）
```

### 7.4 后端卡死排查
```powershell
# 8767 端口谁在监听？
Get-NetTCPConnection -LocalPort 8767 | Select State, OwningProcess

# 进程在但不响应 → kill 重来
Stop-Process -Id <PID> -Force
cd "e:\工作\qingnang-APP\backend"; python run.py
```

### 7.5 Vite 挂了 → ERR_CONNECTION_REFUSED
```powershell
cd "e:\工作\qingnang-APP\frontend"
Remove-Item -Recurse -Force "node_modules\.vite" -ErrorAction SilentlyContinue
npm run dev -- --port 5173 --host 0.0.0.0
```

---

## 8. 一键脚本

`scripts/deploy-local.ps1` 执行步骤 2-5（build → cap sync → gradlew → adb install）。
`scripts/deploy-server.sh` 是服务器侧的一行命令。

---

## 关键路径速查

| 用途 | 路径 |
|------|------|
| Vue 主组件 | `frontend\src\components\QingnangAssistant.vue` |
| 路由 | `frontend\src\router\index.js` |
| Token 定义 | `frontend\src\styles\tokens.css` |
| API client | `frontend\src\api\client.js` |
| 用户 store | `frontend\src\stores\user.js` |
| 后端入口 | `backend\app\main.py` |
| 后端启动 | `backend\run.py` |
| 后端配置 | `backend\app\config.py` |
| Android 工程 | `frontend\android\` |
| APK 输出 | `frontend\android\app\build\outputs\apk\debug\` |
