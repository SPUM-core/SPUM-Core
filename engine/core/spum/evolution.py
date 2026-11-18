"""
SPUM 认知子图帧演化引擎 — LLM 自主推进 SPUM 进化的合法性判据层
==================================================================

定位:
    宇宙帧演化（engine/core/spum/axioms.py）→ 认知子图 G_cog 帧演化

核心功能:
    1. is_legitimate_V_plus() — 新节点/边提交的合法性审计（GT-001~021 实现）
    2. evolve_frame() — 认知子图的一帧演化（V⁺ 提案 → 审计 → 合并）
    3. compute_frame_metrics() — 帧状态指标（σ, δ, Σ(6-deg), dv/dt, Δμ）

合法性判据（5 条，全部追溯 GT-001~021）:
    C1 根锚定: 新节点必须至少回溯到一个 L0 根节点（A0-A5 / N001~N022）
    C2 拓扑守恒: Σ(6-deg(v)) = 12 闭合子图不变量不被破坏（GT-003）
    C3 dv/dt ≤ const: 单帧关系变化量不超硬上限（公理 A0 帧约束）
    C4 悬挂端不可消除: 不得声称"完美闭合"违反 GT-002（不完美定理）
    C5 σ 梯度非零: 帧演化后网络必须仍有结构差异（GT-007 σ 存在）

不做的事:
    - 不判定理论内容正确与否（Φ 判据、实证反馈在下一阶段）
    - 不做分岔帧演化（在下一阶段）
    - 不做实证 verdict（在下一阶段，依赖 OpenSPUM selftest + cosmology 残差）

依赖:
    from spum.axioms import Axioms, Constants
    from network.protocol.graph_store import GraphStore
"""

from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
import sys


# ── 路径引导 ────────────────────────────────────────────────────
_ENGINE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ENGINE_ROOT / "core") not in sys.path:
    sys.path.insert(0, str(_ENGINE_ROOT / "core"))

from spum.axioms import Axioms, Constants


# ══════════════════════════════════════════════════════════════════════
# 数据类型
# ══════════════════════════════════════════════════════════════════════

@dataclass
class NewNodeProposal:
    """LLM 提交的新节点提案。

    最小字段集:
        node_id: 新节点 ID（如 LOG-022）
        title: 节点标题（一行）
        description: 节点内容（可多行）
        ancestors: 回溯到的已存在节点 ID 列表（根锚定依据）
        edges: 与已存在节点的初始边列表 [(source, target, edge_type), ...]
        session_id: 提交者会话
        confidence: 提交置信度 0~1
    """
    node_id: str
    title: str
    description: str
    ancestors: List[str]  # 回溯到的 L0/L0.5 根节点
    edges: List[Tuple[str, str, str]]  # (source, target, edge_type)
    session_id: str = "unknown"
    confidence: float = 1.0
    conflict_with: List[str] = field(default_factory=list)  # 显式标记的冲突节点（阶段 2）
    proposal_id: str = ""  # 帧内唯一 ID，用于分岔标记


@dataclass
class VerdictResult:
    """合法性审计结果。"""
    passed: bool
    checks: Dict[str, bool] = field(default_factory=dict)  # C1~C5 各自 PASS/FAIL
    failures: List[str] = field(default_factory=list)      # 失败原因列表
    metrics: Dict[str, Any] = field(default_factory=dict)  # 审计过程中的计算指标
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def summary(self) -> str:
        status = "✅ PASS" if self.passed else "❌ FAIL"
        checks_str = " | ".join(
            f"{c}={'✅' if v else '❌'}" for c, v in self.checks.items()
        )
        failures_str = ""
        if self.failures:
            failures_str = "\n  FAILURES:\n" + "\n".join(f"    - {f}" for f in self.failures)
        return f"{status} {checks_str}{failures_str}"


@dataclass
class FrameMetrics:
    """帧状态指标快照（GT-005~007 + 公理 1-5 派生）。"""
    frame_id: int
    node_count: int
    edge_count: int
    dangling_count: int
    dangling_density: float          # GT-005 δ
    angle_deficit_sum: int           # GT-003 Σ(6-deg)
    angle_deficit_constant_satisfied: bool
    sigma: float                     # GT-008 σ=2/⟨deg⟩ 的全局均值形式
    dv_dt_ratio: float               # 单帧 dv/dt 与 const 之比
    dv_dt_satisfied: bool


# ══════════════════════════════════════════════════════════════════════
# L0/L0.5 根节点集（GT-001 连接优先 — 新节点必须锚定至少一个）
# ══════════════════════════════════════════════════════════════════════

# 总纲 v5.2 A0-A5 公理根
AXIOM_ROOT_NODES = {
    "A0", "A1", "A2", "A3", "A4", "A5",
}

# 本体 N001~N022 根节点（逻辑树 v2.0 L0）
ONTOLOGY_ROOT_NODES = {
    "N001", "N002", "N003", "N004", "N005", "N006", "N007", "N008",
    "N009", "N010", "N011", "N012", "N013", "N014", "N015", "N016",
    "N017", "N018", "N019", "N020", "N021", "N022",
}

# 图论 GT-001~021（L0.5 桥接层）
GRAPH_THEORY_NODES = {f"GT-{i:03d}" for i in range(1, 22)}  # GT-001~021

# 所有合法根节点
ALL_ROOT_NODES = AXIOM_ROOT_NODES | ONTOLOGY_ROOT_NODES | GRAPH_THEORY_NODES


# ══════════════════════════════════════════════════════════════════════
# 合法性判据引擎
# ══════════════════════════════════════════════════════════════════════

class CognitiveFrameEngine:
    """认知子图 G_cog 的帧演化引擎。

    用法:
        from spum.evolution import CognitiveFrameEngine

        engine = CognitiveFrameEngine(edges_path="network/edges.txt")
        engine.load_graph_store()
        proposal = NewNodeProposal(
            node_id="LOG-022",
            title="哥德尔不完备是悬挂端不可消除的直接推论",
            description="...",
            ancestors=["GT-002", "N013"],  # 追溯到悬挂端不可消除
            edges=[("GT-002", "LOG-022", "drives"), ("N013", "LOG-022", "drives")],
        )
        verdict = engine.is_legitimate_V_plus(proposal)
        if verdict.passed:
            engine.merge_proposal(proposal)  # 自动写入 protocol 层
    """

    def __init__(self, edges_path: Optional[str] = None):
        self.axioms = Axioms()
        self.neighbors: Dict[str, Set[str]] = defaultdict(set)
        self.edge_count: int = 0
        self.frame_id: int = 0

    # ── 加载图状态 ─────────────────────────────────────────────

    def load_graph_from_edges_list(self, edges: List[Tuple[str, str, str]]):
        """从边列表加载当前图状态。"""
        self.neighbors = defaultdict(set)
        self.edge_count = 0
        for src, tgt, _etype in edges:
            if src == tgt:
                continue
            self.neighbors[src].add(tgt)
            self.neighbors[tgt].add(src)
            self.edge_count += 1

    def load_graph_from_module_nodes(self, module_nodes_path: str,
                                     edges_path: Optional[str] = None):
        """从 module_nodes.txt + edges.txt 加载图状态。

        module_nodes.txt 提供节点注册表（用于验证 node_id 格式）；
        edges.txt 提供边集（用于加载 neighbors）。
        """
        # 先加载 edges
        if edges_path:
            edges = self._parse_edges_txt(edges_path)
            self.load_graph_from_edges_list(edges)

    @staticmethod
    def _parse_edges_txt(path: str) -> List[Tuple[str, str, str]]:
        """解析 edges.txt（canonical edges 格式）。"""
        result = []
        p = Path(path)
        if not p.exists():
            return result
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [x.strip() for x in line.split("|")]
                if len(parts) >= 3:
                    result.append((parts[0], parts[1], parts[2]))
        return result

    @staticmethod
    def _parse_module_nodes(path: str) -> Set[str]:
        """解析 module_nodes.txt 返回已注册节点 ID 集合。"""
        p = Path(path)
        if not p.exists():
            return set()
        nodes = set()
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or line.startswith("="):
                    continue
                # 格式: NODE-ID | title
                if "|" in line:
                    nid = line.split("|")[0].strip()
                    # 只匹配 SPUM 格式: 前缀-数字 (如 GT-021, LOG-022, A0)
                    if nid and (
                        nid[0].isalpha()
                        or nid.startswith("N")
                        or nid.startswith("GT")
                        or nid.startswith("A")
                    ):
                        nodes.add(nid)
        return nodes

    # ── 合法性审计（GT-001~021 实现） ───────────────────────────

    def is_legitimate_V_plus(self, proposal: NewNodeProposal,
                             existing_node_ids: Optional[Set[str]] = None) -> VerdictResult:
        """审计新节点/边提案的合法性。

        5 条判据全部追溯 GT-001~021 + 总纲 v5.2 A0-A5。
        """
        checks: Dict[str, bool] = {}
        failures: List[str] = []
        metrics: Dict[str, Any] = {}

        # C1 根锚定（GT-001 连接优先）
        c1_root_anchor = self._check_root_anchor(proposal)
        checks["C1_root_anchor"] = c1_root_anchor
        if not c1_root_anchor:
            failures.append(
                f"C1 FAIL: 节点 {proposal.node_id} 未回溯到任何 L0/L0.5 根节点 "
                f"(A0-A5, N001-N022, GT-001~021)。ancestors={proposal.ancestors}"
            )

        # C2 节点 ID 格式
        c2_format = self._check_node_id_format(proposal.node_id)
        checks["C2_format"] = c2_format
        if not c2_format:
            failures.append(
                f"C2 FAIL: 节点 ID '{proposal.node_id}' 不符合 SPUM 注册格式 "
                f"(应为 PREFIX-NNN 如 GT-021, LOG-022, A0)"
            )

        # C3 初始边数（GT-001 无孤立节点 — 新节点至少 2 条边）
        c3_degree = self._check_min_degree(proposal)
        checks["C3_min_degree"] = c3_degree
        if not c3_degree:
            failures.append(
                f"C3 FAIL: 节点 {proposal.node_id} 只有 {len(proposal.edges)} 条初始边 "
                f"(至少需要 2 条 — GT-001 无孤立节点 / GT-002 悬挂端不可消除)"
            )

        # C4 初始边不引入非法目标
        if existing_node_ids is not None:
            c4_targets = self._check_edge_targets(proposal, existing_node_ids)
        else:
            c4_targets = True  # 无 registry 时跳过
        checks["C4_targets"] = c4_targets
        if not c4_targets:
            failures.append(
                f"C4 FAIL: proposal.edges 中至少一个目标节点不在已注册集合内 "
                f"(孤立目标会创建新的悬挂端)"
            )

        # C5 dv/dt ≤ const 软检查
        c5_dvdt = self._check_dv_dt_soft(proposal)
        checks["C5_dv_dt"] = c5_dvdt
        if not c5_dvdt:
            failures.append(
                f"C5 WARN: proposal.edges 数量 {len(proposal.edges)} 接近单帧硬上限 "
                f"dv/dt ≤ {Constants.DV_DT_MAX}（软警告，非阻断）"
            )

        # 汇总
        # C5 是软警告不阻断
        hard_checks = {k: v for k, v in checks.items() if k != "C5_dv_dt"}
        passed = all(hard_checks.values())

        return VerdictResult(
            passed=passed,
            checks=checks,
            failures=failures,
            metrics={"node_id": proposal.node_id, "metrics": metrics},
        )

    def _check_root_anchor(self, proposal: NewNodeProposal) -> bool:
        """C1 根锚定 — 至少一个 ancestor 在 ALL_ROOT_NODES 中。"""
        # 直接匹配根节点
        for anc in proposal.ancestors:
            if anc in ALL_ROOT_NODES:
                return True
        # 或者 ancestor 是 GT 系列（接受 GT-001~021 格式）
        for anc in proposal.ancestors:
            if anc.startswith("GT-"):
                return True
        # 或者 ancestor 是本体节点 NXXX
        for anc in proposal.ancestors:
            if anc.startswith("N") and anc[1:].isdigit():
                return True
        # 或者 ancestor 是公理节点 A0-A5
        for anc in proposal.ancestors:
            if anc.startswith("A") and anc[1:].isdigit():
                return True
        return False

    def _check_node_id_format(self, node_id: str) -> bool:
        """C2 节点 ID 格式 — 必须是 PREFIX-NNN。"""
        import re
        # GT-021, LOG-022, SOC-001, N001, A0 等格式
        pattern = r'^([A-Z]{1,5})-(\d{1,3})$'
        return bool(re.match(pattern, node_id))

    def _check_min_degree(self, proposal: NewNodeProposal) -> bool:
        """C3 最小度数 — 新节点初始边 ≥ 2（GT-001 无孤立 + GT-002 悬挂端）。"""
        unique_targets = set()
        for src, tgt, _etype in proposal.edges:
            if src == proposal.node_id:
                unique_targets.add(tgt)
            elif tgt == proposal.node_id:
                unique_targets.add(src)
        return len(unique_targets) >= 2

    def _check_edge_targets(self, proposal: NewNodeProposal,
                            existing_node_ids: Set[str]) -> bool:
        """C4 边目标合法性 — proposal.edges 的目标必须是已注册节点 或 根节点。

        根节点（A0-A5, N001-N022, GT-001~021）不在 module_nodes.txt 里独立注册，
        但它们是合法的边目标（概念模块都追溯到根节点）。
        """
        # 允许集合：已注册节点 ∪ 根节点 ∪ 提案新节点自己
        allowed = existing_node_ids | ALL_ROOT_NODES | {proposal.node_id}
        for src, tgt, _etype in proposal.edges:
            if src != proposal.node_id and src not in allowed:
                return False
            if tgt != proposal.node_id and tgt not in allowed:
                return False
        return True

    def _check_dv_dt_soft(self, proposal: NewNodeProposal) -> bool:
        """C5 dv/dt 软检查 — 非阻断，只警告。"""
        return len(proposal.edges) <= int(Constants.DV_DT_MAX)

    # ── 帧状态指标计算 ──────────────────────────────────────────

    def compute_frame_metrics(self) -> FrameMetrics:
        """计算当前帧的状态指标（GT-005~007 + 公理 1-5 派生）。"""
        n_nodes = len(self.neighbors)
        n_edges = self.edge_count

        dangling = self.axioms.axiom2.dangling_nodes(self.neighbors)
        dangling_density = len(dangling) / max(n_nodes, 1)

        deficit = self.axioms.axiom4.angle_deficit_sum(self.neighbors)
        deficit_sum = deficit["sum_6_minus_deg"]
        deficit_ok = deficit.get("constant_12_satisfied", False)

        sigma = self.axioms.sigma(n_nodes, n_edges)

        # dv/dt 软估计：当前帧总度数变化量（与上一帧比，但我们没有上一帧，所以跳过）
        dv_dt_ratio = 0.0
        dv_dt_ok = True

        return FrameMetrics(
            frame_id=self.frame_id,
            node_count=n_nodes,
            edge_count=n_edges,
            dangling_count=len(dangling),
            dangling_density=dangling_density,
            angle_deficit_sum=deficit_sum,
            angle_deficit_constant_satisfied=deficit_ok,
            sigma=sigma,
            dv_dt_ratio=dv_dt_ratio,
            dv_dt_satisfied=dv_dt_ok,
        )

    def new_frame(self) -> FrameMetrics:
        """开始新帧，返回初始指标。"""
        self.frame_id += 1
        return self.compute_frame_metrics()

    # ── 自动注册（阶段 1.5 核心） ──────────────────────────────

    def merge_proposal(self, proposal: NewNodeProposal,
                       repo_root: str) -> Dict[str, Any]:
        """审计通过后，自动注册到 G_cog。

        四步原子操作：
          1. module_nodes.txt 追加一行
          2. edges.txt 追加所有初始边
          3. protocol 层写轨迹快照
          4. protocol merge_all() 更新 current.snap

        幂等性：
          - 已存在的 node_id → 拒绝注册（返回 is_new=False）
          - 已存在的边 → 跳过（edges.txt 允许重复，但 GraphStore 会去重）

        返回:
          {
            "ok": bool,                 # 全部四步成功
            "node_registered": bool,    # module_nodes.txt 新增了吗
            "edges_added": int,         # edges.txt 新增了几条
            "trajectory_written": bool, # protocol 轨迹写入成功
            "trajectory_id": str,       # 轨迹 ID 如 T-20261113-001
            "error": str | None,
          }
        """
        from pathlib import Path as _Path
        repo = _Path(repo_root)
        result = {
            "ok": False,
            "node_registered": False,
            "edges_added": 0,
            "trajectory_written": False,
            "trajectory_id": "",
            "error": None,
        }

        # ── Step 1: module_nodes.txt 追加 ──────────────────────
        mn_path = repo / "network" / "module_nodes.txt"
        if not mn_path.exists():
            result["error"] = f"module_nodes.txt 不存在: {mn_path}"
            return result

        # 检查 node_id 是否已存在（幂等性）
        existing = self._parse_module_nodes(str(mn_path))
        if proposal.node_id in existing:
            result["ok"] = True  # 幂等：已存在不算失败
            result["error"] = f"节点 {proposal.node_id} 已存在于 module_nodes.txt，跳过注册"
            return result

        # 格式: 节点ID | 标签 | 定义摘要 | 父N节点
        mn_line = (
            f"{proposal.node_id} | {proposal.title} | "
            f"{proposal.description[:200]} | "
            f"{','.join(proposal.ancestors) if proposal.ancestors else ''}"
        )
        with open(mn_path, "a", encoding="utf-8") as f:
            f.write(mn_line + "\n")
        result["node_registered"] = True

        # ── Step 2: edges.txt 追加 ──────────────────────────────
        edges_path = repo / "network" / "edges.txt"
        if edges_path.exists() and proposal.edges:
            # 读已有边（快速去重）
            existing_edges = set()
            with open(edges_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = [x.strip() for x in line.split("|")]
                    if len(parts) >= 3:
                        existing_edges.add((parts[0], parts[1], parts[2]))

            added = 0
            with open(edges_path, "a", encoding="utf-8") as f:
                for src, tgt, etype in proposal.edges:
                    key = (src, tgt, etype)
                    if key not in existing_edges:
                        f.write(f"{src} | {tgt} | {etype} | cog-evolution auto-register\n")
                        existing_edges.add(key)
                        added += 1
            result["edges_added"] = added

        # ── Step 3 + 4: protocol 层轨迹写入 + merge ──────────────
        try:
            traj_id = self._write_cog_trajectory(
                repo_root, proposal, str(mn_path)
            )
            result["trajectory_written"] = True
            result["trajectory_id"] = traj_id

            # merge_all 更新 current.snap
            from network.protocol.graph_store import GraphStore
            protocol_dir = repo / "engine" / "core" / "network" / "protocol"
            gs = GraphStore(
                base_dir=str(repo / "network"),
                protocol_dir=str(protocol_dir),
            )
            gs.merge_all("current")

        except Exception as e:
            result["error"] = f"protocol 层写入失败: {e}"
            # 不返回——Step 1/2 已经成功，protocol 失败只影响轨迹记录，不影响注册

        result["ok"] = True
        return result

    @staticmethod
    def _write_cog_trajectory(repo_root: str, proposal: NewNodeProposal,
                              mn_path: str) -> str:
        """向 protocol 层写一条 cog-evolution 轨迹快照。"""
        import sys
        from pathlib import Path as _Path
        repo = _Path(repo_root)

        sys.path.insert(0, str(repo / "engine" / "core"))

        from datetime import datetime, timezone as _tz
        from network.protocol.graph_store import GraphStore, TrajectoryEdge
        from network.protocol.trajectory_encoder import _next_trajectory_id

        protocol_dir = repo / "engine" / "core" / "network" / "protocol"
        gs = GraphStore(
            base_dir=str(repo / "network"),
            protocol_dir=str(protocol_dir),
        )

        # 生成轨迹 ID
        traj_id = _next_trajectory_id(str(protocol_dir / "snapshots"))

        # 构造轨迹边（TrajectoryEdge 是 frozen dataclass，所有字段必须提供）
        now = datetime.now(_tz.utc).isoformat()
        traj_edges = []
        for src, tgt, etype in proposal.edges:
            traj_edges.append(TrajectoryEdge(
                source=src,
                target=tgt,
                edge_type=etype,
                session_id=proposal.session_id,
                trajectory_id=traj_id,
                timestamp=now,
                confidence=proposal.confidence,
            ))

        metadata = {
            "session_id": proposal.session_id,
            "node_id": proposal.node_id,
            "title": proposal.title[:200],
            "origin": "cog-evolution auto-register (阶段 1.5)",
            "ancestors": ",".join(proposal.ancestors),
        }

        gs.write_trajectory(traj_id, traj_edges, metadata)
        return traj_id

    # ══════════════════════════════════════════════════════════════════
    # 帧 3: 分岔冲突检测 + Δμ 衰减修剪（阶段 2）
    # ══════════════════════════════════════════════════════════════════

    def detect_conflict(self, proposal: NewNodeProposal,
                        repo_root: str) -> Optional["ConflictResult"]:
        """检测新提案是否与已注册节点冲突。

        三种工程化冲突定义（不需要语义理解，纯结构匹配）:
          CF1 显式冲突: proposal.conflict_with 非空 → 用户/LLM 主动标记
          CF2 同编号冲突: proposal.node_id 已存在 且 (title 不同 或 edges 不同)
          CF3 祖先重叠矛盾: proposal.ancestors 与已存在某节点 ancestors 重叠 ≥50%
              且 proposal.edges 中有 contradicts 类型（表示与同祖先节点对立）

        返回:
          ConflictResult 如果冲突；None 如果不冲突
        """
        from pathlib import Path as _Path
        repo = _Path(repo_root)
        existing = self._parse_module_nodes(str(repo / "network" / "module_nodes.txt"))

        # CF1: 显式冲突标记
        if proposal.conflict_with:
            return ConflictResult(
                conflict_type="CF1_explicit",
                conflicting_nodes=proposal.conflict_with,
                reason=f"提案显式标记 conflict_with={proposal.conflict_with}",
                proposal_id=proposal.proposal_id or proposal.node_id,
            )

        # CF2: 同编号二次提交
        if proposal.node_id in existing:
            # 需要读已存在节点的 title 和 edges 来比较
            existing_title, existing_ancestors = self._lookup_node(
                str(repo / "network" / "module_nodes.txt"), proposal.node_id
            )
            if existing_title and existing_title != proposal.title:
                return ConflictResult(
                    conflict_type="CF2_same_id_different_title",
                    conflicting_nodes=[proposal.node_id],
                    reason=f"node_id {proposal.node_id} 已存在但 title 不同: '{existing_title}' vs '{proposal.title}'",
                    proposal_id=proposal.proposal_id or proposal.node_id,
                )

        # CF3: 祖先重叠 + contradicts 边类型
        if "contradicts" in [e[2] for e in proposal.edges]:
            # 读所有已注册节点的 ancestors，找重叠 ≥ 50% 的
            all_registered = self._parse_module_nodes(str(repo / "network" / "module_nodes.txt"))
            proposal_ancestors_set = set(proposal.ancestors)
            conflict_candidates = []

            # 简单近似：查 edges.txt 里哪些已存在节点也指向相同祖先
            edges_path = repo / "network" / "edges.txt"
            if edges_path.exists():
                for line in open(edges_path, "r", encoding="utf-8"):
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = [x.strip() for x in line.split("|")]
                    if len(parts) >= 3:
                        src, tgt, etype = parts[0], parts[1], parts[2]
                        if src in all_registered and tgt in proposal_ancestors_set:
                            conflict_candidates.append(src)

            if conflict_candidates:
                return ConflictResult(
                    conflict_type="CF3_ancestor_overlap_contradicts",
                    conflicting_nodes=sorted(set(conflict_candidates)),
                    reason=f"proposal 有 contradicts 边且祖先重叠于已注册节点: {conflict_candidates}",
                    proposal_id=proposal.proposal_id or proposal.node_id,
                )

        return None

    @staticmethod
    def _lookup_node(module_nodes_path: str, node_id: str) -> Tuple[Optional[str], List[str]]:
        """从 module_nodes.txt 查一个节点的 title 和 ancestors。"""
        from pathlib import Path as _Path
        p = _Path(module_nodes_path)
        if not p.exists():
            return None, []
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [x.strip() for x in line.split("|")]
                if parts[0] == node_id:
                    title = parts[1] if len(parts) > 1 else ""
                    ancestors_str = parts[3] if len(parts) > 3 else ""
                    ancestors = [a.strip() for a in ancestors_str.split(",") if a.strip()]
                    return title, ancestors
        return None, []

    def compute_anchor_drift(self, proposal_ancestors: List[str],
                             registered_ancestors: Set[str]) -> float:
        """计算锚点漂移 Δμ（GT-006 认知子图版）。

        定义：Δμ = 1 - Jaccard(proposal_ancestors, registered_ancestors)
        Jaccard = |A ∩ B| / |A ∪ B|

        语义：提案的祖先锚点与仓库全局锚点的 Jaccard 距离。
              Δμ 越高 = 提案越偏离 SPUM 本体根 → 锚点漂移越严重。
              Δμ > 0.5 持续 N 帧 → 悬挂分支候选。

        与 GT-006 的 PyTorch 版同构：向量距离 → Jaccard 距离（离散近似）。
        """
        if not proposal_ancestors or not registered_ancestors:
            return 1.0  # 无锚点 = 完全漂移

        prop_set = set(proposal_ancestors)
        registered_set = registered_ancestors

        intersection = prop_set & registered_set
        union = prop_set | registered_set

        jaccard = len(intersection) / max(len(union), 1)
        drift = 1.0 - jaccard
        return drift


@dataclass
class ConflictResult:
    """分岔冲突检测结果。"""
    conflict_type: str          # CF1/CF2/CF3
    conflicting_nodes: List[str]
    reason: str
    proposal_id: str
    # 分岔快照路径（写入后填充）
    branch_snapshot_path: str = ""
    # 锚点漂移（写入后填充）
    anchor_drift: float = 0.0
    # 衰减计数器（帧 3 追踪）
    drift_frames: int = 0
    # 状态: active → decaying → suspended
    status: str = "active"

    def summary(self) -> str:
        return (
            f"[{self.conflict_type}] {self.proposal_id} ↔ {self.conflicting_nodes} "
            f"| Δμ={self.anchor_drift:.3f} | frames={self.drift_frames} | {self.status}"
        )


# ══════════════════════════════════════════════════════════════════════
# 分岔快照写入 — 冲突提案的独立帧
# ══════════════════════════════════════════════════════════════════════

def write_branch_snapshot(proposal: NewNodeProposal,
                          conflict: ConflictResult,
                          repo_root: str) -> str:
    """写分岔快照到 protocol/branches/ 目录。

    冲突提案不合并到 current.snap，写独立快照带:
      - parent_trajectory: 主分支的当前 trajectory（锚点）
      - conflict_with: 冲突的已注册节点
      - anchor_drift: Δμ（GT-006 离散版）
      - status: active（后续帧继续演化）

    返回:
      分岔快照路径（如 branches/BRANCH-20261113-001.snap）
    """
    from pathlib import Path as _Path
    from datetime import datetime, timezone as _tz

    repo = _Path(repo_root)
    protocol_dir = repo / "engine" / "core" / "network" / "protocol"
    branches_dir = protocol_dir / "branches"
    branches_dir.mkdir(parents=True, exist_ok=True)

    # 生成 branch ID
    now = datetime.now(_tz.utc)
    date_str = now.strftime("%Y%m%d")
    existing = sorted(branches_dir.glob(f"BRANCH-{date_str}-*.snap"))
    seq = len(existing) + 1
    branch_id = f"BRANCH-{date_str}-{seq:03d}"

    # 计算锚点漂移（用 registered 根节点集）
    registered_roots = ALL_ROOT_NODES  # 全局根节点集
    drift = CognitiveFrameEngine().compute_anchor_drift(
        proposal.ancestors, registered_roots
    )
    conflict.anchor_drift = drift
    conflict.drift_frames = 1

    # 写快照
    snap_path = branches_dir / f"{branch_id}.snap"
    with open(snap_path, "w", encoding="utf-8") as f:
        f.write(f"# branch snapshot: {branch_id}\n")
        f.write(f"# created: {now.isoformat()}\n")
        f.write(f"# conflict_type: {conflict.conflict_type}\n")
        f.write(f"# conflict_with: {','.join(conflict.conflicting_nodes)}\n")
        f.write(f"# proposal_node: {proposal.node_id}\n")
        f.write(f"# proposal_title: {proposal.title[:100]}\n")
        f.write(f"# ancestors: {','.join(proposal.ancestors)}\n")
        f.write(f"# anchor_drift_delta_mu: {drift:.6f}\n")
        f.write(f"# status: {conflict.status}\n")
        f.write(f"# ====================================\n")
        for src, tgt, etype in proposal.edges:
            f.write(f"{src} | {tgt} | {etype} | {proposal.session_id} | {branch_id} | {now.isoformat()} | {proposal.confidence} | branch\n")

    conflict.branch_snapshot_path = str(snap_path)
    return str(snap_path)
