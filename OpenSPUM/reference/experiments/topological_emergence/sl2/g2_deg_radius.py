# -*- coding: utf-8 -*-
"""G2 半径由关系数定，只解位置

口径（既有，非本轮新设）：节点的"大小"由关系数决定。
于是半径 r_i = f(deg_i)，不再是自由变量。剩下只有位置。

每个球的"够得着"半径 = r_i + r_j。若一条边两端距离大于这个和，
就是够不着——几何上这条关系立不住。
反过来，非边两端距离小于这个和，就是穿透——几何上不允许。

能量 = Σ边 (|d| - (ri+rj))² + λ Σ非边 max(0, (ri+rj) - |d|)²
位置梯度下降，五次不同初值取最好。

判据：
    残差 < 0.05·平均半径 且 穿透 = 0  →  这个岛是一个球堆积
"""

import json
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import components
from openspum_engine import SPUM

N, SEED = 500, 20261208


def subgraph(adj, nodes):
    nodes = sorted(nodes)
    idx = {v: k for k, v in enumerate(nodes)}
    es = []
    for v in nodes:
        for w in adj[v]:
            if w in idx and v < w:
                es.append((idx[v], idx[w]))
    return nodes, es


def radii_from_deg(es, n, kind):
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
    return [x / m for x in r], deg


def solve_pos(es, n, r, iters=2500, seed=1, lam=3.0):
    rng = random.Random(seed)
    x = [[rng.uniform(-1, 1) * n ** 0.34 for _ in range(3)] for _ in range(n)]
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    ne = [(i, j) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]

    step = 0.05
    for it in range(iters):
        gx = [[0.0] * 3 for _ in range(n)]
        for i, j in es:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            c = 2.0 * (L - (r[i] + r[j])) / L
            for k in range(3):
                gx[i][k] += c * dx[k] / n
                gx[j][k] -= c * dx[k] / n
        for i, j in ne:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            p = r[i] + r[j] - L
            if p > 0:
                c = 2.0 * lam * p / L
                # 排斥：梯度方向与"拉开"相反，故此处取负
                for k in range(3):
                    gx[i][k] -= c * dx[k] / n
                    gx[j][k] += c * dx[k] / n
        for i in range(n):
            for k in range(3):
                x[i][k] -= step * gx[i][k]
        if it % 400 == 399:
            step *= 0.55

    err = [abs(math.dist(x[i], x[j]) - (r[i] + r[j])) for i, j in es]
    pen = 0
    pen_max = 0.0
    for i, j in ne:
        o = r[i] + r[j] - math.dist(x[i], x[j])
        if o > 1e-2:
            pen += 1
            pen_max = max(pen_max, o)
    return (max(err) if err else 0.0), (sum(err) / len(err) if err else 0.0), pen, pen_max


# 自检：四面体（4 点两两相连，等半径）应解出边长 2 的正四面体
_tet = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
_chk = solve_pos(_tet, 4, [1.0] * 4, iters=1500, seed=0)
print("自检 正四面体：残差 %.4f  穿透 %d  （应≈0）\n" % (_chk[0], _chk[2]))

g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()
comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)

rows = {}
for kind in ("lin", "sqrt", "equal"):
    print("=" * 78)
    print("半径口径：%s" % {"lin": "r ∝ 关系数", "sqrt": "r ∝ √关系数", "equal": "全部相等"}[kind])
    print("=" * 78)
    print("  V    E   残差max  残差均  穿透  最大穿透   判定")
    ok = 0
    rec = []
    for c in comps[:10]:
        nodes, es = subgraph(g.adj, c)
        r, deg = radii_from_deg(es, len(nodes), kind)
        best = None
        for s in range(5):
            res = solve_pos(es, len(nodes), r, iters=2000, seed=s)
            key = (res[2], res[0])
            if best is None or key < (best[2], best[0]):
                best = res
        mx, mn, pen, pm = best
        good = mx < 0.05 and pen == 0
        ok += good
        print("  %2d  %3d  %7.3f  %6.3f  %4d  %8.3f   %s" %
              (len(nodes), len(es), mx, mn, pen, pm, "可实现" if good else "不行"))
        rec.append({"V": len(nodes), "E": len(es), "max_err": mx, "mean_err": mn,
                    "pen": pen, "pen_max": pm, "ok": good})
    print("\n  可实现：%d/10\n" % ok)
    rows[kind] = {"ok": ok, "rows": rec}

json.dump(rows, open("g2_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("g2_report.json 已写")