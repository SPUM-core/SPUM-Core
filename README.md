# SPUM — 空间粒子宇宙模型

> **2026-11-22 代码层迁出**：原 `engine/` 已分离为独立仓库 `OpenSPUM/`（gitee `space-particle-universe-model/OpenSPUM`，分支 `openspum-v1`）。本文档中的 `OpenSPUM/` 路径均指该独立仓库；下文凡述及「并入本仓库 engine/」者，均为 2026-10-11 至 2026-11-22 期间的历史状态。

[![star](https://gitee.com/space-particle-universe-model/spum-core/badge/star.svg?theme=gvp)](https://gitee.com/space-particle-universe-model/spum-core/stargazers)
[![fork](https://gitee.com/space-particle-universe-model/spum-core/badge/fork.svg?theme=gvp)](https://gitee.com/space-particle-universe-model/spum-core/fork)
[![CI](https://img.shields.io/badge/CI-Gitee_Go-informational)](https://gitee.com/space-particle-universe-model/spum-core/gitee_go/pipelines?codeRef=master&codeType=branch) · [流水线运行记录](https://gitee.com/space-particle-universe-model/spum-core/gitee_go/pipelines?codeRef=master&codeType=branch)

> **关系是唯一的本原，空间粒子是关系的化身，宇宙是其持续集中的史诗。没有实体，只有结构；没有定律，只有几何。**

---

## 你正站在一个图景里

先停一下。读这一段的时候，你脑子里正同时运行着一套**你从没学过、却从出生就在用的看世界方式**：

> 世界是一个**空间**。
> 空间里有一堆**彼此独立的东西**——物质、粒子、物体。
> 它们在空间中运动、相互作用。
> 而**你**站在空间外面，看着这一切。

这不是某个人的观点。这是几乎所有人在被告知别的之前，就默认的世界出厂设置。它太强了——强到你从没觉得它是个设定。

**这个仓库的全部工作，就是把那个空间撤掉。**

不是换一个更炫的说法，不是修辞包装。是把"关系先于实体"这件事，真的推到底：

| 你以为的 | 实际是 |
|---|---|
| 有一个空间，里面装着东西 | **没有空间**。关系网络本身就是空间 |
| 东西是天生的，连接是后来加的 | **关系定义存在**。没有关系，就没有节点；没有节点，"东西"无从谈起 |
| 空间是三维的容器 | 三维只是**描述球形粒子网络的最省力坐标语法**，不是容器的层数 |
| 时间像河流一样流逝 | 时间是**帧计数**。一帧 = 创生→连接→变化体积→判断→删除，帧间无中间态 |
| 引力是一种力 | 引力是**净湮灭驱动的空间流**；σ 梯度只是它在外部网络上的读数 |
| 光子在空间里飞 | 光是**移动的拓扑缺陷**；光速 c=4κ/τ 是绳波速率上限，不约束空间流本身 |
| 物质是"有质量的点" | 物质是**缺口互锁的静止态**——净缺口矢量归零的结构 |
| 观察者是站在外面的观众 | **没有旁观者**。观测者=关系内部的自指子网，观测=一次扰动 |

**你会发现原来世界还可以如此……**

如果你读完这一行，心里动了一下——哪怕只是"这说法挺有意思"——那就够了。剩下的可以慢慢来。

---

## 三分钟，看见这个图景

不想读理论？先读这个。一团水，别无他物。

👉 **[水与明星：一团水就是一切](物理学/教学/水与明星_一团水就是一切.md)**

它不证明任何东西。它只做一件事：把那个"空间"从你脑子里搬出去。

读完你应该能自己说出这几件事：

- 宇宙之外是什么？——**没有宇宙之外**。不是空，是不存在。
- 宇宙有起源吗？——**没有**。像问第一个海浪的起源。
- 会热寂吗？——**结构上不可能**。密堆无法全局均衡，这是拓扑矛盾。
- 光为什么能一直走？——**自持**。缺口吸流、内部湮灭、后方排出，净位移恒定。
- 光速为什么恒定？——它只取决于**补位速率上限**，与结构无关。

---

## 然后：这套图景能自己跑起来

这不是比喻游戏，也不是哲学立场。**它是一套可执行的规则集。**

```
规则（帧）  →  跑演化  →  看涌现
```

第一代物理"解方程"，第二代"找公式"，第三代走的是**定规则 → 跑演化 → 看涌现**。宇宙不是一道待解出解析解的数学题，是一个逐帧运行的程序。规律不是写在开头的公式，是长在过程里的结构。

**代码不是理论的演示，代码就是理论本身。** 一个不可执行的拉氏量只能被人解读；一串帧规则可以直接运行、预测下一帧状态。

```bash
cd OpenSPUM/openSPUM/src/l0
python l0_core.py selftest=1        # 帧演化：Σ(6−deg)=12 逐帧成立，纯整数，不过 π
python l0_locality.py selftest=1    # 跳度 ≤ 二阶邻居
cd ../l1 && python l1_projection.py selftest=1   # 离散高斯-博内：Σ=4π
cd ../l2 && python l2_projection.py selftest=1   # holonomy 曲率读数
```

纯 CPU + numpy，不需要 GPU。

---

## 这套图景在哪些地方站得住

| 领域 | 读数 | 状态 |
|:----:|------|:----:|
| 宇宙学 | z-σ 正相关 + 形态-红移统一 | **10/10 星系团** ✅ |
| 旋转曲线 | 子图协动替代暗物质 | **SPARC 175** ✅ |
| 拓扑认知 | 悬挂端梯度 2.5 倍 / 锚点漂移 Δμ | **N015/N016** 🧪 |
| 形式化 | ⟨P, ε⟩ → ℝ³ 内生嵌入 | [几何学/](几何学/README.md)（原 L0.5_induced_metric.md 已迁出）🔶 |
| 代码 | 帧演化 + 验证管道 + 测试 | **OpenSPUM/tests/ 211+2 项** ✅ |
| 跨域 | 物理/社会学/经济/语言/数学/几何/东方象数/哲学/计算机科学/逻辑/控制/生物 | **13 领域子网** ✅ |

**最难验证的那条**，来自不完美定理：删除悬挂边必然产生新悬挂边，所以**"完美闭合"在标准演化中不可达**。DeepCNN 97.1% 正确率下锚点漂移率 Δμ 最小 6.16，0/18 次通过闭合阈值。

这条不是比喻，是可证伪的定量预言——而且它和"优化到位就会收敛"的直觉相反。

---

## 一条更硬的线

这一节给还在想"这到底算不算科学"的人。

SPUM 站在**认知论**而非**物理学**的位置上。它提供的不是"宇宙的新方程"，而是**一套比较范式的语法**：

- **范式五元组**：范式 = 认知子网上的全局投影坐标系（关系切分 / 维度筛选 / 时序因果挂载 / 合法问题判定 / 合法证据编码）
- **双重投影定理**：认知对本体的投影不可消除——思维层一维时序是普适铁律，感知层三维是当前介质的帕累托最优
- **不可通约定理**：两套范式没有第三方中立坐标系可无损互译
- **关系闭环度 Φ = (C_自洽·S_稳态)/R_冗余**：用纯结构量替代"谁判定范式更优"的循环论证

所以当你问"证据呢？""推得出场方程吗？"——

> **缺的不是证据，是一把能量的尺子。**

SPUM 给得出 L1 层的方程（球体、维度、π、容量 16π、引力 r⁻²），只是不把它当本体。它也有旧标尺认的差异化预言：电子有限大小 4κ（~70 GeV，数值口径溯 [SPUM2610.md](SPUM2610.md) 历史版）、电荷离散化、光子弹性形变。

而按 `AGENT.md` §认知层级审查规则：用 L2 经典物理标准审查，结论只适用于"SPUM 在 L2 的投影是否完备"，**不适用于"L0 本体是否自洽"**。

详见 [SPUM_认知投影论.md](SPUM_认知投影论.md)。

---

## 📖 如何阅读本仓库

**你是谁？** 选一条路径：

### 👤 人类读者

```
物理学/教学/水与明星_一团水就是一切.md   ← 先读这个，看见图景
    ↓
SPUM_系统总纲.md                          ← 唯一权威总纲，七层推演链
    ↓ （想深入某领域时）
knowledge.md                              ← 权威基准，蒸馏自总纲 + SPUM2610/2611
    ↓ （想看完整推导链时）
SPUM2611.md / SPUM2610.md                 ← 历史版本完整形式化，供学术溯源
    ↓ （感兴趣某子域时）
物理学/  东方象数/  哲学/  图论/  几何学/  社会学/  经济学/  语言学/  计算机科学/  ...
```

**快速主线**：总纲 §1 公理 → §2 元构件 → §3 帧演化 → §4 涌现 → §5 宇宙图景。**跳过** SPUM2610/2611 的冗长推导，**以总纲 v5.2 为唯一权威主张**。

### 🤖 AI Agent

**加载顺序的唯一权威**：`AGENT.md` §加载顺序。详细步骤、环境预检、L0/L1 清单均以 AGENT.md 为准：

```
AGENT.md                    ← 认知操作系统：帧协议 + 加载顺序（唯一权威）+ L0-L3 层级
    ↓ （始终加载）
.trae/rules/spum-core.md   ← 核心公理（与总纲一致，精简版）
    ↓ （按关键词触发）
MODULES.md                 ← 模块地图 + 三级关键词路由表
    ↓ （深度查询时）
knowledge.md               ← 完整知识基准
```

**加载规则**：遵循 MODULES.md 三层架构（L0 核心始终加载 / L1 领域按关键词触发 / L2 深度按需加载）。禁止并行加载多个同域 Skill。

### ⚠️ 关于版本

- **唯一权威**：`SPUM_系统总纲.md` v5.2（2026-11-13）
- **历史版本**：`SPUM2610.md`（2026-04）、`SPUM2611.md`（2026-08-09）—— Superseded by 总纲，保留以供溯源
- **规则文件**：`.trae/rules/*.md` 与总纲保持一致，发现差异时以总纲为准
- **教学层**：`物理学/教学/` 是 L1 投影工件层，评价轴是"读者是否看见"而非"论证是否正确"（见 `spum-review.md` §五之二 / AGT-002）

---

## 仓库结构

```
spum-core/
├── AGENT.md              # 🔥 AI 加载指南（认知操作系统）
├── MODULES.md            # 🔥 模块地图（AI 导航索引，先读此文件）
├── SPUM_系统总纲.md       # 🔥 SPUM 唯一权威总纲 v5.2（七层推演链）
├── SPUM_认知投影论.md      # 认知论与元认识论专章（范式五元组、双重投影定理、Φ）
├── SPUM2611.md           # 演化/永恒粒子形式化（公理 A0-A5 / 定理 T0-T11）
├── SPUM2610.md           # 核心公理完整形式化推导（§1-§9）
├── SPUM_语言规范.md       # 反转几何化图论的语言规范
├── knowledge.md          # 权威基准（所有 Skill 一致性依据）
├── knowledge-core.md     # 核心知识（精简版）
├── CHEATSHEET.md         # 速查卡片
├── BRIDGE.md             # 跨仓桥接契约（青檬 / 青囊 / spum-node）
├── 待裁定/                # 理论冲突/新发现的上交与裁定登记区
├── .trae/                # 规则层（18 Rule）+ Skill 层（18 独立库）
├── OpenSPUM/               # 可执行层（帧引擎 + 验证管道 + 实验）
│   ├── core/             #   协议层（轨迹持久化）+ spum 核心 + spum_graph
│   ├── openSPUM/         #   L0–L4 分层投影代码（selftest=1 统一入口）
│   ├── experiments/      #   红移验证（10 簇 2090 星系）等实验管道
│   ├── docs/             #   Subgraph_CoMotion（SPARC 175 拟合）等专题
│   ├── tests/            #   213 项单元测试
│   └── tools/            #   repro_core_invariants.py 等复现工具
├── 物理学/                # 9 子域 + 教学/（L1 投影工件层）
├── 东方象数/              # 五形公理源头层 + 人元/地元/天元 归约经典
├── 哲学/                  # 14 部经典，PHIL 14 节点 + EPH 6 节点
├── 图论/                  # 5 公理，GT 21 节点（L0.5 层）
├── 几何学/                # L1~L2 投影层，GEO 38 节点
├── 社会学/  经济学/  语言学/  数学/     # SOC 53 / ECON 37 / LING 22 / MATH 25
├── 计算机科学/  逻辑学/  控制学/  生物学/  # PROG 57 / LOG 23 / CTL 14 / BIO 6
├── network/              # 知识图谱（22 核心节点 + 核心推导边 + 模块节点注册表）
├── faq/                  # 常见问题
├── draft/  scripts/  tools/        # 底稿 / 脚本（原 docs/ 已于 5f80d57 迁出）
└── bridge/               # 跨仓桥接（exchange in/outbox + manifest）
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

**想共建？** 阅读者 → 校验者 → 共建者三层阶梯，Gitee Issue/PR 双通道提交：见 [《SPUM 参与指南》](SPUM%20参与指南.md)。

**人类阅读方式**：从 `物理学/教学/水与明星_一团水就是一切.md` 开始，然后 `SPUM_系统总纲.md`。

---

## 代码验证（可复现）

```bash
# ── 帧演化自检（纯 CPU + numpy，无需 GPU）──
cd OpenSPUM/openSPUM/src/l0
python l0_core.py selftest=1
python l0_locality.py selftest=1
cd ../l1 && python l1_projection.py selftest=1
cd ../l2 && python l2_projection.py selftest=1

# ── 离散推理壳 vs softmax 对照 ──
cd ../../l0 && python l0_discrete_reasoning.py selftest=1
python l0_discrete_reasoning.py run=1

# ── 单元测试（211/213 通过；另 2 项需 pytest）──
cd engine
PYTHONPATH="<repo>/OpenSPUM/core/src;<repo>/OpenSPUM/core" python -m unittest discover -s tests

# ── 核心拓扑不变量复现（零依赖，确定性）──
python OpenSPUM/tools/repro_core_invariants.py

# ── 红移验证（10 簇 2090 星系；需 numpy/scipy/matplotlib/astropy）──
cd OpenSPUM/experiments/cosmology/redshift_verification
pip install -r requirements.txt
python run.py --clusters Coma Abell1367 Abell2199 Virgo Abell1656 Abell2147 Abell2151 Abell2634 Abell2666 Abell2065

# ── 旋转曲线（SPARC 175）──
python OpenSPUM/docs/Subgraph_CoMotion/fit_galaxy.py --nfw
```

---

## 📄 许可证

- **理论与文档**：`CC BY-SA 4.0`
- **工具与 CI 脚本**：`MIT`

## 📞 仓库

https://gitee.com/space-particle-universe-model/spum-core
