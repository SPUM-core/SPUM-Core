# -*- coding: utf-8 -*-
"""G5 校尺子 + 测岛（大学习率、多种子取最好）

先校：K4 / 二十面体 / 立方体 / FCC13，全部必须通过，否则不测岛。
再测：closure 稳态的十个最大岛，问"这个岛是不是某个球堆积的接触图"。
"""

import json
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ballgeom import adam, k4, icosa, cube, fcc13
from observe import components
from openspum_engine import SPUM

N, SEED = 500, 20261208
LR, STEPS, SEEDS = 0.25, 4000, 3


def best_of(es, n, r, seeds=SEEDS):
    best = None
    for s in range(seeds):
        res = adam(es, n, r, steps=STEPS, seed=s, lr=LR)
        if best is None or (res["pen"], res["max_err"]) < (best["pen"], best["max_err"]):
            best = res
    return best


def subgraph(adj, nodes):
    nodes = sorted(nodes)
    idx = {v: k for k, v in enumerate(nodes)}
    es = []
    for v in nodes:
        for w in adj[v]:
            if w in idx and v < w:
                es.append((idx[v], idx[w]))
    return nodes, es


def radii_deg(es, n, kind):
    deg = [0] * n
    for i, j in es:
        deg[i] += 1
        deg[j] += 1
    if kind == "lin":
        r = [float(d) for d in deg]
    elif kind == "sqrt":
        r = [math.sqrt(d) for d in deg]
    else:
        r = [1.0] * n
    m = sum(r) / n
    return [max(0.3, x / m) for x in r]


print("=" * 78)
print("G5 校尺子")
print("=" * 78)
allok = True
for name, fn in [("K4", k4), ("二十面体", icosa), ("立方体", cube), ("FCC13", fcc13)]:
    r, es = fn()
    b = best_of(es, len(r), r)
    ok = b["max_err"] < 0.05 and b["pen"] == 0
    allok &= ok
    print("  %-8s V=%2d E=%3d  残差 %.4f  穿透 %d  %s" %
          (name, len(r), len(es), b["max_err"], b["pen"], "认出" if ok else "认不出"))
if not allok:
    print("\n  尺子不可用，不测岛")
    sys.exit(1)
print("\n  尺子通过\n")

g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()
comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)

print("=" * 78)
print("G5 测岛：closure 的岛是不是球堆积的接触图")
print("=" * 78)
out = {}
for kind in ("sqrt", "equal"):
    print("  —— 半径口径 %s" % kind)
    print("    V    E  残差max  残差均  穿透  最大穿透  判定")
    rows, okc = [], 0
    for c in comps[:8]:
        nodes, es = subgraph(g.adj, c)
        r = radii_deg(es, len(nodes), kind)
        b = best_of(es, len(nodes), r)
        good = b["max_err"] < 0.05 and b["pen"] == 0
        okc += good
        print("   %3d  %4d  %7.3f  %6.3f  %4d  %8.3f  %s" %
              (len(nodes), len(es), b["max_err"], b["mean_err"],
               b["pen"], b["pen_max"], "是" if good else "不是"))
        rows.append({"V": len(nodes), "E": len(es), "ok": good, **b})
    print("      可实现 %d/8\n" % okc, flush=True)
    out[kind] = {"ok": okc, "rows": rows}

json.dump(out, open("g5_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("g5_report.json 已写")