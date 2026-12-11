# -*- coding: utf-8 -*-
"""isolate_audit.py — 孤点归因：算法饿死的，还是可能性图本来就没有可能的？

判据：把「P 中度数为 0 的节点」单列出来。这些节点在可能性图里没有任何
潜在邻居，任何算法都救不回来 —— 不是阻断的问题，是可能性输入的问题。
把它们减掉之后剩下的，才是算法真正造成的孤点。
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bench_criteria import k_min_deg
from possibility import PossibilityNetwork, run_priority_key


def random_potential(n, p, seed):
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def main():
    print(f"{'图':<5}{'P中度0':>7}{'孤点':>6}{'算法孤点':>9}{'剩余可能性':>11}{'有效覆盖':>9}")
    print("-" * 50)
    for s in range(1, 6):
        net = PossibilityNetwork(40, random_potential(40, 0.12, s), kappa=2)
        zero = sum(1 for v in range(net.n) if len(net.P[v]) == 0)
        R = run_priority_key(net, k_min_deg)
        d = [0] * net.n
        for u, v in R:
            d[u] += 1
            d[v] += 1
        iso = sum(1 for x in d if x == 0)
        live = net.n - zero
        cap = min(live * net.kappa // 2, len(net.edges_all()))
        res = sum(net.kappa - x for v, x in enumerate(d) if len(net.P[v]) > 0)
        print(f"#{s:<4}{zero:>7}{iso:>6}{iso - zero:>9}{res:>11}{len(R)/cap:>9.1%}")
    print()
    print("算法孤点 = 孤点 − 可能性图零度节点。全为 0 表示：")
    print("剩下的每一个孤点，都是输入里本来就没有可能性的节点，不是阻断吃掉的。")


if __name__ == "__main__":
    main()