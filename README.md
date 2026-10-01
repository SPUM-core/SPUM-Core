# SPUM 引擎（spum-engine）｜L0-L4 数字模拟推演引擎

> **最后更新：2026-09-25 | 版本：v0.1（活跃开发中）**
> **角色定位**：SPUM 理论的数字物理模拟器——将 SPUM 的拓扑公理（⟨P, ε⟩ 关系网络 + 五步帧演化规则）逐层实现为可执行代码，在 L0→L1→L2→L3→L4 五层上还原物理世界的涌现。
> **战略地位**：SPUM 理论的"实证层"——理论在 spum-core 里写，预言在本引擎里跑通。引力 r⁻³ 差异、不完美定理验证、五形拓扑涌现、核物理锁壳，全部在这里数值推演。

---

## 层级架构

| 层级 | 定位 | 本仓实现 | 对应物理/化学 |
|------|------|---------|--------------|
| **L0** | 拓扑计数层 | `openSPUM/src/l0/`（l0_core.py, l0_topology.py, vspt_layer.py） | 空间粒子的拓扑约束、晶子密堆、悬挂边演化 |
| **L1** | 动力学层 | `openSPUM/src/l1/`（l1_frame_player.py, l1_projection.py） | 帧演化、创生湮灭、净湮灭效应（引力） |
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
│   │   ├─ l1/                        ← L1 动力学层（6 文件）
│   │   ├─ l2/                        ← L2 五形识别层（1 文件）
│   │   ├─ l3/                        ← L3 工程可视化层（1 文件）
│   │   └─ l4/                        ← L4 演化层（1 文件）
│   ├─ tests/                         ← openSPUM 测试
│   └─ _archive_v1/                   ← Phase 0-4 历史存档
├─ experiments/                       ← 实证实验场
│   ├─ chemistry/                     ← 核物理锁壳、碳12结合能、水三相态
│   ├─ cosmology/                     ← 宇宙学：诱导度量、引力 r⁻³、红移验证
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
| σ 梯度引力场（r⁻³ 预言） | L1 | 运行中 |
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
| **向前（消费）** | 任何编程任务 → 加载 `e:/工作/spum-core/编程学/编程速查.md`（Single-Shot，~100 行）→ 深度推导时升级加载 `skill.md` + 对应 `spum-*.md` |
| **向后（回写）** | 编程中获得新经验（新概念/现有定义冲突/新SPUM直觉→编程动作启示）→ 按 `e:/工作/spum-core/编程学/迭代协议.md` 五步管线回写 spum-core |

- **锚点不变**：程序=人工认知子图在硬件子图上重建σ同构的协议（PROG-001）
- **核心速查**：29 PROG 节点极简索引、R1-R9 编程学映射、13 条 AI 编程高频判断——全部在 `编程速查.md`

> **回写触发阈值**：只要不是"按既有定义执行"（需要判断/权衡/选择），就值得记录一条 ITER。真实实践是编程学唯一的生长源。
