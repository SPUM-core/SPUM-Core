# -*- coding: utf-8 -*-
"""SPUM 社会学·社会健康仪表盘（Phase 5.1）。

输入一张社会/组织网络图（边表 CSV：每行 `源,目标[,权重]`，可带表头），
输出 C1~C8 组可计算指标读数 + H_social 五维健康向量是否越界 +
σ 分布/度分布直方图 + 介数中心性(BC)排行。

- 纯 Python 标准库（无 numpy/networkx），复用 sim/metrics.py。
- 不传 --edges 时，用引擎生成一张确定性合成社会做演示。
- 健康阈值全部为 [经验候选/模拟标定]，不是承诺；R5 社会版：悬挂端 δ 不
  可能归零，本工具只报告"当前是否落在 H_social 经验区间"，不宣称消除问题。

用法
----
    python sim/dashboard.py                          # 合成社会演示
    python sim/dashboard.py --edges mynet.csv       # 读边表
    python sim/dashboard.py --edges net.csv --out report.txt
    python sim/dashboard.py --json                  # 额外打印机器可读 JSON
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys

# 兼容 "python sim/dashboard.py" 与 "from sim import dashboard" 两种运行方式
try:
    from . import metrics as M
    from .society_core import Society
except ImportError:  # pragma: no cover
    _HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.dirname(_HERE))  # 加入 社会学/，以 sim 包方式导入
    from sim import metrics as M
    from sim.society_core import Society

# H_social 五维经验下限（[模拟标定]，非物理常数；低于此值判"越界"）。
# 取值来源：verify_thresholds.py 对"健康族(冗余/低衰减/温和马太) vs 病态族
# (唯一桥/高衰减/强马太)"各 10 颗种子扫描，取健康族 P10 与病态族 P90 的中点。
# 仅为 n≈100 合成社会的尺度参照，真实社会须用本地网络重新标定（R5 只分区间）。
H_FLOOR = {
    "connectivity": 0.68,   # 最大连通分量占比（健康P10 1.00 / 病态P90 0.36）
    "low_isolation": 0.77,  # 1 - 孤立者占比
    "low_inequality": 0.59, # 1 - 度数基尼（对应基尼上限约 0.41）
    "low_dangling": 0.63,   # 1 - 悬挂端率 δ（对应 δ 上限约 0.37）
    "reachability": 0.28,   # 1/(1+L)
}
H_NAME = {
    "connectivity": "连通性",
    "low_isolation": "低孤立",
    "low_inequality": "低不平等",
    "low_dangling": "低悬挂(δ)",
    "reachability": "可达性",
}


def load_graph_from_csv(path: str) -> M.Graph:
    """读边表 CSV：`源,目标[,权重]`。支持整数 id 或字符串名字（自动编号）。

    以 '#' 开头的行与空行忽略；表头若含非数字首格则跳过。
    """
    name_to_id: dict[str, int] = {}

    def get_id(name: str) -> int:
        name = name.strip()
        if name not in name_to_id:
            name_to_id[name] = len(name_to_id)
        return name_to_id[name]

    edges: list[tuple[int, int, float]] = []
    with io.open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if not row or not row[0].strip() or row[0].lstrip().startswith("#"):
                continue
            cells = [c.strip() for c in row if c.strip() != ""]
            if len(cells) < 2:
                continue
            # 跳过表头：前两格都不是数字/已知名
            try:
                u = int(cells[0])
            except ValueError:
                if cells[0] in ("source", "src", "源", "from"):
                    continue
                u = get_id(cells[0])
            try:
                v = int(cells[1])
            except ValueError:
                v = get_id(cells[1])
            w = 1.0
            if len(cells) >= 3:
                try:
                    w = float(cells[2])
                except ValueError:
                    w = 1.0
            edges.append((u, v, w))
    n = max([max(u, v) for u, v, _ in edges] + [-1]) + 1
    G = M.Graph(n)
    for u, v, w in edges:
        G.add_edge(u, v, w)
    return G


def demo_graph(seed: int = 7) -> M.Graph:
    """确定性合成社会：5 个小社区 + 增长，带轻度马太。"""
    k, c = 5, 24
    n = k * c
    groups = [ci for ci in range(k) for _ in range(c)]
    S = Society(n, birth_rate=0.12, decay=0.08, matthew=1.1, d_max=60,
                in_group_bias=2.0, groups=groups, seed=seed)
    # 初始社区内密边
    import random
    rng = random.Random(seed)
    for ci in range(k):
        members = list(range(ci * c, (ci + 1) * c))
        for i, u in enumerate(members):
            for v in members[i + 1:]:
                if rng.random() < 0.12:
                    S.add_edge(u, v, 1.0)
    # 每个社区 2 个网关连成跨社区骨架（避免唯一桥）
    gateways = [members_slice for members_slice in
                [list(range(ci * c, ci * c + 2)) for ci in range(k)]]
    for ci in range(k - 1):
        S.add_edge(ci * c, (ci + 1) * c, 1.0)
        S.add_edge(ci * c + 1, (ci + 1) * c + 1, 1.0)
    S.run(40)
    return S


def _histogram(values, bins=10, width=30):
    """ASCII 直方图（对非负整数度数向量）。"""
    if not values:
        return "  （无数据）\n"
    lo, hi = min(values), max(values)
    if hi == lo:
        return f"  全部 = {lo}\n"
    edges = [lo + (hi - lo) * i / bins for i in range(bins + 1)]
    counts = [0] * bins
    for x in values:
        idx = min(bins - 1, int((x - lo) / (hi - lo) * bins))
        counts[idx] += 1
    mx = max(counts)
    lines = []
    for i in range(bins):
        bar = "█" * int(round(counts[i] / mx * width)) if mx else ""
        lines.append(f"  {edges[i]:5.1f}~{edges[i+1]:5.1f} | {bar} {counts[i]}")
    return "\n".join(lines) + "\n"


def build_report(G: M.Graph) -> dict:
    """计算 C1~C8 组指标 + 健康向量 + 排行，返回结构化 dict。"""
    deg = G.degrees()
    labels = M.label_propagation(G)
    n_comm = len(set(labels))
    bc = M.betweenness(G)
    sizes = M.component_sizes(G)
    health = M.social_health_vector(G)
    breaches = {k: (health[k] < H_FLOOR[k]) for k in health}
    top_bc = sorted(range(G.n), key=lambda v: bc[v], reverse=True)[:10]
    top_deg = sorted(range(G.n), key=lambda v: deg[v], reverse=True)[:10]
    metrics = {
        "N_nodes": G.n,
        "N_edges": G.edge_count(),
        "C1.1_sigma": M.sigma_social(G),
        "C1.2_mean_degree": M.mean_degree(G),
        "C1.3_mean_path_L": M.mean_path_length(G),
        "C1.4_clustering_C": M.clustering_coefficient(G),
        "C1.5_dangling_delta": M.dangling_rate(G),
        "C1.2_powerlaw_gamma": M.fit_powerlaw_gamma(G),
        "C2.1_modularity_Q": M.modularity(G, labels),
        "C2_n_communities": n_comm,
        "C3.2_BC_concentration_kappa": M.concentration_centrality(G),
        "C3.3_hierarchy_depth": M.hierarchy_depth(G),
        "C4.2_degree_gini": M.degree_gini(G),
        "isolated_frac": sum(1 for d in deg if d == 0) / G.n,
        "largest_component_frac": sizes[0] / G.n if sizes else 0.0,
        "n_components": len(sizes),
    }
    return {
        "metrics": metrics,
        "health": health,
        "health_breach": breaches,
        "health_floor": H_FLOOR,
        "top_betweenness": [(v, round(bc[v], 4), deg[v]) for v in top_bc],
        "top_degree": [(v, deg[v]) for v in top_deg],
        "degree_dist": deg,
    }


def render_text(rep: dict, source: str) -> str:
    m = rep["metrics"]
    out = []
    out.append("=" * 64)
    out.append("SPUM 社会学·社会健康仪表盘（Phase 5.1）")
    out.append(f"数据来源：{source}")
    out.append("=" * 64)

    def fmt(x):
        if isinstance(x, float):
            return "inf" if x == float("inf") else ("nan" if x != x else f"{x:.4f}")
        return str(x)

    out.append("\n— C1~C4 组可计算指标 —")
    labels = [
        ("C1.1 σ_social（社会密度=|V|/|E|，高=人多关系稀）", "C1.1_sigma"),
        ("C1.2 平均度数 ⟨deg⟩", "C1.2_mean_degree"),
        ("C1.2 度分布幂指数 γ（尾部<20点则 nan）", "C1.2_powerlaw_gamma"),
        ("C1.3 平均路径长度 L（最大分量）", "C1.3_mean_path_L"),
        ("C1.4 聚类系数 C", "C1.4_clustering_C"),
        ("C1.5 悬挂端率 δ（deg<2 占比，R5 恒>0）", "C1.5_dangling_delta"),
        ("C2.1 模块度 Q", "C2.1_modularity_Q"),
        ("C2   社区数（标签传播）", "C2_n_communities"),
        ("C3.2 介数集中度 κ=maxBC/ΣBC", "C3.2_BC_concentration_kappa"),
        ("C3.3 层级深度 H_depth", "C3.3_hierarchy_depth"),
        ("C4.2 度数基尼系数", "C4.2_degree_gini"),
        ("孤立者占比（deg=0）", "isolated_frac"),
        ("最大连通分量占比", "largest_component_frac"),
        ("连通分量数", "n_components"),
        ("节点数 / 边数", None),
    ]
    for name, key in labels:
        if key is None:
            out.append(f"  {name:42s}: {m['N_nodes']} / {m['N_edges']}")
        else:
            out.append(f"  {name:42s}: {fmt(m[key])}")

    out.append("\n— C1.6 H_social 健康向量（阈值 [经验候选]）—")
    for k in ["connectivity", "low_isolation", "low_inequality",
              "low_dangling", "reachability"]:
        val = rep["health"][k]
        floor = rep["health_floor"][k]
        flag = "✗ 越界" if rep["health_breach"][k] else "✓ 区间内"
        out.append(f"  {H_NAME[k]:10s} {val:6.3f}  下限 {floor:.2f}  [{flag}]")
    if any(rep["health_breach"].values()):
        out.append("  → 存在维度越出 H_social 经验区间；建议控制 δ/∇σ（见政策沙盘）。")
    else:
        out.append("  → 五维均在 H_social 经验区间（不代表完美，R5 悬挂端恒存）。")

    out.append("\n— 度分布直方图 —")
    out.append(_histogram(rep["degree_dist"]).rstrip())

    out.append("\n— 介数中心性 BC Top10（节点, BC, 度数）—")
    for v, b, d in rep["top_betweenness"]:
        out.append(f"  节点 {v:>4d}  BC={b:7.4f}  deg={d}")
    out.append("\n— 度数 Top10（节点, 度数）—")
    out.append("  " + "  ".join(f"{v}:{d}" for v, d in rep["top_degree"]))
    out.append("\n声明：δ/不平等不可消除（R5），本报告仅指示当前拓扑相对经验区间的位置，")
    out.append("      不构成任何'消除问题'的承诺；阈值为经验候选，需 verify_thresholds 标定。")
    out.append("=" * 64)
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="SPUM 社会健康仪表盘")
    ap.add_argument("--edges", help="边表 CSV 路径（源,目标[,权重]）；缺省用合成社会")
    ap.add_argument("--out", help="文本报告输出文件；缺省打印到 stdout")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--json", action="store_true", help="额外输出机器可读 JSON")
    args = ap.parse_args(argv)

    if args.edges:
        G = load_graph_from_csv(args.edges)
        source = f"CSV {args.edges}"
    else:
        G = demo_graph(args.seed)
        source = "引擎合成社会（5 社区+增长，演示）"
    rep = build_report(G)
    text = render_text(rep, source)
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="") as fh:
            fh.write(text + "\n")
        print(f"报告已写入 {args.out}")
    else:
        print(text)
    if args.json:
        payload = {k: v for k, v in rep.items() if k not in ("degree_dist",)}
        print("\n" + json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
