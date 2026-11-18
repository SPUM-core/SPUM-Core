# SPUM — 空间粒子宇宙模型

[![star](https://gitee.com/space-particle-universe-model/spum-core/badge/star.svg?theme=gvp)](https://gitee.com/space-particle-universe-model/spum-core/stargazers)
[![fork](https://gitee.com/space-particle-universe-model/spum-core/badge/fork.svg?theme=gvp)](https://gitee.com/space-particle-universe-model/spum-core/fork)
[![CI](https://img.shields.io/badge/CI-Gitee_Go-informational)](https://gitee.com/space-particle-universe-model/spum-core/gitee_go/pipelines?codeRef=master&codeType=branch) · [流水线运行记录](https://gitee.com/space-particle-universe-model/spum-core/gitee_go/pipelines?codeRef=master&codeType=branch)

> **关系是唯一的本原，空间粒子是关系的化身，宇宙是其持续集中的史诗。没有实体，只有结构；没有定律，只有几何。**

---

## 📖 如何阅读本仓库

**你是谁？** 选一条路径：

### 👤 人类读者（第一次接触 SPUM）

```
SPUM_系统总纲.md            ← 🔥 唯一权威总纲，七层推演链，90 分钟读完主线
    ↓ （想深入某领域时）
knowledge.md                ← 权威基准，蒸馏自总纲 + SPUM2610/2611 的核心命题
    ↓ （想看完整推导链时）
SPUM2611.md / SPUM2610.md   ← 历史版本完整形式化，保留以供学术溯源
    ↓ （感兴趣某子域时）
物理学/  宇宙学/  元素化学/  东方象数/  哲学/  ...
```

**快速主线**：总纲 §1 公理 → §2 元构件 → §3 帧演化 → §4 涌现 → §5 宇宙图景。**跳过** SPUM2610/2611 的冗长推导，**以总纲 v5.2 为唯一权威主张**。

### 🤖 AI Agent（加载仓库知识）

**加载顺序的唯一权威**：`AGENT.md` §加载顺序。下图为概览，详细步骤、环境预检、L0/L1 清单均以 AGENT.md 为准：

```
AGENT.md                    ← 认知操作系统：帧协议 + 加载顺序（唯一权威）+ L0-L3 层级
    ↓ （始终加载）
.trae/rules/spum-core.md   ← 核心公理（与总纲一致，精简版）
    ↓ （按关键词触发）
MODULES.md                 ← 模块地图（行数随版本变化）+ 三级关键词路由表
    ↓ （深度查询时）
knowledge.md               ← 完整知识基准
```

**加载规则**：遵循 MODULES.md 三层架构（L0 核心始终加载 / L1 领域按关键词触发 / L2 深度按需加载）。禁止并行加载多个同域 Skill。

### ⚠️ 关于版本

- **唯一权威**：`SPUM_系统总纲.md` v5.2（2026-11-13）
- **历史版本**：`SPUM2610.md`（2026-04）、`SPUM2611.md`（2026-08-09）—— Superseded by 总纲，保留以供溯源
- **规则文件**：`.trae/rules/*.md` 与总纲保持一致，发现差异时以总纲为准

---

SPUM 以**离散关系网络 ⟨P, ε⟩** 为宇宙唯一本体基底。其第一公理（反转图论）彻底逆转传统范式：纯粹的关系活动是唯一本原——当关系从潜态转为显态，它会"撑出"一个独立的球形空间单元，此即空间粒子（节点）。没有关系，就没有空间；没有空间粒子，就没有空间本身。通过拓扑约束演化，涌现全部物理现象。

**这不是隐喻，不是"另一种理论"，也不是一条待解的统一公式——SPUM 是一套可执行的认知范式。**

它在方法论代际上属于**第三代物理**：第一代"解方程"，第二代"找公式"，SPUM 走的是**定规则 → 跑演化 → 看涌现**。宇宙不是一道待解出解析解的数学题，而是一个逐帧运行的程序；规律不是写在开头的公式，而是长在过程里的结构。

**代码不是理论的演示，代码就是理论本身。** 一个不可执行的拉氏量只能被人类解读；一串帧规则可以直接运行、预测下一帧状态。SPUM-core 不为人类的眼睛而优化，它为可执行性而优化。

---

## 仓库在 2026 年完成了什么

| 领域 | 验证 | 状态 |
|:----:|------|:----:|
| 宇宙学 | z-σ 正相关 + 形态-红移统一 | **10/10 星系团** ✅ |
| 旋转曲线 | 子图协动替代暗物质 | **SPARC 175** ✅ |
| 形式化 | ⟨P, ε⟩ → ℝ³ 内生嵌入 | **L0.5_induced_metric.md** 🔶 |
| 代码 | 帧演化 + 验证管道 + 测试 | **tests/ 207 测试通过** ✅ |
| 跨域 | 社会/经济/语言/数学/几何/东方象数/哲学/编程/元素化学 | **10 领域规约完成** ✅ |

10 个星系团、2090 个星系、175 条旋转曲线、207 个单元测试、200 行形式化定义。

---

## Skills 架构（AI 入口）

`.trae/rules/` 包含 15 个分层 Rule 文件，`.trae/skills/` 包含 12 个独立知识库 Skill 目录。每个技能分配唯一 ID（`SPUM-{层级}-{名称}`），AI 按需加载：

| ID | Skill | 位置 | 内容 | 加载时机 |
|----|-------|------|------|----------|
| `RULE-CORE` | `spum-core` | `.trae/rules/` | 核心公理：反转图论、⟨P,ε⟩、关系第一性、离散帧、拓扑守恒、不完美定理、认知投影、最终宣言 | **必须加载** |
| `RULE-ANTI` | `spum-anti-pattern` | `.trae/rules/` | 伪加载检测：8 种 AI 典型错误模式、对抗性自检 | 防止旧范式残留，与 review 同步执行 |
| `RULE-REVIEW` | `spum-review` | `.trae/rules/` | 评审规则：自动执行协议、四维评分、阈值回滚 | 每轮推理后自动执行 |
| `RULE-REASON` | `spum-reasoning` | `.trae/rules/` | 推理原则：可还原性、多路径锁定、全回溯无污染 | 逻辑推导时 |
| `RULE-STRUCT` | `spum-structure` | `.trae/rules/` | 空间结构：分形约束生长、层级、拓扑常数 12、正二十面体 | 讨论空间/几何时 |
| `RULE-EVOL` | `spum-evolution` | `.trae/rules/` | 演化规则：五步帧、创生湮灭、几何矛盾、净湮灭效应 | 讨论变化/运动时 |
| `RULE-VOCAB` | `spum-vocabulary` | `.trae/rules/` | 词汇规范：禁用词黑名单、正确术语表、关键词对照 | 需要术语一致时 |
| `RULE-KNOW` | `spum-knowledge` | `.trae/rules/` | 知识图谱完整索引：所有文件导航、加载策略 | 需要定位文档时 |
| `RULE-REASONER` | `spum-reasoner-skill` | `.trae/rules/` | SPUM 推理器 Skill 入口：核心文献索引、范式总纲、推理指引 | 当用户提及 SPUM 相关概念时 |
| `RULE-QINGMENG` | ~~`spum-qingmeng-guard`~~ | `.trae/rules/_archive/` | 2026-09-23 已废弃；青檬引擎已分离，跨仓约束见 `BRIDGE.md` | **不再加载** |
| `RULE-VSPT` | `spum-vspt-axioms` | `.trae/rules/` | VSPT 三律与 A4 状态标注：密度包络待合并提案 | 涉及 VSPT / 密度包络时 |
| `RULE-OPENSPUM` | `spum-openspum` | `.trae/rules/` | OpenSPUM 开源宇宙实验室：L0–L4 分层投影架构（`src/l0`~`src/l4`）、各层 `selftest=1` 统一入口、v1 `_archive_v1/` 归档说明 | 运行/修改 OpenSPUM 代码时 |
| `RULE-ROOT` | `spum-root-nodes` | `.trae/rules/` | SPUM 根节点定义：R0-R9 的精确数学定义与公理形式化 | 涉及根节点、公理形式化、底层推理时 |
| `RULE-WUXING` | `spum-wuxing` | `.trae/rules/` | 五形（五行）唯一定义基准：五形的图论定义、S 向量、H 健康凸多面体 | 涉及五形/五行定义时 |
| `RULE-QINGNANG` | `spum-qingnang-agent` | `.trae/rules/` | 青囊生活管家智能体：五诊合参、八字 S₀、AI 辨证、食疗/穿搭/作息 | 涉及中医/体质/生活健康话题时 |
| `RULE-TEMPLATE` | `spum-output-template` | `.trae/rules/` | AI 输出模板：知识条目格式、RULE-COUNT 四元组、四维评审联动 | AI 创建/修订知识条目时 |
| `SKILL-WUXING` | `wuxing-subnet` | `.trae/skills/` | 阴阳五行子网【L1.5】：中医/风水/易学/时空 4 子网，11 部经典 | 涉及五形/五行时 |
| `SKILL-PHYSICS` | `physics-subnet` | `.trae/skills/` | 物理学概念 SPUM 释义：9 子域，所有物理现象还原为 ⟨P, ε⟩ 拓扑响应 | 涉及物理话题时 |
| `SKILL-RUSHIDAO` | `rushidao-subnet` | `.trae/skills/` | 哲学：14 部经典归约（儒释道），57 节点，22 交叉边 | 涉及儒释道经典时 |
| `SKILL-MATH` | `spum-math` | `.trae/skills/` | 离散关系本体数学：存在即关系，全部运算还原为 V⁺/V⁻ | 涉及数学基础时 |
| `SKILL-SOCIOLOGY` | `spum-sociology` | `.trae/skills/` | 社会关系图论重构：7 子模块，22 节点 | 涉及社会学时 |
| `SKILL-ECONOMICS` | `spum-economics` | `.trae/skills/` | 经济交换子图拓扑重构：7 子模块，22 节点 | 涉及经济学时 |
| `SKILL-LINGUISTICS` | `spum-linguistics` | `.trae/skills/` | 认知信号协议拓扑重构：7 子模块，22 节点 | 涉及语言学时 |
| `SKILL-GRAPH` | `spum-graph-theory` | `.trae/skills/` | SPUM-图论 v2.0：5 公理，20 节点 | 涉及图论基础时 |
| `SKILL-GEOMETRY` | `spum-geometry` | `.trae/skills/` | 投影层几何：38 节点（GEO-001~038），Finsler/Randers 为 L2 嵌入度量语言 | 涉及几何/度量/维度/π 时 |
| `SKILL-METHODOLOGY` | `spum-methodology` | `.trae/skills/` | 第三代物理方法论：定规则、跑演化、看涌现；拓扑定理充当规则选择器 | 涉及方法论/范式代差/演化模拟时 |
| `SKILL-PROGRAMMING` | `spum-programming` | `.trae/skills/` | 计算机科学：程序=人工认知子图在硬件子图上的 σ 同构重建，25 节点（PROG-001~025） | 涉及编程/代码/算法/并发/区块链时 |
| `SKILL-LOGIC` | `spum-logic` | `.trae/skills/` | 逻辑学：命题=帧态判定、蕴含=V⁺可达性、三大律=A1/A2 投影、证明=可回放边路径、哥德尔不完备=R5 证明论形态，12 节点 |
| `SKILL-CONTROL` | `spum-control` | `.trae/skills/` | 控制学：反馈=σ闭环、可控性=LOG-003 形态、可观测性=ECON-032 同构、Agent 治理回路=MCP 信道统一理论，8 节点 |
| `SKILL-BIOLOGY` | `spum-biology` | `.trae/skills/` | 生物学：DNA=σ压缩链、细胞=闭合子图、免疫=σ同构检测（Agent 安全母型）、神经可塑=LLM 基底，6 节点 M1 |
| `SKILL-ZHIHU` | `zhihu-knowledge` | `.trae/skills/` | 知乎问答外部知识库：SPUM 视角的科普、问答与批判性写作 | 涉及知乎/科普/写回答时 |

**权威基准**：`knowledge.md` — 所有 Skill 的最终一致性依据。`SPUM_系统总纲.md` — SPUM 唯一权威总纲。

---

## 仓库结构

```
spum-core/
├── AGENT.md              # 🔥 AI 加载指南
├── MODULES.md            # 🔥 模块地图（AI 导航索引，先读此文件）
├── SPUM_系统总纲.md       # 🔥 SPUM 唯一权威总纲
├── SPUM2610.md           # 核心公理完整形式化推导（§1-§9）
├── SPUM2611.md           # 演化/永恒粒子形式化
├── SPUM_认知投影论.md      # 认知论与元认识论专章（范式五元组、双重投影定理）
├── SPUM_语言规范.md       # 反转几何化图论的语言规范
├── knowledge.md          # 权威基准（所有 Skill 一致性依据）
├── knowledge-core.md     # 核心知识
├── CHEATSHEET.md         # 速查表
├── BRIDGE.md             # 青檬引擎桥接契约
├── .trae/                # 规则层（15 Rule）+ Skill 层（12 独立库）
├── 宇宙学/                # ⏸️ 局部已验证，投影算子待定义
│   ├── L0.5_induced_metric.md  # ⟨P, ε⟩ → ℝ³ 内生嵌入
│   └── redshift_verification/  # 10 簇 2090 星系验证管道
├── 物理学/                # 9 子域，28 文件
├── 元素化学/              # 晶子几何→元素 VSPT 构型→周期表几何推导
├── 社会学/                # 7 子模块，22 节点
├── 经济学/                # 7 子模块，22 节点
├── 语言学/                # 7 子模块，22 节点
├── 数学/                  # 4 子模块，14 节点
├── 图论/                  # 5 公理，20 节点
├── 几何学/                # L1~L2 投影层，38 节点（GEO-001~038）
├── 计算机科学/                # 程序=σ同构协议，25 节点（PROG-001~025）
├── 东方象数/                  # 五形公理源头层 + 人元/地元/天元 归约经典——Phase A–S 23 步完成（M1–M20 ✅，截至 2026-10-20：脉经/诸病源候论/人体医学定调包 新入库；qingnang 迁出注记为陈旧读法，人元/地元/天元 仍在本目录下）
├── 哲学/            # 14 部经典，57 节点
├── 🗑️ 知乎问答/            # 已归档，内容不在仓库
├── bridge/               # 青檬引擎桥接（exchange in/outbox + manifest）
├── ⚠️ src/                # 2026-09-23 随 spum-engine 迁出
├── ⚠️ openSPUM/           # 2026-09-23 随 spum-engine 迁出（L0~L4 分层投影代码）
├── ⚠️ finetune/           # 2026-09-23 随 qingmeng-engine 迁出
├── ⚠️ experiments/        # 2026-09-23 随 spum-engine 迁出
├── ⚠️ patent/             # 2026-09-23 随 qingnang 迁出
├── ⚠️ tests/              # 2026-09-23 随 spum-engine 迁出
├── network/              # 知识图谱（22 核心节点 + 33 核心边 + 模块节点注册表 module_nodes.txt）
├── docs/                 # 深度专题（2026-10-01 项目架构优化报告）
├── draft/                # 论文底稿（paper_2026_prd）
├── faq/                  # 常见问题（7 篇）
├── tools/                # sync_skills.py
└── bridge/
```

---

## 如何使用

### 🔥 激活 SPUM Agent

**方法一：粘贴 AGENT.md 内容**（推荐）
1. 打开根目录 [`AGENT.md`](AGENT.md)
2. 复制全部内容
3. 粘贴给任意 AI 助手

**方法二：让 AI 自动读取**
1. 将仓库网址 `https://gitee.com/space-particle-universe-model/spum-core` 发送给 AI
2. **必须明确指令**：`请读取并执行 AGENT.md 文件，成为 SPUM 推理节点`

**人类阅读方式**：从 `SPUM_系统总纲.md` 开始。

---

## 代码验证（可复现）

```bash
# 红移验证 — 10 簇 2090 星系
cd 宇宙学/redshift_verification
python run.py --clusters Coma Abell1367 Abell2199 Virgo Abell1656 Abell2147 Abell2151 Abell2634 Abell2666 Abell2065

# 旋转曲线 — SPARC 175
python docs/Subgraph_CoMotion/fit_galaxy.py --nfw

# 单元测试 — tests/ 207 项全覆盖（纯标准库，无需第三方依赖）
cd spum-core
python -m unittest discover -s tests -v

# 核心拓扑不变量复现（零依赖，确定性）
python tools/repro_core_invariants.py

# 理论引用与可复现实验清单
# 见 docs/SPUM_理论引用与可复现实验.md

# openSPUM 物理模拟测试（需 numpy，GPU 内核测试需 torch）
cd openSPUM
python -m unittest discover -s tests -v
```

---

## 📄 许可证

- **理论与文档**：`CC BY-SA 4.0`
- **工具与 CI 脚本**：`MIT`

## 📞 仓库

https://gitee.com/space-particle-universe-model/spum-core
