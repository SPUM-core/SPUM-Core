# 青囊项目速查表（references）

## API 端点速查

### 青囊后端 8767

| 方法 | 路径 | 说明 | 文件位置 |
|---|---|---|---|
| POST | `/api/v1/auth/register` | 注册 | auth.py |
| POST | `/api/v1/auth/login` | 登录 → JWT | auth.py |
| GET | `/api/v1/auth/me` | 当前用户 | auth.py |
| POST | `/api/v1/cases/onboard` | 建档（基础信息 + 体质画像） | cases.py |
| GET | `/api/v1/cases/today` | 今日建议（向量 + 成熟度） | cases.py |
| GET | `/api/v1/cases/report` | 综合报告 PDF | cases.py |
| POST | `/api/v1/cases/train` | 向量微调训练 | cases.py |
| GET | `/api/v1/cases/trajectory` | 时间线向量轨迹 | cases.py |
| POST | `/api/v1/observations` | 采集日常观测 | observations.py |
| POST | `/api/v1/observations/ai-note` | AI 生成备注 | observations.py |
| GET | `/api/v1/assistant/inquiry/list` | 当前用户的问诊 session（completed） | assistant.py:2954 |
| POST | `/api/v1/assistant/inquiry` | 启动新问诊 | assistant.py |
| GET | `/api/v1/assistant/inquiry/{sid}` | session 详情 | assistant.py:3161 |
| POST | `/api/v1/assistant/inquiry/{sid}/answer` | 回答当前问题 | assistant.py |
| POST | `/api/v1/assistant/chat` | 青囊管家自由聊天 | assistant.py |
| GET | `/api/v1/assistant/reasoning/lifestyle` | 每日生活提醒（调 qingmeng-engine） | assistant.py |
| GET | `/api/v1/assistant/settings` | LLM provider / 主题 / 字号 | settings |

### qingmeng-engine 8000

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/v1/chat` | 同步 chat（支持 provider_override） |
| POST | `/v1/chat/stream` | SSE stream（支持 provider_override） |
| GET | `/health` | 健康检查 |

---

## 前端 Storage Key 速查（`utils/storage.js`）

### 全局 key（`getGlobal / setGlobal / removeGlobal`）—— **无 scope 前缀**

| Key | 类型 | 说明 |
|---|---|---|
| `qn_token` | string | JWT access token |
| `qingnang_onboarded` | `"true"` | 建档完成标记 |
| `guide_home_completed` | `"1"` | 主页引导完成 |
| `guide_case_completed` | `"1"` | 体质页引导完成 |
| `guide_collect_completed` | `"1"` | 采集页引导完成 |
| `fresh_from_onboarding` | `"1"` | onboarding 刚完成 → 强制清引导标记 |
| `qingnang_settings` | JSON | llm_provider / theme / fontSize |

### 用户 scope key（`get / set / remove`）—— **自动加 `qn:{userId}:` 前缀**

| SubKey | 说明 |
|---|---|
| `v_base` | 先天五行向量缓存 |
| `v_baseline_{date}` | 基准线（训练后） |
| `v_current_{date}` | 当前向量 |
| `maturity_report` | 成熟度报告缓存 |
| `today_advice_cache` | 今日建议（按日期 + provider 分桶） |

---

## GuideOverlay GUIDE_GROUPS selector 映射

| 路由 | 步数 | selector | 说明 |
|---|---|---|---|
| `/` home | 6 | `.layout__nav` | 主页导航 |
| | | `.page.home .hero-row` | 先天画像卡 |
| | | `.page.home .todo-grid` | 今日建议 |
| | | `.assistant-root .fab` | 青囊管家 FAB |
| `/case` case | 5 | `.layout__nav a[href="/case"]` | 体质页导航 |
| | | `.page.case .tl-wrap` | 报告时间线 |
| | | `.page.case .foundation-wrap .clickable-card` | 先天基底卡 |
| `/collect` collect | 3 | `.hero-cta-btn` | 数据采集 CTA |
| | | `.page.collect-entry` | 采集中心 |

---

## LLM Provider 三层映射

```
前端 Settings    →    后端 assistant.py    →    qingmeng-engine
settings.llm_provider    payload.provider_override    model.py chat_messages()
───────────────────    ──────────────────────────    ───────────────────────
"spum" (默认)           直接字符串                    provider_override
                        如果为空 → 读 env LLM_PROVIDER
                        如果是 "deepseek" 但没 API key → 降级 Ollama
```

---

## 向量格式

所有五行向量都是 JSON：

```json
{"wood": 30, "fire": 27, "earth": 40, "metal": 3, "water": 0}
```

归一化到和=100。不足五行时用补零。
