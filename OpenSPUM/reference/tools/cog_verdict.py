#!/usr/bin/env python3
"""
SPUM 认知合法性审计 CLI — cog_verdict.py
=========================================

用法:
    # 审计当前仓库所有已注册节点（module_nodes.txt 343 节点基准测试）
    py cog_verdict.py audit_repo

    # 提交一个新节点提案
    py cog_verdict.py propose \
        --node-id LOG-022 \
        --title "哥德尔不完备是悬挂端不可消除的直接推论" \
        --ancestors GT-002 N013 \
        --edges GT-002->LOG-022:drives N013->LOG-022:drives \
        --session trae

    # 审计一个已有节点
    py cog_verdict.py check --node-id LOG-021

输出:
    每条命令都返回 VerdictResult（JSON）+ 终端 summary
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

# 路径引导
_ENGINE_ROOT = Path(__file__).resolve().parent.parent
_SPUM_CORE = _ENGINE_ROOT.parent

sys.path.insert(0, str(_ENGINE_ROOT / "core"))

from spum.evolution import (
    CognitiveFrameEngine,
    NewNodeProposal,
    VerdictResult,
    ALL_ROOT_NODES,
)


def _load_paths() -> Dict[str, Path]:
    """确定仓库关键文件路径。"""
    return {
        "module_nodes": _SPUM_CORE / "network" / "module_nodes.txt",
        "edges": _SPUM_CORE / "network" / "edges.txt",
        "nodes": _SPUM_CORE / "network" / "nodes.txt",
    }


def cmd_audit_repo(args):
    """审计整个仓库已注册节点（基准测试）。"""
    paths = _load_paths()
    engine = CognitiveFrameEngine()

    # 加载 graph store
    edges = engine._parse_edges_txt(str(paths["edges"]))
    engine.load_graph_from_edges_list(edges)
    registered = engine._parse_module_nodes(str(paths["module_nodes"]))

    print(f"=== SPUM 认知合法性审计 ===")
    print(f"module_nodes: {len(registered)} 节点已注册")
    print(f"edges: {len(edges)} 边")
    print(f"neighbors: {len(engine.neighbors)} 节点 / {engine.edge_count} 边")
    print()

    # 帧状态指标
    metrics = engine.compute_frame_metrics()
    print(f"=== 帧状态指标 ===")
    print(f"  δ (GT-005 悬挂端密度):   {metrics.dangling_density:.4f}  (GT-002: 必须 > 0)")
    print(f"  Σ(6-deg) (GT-003):       {metrics.angle_deficit_sum}  {'✅ = 12' if metrics.angle_deficit_constant_satisfied else '❌ ≠ 12'}")
    print(f"  σ (GT-008):              {metrics.sigma:.4f}")
    print(f"  dv/dt ≤ const (公理A0):  {metrics.dv_dt_ratio:.4f}  {'✅' if metrics.dv_dt_satisfied else '❌'}")
    print()

    # 根节点集统计
    roots_in_registry = registered & ALL_ROOT_NODES
    print(f"=== 根节点集 ===")
    print(f"  公理根 (A0-A5):          {len({'A0','A1','A2','A3','A4','A5'} & registered)} / 6")
    print(f"  本体根 (N001-N022):      {len({f'N{i:03d}' for i in range(1,23)} & registered)} / 22")
    print(f"  图论根 (GT-001~021):     {len({f'GT-{i:03d}' for i in range(1,22)} & registered)} / 21")
    print(f"  合计根节点覆盖率:         {len(roots_in_registry)} / {len(ALL_ROOT_NODES)}")
    print()

    # 逐节点审计（抽样：选 10 个典型节点）
    print(f"=== 典型节点审计（抽样 10 个） ===")
    samples = ["GT-001", "GT-021", "N013", "LOG-001", "MATH-001",
               "SOC-001", "ECON-001", "PROG-001", "PHIL-001", "CTL-001"]
    for nid in samples:
        if nid in registered:
            verdict = engine.is_legitimate_V_plus(
                NewNodeProposal(
                    node_id=nid, title=f"审计 {nid}", description="audit",
                    ancestors=[], edges=[],  # 无祖先 → C1 会 FAIL（因为这是已注册节点，不是新提案）
                ),
                existing_node_ids=registered,
            )
            status = "✅ REGISTERED" if nid in registered else "❌ UNKNOWN"
            root_check = nid in ALL_ROOT_NODES
            print(f"  {nid:12s}  {status}  root={root_check}  {verdict.summary().split(chr(10))[0]}")
    print()

    # 汇总
    print(f"=== 汇总 ===")
    print(f"  已注册节点:  {len(registered)}")
    print(f"  根节点覆盖:  {len(roots_in_registry)} / {len(ALL_ROOT_NODES)}")
    print(f"  拓扑常数 12: {'✅ satisfied' if metrics.angle_deficit_constant_satisfied else '❌ NOT SATISFIED'}")
    print(f"  悬挂端 δ:    {metrics.dangling_density:.4f} (> 0 符合 GT-002)")
    print(f"  图状态:      {metrics.node_count} 节点 / {metrics.edge_count} 边")

    # 输出 JSON
    result = {
        "registered_nodes": len(registered),
        "edges": len(edges),
        "frame_metrics": {
            "node_count": metrics.node_count,
            "edge_count": metrics.edge_count,
            "dangling_density": metrics.dangling_density,
            "angle_deficit_sum": metrics.angle_deficit_sum,
            "constant_12_satisfied": metrics.angle_deficit_constant_satisfied,
            "sigma": metrics.sigma,
        },
        "root_coverage": {
            "total_roots": len(ALL_ROOT_NODES),
            "covered": len(roots_in_registry),
        },
        "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    }
    print()
    print(f"=== JSON ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def cmd_propose(args):
    """提交新节点提案（干运行，只审计不注册）。"""
    paths = _load_paths()
    engine = CognitiveFrameEngine()

    edges = engine._parse_edges_txt(str(paths["edges"]))
    engine.load_graph_from_edges_list(edges)
    registered = engine._parse_module_nodes(str(paths["module_nodes"]))

    # 解析 args.edges: 格式 "SRC->TGT:TYPE SRC->TGT:TYPE"
    edges_parsed = []
    for e_str in args.edges or []:
        # SRC->TGT:TYPE
        parts = e_str.split("->")
        if len(parts) == 2:
            src = parts[0].strip()
            rest = parts[1].strip()
            if ":" in rest:
                tgt, etype = rest.split(":", 1)
            else:
                tgt, etype = rest, "drives"
            edges_parsed.append((src.strip(), tgt.strip(), etype.strip()))

    proposal = NewNodeProposal(
        node_id=args.node_id,
        title=args.title,
        description=args.description or "(no description)",
        ancestors=args.ancestors or [],
        edges=edges_parsed,
        session_id=args.session or "cog_verdict_cli",
        confidence=args.confidence or 1.0,
    )

    print(f"=== 新节点提案 ===")
    print(f"  node_id:     {proposal.node_id}")
    print(f"  title:       {proposal.title}")
    print(f"  ancestors:   {proposal.ancestors}")
    print(f"  edges:       {proposal.edges}")
    print(f"  registered:  {len(registered)} 节点")
    print()

    verdict = engine.is_legitimate_V_plus(proposal, existing_node_ids=registered)
    print(f"=== 合法性审计结果 ===")
    print(verdict.summary())

    apply_result = None
    if getattr(args, "apply", False):
        if verdict.passed:
            repo_root = str(Path(paths["module_nodes"]).resolve().parent.parent)
            apply_result = engine.merge_proposal(proposal, repo_root)
            print(f"=== 自动注册结果 (--apply) ===")
            print(f"  ok:                 {apply_result['ok']}")
            print(f"  node_registered:    {apply_result['node_registered']}")
            print(f"  edges_added:        {apply_result['edges_added']}")
            print(f"  trajectory_written: {apply_result['trajectory_written']}")
            print(f"  trajectory_id:      {apply_result['trajectory_id']}")
            if apply_result.get("error"):
                print(f"  error:              {apply_result['error']}")
        else:
            print(f"=== --apply 被跳过：审计未通过 ===")

    result = {
        "proposal": {
            "node_id": proposal.node_id,
            "title": proposal.title,
            "ancestors": proposal.ancestors,
            "edges": proposal.edges,
        },
        "verdict": {
            "passed": verdict.passed,
            "checks": verdict.checks,
            "failures": verdict.failures,
        },
        "apply": apply_result,
    }
    print()
    print(f"=== JSON ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    sys.exit(0 if verdict.passed else 1)


def cmd_check(args):
    """审计已存在节点（查它是否仍满足判据）。"""
    paths = _load_paths()
    engine = CognitiveFrameEngine()

    registered = engine._parse_module_nodes(str(paths["module_nodes"]))
    node_id = args.node_id

    if node_id not in registered:
        print(f"❌ 节点 {node_id} 不在 module_nodes.txt 里")
        sys.exit(1)

    print(f"=== 节点 {node_id} ===")
    print(f"  registered: ✅")

    # 构造一个假的 proposal（因为 is_legitimate_V_plus 的接口是 proposal）
    verdict = engine.is_legitimate_V_plus(
        NewNodeProposal(
            node_id=node_id, title="", description="",
            ancestors=[], edges=[],
        ),
        existing_node_ids=registered - {node_id},
    )
    print(f"  C2 (格式): {'✅' if verdict.checks.get('C2_format', False) else '❌'}")
    print(f"  C1 (根锚定): 对已注册节点不强制（注册时已过审）")


def cmd_propose_branch(args):
    """分岔冲突提案（帧 3）。"""
    paths = _load_paths()
    engine = CognitiveFrameEngine()

    repo_root = str(Path(paths["module_nodes"]).resolve().parent.parent)
    edges = engine._parse_edges_txt(str(paths["edges"]))
    engine.load_graph_from_edges_list(edges)
    registered = engine._parse_module_nodes(str(paths["module_nodes"]))

    # 解析 edges 参数
    edges_parsed = []
    for e_str in args.edges or []:
        if "->" not in e_str:
            continue
        parts = e_str.split("->")
        src = parts[0].strip()
        rest = parts[1].strip()
        tgt, etype = rest.split(":", 1) if ":" in rest else (rest, "drives")
        edges_parsed.append((src.strip(), tgt.strip(), etype.strip()))

    proposal = NewNodeProposal(
        node_id=args.node_id,
        title=args.title,
        description="",
        ancestors=args.ancestors or [],
        edges=edges_parsed,
        session_id=args.session or "cog_verdict_cli",
        conflict_with=args.conflict_with or [],
        proposal_id=f"branch-{args.node_id}",
    )

    # Step 1: 合法性审计（C1-C5）
    print(f"=== 帧 3 分岔冲突提案 ===")
    print(f"  node_id:         {proposal.node_id}")
    print(f"  title:           {proposal.title[:80]}")
    print(f"  ancestors:       {proposal.ancestors}")
    print(f"  edges:           {proposal.edges}")
    print(f"  conflict_with:   {proposal.conflict_with}")
    print()

    verdict = engine.is_legitimate_V_plus(proposal, existing_node_ids=registered)
    print(f"=== Step 1: 合法性审计 (C1-C5) ===")
    print(verdict.summary())

    if not verdict.passed:
        print(f"❌ 合法性审计未通过，帧 3 终止")
        sys.exit(1)

    # Step 2: 冲突检测
    print()
    print(f"=== Step 2: 冲突检测 ===")
    conflict = engine.detect_conflict(proposal, repo_root)

    if conflict is None:
        print(f"  ✅ 未检测到冲突 — 正常帧演化，建议用 propose --apply 注册")
        print()
        print(f"  帧 3 未触发（冲突检测返回 None）")
        sys.exit(0)

    print(f"  ✅ 检测到冲突: {conflict.conflict_type}")
    print(f"     conflicting_nodes: {conflict.conflicting_nodes}")
    print(f"     reason: {conflict.reason}")

    # Step 3: 写分岔快照
    print()
    print(f"=== Step 3: 写分岔快照 ===")
    from spum.evolution import write_branch_snapshot
    branch_path = write_branch_snapshot(proposal, conflict, repo_root)
    print(f"  ✅ 分岔快照已写入: {branch_path}")
    print(f"     Δμ (GT-006 锚点漂移): {conflict.anchor_drift:.6f}")
    print(f"     drift_frames: {conflict.drift_frames}")
    print(f"     status: {conflict.status}")

    # Step 4: 验证主分支未被污染
    print()
    print(f"=== Step 4: 主分支完整性检查 ===")
    import subprocess
    current_snap = Path(paths["module_nodes"]).resolve().parent.parent / \
                   "engine" / "core" / "network" / "protocol" / "merged" / "current.snap"
    if current_snap.exists():
        # 检查 LOG-024（如果冲突是 CF2）是否不在主分支 current.snap 里
        content = current_snap.read_text(encoding="utf-8")
        in_main = proposal.node_id in content
        print(f"  main current.snap 包含 {proposal.node_id}: {in_main} {'❌ 应该不包含！' if in_main else '✅ 分岔正确隔离'}")

    result = {
        "proposal": {
            "node_id": proposal.node_id,
            "ancestors": proposal.ancestors,
            "conflict_with": proposal.conflict_with,
        },
        "verdict": {"passed": verdict.passed, "checks": verdict.checks},
        "conflict": {
            "detected": True,
            "conflict_type": conflict.conflict_type,
            "conflicting_nodes": conflict.conflicting_nodes,
            "anchor_drift_delta_mu": conflict.anchor_drift,
        },
        "branch_snapshot": branch_path,
    }
    print()
    print(f"=== JSON ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def cmd_empirical(args):
    """帧 4 实证反馈裁判。"""
    paths = _load_paths()
    repo_root = str(Path(paths["module_nodes"]).resolve().parent.parent)

    from spum.experimental import experimental_verdict

    node_id = args.node_id
    module_hint = args.module_hint
    module_guess = module_hint or node_id.split("-")[0] if "-" in node_id else node_id

    print(f"=== 帧 4 实证反馈裁判 ===")
    print(f"  node_id:       {node_id}")
    print(f"  module_hint:   {module_guess}")
    print(f"  referees:      {args.referees or 'all'}")
    print()

    verdict = experimental_verdict(node_id, repo_root, module_hint)

    # 按 --referees 过滤输出（如果指定了）
    if args.referees:
        filtered = {}
        for ref_name in args.referees:
            key = f"{ref_name}_" if len(ref_name) == 2 else ref_name
            for k, v in verdict.referees.items():
                if k.startswith(key):
                    filtered[k] = v
                    break
        verdict.referees = filtered

    print(f"=== 实证判决 ===")
    print(verdict.summary())

    result = {
        "node_id": node_id,
        "module": module_guess,
        "gate": verdict.gate,
        "passed": verdict.passed,
        "referees": verdict.referees,
        "timestamp": verdict.timestamp,
    }
    print()
    print(f"=== JSON ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    sys.exit(0 if verdict.passed else 1)


def main():
    parser = argparse.ArgumentParser(description="SPUM 认知合法性审计")
    sub = parser.add_subparsers(dest="command", required=True)

    # audit_repo
    sub.add_parser("audit_repo", help="审计整个仓库已注册节点")

    # propose
    p_prop = sub.add_parser("propose", help="提交新节点提案（干运行）")
    p_prop.add_argument("--node-id", required=True, help="如 LOG-022")
    p_prop.add_argument("--title", required=True, help="一行标题")
    p_prop.add_argument("--description", default="", help="可选描述")
    p_prop.add_argument("--ancestors", nargs="*", default=[], help="根节点回溯列表（可空）")
    p_prop.add_argument("--edges", nargs="*", default=[], help="SRC->TGT:TYPE 格式（可空）")
    p_prop.add_argument("--session", default="cog_verdict_cli")
    p_prop.add_argument("--confidence", type=float, default=1.0)
    p_prop.add_argument("--apply", action="store_true",
                        help="审计通过后自动注册到 module_nodes.txt + edges.txt + protocol 层")

    # check
    p_check = sub.add_parser("check", help="审计已存在节点")
    p_check.add_argument("--node-id", required=True)

    # propose_branch — 帧 3 分岔冲突提案
    p_branch = sub.add_parser("propose_branch",
                              help="提交分岔冲突提案（带 conflict_with → 写独立分支快照，不合并主分支）")
    p_branch.add_argument("--node-id", required=True)
    p_branch.add_argument("--title", required=True)
    p_branch.add_argument("--ancestors", nargs="*", default=[])
    p_branch.add_argument("--edges", nargs="*", default=[])
    p_branch.add_argument("--conflict-with", nargs="*", default=[],
                          help="显式冲突节点（CF1），或留空自动检测 CF2/CF3")
    p_branch.add_argument("--session", default="cog_verdict_cli")

    # empirical — 帧 4 实证反馈
    p_emp = sub.add_parser("empirical",
                           help="给一个节点跑实证裁判(R1 selftest / R2 cosmology / R3 thermodynamics)")
    p_emp.add_argument("--node-id", required=True)
    p_emp.add_argument("--module-hint", default=None,
                       help="模块前缀提示(FI/NUC/GEO/MATH/LOG...)，不填自动从 node_id 猜")
    p_emp.add_argument("--referees", nargs="*", default=None,
                       help="只跑指定裁判 (R1 R2 R3)，不填跑全部")

    args = parser.parse_args()

    if args.command == "audit_repo":
        cmd_audit_repo(args)
    elif args.command == "propose":
        cmd_propose(args)
    elif args.command == "check":
        cmd_check(args)
    elif args.command == "propose_branch":
        cmd_propose_branch(args)
    elif args.command == "empirical":
        cmd_empirical(args)


if __name__ == "__main__":
    main()
