# -*- coding: utf-8 -*-
"""bench_criteria.py — 机制固定，只换判据：看核心—边缘偏置是不是判据带进来的。

唯一性由机制保证（优先级是全序 ⇒ 良基递推 ⇒ 解唯一），
所以这里每一行都应该只有 1 种快照。变量只有一个：那张唯一的快照长什么样。

关心的量：
  iso     被彻底阻断的孤点（度数 0）——上一版 40 个里出了 7 个
  deg1    只剩一条关系的节点
  cover   现实化 / 理论上限 min(|V|κ/2, |E_P|)
  spread  度数分布与 κ 的距离（0 表示全部刚好饱和）

零依赖。
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from possibility import (
    PossibilityNetwork,
    hkey,
    run_priority_key,
    snapshot,
)


# ---------------------------------------------------------------- 判据

def k_common_desc(u, v, net):
    """共同可能邻居越多越优先（上一版基准）。"""
    return -len(net.P[u] & net.P[v])


def k_hash(u, v, net):
    """纯身份键：不读任何拓扑。用来当对照——偏置如果消失，说明是判据的锅。"""
    return hkey(u, v)


def k_sum_deg(u, v, net):
    """两端度数之和越小越优先：让稀缺的先占用。"""
    return (len(net.P[u]) + len(net.P[v]), hkey(u, v))


def k_max_deg(u, v, net):
    """最受约束的那一端优先：经典的最小剩余优先。"""
    return (max(len(net.P[u]), len(net.P[v])), hkey(u, v))


def k_common_asc(u, v, net):
    """共同邻居越少越优先：反聚集。"""
    return (len(net.P[u] & net.P[v]), hkey(u, v))


def k_min_deg(u, v, net):
    """度数较小的一端优先，再按共邻。"""
    return (min(len(net.P[u]), len(net.P[v])), -len(net.P[u] & net.P[v]), hkey(u, v))


CRITERIA = [
    ("共邻·降", k_common_desc),
    ("哈希（对照）", k_hash),
    ("度和·升", k_sum_deg),
    ("最大度·升", k_max_deg),
    ("共邻·升", k_common_asc),
    ("最小度·升", k_min_deg),
]


# ---------------------------------------------------------------- 度量

def metrics(net, R):
    d = [0] * net.n
    for u, v in R:
        d[u] += 1
        d[v] += 1
    cap = min(net.n * net.kappa // 2, len(net.edges_all()))
    return {
        "iso": sum(1 for x in d if x == 0),
        "deg1": sum(1 for x in d if x == 1),
        "sat": sum(1 for x in d if x >= net.kappa),
        "mean": sum(d) / net.n,
        "max": max(d),
        "cover": len(R) / cap if cap else 0.0,
        "dist": {k: d.count(k) for k in sorted(set(d))},
    }


def random_potential(n, p, seed):
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def bench(n=40, p=0.12, kappa=2, seeds=(1, 2, 3, 4, 5)):
    print("=" * 78)
    print(f"判据对照（n={n}, p={p}, κ={kappa}, {len(seeds)} 张图取平均）")
    print("=" * 78)
    print(f"{'判据':<12}{'孤点':>6}{'deg1':>6}{'饱和':>6}{'平均度':>7}{'覆盖':>7}{'快照种类':>9}")
    print("-" * 78)

    rows = []
    for name, fn in CRITERIA:
        agg = {"iso": 0, "deg1": 0, "sat": 0, "cover": 0.0, "mean": 0.0}
        snaps = 0
        dists = []
        for s in seeds:
            net = PossibilityNetwork(n, random_potential(n, p, s), kappa=kappa)
            R = run_priority_key(net, fn)
            m = metrics(net, R)
            agg["iso"] += m["iso"]
            agg["deg1"] += m["deg1"]
            agg["sat"] += m["sat"]
            agg["cover"] += m["cover"]
            agg["mean"] += m["mean"]
            dists.append(m["dist"])
            # 唯一性复验：两条随机事件调度
            s2 = {snapshot(run_priority_key(net, fn, rng=random.Random(99 + s))),
                  snapshot(run_priority_key(net, fn, rng=random.Random(77 + s)))}
            if len(s2) > 1:
                snaps += 1
        k = len(seeds)
        rows.append({
            "criterion": name,
            "iso": agg["iso"] / k,
            "deg1": agg["deg1"] / k,
            "sat": agg["sat"] / k,
            "mean": agg["mean"] / k,
            "cover": agg["cover"] / k,
            "unstable_graphs": snaps,
            "dist_example": dists[0],
        })
        print(
            f"{name:<12}{agg['iso']/k:>6.1f}{agg['deg1']/k:>6.1f}{agg['sat']/k:>6.1f}"
            f"{agg['mean']/k:>7.2f}{agg['cover']/k:>7.1%}"
            f"{'全唯一' if snaps == 0 else f'{snaps} 图不唯一':>9}"
        )
    print()
    return rows


def main():
    all_rows = {}
    for (n, p, kappa) in [(40, 0.12, 2), (40, 0.12, 3), (100, 0.05, 2)]:
        key = f"n{n}_p{p}_k{kappa}"
        all_rows[key] = bench(n=n, p=p, kappa=kappa)
        print()

    # 把对照最好的那条判据的度数分布打出来，看看形状
    print("=" * 78)
    print("判据对照 · 度数分布形状（n=40, p=0.12, κ=2，图#1）")
    print("=" * 78)
    net = PossibilityNetwork(40, random_potential(40, 0.12, 1), kappa=2)
    for name, fn in CRITERIA:
        R = run_priority_key(net, fn)
        m = metrics(net, R)
        bars = "  ".join(f"{k}:{v}" for k, v in m["dist"].items())
        print(f"{name:<12} {bars}")
    print()
    print("读法：共邻·降 会堆出大量 0 度；若某个判据的分布贴近 κ 且孤点很少，")
    print("      说明偏置是判据带来的，机制本身没问题。")


if __name__ == "__main__":
    main()