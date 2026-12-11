# -*- coding: utf-8 -*-
"""G4 用 Adam 解相切系统：先把尺子校通，再测岛

目标函数（位置为变量，半径由关系数定）：
    E = Σ边 (|d| - (ri+rj))²  +  λ Σ非边 max(0, (ri+rj) - |d|)²
第一项要求有关系就精确相切；第二项要求没关系的球不互相穿透。

优化器：Adam（自适应步长，比裸梯度稳得多），多次初值取最好。
尺度规范：解完后按平均半径归一（整体缩放不是参数）。

校尺子（都是标准球接触图）：
    K4        4 球半径 1，棱长 2
    二十面体   12 球半径 1，棱长 2
    立方体     8 球半径 0.5，棱长 1
    FCC13     1 中心 + 12 邻，半径 0.5，接触 36 条
校不通 → 后面所有读数作废。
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


def radii_deg(es, n, kind="sqrt"):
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


def adam(es, n, r, steps=6000, seed=1, lam=2.0, lr=0.02):
    rng = random.Random(seed)
    s = (sum(r) / n) * n ** 0.34
    x = [[rng.uniform(-s, s) for _ in range(3)] for _ in range(n)]
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    ne = [(i, j) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]

    m = [[0.0] * 3 for _ in range(n)]
    v = [[0.0] * 3 for _ in range(n)]
    b1, b2, eps = 0.9, 0.999, 1e-8
    for t in range(1, steps + 1):
        g = [[0.0] * 3 for _ in range(n)]
        for i, j in es:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            c = 2.0 * (L - (r[i] + r[j])) / L / n
            for k in range(3):
                g[i][k] += c * dx[k]
                g[j][k] -= c * dx[k]
        for i, j in ne:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            p = r[i] + r[j] - L
            if p > 0:
                c = 2.0 * lam * p / L / n
                for k in range(3):
                    g[i][k] -= c * dx[k]
                    g[j][k] += c * dx[k]
        for i in range(n):
            for k in range(3):
                m[i][k] = b1 * m[i][k] + (1 - b1) * g[i][k]
                v[i][k] = b2 * v[i][k] + (1 - b2) * g[i][k] * g[i][k]
                mh = m[i][k] / (1 - b1 ** t)
                vh = v[i][k] / (1 - b2 ** t)
                x[i][k] -= lr * mh / (math.sqrt(vh) + eps)

    err = [abs(math.dist(x[i], x[j]) - (r[i] + r[j])) for i, j in es]
    pen = 0
    pm = 0.0
    for i, j in ne:
        o = r[i] + r[j] - math.dist(x[i], x[j])
        if o > 1e-2:
            pen += 1
            pm = max(pm, o)
    return {"max_err": max(err) if err else 0.0,
            "mean_err": sum(err) / len(err) if err else 0.0,
            "pen": pen, "pen_max": pm}


# ---------------- 校尺子 ----------------
def k4():
    return [1.0] * 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def icosa():
    p = (1 + 5 ** 0.5) / 2
    vs = []
    for a in (-1, 1):
        for b in (-p, p):
            vs += [(0, a, b), (a, b, 0), (b, 0, a)]
    es = [(i, j) for i in range(12) for j in range(i + 1, 12)
          if abs(math.dist(vs[i], vs[j]) - 2) < 0.3]
    return [1.0] * 12, es


def cube():
    vs = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    es = [(i, j) for i in range(8) for j in range(i + 1, 8)
          if abs(math.dist(vs[i], vs[j]) - 1) < 1e-6]
    return [0.5] * 8, es


def fcc13():
    vs = [(0, 0, 0)]
    for d in ((1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0),
              (1, 0, 1), (1, 0, -1), (-1, 0, 1), (-1, 0, -1),
              (0, 1, 1), (0, 1, -1), (0, -1, 1), (0, -1, -1)):
        vs.append(d)
    es = [(i, j) for i in range(13) for j in range(i + 1, 13)
          if abs(math.dist(vs[i], vs[j]) - 2 ** 0.5) < 1e-6]
    return [0.5 ** 0.5] * 13, es


print("=" * 80)
print("G4 校尺子（Adam）")
print("=" * 80)
print("  %-10s %3s %3s  残差max  残差均  穿透  判定" % ("图", "V", "E"))
allok = True
for name, fn in [("K4", k4), ("二十面体", icosa), ("立方体", cube), ("FCC13", fcc13)]:
    r, es = fn()
    n = len(r)
    best = None
    for s in range(3):
        res = adam(es, n, r, steps=5000, seed=s)
        if best is None or (res["pen"], res["max_err"]) < (best["pen"], best["max_err"]):
            best = res
    ok = best["max_err"] < 0.05 and best["pen"] == 0
    allok &= ok
    print("  %-10s %3d %3d  %7.4f  %6.4f  %4d  %s" %
          (name, n, len(es), best["max_err"], best["mean_err"], best["pen"],
           "认出" if ok else "认不出"))

if not allok:
    print("\n  ！！尺子仍不可用，停在这里，不测岛")
    sys.exit(1)

print("\n  尺子通过\n")

# ---------------- 测岛 ----------------
g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()
comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)

print("=" * 80)
print("G4 测岛：closure 的岛是不是球堆积的接触图")
print("=" * 80)
print("  V    E   残差max  残差均  穿透  最大穿透  判定")
out = {}
for kind in ("sqrt", "lin", "equal"):
    rows = []
    okc = 0
    print("  —— 半径口径 %s" % kind)
    for c in comps[:10]:
        nodes, es = subgraph(g.adj, c)
        r = radii_deg(es, len(nodes), kind)
        best = None
        for s in range(4):
            res = adam(es, len(nodes), r, steps=5000, seed=s)
            if best is None or (res["pen"], res["max_err"]) < (best["pen"], best["max_err"]):
                best = res
        good = best["max_err"] < 0.05 and best["pen"] == 0
        okc += good
        print("  %2d  %3d  %7.3f  %6.3f  %4d  %8.3f  %s" %
              (len(nodes), len(es), best["max_err"], best["mean_err"],
               best["pen"], best["pen_max"], "是" if good else "不是"))
        rows.append({"V": len(nodes), "E": len(es), "ok": good, **best})
    print("     可实现 %d/10\n" % okc)
    out[kind] = {"ok": okc, "rows": rows}

json.dump(out, open("g4_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("g4_report.json 已写")