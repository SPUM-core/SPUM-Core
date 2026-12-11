import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import components
from openspum_engine import SPUM

N, SEED = 500, 20261208


def cliques_up_to(adj, nodes, k):
    """返回规模 k 的团数量（Bron-Kerbosch 简化版，只到指定规模）。"""
    idx = {v: i for i, v in enumerate(nodes)}
    nb = {v: {idx[w] for w in adj[v] if w in idx} for v in nodes}
    order = sorted(nodes, key=lambda v: -len(nb[v]))
    cnt = [0]
    maxk = [0]

    def bk(R, P, depth):
        if len(R) == k:
            cnt[0] += 1
            return
        if depth > 40:
            return
        for i, v in enumerate(list(P)):
            if len(R) + len(P) - i < k:
                break
            bk(R | {v}, P & nb[v], depth + 1)

    bk(set(), set(range(len(nodes))), 0)
    return cnt[0]


def clique_counts(adj, nodes, kmax=7):
    idx = {v: i for i, v in enumerate(nodes)}
    nb = [set() for _ in nodes]
    for i, v in enumerate(nodes):
        for w in adj[v]:
            if w in idx:
                nb[i].add(idx[w])
    out = {}
    for k in range(3, kmax + 1):
        cnt = [0]

        def bk(R, P):
            if len(R) == k:
                cnt[0] += 1
                return
            if len(R) + len(P) < k:
                return
            for v in list(P):
                bk(R | {v}, P & nb[v])
                P = P - {v}
                if len(R) + len(P) < k:
                    break

        bk(set(), set(range(len(nodes))))
        out[k] = cnt[0]
    return out


g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()

comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)
print("最大十岛的最大团：")
print("  V    E    K3    K4    K5    K6  最大团")
bad = 0
rows = []
for c in comps[:10]:
    cc = clique_counts(g.adj, sorted(c), kmax=6)
    mx = max([k for k, v in cc.items() if v > 0] + [2])
    if mx >= 6:
        bad += 1
    print("  %2d  %3d  %4d  %4d  %3d  %3d     %d" %
          (len(c), sum(1 for v in c for w in g.adj[v] if w in c and v < w),
           cc[3], cc[4], cc[5], cc[6], mx))
    rows.append({"V": len(c), "cliques": cc, "max": mx})

print("\n出现 6-团的岛：%d/10（6 个球两两相切在三维不存在）" % bad)
json.dump(rows, open("g1b_clique.json", "w", encoding="utf-8"))