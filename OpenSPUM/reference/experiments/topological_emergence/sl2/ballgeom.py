# -*- coding: utf-8 -*-
"""ballgeom：球接触几何的求解与校验（无副作用，可被别的脚本 import）

变量只有位置；半径由调用方给定（口径：大小由关系数定）。
目标：有关系就精确相切，没关系就不穿透。
"""

import math
import random


def adam(es, n, r, steps=8000, seed=1, lam=2.0, lr=0.02):
    """标量展开版，内层不做列表推导。"""
    rng = random.Random(seed)
    s = (sum(r) / n) * n ** 0.34
    x0 = [rng.uniform(-s, s) for _ in range(n)]
    x1 = [rng.uniform(-s, s) for _ in range(n)]
    x2 = [rng.uniform(-s, s) for _ in range(n)]
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    ne = [(i, j, r[i] + r[j]) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]
    ee = [(i, j, r[i] + r[j]) for i, j in es]
    rt = math.sqrt
    invn = 1.0 / n

    m0 = [0.0] * n; m1 = [0.0] * n; m2 = [0.0] * n
    v0 = [0.0] * n; v1 = [0.0] * n; v2 = [0.0] * n
    b1, b2, eps = 0.9, 0.999, 1e-8
    for t in range(1, steps + 1):
        g0 = [0.0] * n; g1 = [0.0] * n; g2 = [0.0] * n
        for i, j, tg in ee:
            dx = x0[i] - x0[j]; dy = x1[i] - x1[j]; dz = x2[i] - x2[j]
            L = rt(dx * dx + dy * dy + dz * dz) + 1e-12
            c = 2.0 * (L - tg) / L * invn
            cx = c * dx; cy = c * dy; cz = c * dz
            g0[i] += cx; g1[i] += cy; g2[i] += cz
            g0[j] -= cx; g1[j] -= cy; g2[j] -= cz
        for i, j, tg in ne:
            dx = x0[i] - x0[j]; dy = x1[i] - x1[j]; dz = x2[i] - x2[j]
            L = rt(dx * dx + dy * dy + dz * dz) + 1e-12
            p = tg - L
            if p > 0.0:
                c = 2.0 * lam * p / L * invn
                cx = c * dx; cy = c * dy; cz = c * dz
                g0[i] -= cx; g1[i] -= cy; g2[i] -= cz
                g0[j] += cx; g1[j] += cy; g2[j] += cz
        bc1 = 1.0 - b1 ** t
        bc2 = 1.0 - b2 ** t
        for i in range(n):
            for (mm, vv, gg, xx) in ((m0, v0, g0, x0), (m1, v1, g1, x1), (m2, v2, g2, x2)):
                gi = gg[i]
                mi = b1 * mm[i] + (1 - b1) * gi
                vi = b2 * vv[i] + (1 - b2) * gi * gi
                mm[i] = mi
                vv[i] = vi
                xx[i] -= lr * (mi / bc1) / (rt(vi / bc2) + eps)

    return report(es, n, r, [list(t) for t in zip(x0, x1, x2)])


def report(es, n, r, x):
    err = [abs(math.dist(x[i], x[j]) - (r[i] + r[j])) for i, j in es]
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    pen, pm = 0, 0.0
    for i in range(n):
        for j in range(i + 1, n):
            if j in adj[i]:
                continue
            o = r[i] + r[j] - math.dist(x[i], x[j])
            if o > 1e-2:
                pen += 1
                pm = max(pm, o)
    return {"max_err": max(err) if err else 0.0,
            "mean_err": sum(err) / len(err) if err else 0.0,
            "pen": pen, "pen_max": pm}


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