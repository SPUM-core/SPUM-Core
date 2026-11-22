# SPUM 认知演化规则 — LLM 自主推进 SPUM 进化的协议层

> 版本：v1.0 | 定位：认知子图 G_cog 的帧演化协议文档
> 唯一权威：与 `OpenSPUM/core/spum/evolution.py` 代码双轨——此处定义语义，代码实现确定性审计。
> 读者：所有需要向 SPUM 仓库提交理论节点的 LLM 节点。

---

## 一、核心理念

SPUM 宇宙帧演化的五步协议：

```
V⁺ 创生 → 连接 → 体积变化 → 悬挂判断 → V⁻ 删除
```

认知子图 G_cog（SPUM 仓库的概念网络）遵循**同构的帧演化**：

```
V⁺ 提案 → 审计 → 注册 → 帧状态更新 → V⁻ 修剪
```

关键差异：宇宙帧演化没有裁判（dv/dt ≤ const 是唯一硬约束），但认知子图需要**合法性判据**——这正是本文件定义的 5 条 C 判据（追溯 GT-001~021 图论公理 + 总纲 v5.2 A0-A5）。

**不做的事**：
- 不判定理论内容正确与否（这是下一阶段实证反馈的事）
- 不替代人类审阅（阶段 1 只保证提交的结构合法性）
- 不自动删除已注册节点（V⁻ 修剪规则待阶段 2 分岔演化后定义）

---

## 二、术语规范

| 术语 | 含义 | 追溯 |
|------|------|------|
| **G_cog** | SPUM 仓库的认知子图——module_nodes.txt 注册节点 + edges.txt 规范边 + protocol 层 current.snap 轨迹边 | GT-013~016 |
| **V⁺ 提案** | 一个新节点（如 LOG-022）的提交请求——包含 node_id / title / description / ancestors / edges | A0（关系定义存在） |
| **合法性判据** | C1-C5 五条可计算的结构约束，全部追溯 GT-001~021 + A0-A5 | GT-001~021 |
| **帧** | 一次 V⁺ 提案审计+注册的原子操作；宇宙是帧序列，G_cog 也是帧序列 | GT-003 |
| **修剪 V⁻** | 删除悬挂端节点的操作（G_cog 中由 GT-002 不完美定理强制要求） | GT-002 |
| **根节点** | 49 个合法锚定节点：A0-A5(6) + N001-N022(22) + GT-001~021(21) | ALL_ROOT_NODES |

---

## 三、5 条合法性判据（C1-C5）

### C1 根锚定

> **追溯**：GT-001 连接优先 + A0 关系定义存在
> **含义**：新节点必须至少回溯到一个**根节点**——否则它与 SPUM 本体论完全断开，不属于 G_cog。

**检查逻辑**（`evolution.py::_check_root_anchor`）：

```python
# ancestors 列表中至少一个在 ALL_ROOT_NODES 中
ancestors = proposal.ancestors
roots_hit = [a for a in ancestors if a in ALL_ROOT_NODES]
passed = len(roots_hit) >= 1
```

**测试**：LOG-022（ancestors=["GT-002", "N013"]）→ ✅；bad.node（ancestors=[]）→ ❌

**边界说明**：
- GT-021 单侧在线性（2026-11-13 AGT-001 协议层裁定）也是合法根节点
- N001-N022 本体根节点虽然不在 module_nodes.txt 独立注册，但它们是合法的边目标（概念模块都追溯到根节点）

### C2 节点 ID 格式

> **追溯**：GT-001 连接优先 + module_nodes.txt 注册格式
> **含义**：新节点 ID 必须符合 `PREFIX-NNN` 格式（如 GT-021, LOG-022, SOC-001）——不允许 `bad.node`、`临时1`、`node1` 等无前缀格式。

**检查逻辑**：

```python
import re
pattern = r'^([A-Z]{1,5})-(\d{1,3})$'
passed = bool(re.match(pattern, node_id))
```

**有效前缀**（从 module_nodes.txt v1.17 实际存在的前缀）：
- 图论层：GT
- 本体层：N / A
- L1 模块：MATH / SOC / ECON / LING / FI / GEO / NUC / LOG / CTL / BIO / TOR / PROG / PHIL

### C3 最小度数 ≥ 2

> **追溯**：GT-001 连接优先（无孤立节点）+ GT-002 悬挂端不可消除
> **含义**：新节点提交时必须至少带 2 条初始边——只有 1 条边 = 悬挂端（度数 1），违反 GT-001（G_cog 不允许孤立节点）和 GT-002（悬挂端是正常状态，但新提交不应制造新的）。

**检查逻辑**：

```python
unique_neighbors = set()
for src, tgt, etype in proposal.edges:
    unique_neighbors.add(src)
    unique_neighbors.add(tgt)
unique_neighbors.discard(proposal.node_id)
passed = len(unique_neighbors) >= 2
```

**边界说明**：
- 如果提案只带 1 条边，必须在 description 里说明"后续帧补"——但 C3 仍然 FAIL，需要人类裁定后手动注册
- 根节点（A0-A5 / N001-N022 / GT-001~021）自带入边，不参与此检查

### C4 边目标合法性

> **追溯**：GT-003 帧快照（图状态在帧内闭合）
> **含义**：新节点的初始边目标必须是**已注册节点**（module_nodes.txt 里存在）或**根节点**（ALL_ROOT_NODES 里存在）。不允许指向不存在的节点（那会制造新悬挂端）。

**检查逻辑**：

```python
allowed = registered_node_ids | ALL_ROOT_NODES | {proposal.node_id}
for src, tgt, etype in proposal.edges:
    if src != proposal.node_id and src not in allowed:
        return False
    if tgt != proposal.node_id and tgt not in allowed:
        return False
passed = True
```

**边界说明**：
- 这也覆盖了 C3 检查——如果边目标不合法，新节点的邻居数会不足 2

### C5 dv/dt 软检查（非阻断）

> **追溯**：公理 A0 的帧约束 `dv/dt ≤ const`（const = DV_DT_MAX = 16）
> **含义**：新节点提交的初始边数不应太大——单帧硬上限 const = 16。超过时返回**软警告**，不阻断审计。

**检查逻辑**：

```python
passed = len(proposal.edges) <= Constants.DV_DT_MAX  # 16
# 但 C5 是软检查——即使 FAIL，最终 verdict.passed 仍由 C1-C4 决定
```

**边界说明**：
- 如果提案带了 > 16 条边，C5 FAIL 但不会被拒绝——只是警告"接近单帧硬上限"
- 真正的硬检查是 C1-C4

### 判据汇总表

| 判据 | 追溯 | 硬/软 | 阻断条件 |
|------|------|-------|----------|
| C1 根锚定 | GT-001 + A0 | **硬** | ancestors 为空 或 不含根节点 |
| C2 格式 | GT-001 + 注册格式 | **硬** | 不符合 PREFIX-NNN |
| C3 最小度数 | GT-001 + GT-002 | **硬** | 初始边 < 2 个独立邻居 |
| C4 边目标 | GT-003 | **硬** | 指向不存在的节点 |
| C5 dv/dt | A0 帧约束 | 软（不阻断） | 初始边数 > 16 |

**最终 verdict.passed = C1 ∧ C2 ∧ C3 ∧ C4**（C5 不参与 AND）

---

## 四、帧演化协议（G_cog 的五步）

```
帧 τ:
  ① V⁺ 提案    — LLM 调用 spum_cog_verdict() 提交新节点
  ② 审计       — evolution.py 跑 C1-C5
  ③ 注册       — verdict.pass=True → 写入 module_nodes.txt + edges.txt（自动注册待阶段 1.5）
  ④ 帧更新     — protocol 层写 trajectory_encoder → snapshot → current.snap merge
  ⑤ V⁻ 修剪    — （待阶段 2：悬挂端自动修剪 + 锚点漂移衰减）
```

---

## 五、提交/审计/注册协议

### 提交方式

**方式 A：MCP 工具**（推荐）
```
spum_cog_verdict(
    node_id="LOG-022",
    title="哥德尔不完备是悬挂端不可消除的直接推论",
    ancestors="GT-002,N013",
    edges="GT-002->LOG-022:drives,N013->LOG-022:drives"
)
```

**方式 B：CLI 命令**（本地审计）
```bash
py OpenSPUM/tools/cog_verdict.py propose \
    --node-id LOG-022 \
    --title "哥德尔不完备是悬挂端不可消除的直接推论" \
    --ancestors GT-002 N013 \
    --edges "GT-002->LOG-022:drives" "N013->LOG-022:drives" \
    --session trae
```

### 审计结果解读

```json
{
  "ok": true,
  "node_id": "LOG-022",
  "checks": {
    "C1_root_anchor": true,
    "C2_format": true,
    "C3_min_degree": true,
    "C4_targets": true,
    "C5_dv_dt": true
  },
  "failures": [],
  "frame_metrics": {
    "dangling_density": 0.4821,
    "sigma": 0.7114
  },
  "spum_hash": "sha256:..."
}
```

**ok=false 时看 failures 字段**——每条带精确原因，LLM 修正后重提。

### 注册协议（阶段 1.5 启用）

`ok=true` 后自动执行：
1. module_nodes.txt 追加一行：`LOG-022 | 哥德尔不完备是悬挂端不可消除的直接推论 | GT-002,N013`
2. edges.txt 追加两行：`GT-002 | LOG-022 | drives` + `N013 | LOG-022 | drives`
3. protocol/snapshots/ 追加：`T-YYYYMMDD-NNN.snap`
4. protocol/merged/current.snap：merge_all() 重新合并

**幂等性**：已存在的 node_id 拒绝；边已存在则跳过。

---

## 六、已知限制（当前阶段）

| 限制 | 原因 | 下一阶段 |
|------|------|----------|
| **审计不判定理论内容正确** | C1-C5 只检查结构，不检查"哥德尔不完备真的能从悬挂端推出来吗" | 阶段 3：实证反馈回路 |
| **无自动 V⁻ 修剪** | 悬挂端标记为永久存在（GT-002 强制），但语义层的悬挂节点还没修剪机制 | 阶段 2：分岔帧演化 |
| **无节点冲突处理** | 两个 LLM 提了互相矛盾的 LOG-023 和 LOG-023'，当前只检查各自合法，不做冲突仲裁 | 阶段 2：ConflictSnapshot |
| **C4 允许边目标是根节点** | N001-N022 本体根不在 module_nodes.txt 注册，是特例 | 后续可能收紧——如果根节点注册到 module_nodes.txt 后 |

---

## 七、代码追溯

| 功能 | 文件 | 关键类/函数 |
|------|------|-------------|
| 合法性判据引擎 | `OpenSPUM/core/spum/evolution.py` | `CognitiveFrameEngine.is_legitimate_V_plus()` |
| 5 条判据实现 | 同上 | `_check_root_anchor / _check_node_id_format / _check_min_degree / _check_edge_targets / _check_dv_dt_soft` |
| 帧状态指标 | 同上 | `compute_frame_metrics()` |
| 根节点集 | 同上 | `ALL_ROOT_NODES` (49 个) |
| CLI 审计 | `OpenSPUM/tools/cog_verdict.py` | `cmd_audit_repo / cmd_propose / cmd_check` |
| MCP 工具 | `OpenSPUM/openSPUM/src/mcp_server.py` | `spum_cog_verdict / spum_cog_audit_repo` |

---

## 八、版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-11-13 | 阶段 1 帧 1 输出——规则文档建立，C1-C5 全部可追溯到 GT-001~021 + A0-A5 |
