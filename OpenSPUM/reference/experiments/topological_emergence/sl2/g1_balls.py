# -*- coding: utf-8 -*-
"""G1 节点就是小球：把相切当方程解，半径不许自己挑

几何不是"给图找一个好看的嵌入"，而是规则本身：
    有关系的两个球，球面精确相切   |xi - xj| = ri + rj
    没关系的两个球，不许穿透       |xi - xj| >= ri + rj

所以半径不是参数，是约束的解。给定一张岛的图，问：
    能不能解出一组 (位置, 半径) 让每条边都相切，且非边不穿透？

能解 → 这个岛本来就是一个球堆积，形状是被关系唯一决定的（差一个刚体运动）
不能解 → 这个状态几何不接受，规则应当拒绝它

判据（事前写死）：
    成功：残差 max|d-(ri+rj)| / 平均半径 < 0.05，且穿透对数 = 0
    失败：残差大 → 需要更多自由（或该图不是接触图）
          穿透多 → 约束不足，soft 排斥压不住

能量 = Σ边 (|d| - ri - rj)² + λ Σ非边 max(0, ri+rj-|d|)² + μ Σ max(0, ε-ri)²
梯度下降，半径归一化到均值 1（整体尺度是规范自由度，不是参数）。
"""

import json
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import components
from openspum_engine import SPUM

N = 500
SEED = 20261208


def subgraph(g, nodes):
    nodes = sorted(nodes)
    idx = {v: k for k, v in enumerate(nodes)}
    es = []
    for v in nodes:
        for w in g.adj[v]:
            if w in idx and v < w:
                es.append((idx[v], idx[w]))
    return nodes, es


def realize(es, n, iters=3000, seed=1, lam=1.0, mu=10.0):
    rng = random.Random(seed)
    x = [[rng.uniform(-1, 1) for _ in range(3)] for _ in range(n)]
    r = [1.0] * n
    adj = [set() for _ in range(n)]
    for i, j in es:
        adj[i].add(j)
        adj[j].add(i)
    nonedge = [(i, j) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]

    lr = 0.02
    for it in range(iters):
        gx = [[0.0] * 3 for _ in range(n)]
        gr = [0.0] * n
        for i, j in es:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            s = L - (r[i] + r[j])
            c = 2.0 * s / L
            for k in range(3):
                gx[i][k] += c * dx[k]
                gx[j][k] -= c * dx[k]
            gr[i] -= 2.0 * s
            gr[j] -= 2.0 * s
        for i, j in nonedge:
            dx = [x[i][k] - x[j][k] for k in range(3)]
            L = math.sqrt(sum(d * d for d in dx)) + 1e-12
            p = r[i] + r[j] - L
            if p > 0:
                c = 2.0 * lam * p / L
                for k in range(3):
                    gx[i][k] += c * dx[k]
                    gx[j][k] -= c * dx[k]
                gr[i] += 2.0 * lam * p
                gr[j] += 2.0 * lam * p
        for i in range(n):
            if r[i] < 0.05:
                gr[i] += 2.0 * mu * (r[i] - 0.05)
        for i in range(n):
            for k in range(3):
                x[i][k] -= lr * gx[i][k]
            r[i] = max(1e-3, r[i] - lr * gr[i])
        if it % 500 == 499:
            lr *= 0.6
        # 归一化：整体尺度是规范自由度
        sc = sum(r) / n
        for i in range(n):
            r[i] /= sc
            for k in range(3):
                x[i][k] /= sc

    err = []
    for i, j in es:
        L = math.dist(x[i], x[j])
        err.append(abs(L - (r[i] + r[j])))
    pen = 0
    pen_max = 0.0
    for i, j in nonedge:
        L = math.dist(x[i], x[j])
        o = r[i] + r[j] - L
        if o > 1e-2:
            pen += 1
            pen_max = max(pen_max, o)
    return {"max_err": max(err) if err else 0.0,
            "mean_err": sum(err) / len(err) if err else 0.0,
            "pen": pen, "pen_max": pen_max,
            "rmin": min(r), "rmax": max(r), "r": r}


def main():
    print("=" * 78)
    print("G1 节点就是小球：解相切，半径由约束定")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(7000):
        g.step()

    comps = sorted((c for c in components(g) if len(c) > 3), key=len, reverse=True)
    print(f"\n  岛 {len(comps)} 个，取前 12 大逐个解相切\n")
    print(f"  {'V':>3}{'E':>5}{'残差max':>9}{'残差均':>8}{'穿透':>6}"
          f"{'最大穿透':>9}{'半径范围':>14}  判定")

    rows = []
    ok = 0
    for c in comps[:12]:
        nodes, es = subgraph(g, c)
        res = realize(es, len(nodes), iters=2500, seed=7)
        good = res["max_err"] < 0.05 and res["pen"] == 0
        ok += good
        tag = "可实现" if good else ("残差大" if res["max_err"] >= 0.05 else "有穿透")
        print(f"  {len(nodes):>3}{len(es):>5}{res['max_err']:>9.3f}"
              f"{res['mean_err']:>8.3f}{res['pen']:>6}{res['pen_max']:>9.2f}"
              f"{res['rmin']:>7.2f}-{res['rmax']:<6.2f}  {tag}")
        rows.append({"V": len(nodes), "E": len(es),
                     "max_err": res["max_err"], "mean_err": res["mean_err"],
                     "pen": res["pen"], "pen_max": res["pen_max"],
                     "rmin": res["rmin"], "rmax": res["rmax"]})

    print(f"\n  可实现（残差<0.05 且无穿透）：{ok}/12")

    json.dump({"rows": rows, "ok": ok},
              open("g1_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  g1_report.json 已写")


if __name__ == "__main__":
    main()