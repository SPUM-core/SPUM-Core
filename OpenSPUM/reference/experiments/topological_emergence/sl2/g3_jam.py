# -*- coding: utf-8 -*-
"""G3 让球自己挤压到静止，再从接触里读图

不再是"给图找坐标"，而是反过来：
    把球扔进空间，接触的球弹开，有关系的球互相拉，加阻尼，跑到静止。
    静止后读"谁和谁挨着"——这才是从几何里读出来的关系。

然后拿它跟目标图的边比：
    recall  = 目标边中，静止后真接触上的比例
    precision = 真接触的对里，属于目标边的比例

若图是某个球堆积的接触图 → recall = precision = 1。
若不是 → 要么拉不住（有边悬空），要么多余接触（非边挤到一起）。

力：
    目标边：弹簧，自然长度 ri+rj，双向
    非边：  单向排斥，只在 |d| < ri+rj 时作用
    阻尼 0.5，速度积分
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


def radii(es, n, kind):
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
    return [max(0.2, x / m) for x in r]


def jam(es, n, r, steps=4000, seed=1, rep=4.0, tol=0.02):
    rng = random.Random(seed)
    s = (sum(r) / n) * n ** 0.34
    x = [[rng.uniform(-s, s) for _ in range(3)] for _ in range(n)]
    v = [[0.0] * 3 for _ in range(n)]
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    ne = [(i, j) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]

    dt, damp = 0.05, 0.5
    for it in range(steps):
        f = [[0.0] * 3 for _ in range(n)]
        for i, j in es:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            c = (L - (r[i] + r[j])) / L
            for k in range(3):
                f[i][k] -= c * dx[k]
                f[j][k] += c * dx[k]
        for i, j in ne:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            p = r[i] + r[j] - L
            if p > 0:
                c = rep * p / L
                for k in range(3):
                    f[i][k] += c * dx[k]
                    f[j][k] -= c * dx[k]
        for i in range(n):
            for k in range(3):
                v[i][k] = (v[i][k] + f[i][k] * dt) * damp
                x[i][k] += v[i][k] * dt

    tgt = {(i, j) for i, j in es}
    got = set()
    for i in range(n):
        for j in range(i + 1, n):
            L = math.dist(x[i], x[j])
            if L <= r[i] + r[j] + tol:
                got.add((i, j))
    rec = len(tgt & got) / len(tgt) if tgt else 0.0
    prec = len(tgt & got) / len(got) if got else 0.0
    # 目标边的最大"拉开量"：说明这条关系在几何上够不着
    gap = 0.0
    for i, j in es:
        gap = max(gap, math.dist(x[i], x[j]) - (r[i] + r[j]))
    return rec, prec, gap, len(got), len(tgt)


g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()
comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)

print("=" * 84)
print("G3 球自己挤压，从接触里读图")
print("=" * 84)
print("  V    E   半径口径  recall  precision  最大悬空  接触数  判定")
out = {}
for kind in ("equal", "sqrt", "lin"):
    rec_rows = []
    okc = 0
    for c in comps[:8]:
        nodes, es = subgraph(g.adj, c)
        r = radii(es, len(nodes), kind)
        best = None
        for s in range(3):
            res = jam(es, len(nodes), r, steps=3000, seed=s)
            if best is None or res[0] + res[1] > best[0] + best[1]:
                best = res
        rec, prec, gap, ng, nt = best
        good = rec > 0.95 and prec > 0.95
        okc += good
        print("  %2d  %3d   %-7s  %6.2f  %9.2f  %7.2f  %4d/%d  %s" %
              (len(nodes), len(es), kind, rec, prec, gap, ng, nt,
               "是接触图" if good else "不是"))
        rec_rows.append({"V": len(nodes), "E": len(es), "recall": rec,
                         "precision": prec, "gap": gap, "contacts": ng, "ok": good})
    print("    —— %s：%d/8 是接触图\n" % (kind, okc))
    out[kind] = {"ok": okc, "rows": rec_rows}

json.dump(out, open("g3_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("g3_report.json 已写")