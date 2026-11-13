---
name: qingnang-app
description: SPUM 青囊全栈项目维护与开发指引 覆盖后端路由 前端引导 问诊 体质画像 生活提醒 数据模型与 Windows 启动脚本
---

# 青囊 QINGNANG App · 项目维护指引

**项目根**: `<workspaceFolder>` (本目录为 `qingnang-app`)
**技术栈**: Vue 3 + Vite 5173 / FastAPI 8767 / PostgreSQL 5432 / ⚠️ qingmeng-engine 8000 (目录不存在，随 spum-engine 迁出) / Ollama 11434
**数据库**: PostgreSQL `qingnang` (不是 SQLite！`qingnang_test.db` 是旧弃用文件，忽略)

---

## ⚠️ 2026-09-23 qingmeng-engine 迁出说明

`qingmeng-engine` 目录随 spum-engine 迁出本仓库，`e:\工作\qingmeng-engine` 路径已不存在。以下涉及 qingmeng-engine 的启动、端口、API 端点、健康检查等段落保留为参考，后续需要恢复部署说明时再更新。

---

## 1. 启动流程（Windows PowerShell）

### 一键启动

```powershell
# 脚本在 scripts/start.ps1 —— 会自动 kill 旧进程 + 起三服务
.\.trae\skills\qingnang-app\scripts\start.ps1
```

### 手动启动（脚本失效时）

```powershell
# 先清旧进程！uvicorn --reload 在 Windows 上偶尔不 reload
taskkill /F /IM python.exe    # 清 qingmeng-engine + 青囊后端
taskkill /F /IM node.exe      # 可选：清前端

# 1. qingmeng-engine (独立 FastAPI 8000)
cd e:\工作\qingmeng-engine
python -m uvicorn qingmeng_engine.inference.server:app --host 0.0.0.0 --port 8000

# 2. 青囊后端 (FastAPI 8767)
cd e:\工作\qingnang-app\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8767 --reload

# 3. 前端 Vite (5173)
cd e:\工作\qingnang-app\frontend
npm run dev
```

### ⚠️ Windows 关键陷阱

| 问题 | 对策 |
|---|---|
| `uvicorn --reload` 代码改了但路由没更新 | **kill 所有 python.exe 再手动起**，不要靠 reload |
| 端口 8767/8000 被占但进程已死 | `netstat -ano | findstr :8767` 查 PID 再 kill |
| 后端启动报 PostgreSQL 连不上 | 检查 `.env` 里的 `DATABASE_URL`，确认 PostgreSQL 服务在跑 |
| Ollama 本地模型没加载 | `ollama list`，默认模型是 `spum-v9-thinking` |

---

## 2. 端口与环境变量速查

| 服务 | 端口 | 入口 |
|---|---|---|
| 前端 Vite | 5173 | `http://localhost:5173` |
| 青囊后端 API | 8767 | `http://localhost:8767/docs` |
| qingmeng-engine | 8000 | `http://localhost:8000/docs` |
| PostgreSQL | 5432 | `qingnang` DB |
| Ollama | 11434 | 默认本地 |

**后端 `.env` 关键项**:
- `SECRET_KEY` — JWT 签名（手动造 token 测试 API 时要用，line 3）
- `DATABASE_URL` — PostgreSQL 连接
- `DEEPSEEK_API_KEY` — 如果配置了，`llm_provider='deepseek'` 会用；没配时**自动降级 Ollama**
- `QINGMENG_URL` — 默认 `http://localhost:8000`

**前端 storage 两套 key**:

```js
// ❌ 自动加用户 scope 前缀 qn:{userId}:subKey
storage.get('qingnang_settings', {})     // 实际读 qn:QN-886758:qingnang_settings

// ✅ 全局 key（跨账号共享）—— 引导标记、token、onboarded 必须用这个！
storage.getGlobal('guide_home_completed')
storage.setGlobal('qn_token', token)
storage.setGlobal('qingnang_onboarded', 'true')
```

**何时用全局 key**: 引导完成标记、登录状态、首次启动标记、跨设备偏好 —— 任何"不跟用户身份绑定"的偏好

---

## 3. 后端路由陷阱

### FastAPI path param 通配符优先级问题

```
/api/v1/assistant/inquiry/list       ← @router.get("/inquiry/list")  line 2954
/api/v1/assistant/inquiry/{sid}      ← @router.get("/inquiry/{session_id}")  line 3161
```

**如果 `list` 端点新加了但 `/inquiry/{sid}` 先注册**，FastAPI 会把 `list` 当成 `session_id` 去 parse int → `422 Input should be a valid integer`。

**验证方法**（任何时候发现端点 422 "not a valid integer"）：

```bash
curl http://localhost:8767/openapi.json | python -m json.tool | grep "inquiry"
```

**修复**：kill 旧 uvicorn 进程，手动起新的（不要靠 `--reload`）。

### 用户认证

```python
# auth deps: app/api/deps.py → get_current_user()
# JWT payload: {"sub": "QN-xxxxxx", "exp": ...}  → sub claim = qingnang_id（不是 user.id）
# 测试 API 时手动造 token：SECRET_KEY 在 .env line 3
```

---

## 4. 前端常见 Bug Checklist

### Bug 1: 阴历日下拉框永远空

**根因**：`computed` 里调异步 `fetchLunarDays`，computed 先 return `[]`，然后 `lunarDaysCache.value[key] = days` 动态 key 赋值 Vue 检测不到。

**修复模板**:
```js
// ✅ 用 ref + watch，不要 computed + async
const lunarDayOptions = ref([])
watch(() => [form.lunar_year, form.lunar_month_key], async ([ly, lk]) => {
  const days = await fetchLunarDays(ly, lunarMonthParsed.value.month, ...)
  lunarDayOptions.value = Array.from({ length: days }, (_, i) => i + 1)
})
```

### Bug 2: 问诊 submitAnswers 点不动

**根因**: `if (!allAnswered.value...)` — 变量名 `allAnswered` 不存在，应该是 `canSubmit`

### Bug 3: LLM 模型切换无效

三层断裂：
1. 前端 Settings → `'spum'` → 后端要映射成 `'ollama'`
2. qingmeng-engine `model.py` **只在模块加载时读 `LLM_PROVIDER` env var**，要用 `provider_override` 参数 per-call 切换
3. 后端 assistant.py 调 qingmeng-engine 时必须把 `user.settings.llm_provider` 注入 payload

### Bug 4: GuideOverlay 引导层按钮点不动

**根因**: Vue `<transition>` 在某些浏览器 enter-from 阶段阻塞子元素 pointer-events；overlay→bubble 之间 pointer-events 层级混淆

**修复**:
```css
.guide-overlay { pointer-events: none; transition: opacity; }
.guide-bubble  { pointer-events: auto !important; z-index: 3; }
.guide-bubble * { pointer-events: auto !important; }  /* 所有后代都要 */
.guide-mask / .guide-highlight / .guide-arrow { pointer-events: none !important; }
```
```html
<!-- ❌ 不要用 Vue <transition> -->
<div v-show="visible" class="guide-overlay" :style="{ opacity: visible ? 1 : 0 }">
```

### Bug 5: storage scope 初始化 gap

刚 onboarding 完跳主页时，`_userId` 可能还没设 → storage fallback 无前缀 key；下次登录后 scope 有了 → 读写带前缀 key → **两个 key 对不上**。

**修复**: 引导标记、token、onboarded 必须用 `getGlobal/setGlobal/removeGlobal`

### Bug 6: 主页无法滚动（App.vue 根因）

**根因**: App.vue 全局 CSS 两行的"化学反应"：

```css
/* ❌ 导致内容被锁死 */
html, body, #app { height: 100%; }        /* 根元素高度固定为视口 */
html, body { overflow-x: hidden; }         /* CSS 规范副作用！*/
```

CSS 规范规定：**当一个轴显式设为非 visible，另一个轴的 computed 值从 visible 变 auto**。
`html` 同时有 `height: 100%` + `overflow-x: hidden` → html 变成固定高度的滚动容器 → body 继承 → flex 链条压扁内容 → `scrollHeight === clientHeight` → 自然滚不动。

**修复**（App.vue）：
```css
/* ✅ html 只给 body 基准高度，body/#app 用 min-height 允许内容撑开 */
html { height: 100%; }
body, #app { min-height: 100%; }

/* ✅ overflow-x:hidden 只加在 body 和 .app-shell —— 别加 html！*/
body, .app-shell { overflow-x: hidden; max-width: 100vw; }
```

**诊断命令**:
```js
// Console 执行 —— 对比 scrollHeight vs clientHeight
console.log('html', {sH: document.documentElement.scrollHeight, h: document.documentElement.clientHeight, overflowY: getComputedStyle(document.documentElement).overflowY})
window.scrollTo(0, 300); console.log('scrollY:', window.scrollY)
```

**症状**: `html.scrollHeight === html.clientHeight` 且 `window.scrollTo` 后 `scrollY === 0`

---

## 5. 数据模型速查（PostgreSQL）

### inquiry_sessions

| 字段 | 类型 | 说明 |
|---|---|---|
| id | int PK | |
| user_id | int → users.id | |
| stage | varchar(20) | initial→deepen→expand→finalize→done |
| status | varchar(20) | active / completed / abandoned |
| user_context | JSON | v_innate + 身高体重 + bazi |
| history | JSON | 分阶段问答历史 |
| answer_bank | JSON | 累积扁平答案 key→value |
| summary | JSON | 完成时 LLM 生成 `{dominant_pattern, confidence, key_findings, lifestyle_tips, next_action}` |
| completed_at | datetime | |

### cases

v_innate / v_baseline / v_current 都是五行向量 JSON `{wood: 30, fire: 27, earth: 40, metal: 3, water: 0}`

### 种子用户（从 check-db.py 实际查询）

| id | qingnang_id | nickname | onboarded | phone |
|---|---|---|---|---|
| 14 | QN-211671 | 胡运涛 | True | 13900139000 |
| 15 | QN-330152 | 胡运涛 | True | 19275990803 |
| 16 | QN-686164 | 张三 | True | 13912345678 |
| 22 | QN-956321 | 测试用户 | True | 13800138001 |

---

## 6. 调试技巧

### 手动造 JWT 测试 API（SECRET_KEY = `.env` line 3）

```python
import hmac, hashlib, base64, json, time, requests

SECRET = b"262a23b60b8af2ea58f20808f1ceb968dfe0605364401c2d8adb4059def332fd"

def b64url(d): return base64.urlsafe_b64encode(d).rstrip(b"=").decode()

header = json.dumps({"alg": "HS256", "typ": "JWT"}).encode()
payload = json.dumps({"sub": "QN-211671", "exp": int(time.time())+3600}).encode()
sig_input = f"{b64url(header)}.{b64url(payload)}".encode()
sig = hmac.new(SECRET, sig_input, hashlib.sha256).digest()
token = f"{b64url(header)}.{b64url(payload)}.{b64url(sig)}"

r = requests.get("http://127.0.0.1:8767/api/v1/assistant/inquiry/list",
                 headers={"Authorization": f"Bearer {token}"})
print(r.json())
```

### PowerShell 查端口占用

```powershell
netstat -ano | findstr :8767       # 查 PID
taskkill /F /PID 12345             # 清
```

### PostgreSQL 健康检查

```powershell
cd scripts
python check-db.py
```

### 前端 DevTools 调试引导

```js
// Console 过滤 [Guide] 看引导链路
// 手动清引导标记重触发
['guide_home_completed','guide_case_completed','guide_collect_completed']
  .forEach(k => localStorage.removeItem(k))
location.href = '/'
```

---

## 7. 目录结构

```
qingnang-app/
├── backend/                      FastAPI 8767
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── assistant.py      青囊管家 AI + 问诊（2900+ 行）
│   │   │   ├── auth.py           登录/注册
│   │   │   ├── cases.py          onboarding 建档 / 报告 / 轨迹
│   │   │   ├── notifications.py  生活提醒 / qingmeng-engine bridge
│   │   │   └── deps.py           get_current_user / get_current_case
│   │   ├── models/               SQLAlchemy（inquiry.py / case.py / user.py / ...）
│   │   └── config.py             SECRET_KEY / DEEPSEEK_API_KEY 等
│   ├── alembic/                  数据库迁移
│   └── run.py / .env
│
├── frontend/                     Vue 3 + Vite 5173
│   └── src/
│       ├── views/
│       │   ├── DashboardView.vue     主页（先天画像 + 今日建议 + 成熟度）
│       │   ├── CaseDetailView.vue    体质档案（时间线 + 先天基底）
│       │   ├── InquiryView.vue        AI 问诊 4 阶段
│       │   ├── QuestionnaireView.vue  onboarding 建档
│       │   └── CollectView.vue        采集中心
│       ├── components/
│       │   ├── GuideOverlay.vue       游戏引导气泡（跨路由分组）
│       │   ├── LayoutShell.vue        主布局（导航 + Footer）
│       │   └── QingnangAssistant.vue  青囊管家 AI 悬浮球
│       ├── stores/
│       │   ├── vector.js              体质向量（V_base / trajectory）
│       │   ├── user.js                用户信息 + isOnboarded
│       │   └── settings.js            LLM provider / 主题 / 字号
│       ├── api/client.js              axios 实例 + 所有端点封装
│       ├── utils/storage.js           ⚠️ 全局 key vs 用户 scope key
│       └── router/index.js            beforeEach 守卫（onboarding → 强制跳）
│
└── .trae/skills/qingnang-app/       ← 本 skill
    ├── SKILL.md
    ├── scripts/
    │   ├── start.ps1
    │   └── check-db.py
    └── references/
        └── quickref.md
```

---

## 8. 路由守卫规则（router/index.js）

```
未登录 + 需认证页   →  /login
已登录 + 未建档 + 非 onboarding → 强制跳 /onboarding
已登录 + 已建档 + onboarding  →  /
已登录 + 已建档 + /login     →  /
```

**新增路由**要检查 meta.fullScreen —— GuideOverlay / LayoutShell 是否挂载依赖这个标记。
