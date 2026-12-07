# spum-多端架构与运维.md — AI 协作构建多端项目的 SPUM 归约

> **节点**：PROG-030~PROG-037（多端架构 + AI 运维体系 + GPU 加速）
> **迭代**：ITER-018~ITER-026（来自 qingnang-app-core 构建+迁移工程经验）
> **核心立场**：多端项目不是"一套代码多份拷贝"——是 **G_backend / G_frontend / G_apk 三个子图通过 API 契约（σ 边界）连接的闭合多图**。配置单一信源 + 生成器 = σ 投影变换；AI 认知操作系统 + Skill 网络 = AI 作为协作者的帧协议；GPU 加速 = 多帧并行演化（每个 GPU core 跑一个知识子图的 agent）。

---

## 一、PROG-030 · 多端子图架构

### 编程学定义

多端架构 = 多个独立闭合子图 $G_i$（后端/前端/APK）通过**契约边界** $\sigma_{ij}$ 连接的 $\langle P, \varepsilon \rangle$ 子图系统。每个子图内部闭合（独立部署、独立回滚），子图间只有契约边连接。

### SPUM 归约

- 每个端 = 闭合子图 $G_i$（PROG-021 模块化）
- 子图间连接 = API 契约边界 $\sigma_{ij}$（PROG-013 类型系统的工程化）
- 契约边界满足：**只增不改**（R2 契约冻结）→ σ 边界单调递增
- 端与端之间**没有共享配置生成器**（R4 各端自治）→ 每个子图有自己的配置 σ 变换

### AI 编程启示

```
[PROG-030] 多端子图架构 → 启示：
  ✅ 后端更新了，旧 APK 照常工作（子图内部 V⁺/V⁻ 不越界）
  ✅ APK 更新了，旧服务器照常服务（契约边界单向稳定）
  ✅ 没有"同时更新"的概念（牵一发动全身 = 架构失败信号）
  ❌ 反模式：本地 generate.py 一次性生成所有端配置 → 破坏闭合子图边界
```

---

## 二、PROG-031 · API 契约冻结

### 编程学定义

`/api/v1/**` 端点集合构成**冻结契约**：
- 允许：新增端点 / 新增可选字段
- 禁止：删字段 / 改类型 / 加必填字段
- 破坏性变更 → 开 v2，v1 并行，弃用期后删除

### SPUM 归约

- 契约 = 跨子图的 σ 边界约束集
- 冻结 = σ 边界的**单调性约束**（只能加边，不能删边）
- 版本协商 = 客户端-后端的 σ 签名握手（X-Client-Version / X-API-Version）
- 弃用期 = 旧 σ 边界的逐步 V⁻ 删除窗口

### AI 编程启示

```
[PROG-031] API 契约冻结 → 启示：
  ✅ 任何后端字段变更 → 先查 docs/api/v1/schemas/*.md（契约文档）
  ✅ Phase -1 先写契约文档再搬代码 → 搬代码时不瞎改字段
  ❌ 反模式：没契约就搬代码 → 搬完发现响应结构对不上 → 重推一遍
```

---

## 三、PROG-032 · 配置单一信源与生成器

### 编程学定义

**配置单一信源**（ports.toml / version.toml / env.example.toml）+ **配置生成器**（generate.py）构成"配置 → 各端 .env/.conf"的 σ 投影变换。核心约束：**生成器职责分离**——本地只生成本地配置，服务器在服务器内生成服务器配置。

### SPUM 归约

- 配置单一信源 = σ 锚点（全局稳定节点）
- 生成器 = 从 σ 锚点到各端配置的 σ 投影变换
- 职责分离（R4）= **投影变换不跨子图边界**（本地投影只到本地子图，服务器投影只到服务器子图）
- guarded_write() 指纹哈希保护 = V⁺ 操作前的 σ 签名验证（防止手改被静默覆盖）

### AI 编程启示

```
[PROG-032] 配置单一信源 → 启示：
  ✅ 改端口只改 ports.toml → generate.py 全同步到 backend/.env + nginx.conf + systemd + vite
  ✅ 改版本号只改 version.toml → generate.py 派生到 5 处（version.json / package.json / capacitor.config / version.py / 更新响应）
  ❌ 反模式：本地 generate.py 生成服务器配置推上去 → 破坏 R4 职责分离
  ❌ 反模式：env.example.toml 里放真实 IP（如 SERVER_HOST=110.40.143.164）→ 抄一遍又硬编码回去
```

---

## 四、PROG-033 · 地址运行时下发（R3）

### 编程学定义

APK / 前端**不烧**服务器地址。运行时从后端 `/api/v1/config/runtime` 动态拉取真实域名，缓存到 Preferences/localStorage。

### SPUM 归约

- 硬编码服务器地址 = σ 边界被破坏（编译时确定的节点不应绑定到运行时 σ 值）
- 运行时下发 = 子图间动态 σ 协商（客户端启动时向后端请求 σ 边界参数）
- allowNavigation 只留 localhost = 编译时只保留最小必要 σ 边界

### AI 编程启示

```
[PROG-033] 地址运行时下发 → 启示：
  ✅ APK 可在任何服务器上运行（同一 APK 不区分环境）
  ✅ 切换服务器不需要重发 APK
  ❌ 反模式：capacitor.config.json 烧服务器 IP → 重发成本高 + 安全风险
```

---

## 五、PROG-034 · AI 认知操作系统（AGENT.md）

### 编程学定义

AGENT.md 是 AI 协作者的**认知帧协议**：六步帧（加载→对齐→推演→合规闸→执行→沉淀）+ 强制沉淀（第 6 步）。反模式黑名单 = AI 协作的 σ 约束集（禁止跨帧幻觉/禁止路径幻觉/禁止静默跳过等）。

### SPUM 归约

- AI 协作者 = 认知子图 $G_{AI}$
- 六步帧 = AI 子图的帧演化协议（PROG-008 顺序执行的 AI 版）
- 反模式黑名单 = AI 子图的 V⁻ 约束集（哪些操作不能做）
- 强制沉淀 = 帧末必须执行的 V⁺ 操作（写日志 + 提炼经验 → 反哺 G_qingnang 的 σ 锚点）
- Skill 分层网络 = AI 子图到各领域子图的 σ 投影层（路由表）

### AI 编程启示

```
[PROG-034] AI 认知操作系统 → 启示：
  ✅ AI 接手项目第一件事：读 AGENT.md + config/ports.toml + docs/api/v1/endpoints.md
  ✅ 每次改动后强制第 6 步沉淀 → 写 .workbuddy/memory/YYYY-MM-DD.md + 新反模式更新 AGENT.md
  ✅ 跨领域知识通过 Skill 网络路由（不硬编码在单一文件）
  ❌ 反模式：AI 直接开始改代码 → 不读项目结构 → 幻觉 scripts/ 目录
```

---

## 六、PROG-035 · 运维文档体积上限（R5）

### 编程学定义

运维文档（AGENT.md / skill / README）的体积上限由**关联源码规模**的对数函数动态决定：$L = \text{base} + k \cdot \log_2(N+1)$。到达上限 120% 触发压缩重构（细节进代码 / 交叉引用取代重复 / 历史进归档）。

### SPUM 归约

- 文档 = 人工认知子图 $G_{doc}$
- 源码 = 程序子图 $G_{prog}$
- $L = f(N)$ = $G_{doc}$ 的 σ 密度约束（$\sigma_{doc} \leq k \cdot \log_2(|P_{prog}|+1)$）
- 对数函数 = 边际递减效应（大项目允许更长文档，但增长速度慢于线性）
- 触发阈值 120% = σ 密度超健康边界 H → 触发 ΔS 重构

### AI 编程启示

```
[PROG-035] 体积上限公式 → 启示：
  ✅ 代码越多 → 文档越长（但对数增长，不会爆）
  ✅ 代码越少 → 文档必须越精炼（空仓库不允许 100 行 skill）
  ✅ 自动检查脚本：python config/check_docs_size.py --fix
  ❌ 反模式：运维文档无限膨胀 → 2026-10 旧仓 AGENT.md 从 50 行涨到 300 行，90% 重复
```

---

## 七、PROG-036 · 经验沉淀机制

### 编程学定义

**强制沉淀流程**（AI 帧协议第 6 步）：每次对话结束前，必须回顾改动 → 写当日日志 → 提炼长期记忆 → 更新反模式黑名单。日志格式固定（症状 / 根因 / 修复 / 反模式编号）。重复 2-3 次的坑 → 提炼为 MEMORY.md 锚点 → 更新 AGENT.md 反模式。

### SPUM 归约

- 经验沉淀 = AI 子图 $G_{AI}$ 的**跨帧学习**（PROG-027 预训练的 AI 协作版）
- 当日日志 = 逐帧 σ 累积（每帧的 V⁺/V⁻ 操作记录）
- MEMORY.md = 收敛后的稳定 σ 密度（长期记忆 = 稳定态）
- 反模式黑名单 = AI 子图的 V⁻ 禁止集（什么操作永远不能做）

### AI 编程启示

```
[PROG-036] 经验沉淀 → 启示：
  ✅ 没有沉淀的 AI 协作是"每次从零开始"
  ✅ 日志格式固定 → AI 能读懂 + 未来项目能复用
  ❌ 反模式：AI 改完代码不写日志 → 下次换模型踩同一个坑
```

---

## 七（二）、PROG-037 · GPU 加速的 AI 运维并行

### 编程学定义

**Skill 网络 GPU 并行**：将 Skill 分层网络的每个知识子图（qingnang-core hub / backend / frontend / deploy / config）作为独立 agent 的认知上下文，在 GPU 上并行运行多 agent，通过交叉引用边做帧间同步。线性工作流（单 AI 串行加载 skill）→ 交互式工作流（多 AI 同时持有子图、并行演化）。

### SPUM 归约

- 当前线性工作流 = 单帧序列 τ₁ → τ₂ → τ₃（PROG-008 顺序执行）
- 交互式工作流 = 多帧并行 τ₁ᵃ, τ₁ᵇ, τ₁ᶜ（PROG-014 并发）
- 每个 Skill = 一个 AI agent 的**认知子图** $G_{skill}$
- GPU 多 core = 多帧并行的物理实现（τ₁ᵃ 在 CUDA core 1，τ₁ᵇ 在 CUDA core 2）
- 交叉引用表 = **帧间同步边** $\sigma_{ij}$（PROG-015 同步——在 σ 边界处对齐）
- CONTRACT.md R0-R4 = **全局帧不变量**（每帧都检查，防止多 agent 演化出不一致拓扑）

### GPU 不是用来做什么

```
❌ 不是把 markdown 文件塞进 VRAM（那是对 GPU SIMT 架构的误解）
✅ 是把每个 skill 的知识子图 → 一个 agent 的 system prompt / RAG context
✅ 是多个 agent 在同一时刻并行推理（每个 core 一个 agent）
✅ 是 agent 间通过交叉引用 σ 边做同步
```

### 实现路径

| 阶段 | 做什么 | SPUM 对应 |
|---|---|---|
| **Phase 0 ✅** | Skill 分层网络 + 交叉引用 | 软件地基：每个 skill = 独立子图 |
| **Phase 1** | 单 GPU 多 agent 进程池（Ray / asyncio） | PROG-014 并发：同构多帧并行 |
| **Phase 2** | 跨 GPU 子图并行（多卡） | PROG-014 + dv/dt≤const：每卡帧数上限 |
| **Phase 3** | Skill 蒸馏成 embedding 图 | σ 压缩：离散知识子图 → 连续向量空间 |

### 瓶颈

- **帧间同步开销**（PROG-015）：后端 agent 加了新端点 → 前端 agent 和契约 agent 必须暂停当前帧、同步变更、确认不冲突 → 才能继续。同步是 CPU 操作，不受 GPU 加速
- **Sweet spot = 4-8 个并行 agent**：再多同步开销超过并行收益
- **全局帧不变量检查**（CONTRACT R0-R4）：每帧都必须检查，不受并行影响——这是帧演化的约束条件

### AI 编程启示

```
[PROG-037] GPU 加速 AI 运维 → 启示：
  ✅ Skill 网络天然为并行设计——交叉引用表就是 agent 间通信协议
  ✅ 多 agent 并行后，"一个 AI 装所有帽子"的认知过载问题消失
  ✅ 同步边界 = API 契约 σ_ij——不是每个 agent 都能改它
  ❌ 不要试图让 GPU 做帧间同步——那是 CPU 的活
  ❌ 超过 8 个 agent 并行收益递减——同步开销 > 并行收益
```

---

## 八、ITER-018~025 · 青囊项目迭代经验

> 来自 qingnang-app-core 构建（2026-10-15/16）。每条经验可归约到上面的 PROG-030~036 节点。

### ITER-018 · systemd WorkingDirectory 缺失 → LLM 静默跳过

- **症状**：换豆包接入点后 LLM 全 fallback 规则引擎，无报错
- **根因**：systemd unit 没 WorkingDirectory → uvicorn cwd=/ → pydantic_settings 找 /.env → DEEPSEEK_API_KEY 空
- **修复**：WorkingDirectory=/home/ubuntu/qingnang-app-core/backend
- **归约**：[PROG-032] 配置生成器的 cwd 假设 → 运行时边界检查遗漏
- **反模式**：#7

### ITER-019 · nginx sites-enabled 留 .bak → 新配置被忽略

- **症状**：nginx -t 通过，但 nginx 行为和新 conf 不一样
- **根因**：nginx include * 加载全部文件 → 旧 .bak 里多一个 listen 80 → 新 conf 被忽略
- **修复**：sudo rm -f /etc/nginx/sites-enabled/*.bak*
- **归约**：[PROG-030] 多端子图边界 → 部署子图残留 V⁻ 元素
- **反模式**：#6

### ITER-020 · chat_stream.py 和 chat.py 不对称 → 对话窗口显示 JSON 代码

- **症状**：青囊管家回复变成原始 JSON 文本
- **根因**：chat_stream.py 漏 response_format=json_object + 漏 extract_json + done payload 缺字段
- **修复**：两个文件必须对称（response_format / extract_json / done payload 全对）
- **归约**：[PROG-031] API 契约冻结 → 同功能的两个端点必须保持字段对称
- **反模式**：#8

### ITER-021 · generate.py 职责分离漏洞 → 本地生成推服务器配置

- **症状**：本地改了 generate.py 的 env=server 分支 → 推到 Gitee → 新服务器 clone 后自动生效
- **根因**：职责边界不明确 → 本地和服务器的配置生成器共享同一代码路径
- **修复**：generate.py 重写 → env=local 只生成本地，env=server 在服务器内跑
- **归约**：[PROG-032] 配置生成器 σ 投影不能跨子图边界
- **反模式**：#11

### ITER-022 · 配置真源硬编码服务器 IP → 抄一遍硬编码回去

- **症状**：env.example.toml 写了 SERVER_HOST=110.40.143.164 → 新开发者抄到自己的 env.local.toml → 打包进 APK
- **根因**：example 文件不是纯占位符
- **修复**：改 CHANGE_ME_SERVER_HOST（R3 约束）
- **归约**：[PROG-032] 配置单一信源的边界条件 → 占位符必须绝对占位
- **反模式**：#12

### ITER-023 · 运维文档无体积限制 → 无限膨胀

- **症状**：旧仓 AGENT.md 从 50 行涨到 300 行，skill 从 30 行涨到 150 行，90% 内容重复
- **根因**：没有体积上限约束 + 每次踩坑加一条反模式 → 没有压缩重构机制
- **修复**：R5 公式 $L = \text{base} + k \cdot \log_2(N+1)$ + check_docs_size.py 自动检查 + 三原则压缩
- **归约**：[PROG-035] 文档 σ 密度约束
- **反模式**：#14

### ITER-024 · AI 没读项目结构就开始改代码 → 幻觉 scripts/ 目录

- **症状**：AI 试图跑 scripts/deploy.py，实际不存在（真实工具是根目录 deploy_helper.py）
- **根因**：AI 启动时没读 AGENT.md + 没 LS 看目录结构
- **修复**：帧协议第 1 步强制加载 AGENT.md + 强制 Glob 验证文件存在
- **归约**：[PROG-034] AI 认知帧协议 → 加载步骤必须先于执行步骤
- **反模式**：#5

### ITER-025 · AI 改完代码不写日志 → 下次换模型踩同一个坑

- **症状**：同一会话内不同 AI 助手重复踩同一个坑（systemd WorkingDirectory、nginx .bak、chat_stream 不对称）
- **根因**：没有强制沉淀机制
- **修复**：帧协议第 6 步强制沉淀 + .workbuddy/memory/ 日志格式 + 反模式黑名单
- **归约**：[PROG-036] AI 经验沉淀 = 跨帧 σ 累积
- **反模式**：#（每次不沉淀 → 自动新增反模式编号）

---

## 九、编程学映射（R1-R9）

| 根节点 | 多端架构/运维的编程学映射 |
|---|---|
| R1 ⟨P, ε⟩ | 三端子图 $G_{backend} \cup G_{frontend} \cup G_{apk}$ 通过契约边 $\sigma_{ij}$ 连接 |
| R2 V⁺/V⁻ | 部署 = V⁺ 子图切换；回滚 = V⁻ 撤销 V⁺；配置生成 = σ 投影变换 |
| R3 离散帧 τ | AI 协作帧协议（六步）= AI 子图的帧演化 |
| R4 dv/dt≤const | generate.py guarded_write() = 单帧配置变更上限 |
| R5 不完美定理 | AI 幻觉 = 不完美定理的 AI 协作版；运维文档膨胀 = σ 漂移 |
| R6 S 向量 | 项目健康向量：契约冻结度 / 配置一致性 / 反模式黑名单完整度 |
| R7 健康多面体 H | 运维健康态 = 所有端点 200 + LLM 通 + 反模式全检查过 |
| R8 ΔS | 压缩重构 = ΔS 推动文档/架构回到 H |
| R9 σ | 配置生成密度 = 单一信源锚点数 / 派生目标数 |

---

## 十、跨模块连接

| 模块 | 关联 |
|---|---|
| 程序网络（PROG-001~004） | 多端子图架构 = 闭合子图边界的工程化 |
| 软件演化（PROG-020~022） | 配置生成器 = 架构分层的 σ 投影 |
| 大模型与AI（PROG-026~029） | AI 认知操作系统 = AI 作为协作者的帧协议 + 沉淀 = 跨帧 σ 累积 |
| 并发与状态（PROG-014~016） | 各端独立部署 = 多帧并行；契约冻结 = 帧对齐约束 |
| 迭代协议（ITER-001~017） | ITER-018~025 补充 AI 协作运维维度 |
| 五形 | 配置生成 = 木形（骨架）+ 水形（链式投影）+ 火形（∇σ 驱动压缩重构）|

---

## 十一、迭代协议

本模块通过 迭代协议.md (source repository only) 回流。**下一次构建新项目时**：

1. 先立 PROG-030~036 节点（本模块）作为认知锚点
2. 用 ITER-018~025 作为反模式检查清单
3. 构建过程中产生的新经验 → 通过迭代协议回流 → 新增 ITER-NNN
4. 若产生无法归约到 PROG-030~036 的新概念 → 新增 PROG-037+
