# -*- coding: utf-8 -*-
"""E20d 核对 quantum 那 5 个过约束分量到底是什么

E20 报：quantum 过约束 5 个分量、net 合计 +14；最大团 K7。
要验的是：这 5 个分量是不是就是那些装不进三维的超团，账对不对得上。

别猜，打出来：每个过约束分量的 V、E、F、net、分量内最大团。
"""

from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

import sys
sys.setrecursionlimit(100000)


def max_clique(g, nodes):
    best = [0, set()]

    def bk(R, P):
        if not P:
            if len(R) > best[0]:
                best[0], best[1] = len(R), set(R)
            return
        if len(R) + len(P) <= best[0]:
            return
        for v in list(P):
            bk(R | {v}, P & g.adj[v])
            P = P - {v}
            if len(R) + len(P) <= best[0]:
                return

    bk(set(), set(nodes))
    return best


def edge_kinds(g, vs):
    es = [(a, b) for a in vs for b in g.adj[a] if a < b and b in vs]
    inc = Counter()
    for t in triangles(g):
        if all(x in vs for x in t):
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                inc[(min(a, b), max(a, b))] += 1
    hist = Counter(inc.get(e, 0) for e in es)
    return len(es), hist


def main():
    print("=" * 70)
    print("E20d quantum 的过约束分量：是哪些团，账对不对")
    print("=" * 70)
    g = SPUM(n=500, seed=20261208, beta=0.004, mode="quantum")
    for _ in range(7000):
        g.step()
    allt = triangles(g)
    total = 0
    for c in components(g):
        cs = set(c)
        E, hist = edge_kinds(g, cs)
        V = len(cs)
        net = E - (3 * V - 6)
        if net <= 0:
            continue
        F = sum(1 for t in allt if all(x in cs for x in t))
        k, kn = max_clique(g, cs)
        total += net
        print(f"\n  V={V}  E={E}  F={F}  net={net:+d}  最大团 K{k}")
        print(f"    边上面数分布 {dict(sorted(hist.items()))}")
        print(f"    团成员 {sorted(x for x in kn)}")
        # 团自身账
        kE = k * (k - 1) // 2
        print(f"    该团自身：V={k} E={kE} net={kE - (3 * k - 6):+d}"
              f"｜分量多出的边 {E - kE} 条 = net 差的 {net - (kE - (3 * k - 6)):+d}")
    print(f"\n  过约束 net 合计 {total:+d}")


if __name__ == "__main__":
    main()