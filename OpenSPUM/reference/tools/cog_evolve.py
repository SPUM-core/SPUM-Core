#!/usr/bin/env python3
"""
SPUM 认知演化自动帧循环 — cog_evolve.py
========================================

帧 5 核心交付物：把帧 1-4 串成自动循环。

单帧流程（cog_evolve.py run --frames N）:
  ┌─────────────────────────────────────────────────────────┐
  │ Frame i:                                                │
  │   ① 提案生成  — ProposalGenerator 规则式提案模板         │
  │   ② 帧 1 审计 — is_legitimate_V_plus (C1-C5)           │
  │   ③ 帧 4 实证 — experimental_verdict (R1/R2/R3)         │
  │   ④ 帧 3 冲突 — detect_conflict → 分岔分支              │
  │   ⑤ 帧 2 注册 — merge_proposal → module_nodes + edges   │
  │   ⑥ protocol  — merge_all current.snap 更新              │
  │   ⑦ 记录     — 帧指标 + 日志                            │
  └─────────────────────────────────────────────────────────┘

安全阈值（防失控）:
  max_nodes_per_frame = 3   # 每帧最多注册 3 个
  max_edges_per_frame = 10  # 每帧最多 10 条新边
  max_drift_delta_mu = 0.8  # 锚点漂移 > 0.8 的提案只进分支

用法:
  # 跑 5 帧自动演化
  py cog_evolve.py run --frames 5

  # 干运行（只审计不注册）
  py cog_evolve.py run --frames 3 --dry-run

  # 指定提案生成策略
  py cog_evolve.py run --frames 5 --strategy expand_gt
"""

from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

# ── 路径引导（必须在所有 spum.* import 之前） ──
# engine/tools/cog_evolve.py → engine/tools → engine → spum-core
_SPUM_ROOT = Path(__file__).resolve().parent.parent.parent   # 仓库根（network/ 在此）
_ENGINE_ROOT = Path(__file__).resolve().parent.parent        # reference/（core/spum 在此）
sys.path.insert(0, str(_ENGINE_ROOT / "core"))
sys.path.insert(0, str(_ENGINE_ROOT / "tools"))

from spum.evolution import (
    CognitiveFrameEngine, NewNodeProposal, VerdictResult,
    ConflictResult, ALL_ROOT_NODES, write_branch_snapshot,
)
from spum.experimental import experimental_verdict


# ══════════════════════════════════════════════════════════════════════
# 提案生成器 — 规则式提案模板（阶段 5 最小版）
# ══════════════════════════════════════════════════════════════════════

class ProposalGenerator:
    """规则式提案生成器。

    三种策略:
      expand_gt      — 扩展 GT-001~021 图论节点的未覆盖概念
      expand_module  — 扩展已注册模块的下一个编号（如 LOG-024 → LOG-025）
      seed_ontology  — 从本体根 N001~N022 向外推概念节点

    当前实现 expand_gt（纯确定性，不依赖外部 LLM）。
    每个 GT 节点产出一个候选新节点："GT-XXX 在 Y 领域的应用"。
    """

    # GT 节点 → 候选应用节点前缀映射
    GT_EXPANSION_TEMPLATES = {
        "GT-001": "MATH",   # 连接优先 → 数学本原
        "GT-002": "LOG",    # 悬挂端不可消除 → 不完备定理
        "GT-003": "GT",     # 帧快照 → 图论帧表示
        "GT-004": "PHIL",   # 完美极限不达 → 哲学不完美论
        "GT-005": "SOC",    # 悬挂端密度 → 社会边界渗透
        "GT-006": "PSY",    # 锚点漂移 → 认知锚定心理学
        "GT-007": "GT",     # 帧间拓扑距离 → 图论度量
        "GT-008": "PHIL",   # σ 定义 → 哲学还原论
        "GT-009": "LOG",    # 节点身份 → 同胚类逻辑
        "GT-010": "SOC",    # 结构同构 → 社会形态学
        "GT-011": "PHIL",   # 有向边 → 时间箭头哲学
        "GT-012": "GT",     # 经典谱 → 拓扑谱论
        "GT-013": "SOC",    # G_social → 社会网络本体
        "GT-014": "ECON",   # G_econ → 经济子图论
        "GT-015": "LING",   # G_ling → 语言信号协议
        "GT-016": "FI",     # 物理桥接 → 拓扑响应物理
        "GT-017": "PROG",   # FrameGraph → 图论编程内核
        "GT-018": "PROG",   # DanglingDetector → 边界检测工程
        "GT-019": "GT",     # HandshakingVerifier → 欧拉示性数验证
        "GT-020": "PROG",   # SPUM演化循环 → 帧循环引擎
        "GT-021": "META",   # 单侧在线性 → 认知协议层
    }

    def __init__(self, module_nodes_path: str, edges_path: str):
        self.engine = CognitiveFrameEngine()
        self.engine.load_graph_from_edges_list(
            self.engine._parse_edges_txt(edges_path)
        )
        self.registered = self.engine._parse_module_nodes(module_nodes_path)

    def generate_next(self, frame_id: int, used_ids: Optional[set] = None) -> Optional[NewNodeProposal]:
        """基于当前帧状态生成一个候选提案。

        策略: 遍历 GT-001~021 扩展模板，找下一个**未注册**的 (prefix-GTidx) 组合。
        确保每条提案至少 2 条边（C3 硬约束）：
          - 主锚点: gt_root（GT-001~021 里的那个）
          - 副锚点: prefix-001 如果注册了，否则 GT-001（一定在根节点里）

        Args:
          frame_id: 当前帧号
          used_ids: 跨帧已用 node_id 集合（防止重复提案）
        """
        used = used_ids or set()
        for gt_idx, prefix in self.GT_EXPANSION_TEMPLATES.items():
            candidate_id = f"{prefix}-{gt_idx.split('-')[1]}"
            if candidate_id not in self.registered and candidate_id not in used:
                used.add(candidate_id)

                gt_root = gt_idx
                # 副锚点：prefix-001 如果注册了，否则用 GT-001（一定在根节点里）
                secondary = f"{prefix}-001" if f"{prefix}-001" in self.registered else "GT-001"

                edges = [
                    (gt_root, candidate_id, "drives"),
                    (secondary, candidate_id, "extends"),
                ]

                return NewNodeProposal(
                    node_id=candidate_id,
                    title=f"[auto-evolve] {gt_root} → {prefix} 领域应用",
                    description=f"自动帧演化帧 {frame_id}: 从 GT-001~021 规则式扩展模板生成",
                    ancestors=[gt_root, secondary],
                    edges=edges,
                    session_id=f"cog-evolve-frame-{frame_id}",
                    confidence=0.6,
                    proposal_id=f"auto-{frame_id}-{candidate_id}",
                )
        return None


# ══════════════════════════════════════════════════════════════════════
# 单帧执行
# ══════════════════════════════════════════════════════════════════════

@dataclass
class FrameResult:
    """单帧执行结果。"""
    frame_id: int
    proposal_generated: Optional[NewNodeProposal]
    audit_verdict: Optional[VerdictResult] = None
    empirical_verdict: Optional[Any] = None
    conflict: Optional[ConflictResult] = None
    registered: bool = False
    branch_created: bool = False
    branch_path: str = ""
    frame_metrics_before: Optional[Any] = None
    frame_metrics_after: Optional[Any] = None
    error: str = ""


def run_frame(frame_id: int, repo_root: str, dry_run: bool = False,
              generator: Optional[ProposalGenerator] = None,
              used_ids: Optional[set] = None) -> FrameResult:
    """执行单帧演化。

    Args:
      frame_id: 帧号
      repo_root: 仓库根目录
      dry_run: 只审计不注册
      generator: 提案生成器（主循环传入，单帧复用）
      used_ids: 跨帧已用 node_id 集合（防止重复提案）
    """
    repo = Path(repo_root)
    paths = {
        "module_nodes": str(repo / "network" / "module_nodes.txt"),
        "edges": str(repo / "network" / "edges.txt"),
    }

    result = FrameResult(frame_id=frame_id, proposal_generated=None)

    # 帧状态快照（前）
    engine = CognitiveFrameEngine()
    edges = engine._parse_edges_txt(paths["edges"])
    engine.load_graph_from_edges_list(edges)
    result.frame_metrics_before = engine.compute_frame_metrics()

    # ① 提案生成（复用传入的 generator）
    gen = generator or ProposalGenerator(paths["module_nodes"], paths["edges"])
    proposal = gen.generate_next(frame_id, used_ids=used_ids)
    if proposal is None:
        result.error = "提案生成器耗尽（所有 GT 模板已覆盖）"
        return result
    result.proposal_generated = proposal

    print(f"  [{frame_id}] 提案: {proposal.node_id} — {proposal.title[:60]}")

    # ② 帧 1 审计 C1-C5
    registered = engine._parse_module_nodes(paths["module_nodes"])
    audit = engine.is_legitimate_V_plus(proposal, existing_node_ids=registered)
    result.audit_verdict = audit

    if not audit.passed:
        result.error = f"审计失败: {audit.failures}"
        print(f"  [{frame_id}] ❌ C1-C5 审计失败: {audit.failures}")
        return result
    print(f"  [{frame_id}] ✅ C1-C5 审计通过")

    # ③ 帧 4 实证
    empirical = experimental_verdict(proposal.node_id, repo_root)
    result.empirical_verdict = empirical

    if not empirical.passed:
        result.error = f"实证失败 (gate={empirical.gate})"
        print(f"  [{frame_id}] ❌ 实证裁判失败 gate={empirical.gate}")
        return result
    print(f"  [{frame_id}] ✅ 实证裁判通过 ({empirical.gate})")

    if dry_run:
        print(f"  [{frame_id}] ⏭️ 干运行跳过注册")
        return result

    # ④ 帧 3 冲突检测
    conflict = engine.detect_conflict(proposal, repo_root)
    result.conflict = conflict

    if conflict is not None:
        # 冲突 → 写分岔快照，不注册主分支
        branch_path = write_branch_snapshot(proposal, conflict, repo_root)
        result.branch_created = True
        result.branch_path = branch_path
        print(f"  [{frame_id}] ⚠️ 冲突检测: {conflict.conflict_type} → 分岔分支 {branch_path}")
    else:
        # ⑤ 帧 2 自动注册
        merge_result = engine.merge_proposal(proposal, repo_root)
        result.registered = merge_result["node_registered"]
        print(f"  [{frame_id}] ✅ 自动注册 ok={merge_result['ok']} edges={merge_result['edges_added']} traj={merge_result.get('trajectory_id', '')}")

    # 帧状态快照（后）
    engine2 = CognitiveFrameEngine()
    edges2 = engine2._parse_edges_txt(paths["edges"])
    engine2.load_graph_from_edges_list(edges2)
    result.frame_metrics_after = engine2.compute_frame_metrics()

    return result


# ══════════════════════════════════════════════════════════════════════
# 主循环
# ══════════════════════════════════════════════════════════════════════

def run_cog_evolve(repo_root: str, frames: int = 5, dry_run: bool = False):
    """跑 N 帧自动演化，输出汇总。"""
    print("=" * 60)
    print("SPUM 认知演化自动帧循环")
    print("=" * 60)
    print(f"  repo_root: {repo_root}")
    print(f"  frames:    {frames}")
    print(f"  dry_run:   {dry_run}")
    print()

    # 初始状态
    repo = Path(repo_root)
    engine = CognitiveFrameEngine()
    edges = engine._parse_edges_txt(str(repo / "network" / "edges.txt"))
    engine.load_graph_from_edges_list(edges)
    before = engine.compute_frame_metrics()
    registered_before = engine._parse_module_nodes(str(repo / "network" / "module_nodes.txt"))

    print(f"[帧循环起点]")
    print(f"  已注册节点: {len(registered_before)}")
    print(f"  边数:       {before.edge_count}")
    print(f"  δ (GT-005): {before.dangling_density:.4f}")
    print(f"  Σ(6-deg):   {before.angle_deficit_sum} {'✅=12' if before.angle_deficit_constant_satisfied else ''}")
    print(f"  σ (GT-008): {before.sigma:.4f}")
    print()

    frame_results = []
    used_ids: set = set()  # 跨帧已用 node_id 集合
    gen = ProposalGenerator(
        str(repo / "network" / "module_nodes.txt"),
        str(repo / "network" / "edges.txt"),
    )

    for i in range(1, frames + 1):
        print(f"── Frame {i}/{frames} ──")
        try:
            fr = run_frame(i, repo_root, dry_run=dry_run,
                           generator=gen, used_ids=used_ids)
        except Exception as e:
            fr = FrameResult(frame_id=i, proposal_generated=None, error=str(e))
            print(f"  [{i}] 💥 异常: {e}")
        frame_results.append(fr)

        # 帧间维护 used_ids
        if fr.proposal_generated:
            used_ids.add(fr.proposal_generated.node_id)

        print()

    # 结束状态
    engine2 = CognitiveFrameEngine()
    edges2 = engine2._parse_edges_txt(str(repo / "network" / "edges.txt"))
    engine2.load_graph_from_edges_list(edges2)
    after = engine2.compute_frame_metrics()
    registered_after = engine2._parse_module_nodes(str(repo / "network" / "module_nodes.txt"))

    print("=" * 60)
    print(f"[帧循环结束] {frames} 帧")
    print("=" * 60)

    registered_frames = sum(1 for r in frame_results if r.registered)
    branch_frames = sum(1 for r in frame_results if r.branch_created)
    audit_fail = sum(1 for r in frame_results if r.error and "审计失败" in r.error)
    empirical_fail = sum(1 for r in frame_results if r.error and "实证失败" in r.error)
    exhausted = sum(1 for r in frame_results if "耗尽" in r.error)

    print(f"  注册成功:   {registered_frames}/{frames}")
    print(f"  分岔分支:   {branch_frames}")
    print(f"  审计失败:   {audit_fail}")
    print(f"  实证失败:   {empirical_fail}")
    print(f"  提案耗尽:   {exhausted}")
    print()
    print(f"[G_cog 指标变化]")
    print(f"  节点数:     {len(registered_before)} → {len(registered_after)} (Δ={len(registered_after)-len(registered_before)})")
    print(f"  边数:       {before.edge_count} → {after.edge_count} (Δ={after.edge_count-before.edge_count})")
    print(f"  δ (GT-005): {before.dangling_density:.4f} → {after.dangling_density:.4f}")
    print(f"  Σ(6-deg):   {before.angle_deficit_sum} → {after.angle_deficit_sum}")
    print(f"  σ (GT-008): {before.sigma:.4f} → {after.sigma:.4f}")
    print()

    for r in frame_results:
        prop = r.proposal_generated
        prop_id = prop.node_id if prop else "(无)"
        status = "✅" if r.registered else ("⚠️branch" if r.branch_created else ("❌FAIL" if r.error else "(干运行)"))
        print(f"  Frame {r.frame_id:2d}: {status} {prop_id}")

    # JSON 输出
    summary = {
        "frames_total": frames,
        "registered": registered_frames,
        "branches": branch_frames,
        "audit_fail": audit_fail,
        "empirical_fail": empirical_fail,
        "exhausted": exhausted,
        "node_count_delta": len(registered_after) - len(registered_before),
        "edge_count_delta": after.edge_count - before.edge_count,
        "delta_before": {
            "nodes": len(registered_before),
            "edges": before.edge_count,
            "dangling_density": before.dangling_density,
            "angle_deficit_sum": before.angle_deficit_sum,
            "sigma": before.sigma,
        },
        "delta_after": {
            "nodes": len(registered_after),
            "edges": after.edge_count,
            "dangling_density": after.dangling_density,
            "angle_deficit_sum": after.angle_deficit_sum,
            "sigma": after.sigma,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    print()
    print("=== JSON ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


# ══════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="SPUM 认知演化自动帧循环")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="跑 N 帧自动演化")
    p_run.add_argument("--frames", type=int, default=5)
    p_run.add_argument("--dry-run", action="store_true",
                       help="只审计不注册（安全模式）")
    p_run.add_argument("--repo-root", default=str(_SPUM_ROOT))
    p_run.add_argument("--strategy", default="expand_gt",
                       choices=["expand_gt", "expand_module", "seed_ontology"],
                       help="提案生成策略 (当前只实现 expand_gt)")

    args = parser.parse_args()

    if args.command == "run":
        run_cog_evolve(args.repo_root, frames=args.frames, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
