# -*- coding: utf-8 -*-
"""SPUM 社会学·健康向量阈值标定（Phase 5.4，偿 P1 遗留）。

Phase 1 验证报告登记：C1.6 健康向量五维阈值、C3 组层级阈值为 [经验候选]，
待多参数健康扫描标定。本脚本不"钦定"物理常数，而是用两族对照网络给出
[模拟标定] 的经验区间：

  健康族：高 birth、低 decay、低 matthew、多网关冗余；
  病态族：低 birth、高 decay、强 matthew、唯一桥。

对每族跑多颗确定性种子，统计五维健康向量与 δ/κ/基尼的分布，
取"健康族低分位 vs 病态族高分位"作为建议阈值（夹在两族之间），
并断言健康族在 connectivity/low_dangling/reachability 上显著高于病态族
（验证阈值方向正确）。

C8 组（淮南子：多尺度/气候 σ 模型）引擎未覆盖，本脚本明确报告"无法标定"，
不伪造阈值。

用法：
    python verify_thresholds.py
    python verify_thresholds.py --seeds 12 --out sim/threshold_calibration.txt
"""
from __future__ import annotations

import argparse
import io
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import metrics as M
from sim.society_core import Society

HEALTH_KEYS = ["connectivity", "low_isolation", "low_inequality",
               "low_dangling", "reachability"]
HEALTH_CN = {
    "connectivity": "连通性", "low_isolation": "低孤立",
    "low_inequality": "低不平等", "low_dangling": "低悬挂(δ)",
    "reachability": "可达性",
}


def healthy_network(seed: int) -> Society:
    """健康族：多社区、双网关、温和马太、低衰减。"""
    k, c = 5, 20
    n = k * c
    groups = [ci for ci in range(k) for _ in range(c)]
    S = Society(n, birth_rate=0.16, decay=0.04, matthew=0.6, d_max=50,
                in_group_bias=1.8, groups=groups, seed=seed)
    rng = random.Random(seed)
    for ci in range(k):
        members = list(range(ci * c, (ci + 1) * c))
        for i, u in enumerate(members):
            for v in members[i + 1:]:
                if rng.random() < 0.14:
                    S.add_edge(u, v, 1.0)
    # 双网关 + 相邻社区互连（冗余）
    for ci in range(k - 1):
        S.add_edge(ci * c, (ci + 1) * c, 1.0)
        S.add_edge(ci * c + 1, (ci + 1) * c + 1, 1.0)
    S.run(35)
    return S


def sick_network(seed: int) -> Society:
    """病态族：低 birth、高衰减、强马太、唯一网关桥。"""
    k, c = 5, 20
    n = k * c + 1
    hub = n - 1
    groups = [ci for ci in range(k) for _ in range(c)] + [0]
    S = Society(n, birth_rate=0.05, decay=0.14, matthew=1.6, d_max=40,
                in_group_bias=1.2, groups=groups, seed=seed)
    rng = random.Random(seed)
    for ci in range(k):
        members = list(range(ci * c, (ci + 1) * c))
        for i, u in enumerate(members):
            for v in members[i + 1:]:
                if rng.random() < 0.08:
                    S.add_edge(u, v, 1.0)
        S.add_edge(hub, members[0], 1.0)  # 每社区唯一网关
    S.run(35)
    return S


def sample(kind, seeds):
    rows = []
    for sd in seeds:
        G = healthy_network(sd) if kind == "healthy" else sick_network(sd)
        h = M.social_health_vector(G)
        rows.append({**h, "delta": M.dangling_rate(G),
                     "kappa": M.concentration_centrality(G),
                     "gini": M.degree_gini(G)})
    return rows


def dist(rows, key):
    xs = sorted(r[key] for r in rows)
    return xs


def quantile(xs, q):
    if not xs:
        return float("nan")
    i = min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))
    return xs[i]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    seeds = list(range(1, args.seeds + 1))
    H = sample("healthy", seeds)
    S = sample("sick", seeds)

    out = ["=" * 64, "SPUM 健康向量阈值标定（Phase 5.4，[模拟标定]）",
           f"健康族 {len(H)} 样本（冗余/低衰减/温和马太） vs 病态族 {len(S)} 样本（唯一桥/高衰减/强马太）",
           "=" * 64]
    out.append(f"\n{'维度':10s} {'健康族中位':>10s} {'健康族P10':>10s} {'病态族中位':>10s} {'病态族P90':>10s} {'建议下限':>8s}")
    suggested = {}
    for k in HEALTH_KEYS:
        hx = dist(H, k); sx = dist(S, k)
        hmed = statistics.median(hx); hp10 = quantile(hx, 0.10)
        smed = statistics.median(sx); sp90 = quantile(sx, 0.90)
        # 建议下限取健康族P10与病态族P90的中点（夹在两族之间）；若两族已重叠则标注
        thr = round((hp10 + sp90) / 2, 2)
        overlap = "（两族重叠,阈值弱）" if sp90 >= hp10 else ""
        suggested[k] = thr
        out.append(f"{HEALTH_CN[k]:10s} {hmed:10.3f} {hp10:10.3f} {smed:10.3f} {sp90:10.3f} {thr:8.2f} {overlap}")

    # 辅助量（δ/κ/基尼）在两族的分布（用于给上限，不进五维下限）
    out.append("\n辅助量（δ 上限 / κ 上限 / 基尼上限）：")
    for key, cn, hi in [("delta", "δ", 0.30), ("kappa", "κ", 0.30), ("gini", "基尼", 0.45)]:
        hx = dist(H, key); sx = dist(S, key)
        # 这些是"越低越健康"，建议上限取健康族P90与病态族P10中点
        hp90 = quantile(hx, 0.90); sp10 = quantile(sx, 0.10)
        up = round((hp90 + sp10) / 2, 2)
        out.append(f"  {cn}: 健康族中位 {statistics.median(hx):.3f} / 病态族中位 {statistics.median(sx):.3f}  建议上限≈{up}")

    # 硬断言：阈值方向正确（健康族关键维显著高于病态族）
    checks = [
        ("连通性：健康族 > 病态族", statistics.median(dist(H, "connectivity")) > statistics.median(dist(S, "connectivity")) + 0.10),
        ("低悬挂：健康族 δ 更低", statistics.median(dist(H, "delta")) < statistics.median(dist(S, "delta"))),
        ("可达性：健康族 > 病态族", statistics.median(dist(H, "reachability")) > statistics.median(dist(S, "reachability"))),
    ]
    passed = sum(1 for _, ok in checks if ok)
    out.append("\n方向断言：")
    for name, ok in checks:
        out.append(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    out.append(f"\n硬断言通过 {passed}/{len(checks)}")
    out.append("\nC8 组（淮南子多尺度/气候 σ 模型）：当前引擎未覆盖，无法标定，保持 [经验候选]。")
    out.append("注意：以上阈值仅为合成网络两族对照的 [模拟标定]，供 dashboard 默认值参照，")
    out.append("      非普适物理常数；真实社会须用本地网络重新标定（R5：不消除，只分区间）。")
    out.append("=" * 64)
    text = "\n".join(out)
    print(text)
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="") as fh:
            fh.write(text + "\n")
        print(f"\n已写入 {args.out}")
    if passed != len(checks):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
