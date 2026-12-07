# -*- coding: utf-8 -*-
"""SPUM 社会学·组织诊断工具（Phase 5.2）。

输入组织沟通/汇报网络边表，输出：
  - Power(v) = α·deg + β·介数 + γ·V⁻能力 三来源分解（SOC-008）；
  - 层级深度 H_depth（SOC-009/SOC-028）；
  - 关键单点（高 BC 且移除后最大分量骤降=低冗余，SOC-010）；
  - 并联通道建议（SOC-010 路径 C：在单点桥接的两个分量之间补冗余边）；
  - 权力度基尼、跨部门桥接一览。

本文件自带一个确定性【合成演示组织】（15 人，含 3 处典型病灶）：
  ① 技术枢纽"TechLead"是研发组与外部的唯一通道（单点）；
  ② 远程成员"Remote1"只挂在 TechLead 一人（信息孤岛/悬挂端）；
  ③ 创始人"Founder"是连接两组的最高介数网关（顶层单点）。
数据完全虚构，仅演示拓扑诊断；不代表任何真实组织。

也可读 CSV（--edges 边表 `源,目标[,权重]`，--top 最高权威节点名）做真实诊断。

纯标准库，复用 sim/metrics.py。
用法：
    python sim/org_diagnose.py
    python sim/org_diagnose.py --edges org.csv --top CEO
"""
from __future__ import annotations

import argparse
import io
import os
import sys

try:
    from . import metrics as M
except ImportError:  # pragma: no cover
    _HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.dirname(_HERE))
    from sim import metrics as M

# Power 三来源默认权重（[经验候选]，可按组织类型调；三项归一化后加权）
ALPHA, BETA, GAMMA = 1.0 / 3, 1.0 / 3, 1.0 / 3


def build_demo_org():
    """返回 (Graph, names, supervisor[下属→上级], top)。15 人合成组织。"""
    # 编号即角色
    names = {
        0: "Founder", 1: "OpsLead", 2: "TechLead",
        3: "Ops-A", 4: "Ops-B", 5: "Ops-C",
        6: "Dev-1", 7: "Dev-2", 8: "Dev-3", 9: "Dev-4",
        10: "PM", 11: "Sales-A", 12: "Sales-B",
        13: "Remote1", 14: "Part-time",
    }
    G = M.Graph(15)
    sup = {}  # 下属 -> 直接上级

    def link(u, v, w=1.0, boss=None):
        G.add_edge(u, v, w)
        if boss is not None:
            # boss 是上级（u=上级,v=下属 或反之）
            sub = v if boss == u else u
            sup[sub] = boss

    # 创始人管两个负责人
    link(0, 1); link(0, 2)
    sup[1], sup[2] = 0, 0
    # 运营组（挂 OpsLead，组内有横向协作，冗余良好）
    for m in (3, 4, 5):
        link(1, m); sup[m] = 1
    G.add_edge(3, 4); G.add_edge(4, 5)
    # 研发组（全部只经 TechLead 与外部连通——TechLead 是唯一桥，单点）
    for m in (6, 7, 8, 9):
        link(2, m); sup[m] = 2
    G.add_edge(6, 7); G.add_edge(7, 8); G.add_edge(8, 9)  # 组内链式
    # PM 挂 Founder，销售两人挂 PM（销售组有横向边）
    link(0, 10); sup[10] = 0
    link(10, 11); link(10, 12); sup[11] = sup[12] = 10
    G.add_edge(11, 12)
    # 病灶②：远程成员只连 TechLead（悬挂端，deg=1）
    link(2, 13); sup[13] = 2
    # 兼职：挂 OpsLead 但没有任何横向边（边缘节点）
    link(1, 14); sup[14] = 1
    return G, names, sup, 0


def _descendants_count(sup: dict, node: int) -> int:
    """node 的全部下属数（含间接），由下属→上级表反推。"""
    children = {}
    for sub, boss in sup.items():
        children.setdefault(boss, []).append(sub)
    total, stack = 0, list(children.get(node, []))
    while stack:
        x = stack.pop()
        total += 1
        stack.extend(children.get(x, []))
    return total


def removal_impact(G: M.Graph, v: int) -> float:
    """移除 v 后最大连通分量占比的下降量（脆弱性贡献，0~1）。"""
    before = M.component_sizes(G)[0] / G.n
    nbr = list(G.adj[v].keys())
    # 临时移除：复制邻接
    saved = {u: dict(G.adj[u]) for u in [v] + nbr}
    for u in nbr:
        G.adj[u].pop(v, None)
    G.adj[v].clear()
    after = M.component_sizes(G)[0] / G.n
    # 还原
    G.adj[v] = saved[v]
    for u in nbr:
        if u in saved:
            G.adj[u] = saved[u]
    return before - after


def parallel_suggestion(G: M.Graph, v: int):
    """SOC-010 路径 C：移除 v 后，其邻居按所属残余分量分组，
    在最大的两组之间各取一个代表，建议加一条并联边。"""
    nbr = list(G.adj[v].keys())
    saved_v = dict(G.adj[v]); saved_u = {u: dict(G.adj[u]) for u in nbr}
    for u in nbr:
        G.adj[u].pop(v, None)
    G.adj[v].clear()
    # 邻居分组（BFS 连通）
    groups = {}
    for s in nbr:
        if s in groups:
            continue
        seen = {s}
        q = [s]
        while q:
            x = q.pop()
            for y in G.adj[x]:
                if y != v and y not in seen and y not in groups:
                    seen.add(y); q.append(y)
        for x in seen:
            groups[x] = s
    clusters = {}
    for x in nbr:
        clusters.setdefault(groups.get(x, x), []).append(x)
    # 还原
    G.adj[v] = saved_v
    for u in nbr:
        G.adj[u] = saved_u[u]
    reps = sorted(clusters.values(), key=len, reverse=True)
    if len(reps) < 2:
        return None
    return reps[0][0], reps[1][0], [len(c) for c in reps]


def diagnose(G: M.Graph, names: dict, sup: dict, top: int, alpha=ALPHA, beta=BETA, gamma=GAMMA):
    n = G.n
    deg = G.degrees()
    bc = M.betweenness(G)
    subs = {v: _descendants_count(sup, v) for v in range(n)}
    # 归一化三来源
    def norm(x):
        m = max(x) if x else 1
        return [v / m if m > 0 else 0.0 for v in x]
    d_n = norm([float(deg[v]) for v in range(n)])
    b_n = norm([bc[v] for v in range(n)])
    g_n = norm([float(subs[v]) for v in range(n)])
    power = [alpha * d_n[v] + beta * b_n[v] + gamma * g_n[v] for v in range(n)]
    impact = {v: removal_impact(G, v) for v in range(n)}
    # 关键单点：BC 高于 75 分位且移除碎裂 > 0.10
    bc_thresh = sorted(bc)[int(0.75 * (n - 1))]
    single_points = sorted(
        [v for v in range(n) if bc[v] >= bc_thresh and impact[v] > 0.10],
        key=lambda v: impact[v], reverse=True)
    gini = M.degree_gini(G)
    return {
        "names": names, "deg": deg, "bc": bc, "subs": subs,
        "d_n": d_n, "b_n": b_n, "g_n": g_n, "power": power,
        "impact": impact, "single_points": single_points,
        "gini": gini, "H_depth": M.hierarchy_depth(G),
        "kappa": M.concentration_centrality(G),
    }


def render(G: M.Graph, rep: dict, source: str) -> str:
    nm = rep["names"]
    out = ["=" * 68, "SPUM 社会学·组织诊断报告（Phase 5.2，SOC-008/009/010）",
           f"数据来源：{source}", "=" * 68]
    out.append(f"\n规模：{G.n} 人 / {G.edge_count()} 条沟通边")
    out.append(f"层级深度 H_depth = {rep['H_depth']}；介数集中度 κ = {rep['kappa']:.3f}；权力度基尼 = {rep['gini']:.3f}")
    out.append("\n— 权力 Power(v) 三来源分解（α·deg + β·BC + γ·V⁻授权，权重各 1/3，[经验候选]）—")
    out.append(f"  {'角色':10s} {'deg':>3s} {'α·deg':>7s} {'β·BC':>7s} {'γ·授权':>7s} {'Power':>7s}")
    order = sorted(range(G.n), key=lambda v: rep["power"][v], reverse=True)
    for v in order:
        out.append(f"  {nm.get(v,str(v)):10s} {rep['deg'][v]:3d} "
                   f"{rep['d_n'][v]/3:7.3f} {rep['b_n'][v]/3:7.3f} {rep['g_n'][v]/3:7.3f} "
                   f"{rep['power'][v]:7.3f}")
    out.append("\n— 关键单点（高介数 + 移除后碎裂，低冗余）—")
    if not rep["single_points"]:
        out.append("  未发现高风险单点（跨部门连接有冗余）。")
    for v in rep["single_points"]:
        out.append(f"  ⚠ {nm.get(v,str(v))}: BC={rep['bc'][v]:.3f}，移除后最大分量 ↓{rep['impact'][v]*100:.0f}%")
        sug = parallel_suggestion(G, v)
        if sug:
            a, b, sizes = sug
            out.append(f"      并联建议（SOC-010 路径C）：在 {nm.get(a,a)} 与 {nm.get(b,b)} "
                       f"之间补一条直接通道（桥接分量规模 {sizes}），降低 {nm.get(v,v)} 的中介垄断。")
    out.append("\n— 悬挂/边缘节点（deg<2，R5 社会不完美恒存，此处提示而非承诺消除）—")
    for v in range(G.n):
        if rep["deg"][v] < 2:
            out.append(f"  · {nm.get(v,str(v))}: deg={rep['deg'][v]}（建议增加第二连接边，避免单点脱落即孤立）")
    out.append("\n解读：Power 是拓扑位置属性而非个人属性；单点风险通过'并联通道'分散，")
    out.append("      目标是把碎裂冲击压进 H_social 区间，不追求零风险（R5）。")
    out.append("=" * 68)
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="SPUM 组织诊断工具")
    ap.add_argument("--edges", help="边表 CSV（源,目标[,权重]）；缺省用合成演示组织")
    ap.add_argument("--top", default="Founder", help="最高权威节点名（CSV 模式，用于定位层级；默认 Founder）")
    args = ap.parse_args(argv)
    if args.edges:
        # 复用 dashboard 的 CSV 读取
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from dashboard import load_graph_from_csv
        G = load_graph_from_csv(args.edges)
        names = {v: str(v) for v in range(G.n)}
        sup = {}
        source = f"CSV {args.edges}（未提供汇报关系，γ·V⁻授权项按 0 计）"
        top = 0
    else:
        G, names, sup, top = build_demo_org()
        source = "合成演示组织（15 人，虚构，含 3 处典型病灶）"
    rep = diagnose(G, names, sup, top)
    print(render(G, rep, source))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
