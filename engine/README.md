# SPUM 引擎（spum-engine）｜L0-L4 数字模拟推演引擎

> **最后更新：2026-11-18 | 版本：v0.2（活跃开发中）**
> **角色定位**：SPUM 理论的数字物理模拟器——将 SPUM 的拓扑公理（⟨P, ε⟩ 关系网络 + 五步帧演化规则）逐层实现为可执行代码，在 L0→L1→L2→L3→L4 五层上还原物理世界的涌现。
> **战略地位**：SPUM 理论的"实证层"——理论在 spum-core 里写，预言在本引擎里跑通。不完美定理验证、五形拓扑涌现、核物理锁壳、三层接触读数（12/42/50），全部在这里数值推演。（引力远程读数权威为 r⁻²；早期 r⁻³ 已废弃。）

---

## 叙事主轴：引擎是阻断驱动的，不是"建立连接"

一度把本引擎描述成"建立关系连接"——那是站在连接侧贴的标签。**本体翻转（MATH-026，2026-11-18）**：存在不是"能到达哪里"，而是**阻断一切不可达之后剩下的那条确定路径**。引擎本体从一开始就是阻断驱动的，四组开关逐条落在"隔"侧：

| 开关 | 阻断侧读法 | 锚点 |
|------|-----------|------|
| `pairing="conserved"` | 湮灭预算约束创生——先定 V⁻ 断边集，再截断创生 | R2 |
| `vplus="gap"` | 饱和处（δ≤0）创生抑制——闭合壳内不给新路径 | R4 |
| `vminus="dense"` | 断过密边，与创生判据破互逆——阻断不由"少连"定义 | R5 |
| `prune` | 悬挂端删除且必再生——阻断永不彻底 | R5 |

演化回路："湮灭降度（制造阻断）→ 再生正角亏（阻断处亏损）→ 创生回填（对偶补偿）→ 新枢纽 → 再过密"。算的是确定路径的逐帧重划，不是连接的净增长。详见 `openSPUM/src/l0/l0_core.py` 头部。

**三层接触读数（GT-022）**：同一中心球被阻断到不同深度，给出三个不得混列的数——**等大接吻数 12**（二十面体顶点，最大球的最大数）/ **全接触数 42**（12 顶点 + 30 边位）/ **容量 50**（30 边位 + 20 面位）。12 ≠ "中心球最多连 12 个球"，它只是等大球子集的上限。落地件 `openSPUM/src/l1/l1_kissing.py`（`python l1_kissing.py selftest=1`，9/9 全绿）。

**自持移动光子结构（定理5.1 落地）**：`openSPUM/src/l1/l1_photon.py` 把"开口驱动的自持位移"写成离散帧算子——带单开口二十面体（悬挂端集=开口）按 id 轮转做**前吞后排**，逐帧净位移 4κ、`|ε|` 守恒、悬挂端必残留。大开口 L=5κ>2κ ⇒ 自持循环逐帧锁定（速度读数 4κ/τ）；小开口 L=2κ=L_c 不满足 L>L_c ⇒ 循环不启动、零位移（轻子候选）；闭合 L=0 ⇒ 循环不启动、零位移（暗物质候选）。**术语纪律**：SPUM 无"阻尼"——自持是 R3 离散帧上的二值判定（L>L_c 启动，否则不启动），不是连续介质式的速度衰减；小开口的"不自持"=循环不启动。**观测简并显式登记**：位移读数上闭合/小开口同为 0 不可分，开口计数上 L=5/2/0 三者可分。边界：c=4κ/τ 是 R12 给定上限，本层只验自持条件、不判外部宇宙光子本体；小开口只判"循环不启动"，静质量按 R13 锁闭深度计、不由阻尼给出。selftest 18/18 全绿。

**统一验证入口**：`openSPUM/openspum.py` 把所有 selftest、四不变量、单元测试、评分器收成一个命令，零新依赖，可机读：

```bash
python engine/openSPUM/openspum.py list                 # 列出全部可跑项（24 selftest + 1 交互）
python engine/openSPUM/openspum.py all                  # 一键：四不变量 + 全量 selftest + 单元测试 + 评分（27 项）
python engine/openSPUM/openspum.py selftest l1          # 单层 / 单模块：selftest l1_photon
python engine/openSPUM/openspum.py readout              # 场景读数：icosa12 → 12/42/50
python engine/openSPUM/openspum.py photon               # 光子结构：大开口 12 帧自持位移
python engine/openSPUM/openspum.py photon closed        # 反向控制：闭合零位移
python engine/openSPUM/openspum.py arbitrate            # 膨胀机制 A/B 净湮灭对照裁定（引擎内一致性，不判外部本体）
python engine/openSPUM/openspum.py --json all           # 机器可读报告（CI 用）
```

---

## 层级架构

| 层级 | 定位 | 本仓实现 | 对应物理/化学 |
|------|------|---------|--------------|
| **L0** | 拓扑计数层 | `openSPUM/src/l0/`（l0_core.py, l0_topology.py, vspt_layer.py） | 空间粒子的拓扑约束、晶子密堆、悬挂边演化 |
| **L1** | 动力学层 | `openSPUM/src/l1/`（l1_frame_player.py, l1_projection.py, l1_kissing.py） | 帧演化、创生湮灭、净湮灭效应（引力）、三层接触读数 12/42/50 |
| **L2** | 五形识别层 | `openSPUM/src/l2/`（l2_projection.py） | 水形链式传输、木形闭合环路、火形密度梯度等五种拓扑相位 |
| **L3** | 工程可视化层 | `openSPUM/src/l3/`（l3_projection.py） | 光谱指纹、宇宙学预言量化验证 |
| **L4** | 演化层 | `openSPUM/src/l4/`（l4_evolution.py） | 长时间尺度演化模拟 |

---

## 目录结构

```
spum-engine/
├─ README.md                          ← 本文件
├─ core/                              ← 核心引擎代码
│   ├─ spum/                          ← SPUM 核心包（api, axioms, domain, frame, reason）
│   ├─ src/                           ← 核心源码（frame engine, review loop, spum_graph）
│   └─ network/                       ← 网络协议、图谱存储
├─ openSPUM/                          ← L0-L4 模拟器（主要开发区）
│   ├─ src/
│   │   ├─ l0/                        ← L0 拓扑计数层（12 文件）
│   │   ├─ l1/                        ← L1 动力学层（7 文件，含 l1_kissing.py 三层读数）
│   │   ├─ l2/                        ← L2 五形识别层（1 文件）
│   │   ├─ l3/                        ← L3 工程可视化层（1 文件）
│   │   └─ l4/                        ← L4 演化层（1 文件）
│   ├─ tests/                         ← openSPUM 测试
│   └─ _archive_v1/                   ← Phase 0-4 历史存档
├─ experiments/                       ← 实证实验场
│   ├─ chemistry/                     ← 核物理锁壳、碳12结合能、水三相态
│   ├─ cosmology/                     ← 宇宙学：诱导度量、引力 r⁻² 读数、红移验证
│   └─ thermodynamics/                ← 热力学竞争实验
├─ tests/                             ← 引擎单元测试（axioms, closure, frame, graph...）
├─ tools/                             ← 工具脚本（一致性审计、不变量验证、版本号规范）
├─ docs/                              ← 理论专题文档（数学/物理支撑）
│   ├─ Combinatorial_Gauss_Bonnet/    ← 离散高斯-博内定理推导
│   ├─ Spatial_Geometry_Genesis/      ← 几何发生学（点→线→面→体→维度）
│   ├─ Subgraph_CoMotion/             ← 子图协动替代暗物质（SPARC 175 星系验证）
│   ├─ Topological_Emergence/         ← 拓扑涌现数学底层（16 定义 + 7 公理）
│   ├─ SPUM_理论引用与可复现实验.md     ← 理论主张的三类分类 + 可复现脚本索引
│   └─ README.md                      ← 核心专题文档索引
└─ .trae/                             ← Trae IDE 规则与技能
    ├─ rules/                         ← 15 条 SPUM 理论规则（core/evolution/wuxing/reasoning 等）
    └─ skills/                        ← 8 个引擎相关 skill（physics/geometry/graph-theory 等）
```

---

## 生态关系

| 项目 | 关系 |
|------|------|
| **spum-core** | 理论权威（公理来源：knowledge.md + SPUM2610.md） |
| **qingnang-APP** | 本仓的消费方——青囊生活管家后端从本仓消费向量计算 API |
| **qingmeng-engine** | 推理服务参照（FastAPI 模式），不直接依赖 |
| **SPUM-PROJECT** | 总控协调层，存放跨项目文档 |

**跨仓契约**：禁止跨仓 import；spum-core 更新的理论公理通过 bridge 契约同步到本仓。

---

## 实验验证状态

| 实验 | 层级 | 状态 |
|------|------|------|
| σ 场引力（remote a ∝ r⁻²，空间流机制） | L1 | 已验证（权威口径 r⁻²，早期 r⁻³ 已废弃） |
| 12 晶子闭环 | L0 | 已实现 |
| 不完美定理（双层） | L0 | 已验证 |
| 水三相态几何推演 | L3 | 进行中 |
| 碳12结合能 | L0 | 已实现 |
| 红移验证（SDSS 数据） | L3 | 结果归档 |

*（内容由AI生成，仅供参考）*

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
