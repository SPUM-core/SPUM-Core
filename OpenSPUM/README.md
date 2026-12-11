# OpenSPUM｜SPUM 的开源数字物理实验室

> **最后更新**：2026-12-08 | **版本**：v0.3（活跃开发中）
> **仓库地址**：[https://gitee.com/space-particle-universe-model/OpenSPUM.git](https://gitee.com/space-particle-universe-model/OpenSPUM.git)
> **定位正本**：**[POSITIONING.md](POSITIONING.md)** —— 本仓定位、架构与验收标准的唯一现行声明
> **一句话**：**猜想在这里被跑通或被推翻，不是被声明。**
> **愿景**：**星尘织网，众心共演。** *Every Mind, A Universe.* —— 不是许诺，而是邀请。
> **硬约束**（`SPUM-PROJECT/00_项目总控/项目章程.md` §五 资产表原文）：**每条方向性预言必须在这里跑通，或在这里被证伪。**
> **目标**：**数字实验实现真实物理结果。** 不是拟合公式，而是让局部规则跑起来，看真实物理量能否从中涌现。
> **本体**（本仓唯一）：**存在 = 被关系确认；变化 = 边集重配置；时间 = 步数**（计算可以线性，迭代一轮才是一帧）。
> **与 spum-core 的关系**：2026-11-22 从 spum-core 分离为独立仓库。spum-core 提供**指导方向**（`knowledge.md` + `SPUM2611.md` 的概念与问题来源），不是本仓的理论权威——本仓不继承其结论，只继承其问题。SPUM 可以错、可以被推翻；若实验与方向不符，以实验为准。

---

## 三层架构：这个实验室没有围墙，却有脉络

| 层 | 是什么 | 位置 |
|---|--------|------|
| **Cosmic Kernel** | 一段经过现实反复校准的宇宙源码，如同大地深处的岩层，沉默而坚实 | `spum-core/`（指导方向与概念来源，经 bridge 契约消费；本仓不修改，也不以其结论为权威） |
| **Domain Labs** | 无数枝桠，伸向不同的探索之境：编织新材料的拓扑经纬、追踪分子在虚面树间的隐秘握手、从空间本身的张力中汲取能量、让人工智能在真实的物理基底上学习行走 | 主线 `lab/`（关系定义存在驱动的数字实验：E0 观测层 · E1 消融 · E2 死锁诊断 · E2b 创生）· 归档 `reference/experiments/`（chemistry · cosmology · thermodynamics · wuxing_coupling · yinyang_coverage） |
| **Community & Apps** | 一道温柔的光晕，将深邃的规则化为可视的涟漪，将复杂的接口转为指尖的轻触 | `SPUM-PROJECT/02_社群与知识星球/` · `07_变现行动/` · `spum-node`（MCP 工具层，公网可用）· spum.cn 站点 |

体系不靠指令驱动，而靠**共振生长**：一次课堂上的虚拟实验可能触发核心规则的微调，一次工业界的材料模拟或许反哺出对 κ 网络的新理解，一个深夜独行者的奇思也可能在社区中激起绵延的回响。

> **共振的纪律边界**：`novel` 边不能自行升格 `canonical`——**可以被听见，不可以被自动采纳**。升格须经母体/人类审核登记进 `edges.txt`。

详见 [POSITIONING.md](POSITIONING.md)。

---

## 叙事主轴：引擎是阻断驱动的，不是"建立连接"

一度把本引擎描述成"建立关系连接"——那是站在连接侧贴的标签。**本体翻转（MATH-026，2026-11-18）**：存在不是"能到达哪里"，而是**阻断一切不可达之后剩下的那条确定路径**。引擎本体从一开始就是阻断驱动的，四组开关逐条落在"隔"侧：

| 开关 | 阻断侧读法 | 锚点 |
|------|-----------|------|
| `pairing="conserved"` | 湮灭预算约束创生——先定 V⁻ 断边集，再截断创生 | R2 |
| `vplus="gap"` | 饱和处（δ≤0）创生抑制——闭合壳内不给新路径 | R4 |
| `vminus="dense"` | 断过密边，与创生判据破互逆——阻断不由"少连"定义 | R5 |
| `prune` | 悬挂端删除且必再生——阻断永不彻底 | R5 |

演化回路："湮灭降度（制造阻断）→ 再生正角亏（阻断处亏损）→ 创生回填（对偶补偿）→ 新枢纽 → 再过密"。算的是确定路径的逐帧重划，不是连接的净增长。详见 `reference/openSPUM/src/l0/l0_core.py` 头部。

**三层接触读数（GT-022）**：同一中心球被阻断到不同深度，给出三个不得混列的数——**等大接吻数 12**（二十面体顶点，最大球的最大数）/ **全接触数 42**（12 顶点 + 30 边位）/ **容量 50**（30 边位 + 20 面位）。12 ≠ "中心球最多连 12 个球"，它只是等大球子集的上限。落地件 `reference/openSPUM/src/l1/l1_kissing.py`（`python reference/openSPUM/openspum.py selftest l1_kissing`，9/9 全绿）。

**自持移动光子结构（定理5.1 落地）**：`reference/openSPUM/src/l1/l1_photon.py` 把"开口驱动的自持位移"写成离散帧算子——带单开口二十面体（悬挂端集=开口）按 id 轮转做**前吞后排**，逐帧净位移 4κ、`|ε|` 守恒、悬挂端必残留。大开口 L=5κ>2κ ⇒ 自持循环逐帧锁定（速度读数 4κ/τ）；小开口 L=2κ=L_c 不满足 L>L_c ⇒ 循环不启动、零位移（轻子候选）；闭合 L=0 ⇒ 循环不启动、零位移（暗物质候选）。**术语纪律**：SPUM 无"阻尼"——自持是 R3 离散帧上的二值判定（L>L_c 启动，否则不启动），不是连续介质式的速度衰减；小开口的"不自持"=循环不启动。**观测简并显式登记**：位移读数上闭合/小开口同为 0 不可分，开口计数上 L=5/2/0 三者可分。边界：c=4κ/τ 是 R12 给定上限，本层只验自持条件、不判外部宇宙光子本体；小开口只判"循环不启动"，静质量按 R13 锁闭深度计、不由阻尼给出。selftest 18/18 全绿。

**统一验证入口**：`reference/openSPUM/openspum.py` 把所有 selftest、四不变量、单元测试收成一个命令，零新依赖，可机读：

```bash
python reference/openSPUM/openspum.py list                  # 列出全部可跑项（27 selftest + 1 交互 + verify + unit）
python reference/openSPUM/openspum.py all                   # 一键：四不变量 + 全量 selftest + 单元测试（26 项）
python reference/openSPUM/openspum.py selftest l0           # 单层 / 单模块
python reference/openSPUM/openspum.py selftest l1_kissing   # 单模块
python reference/openSPUM/openspum.py verify                # 四项核心不变量复现
python reference/openSPUM/openspum.py unit                  # 引擎单元测试套件
python reference/openSPUM/openspum.py readout               # 场景读数：icosa12 → 12/42/50
python reference/openSPUM/openspum.py readout cubic14 54    # 反向控制
python reference/openSPUM/openspum.py photon                # 光子结构：大开口 12 帧自持位移
python reference/openSPUM/openspum.py photon closed         # 反向控制：闭合零位移
python reference/openSPUM/openspum.py arbitrate             # 膨胀机制 A/B 净湮灭对照裁定
python reference/openSPUM/openspum.py score <path> [ctype]  # 四维评分器（需手动指定目标文件）
python reference/openSPUM/openspum.py --json all            # 机器可读报告（CI 用）
```

---

## 层级架构

| 层级 | 定位 | 本仓实现 | 对应物理/化学 |
|------|------|---------|--------------|
| **L0** | 拓扑计数层 | `reference/openSPUM/src/l0/`（l0_core.py, l0_topology.py, vspt_layer.py） | 空间粒子的拓扑约束、晶子密堆、悬挂边演化 |
| **L1** | 动力学层 | `reference/openSPUM/src/l1/`（l1_frame_player.py, l1_projection.py, l1_kissing.py） | 帧演化、创生湮灭、净湮灭效应（引力）、三层接触读数 12/42/50 |
| **L2** | 五形识别层 | `reference/openSPUM/src/l2/`（l2_projection.py） | 水形链式传输、木形闭合环路、火形密度梯度等五种拓扑相位 |
| **L3** | 工程可视化层 | `reference/openSPUM/src/l3/`（l3_projection.py） | 光谱指纹、宇宙学预言量化验证 |
| **L4** | 演化层 | `reference/openSPUM/src/l4/`（l4_evolution.py） | 长时间尺度演化模拟 |

---

## 目录结构

```
OpenSPUM/
├─ README.md                          ← 本文件
├─ POSITIONING.md                     ← 定位与验收标准
├─ LICENSE                            ← Apache 2.0
├─ .gitignore
│
├─ lab/                               ← 主线：关系定义存在驱动的数字实验
│   ├─ graph.py                       ← 图原语（唯一读写入口）
│   ├─ observe.py                     ← 唯一观测层（块/桥/接缝/面/割点/骨架桥）
│   ├─ verdict.py                     ← 五态判定
│   ├─ run.py                         ← 统一驱动（e0 / e1a / e1b / e2 / e2b）
│   ├─ e1a_conservation.py            ← 守恒消融：守恒是涌现还是构造
│   ├─ e1b_face_rates.py              ← 面簇生死速率：独立快变量还是几何投影
│   ├─ e2_completeness.py             ← 死锁诊断：叶子桥误判 vs 真瓶颈
│   ├─ e2b_growth.py                  ← 创生能否解死锁：跨块加边 vs 新节点接入
│   ├─ openspum_engine.py             ← 关系网络引擎（closure / fuse / quantum）
│   ├─ *_report.json                   ← 各实验读数（机读）
│   └─ 其余 *.py                       ← 历史探索脚本（冻结，作实验日志）
│
├─ reference/                         ← 另一条方向的导引数据（归档，不删不弃）
│   ├─ openSPUM/                      ← L0-L4 模拟器（146 文件，13/13 自验通过）
│   │   ├─ openspum.py                ← 统一验证入口（list/selftest/verify/unit）
│   │   └─ src/l0 ~ l4/               ← 拓扑计数 / 动力学 / 五形 / 可视化 / 演化
│   ├─ core/                          ← 核心引擎（自 spum-engine 继承）
│   │   ├─ spum/                      ← axioms / frame / domain / reason / api
│   │   ├─ src/                       ← frame engine + spum_graph
│   │   └─ network/                   ← 节点/边/模块注册表 + protocol
│   ├─ experiments/                   ← chemistry / cosmology / thermodynamics / wuxing_coupling / yinyang_coverage
│   ├─ tools/                         ← 一致性审计、认知子图裁决
│   ├─ tests/                         ← 引擎单元测试
│   └─ docs/                          ← 理论专题文档
│
├─ bridge/                            ← 跨仓协议（inbox / outbox，边车 sha256）
├─ network/                           ← 图论注册表（nodes / edges / module_nodes）
├─ .trae/                             ← 规则与推理纪律
└─ .github/                           ← CI（experiments 门禁）
```

---

## 生态关系

| 项目 | 关系 |
|------|------|
| **spum-core** | 指导方向（`knowledge.md` + `SPUM2611.md` 的概念与问题来源）；不构成本仓的结论裁定方，实验可推翻其猜想 |
| **lab/** | 本仓主线：关系定义存在驱动的数字实验。不继承 spum-core 的结论，只继承其问题 |
| **reference/** | 另一条方向的完整代码与数据（L0-L4 模拟器、spum-engine 继承、旧域实验）。归档不废弃，可随时取用 |
| **qingnang-APP** | 本仓的消费方——青囊生活管家后端从本仓消费向量计算 API |
| **qingmeng-engine** | 推理服务参照（FastAPI 模式），不直接依赖 |
| **SPUM-PROJECT** | 总控协调层，存放跨项目文档 |

**跨仓契约**：禁止跨仓 import；spum-core 的概念与判据通过 bridge 契约单向参考，不构成本仓结论的裁定权。`manifest.json` 的 `engine-core-code` / `engine-spum-graph` / `engine-network-protocol` 为 2026-10-11 spum-engine → spum-core 的导出条目，分离后 OpenSPUM 直接持有源文件，消费方改为从本仓取。

---

## 实验验证状态

| 实验 | 层级 | 状态 |
|------|------|------|
| σ 场引力（remote a ∝ r⁻²，空间流机制） | L1 | 已验证（现行口径 r⁻²，早期 r⁻³ 已废弃） |
| 12 晶子闭环 | L0 | 已实现 |
| 不完美定理（双层） | L0 | 已验证 |
| 水三相态几何推演 | L3 | 进行中 |
| 碳12结合能 | L0 | 已实现 |
| 红移验证（SDSS 数据） | L3 | 结果归档 |

---

## 开发入门

```bash
# 克隆
git clone https://gitee.com/space-particle-universe-model/OpenSPUM.git
cd OpenSPUM

# 零依赖——只需要 Python 3.10+
python -c "import sys; print(sys.version)"

# 主线：关系网络实验（lab/）
cd lab
python run.py e0            # 观测层自检 5/5
python run.py e1a           # 守恒消融：守恒是涌现还是构造
python run.py e1b           # 面簇生死速率：独立快变量还是几何投影
python run.py e2            # 死锁诊断：叶子桥误判 vs 真瓶颈
python run.py e2b           # 创生能否解死锁
cd ..

# 参考层：另一方向（reference/，归档但可跑）
python reference/openSPUM/openspum.py selftest l0    # 13/13 全绿
python reference/openSPUM/openspum.py readout        # icosa12 → 12/42/50
python reference/openSPUM/openspum.py photon         # 大开口 12 帧自持
python reference/openSPUM/openspum.py all            # 26/26 通过
```

---

## 编程方法论桥接

> 本仓（Python 代码实现）和 qingmeng-engine（LLM 训练推理）都是 SPUM 编程学的高频消费端。任何 AI 在本仓做编程/代码/算法/并发/Bug 任务时，**必须**加载 SPUM 编程学速查卡。

| 方向 | 路径 |
|------|------|
| **向前（消费）** | 任何编程任务 → 加载 `${spum-core}计算机科学/编程速查.md`（Single-Shot，~100 行）→ 深度推导时升级加载 `skill.md` + 对应 `spum-*.md` |
| **向后（回写）** | 编程中获得新经验（新概念/现有定义冲突/新SPUM直觉→编程动作启示）→ 按 `${spum-core}计算机科学/迭代协议.md` 五步管线回写 spum-core |

- **锚点不变**：程序=人工认知子图在硬件子图上重建σ同构的协议（PROG-001）
- **核心速查**：29 PROG 节点极简索引、R1-R9 编程学映射、13 条 AI 编程高频判断——全部在 `编程速查.md`

> **回写触发阈值**：只要不是"按既有定义执行"（需要判断/权衡/选择），就值得记录一条 ITER。真实实践是编程学唯一的生长源。

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v0.4 | 2026-12-08 | 目录重构：`lab/` 提为主线（关系定义存在驱动的数字实验），`openSPUM/`、`core/`、旧域实验、`tools/`、`tests/`、`docs/`、`scripts/` 移入 `reference/` 归档。`openspum.py` 的 ROOT=parents[1] 自动落在 reference，路径零改动；lab 自包含零跨目录依赖。CI 分支收敛为 main。 |
| v0.3 | 2026-12-08 | 定位修正：spum-core 由"理论权威"改为"指导方向"；新增本仓唯一本体（存在 = 被关系确认；变化 = 边集重配置；时间 = 步数）与目标（数字实验实现真实物理结果）。 |
| v0.2 | 2026-11-22 | 从 spum-core 分离为独立仓库，正式更名为 OpenSPUM。openspum.py 路径自洽（ROOT=parents[1]），去掉 spum-core 硬引用。score 从 all 中拆出（需手动指定目标文件）。26/26 验证全绿。 |
| v0.1 | 2026-10-11 | 以 spum-engine 名义并入 spum-core（git subtree），定位为 L0-L4 数字模拟推演引擎 |
