# -*- coding: utf-8 -*-
"""quality_sweep.py — 判据决定质量：抽样 300 个随机全序，看孤点能压到几。

为什么这样问
------------
"0.8 个孤点是结构上躲不掉，还是贪心留下的？"
如果抽样里出现过孤点=0，那它就不是结构的，只是判据没选好。
如果无论怎么排最少都是那么多，那就是图本身逼出来的。

顺带把两条轴分开记：
  身份  给定判据 → 快照唯一（已验）
  质量  换判据 → 孤点/覆盖率大幅变化（本次验）
"

零依赖。
"""

import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from possibility import PossibilityNetwork, hkey, run_priority_key


def random_potential(n, p, seed):
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def metrics(net, R):
    d = [0] * net.n
    for u, v in R:
        d[u] += 1
        d[v] += 1
    cap = min(net.n * net.kappa // 2, len(net.edges_all()))
    return {
        "iso": sum(1 for x in d if x == 0),
        "cover": len(R) / cap if cap else 0.0,
        "deg": d,
    }


def sample(net, rounds=300, salt=0):
    """同一张图，300 个互不相干的随机全序。每条都给一个唯一快照，质量不同。"""
    iso, cover, edge_cnt = [], [], []
    for i in range(rounds):
        s = salt * 100003 + i
        fn = lambda u, v, g, _s=s: hkey(_s, u, v)
        R = run_priority_key(net, fn)
        m = metrics(net, R)
        iso.append(m["iso"])
        cover.append(m["cover"])
        edge_cnt.append(len(R))
    return iso, cover, edge_cnt


def main():
    print("=" * 76)
    print("一、随机图：300 个随机全序下的质量分布")
    print("=" * 76)
    print(f"{'图':<6}{'孤点 min/中位/max':>22}{'覆盖率 min/max':>18}{'边数 min/max':>16}")
    print("-" * 76)

    for s in (1, 2, 3, 4, 5):
        net = PossibilityNetwork(40, random_potential(40, 0.12, s), kappa=2)
        iso, cover, ec = sample(net, 200, salt=s)
        print(
            f"#{s:<5}{min(iso):>8} / {statistics.median(iso):.0f} / {max(iso):<6}"
            f"{min(cover):>10.1%} - {max(cover):<7.1%}{min(ec):>8} - {max(ec):<6}"
        )
    print()

    # 对照：最小度·升 与 随机序里的最优，差多少
    print("=" * 76)
    print("二、启发式 vs 抽样最优（n=40, κ=2）")
    print("=" * 76)
    from bench_criteria import k_min_deg

    for s in (1, 2, 3, 4, 5):
        net = PossibilityNetwork(40, random_potential(40, 0.12, s), kappa=2)
        iso, cover, _ = sample(net, 200, salt=s)
        R = run_priority_key(net, k_min_deg)
        m = metrics(net, R)
        print(
            f"#{s}  最小度·升：孤点 {m['iso']}  覆盖 {m['cover']:.1%}"
            f"   │ 随机抽样最优：孤点 {min(iso)}  覆盖 {max(cover):.1%}"
            f"   │ 差 {m['iso'] - min(iso):+d} 个孤点"
        )
    print()

    # 结构性孤点长什么样：星形图，κ=1，5 片叶子只能连中心
    print("=" * 76)
    print("三、结构必然的孤点长什么样（星形，中心 0，叶子 1..5，κ=1）")
    print("=" * 76)
    star = PossibilityNetwork(6, [(0, i) for i in range(1, 6)], kappa=1)
    iso, cover, _ = sample(star, 50, salt=9)
    print(f"50 个随机全序：孤点 {min(iso)} ~ {max(iso)}（中位 {statistics.median(iso):.0f}）")
    print("中心容量 1，5 片叶子争 1 个槽 → 无论怎么排，至少 4 个孤点。")
    print("这就是「结构必然」：不是贪心的锅，是图和容量本身逼出来的。")
    print()

    # 孤点是谁：度数低的是不是更容易被饿死
    print("=" * 76)
    print("四、孤立的是谁？（图#1，200 个随机序）")
    print("=" * 76)
    net = PossibilityNetwork(40, random_potential(40, 0.12, 1), kappa=2)
    degp = [len(net.P[v]) for v in range(net.n)]
    iso_hits = [0] * net.n
    for i in range(200):
        fn = lambda u, v, g, _s=i: hkey(_s, u, v)
        R = run_priority_key(net, fn)
        d = metrics(net, R)["deg"]
        for v in range(net.n):
            if d[v] == 0:
                iso_hits[v] += 1
    hot = sorted(range(net.n), key=lambda v: -iso_hits[v])[:8]
    print("被孤立最频繁的节点（潜在度数 → 被孤立的频次/200）：")
    for v in hot:
        if iso_hits[v] == 0:
            continue
        print(f"  节点 {v:2d}：潜在度数 {degp[v]:2d} → {iso_hits[v]:3d}")
    print(f"全图平均潜在度数 {sum(degp)/net.n:.2f}")
    print()


if __name__ == "__main__":
    main()