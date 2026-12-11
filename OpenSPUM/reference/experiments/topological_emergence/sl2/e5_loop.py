# -*- coding: utf-8 -*-
"""E5 闭环：基底 → 投影 → 反馈基底

不是"关系是小球"，而是：
    图（基底）  --投影-->  球堆  --矛盾-->  改图（新基底）  --投影-->  ...

投影必然产生矛盾，矛盾不是错误，是驱动。矛盾是双向的：
    一条边拉不到（两球够不着）      → 这条关系是虚的   → 断
    一个非边被挤穿（两球其实挨着）  → 这条关系没记上   → 生

规则（无随机、无度数判据，全由几何量决定）：
    每次迭代：删掉"拉得最远"的那条边，加上"穿得最深"的那个非边。边数守恒。

量：
    矛盾 = Σ边 max(0, d-(ri+rj))  +  Σ非边 max(0, (ri+rj)-d)
    按平均直径归一，读"每个球摊到多少矛盾"。

判据（事前写死）：
    若矛盾单调下降并趋近 0，且最终图在重新投影下穿透=0 →
        说明闭环能收敛到一个自洽的球堆积接触图，这就是"晶子"的候选
    若矛盾不降、或边被删成稀疏树 → 这个反馈规则不对
"""

import json
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ballgeom import adam

N = 24
Z_TARGET = 6.0
ITERS = 60
STEPS = 2500
SEED = 20261209


def solve(n, edges, r, x0=None, steps=STEPS, seed=1, lr=0.25):
    """返回位置与双向矛盾（标量展开，内层不做列表推导）"""
    rng = random.Random(seed)
    if x0 is None:
        s = 2.0 * n ** 0.34
        X0 = [rng.uniform(-s, s) for _ in range(n)]
        X1 = [rng.uniform(-s, s) for _ in range(n)]
        X2 = [rng.uniform(-s, s) for _ in range(n)]
    else:
        X0 = [p[0] for p in x0]
        X1 = [p[1] for p in x0]
        X2 = [p[2] for p in x0]

    adj = [set() for _ in range(n)]
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    ee = [(i, j, r[i] + r[j]) for i, j in edges]
    ne = [(i, j, r[i] + r[j]) for i in range(n) for j in range(i + 1, n) if j not in adj[i]]

    m0 = [0.0] * n; m1 = [0.0] * n; m2 = [0.0] * n
    v0 = [0.0] * n; v1 = [0.0] * n; v2 = [0.0] * n
    b1, b2, eps = 0.9, 0.999, 1e-8
    rt = math.sqrt
    for t in range(1, steps + 1):
        g0 = [0.0] * n; g1 = [0.0] * n; g2 = [0.0] * n
        for i, j, tg in ee:
            dx = X0[i] - X0[j]; dy = X1[i] - X1[j]; dz = X2[i] - X2[j]
            L = rt(dx * dx + dy * dy + dz * dz) + 1e-12
            c = 2.0 * (L - tg) / L
            cx = c * dx; cy = c * dy; cz = c * dz
            g0[i] += cx; g1[i] += cy; g2[i] += cz
            g0[j] -= cx; g1[j] -= cy; g2[j] -= cz
        for i, j, tg in ne:
            dx = X0[i] - X0[j]; dy = X1[i] - X1[j]; dz = X2[i] - X2[j]
            L = rt(dx * dx + dy * dy + dz * dz) + 1e-12
            p = tg - L
            if p > 0.0:
                c = 4.0 * p / L / n
                cx = c * dx; cy = c * dy; cz = c * dz
                g0[i] -= cx; g1[i] -= cy; g2[i] -= cz
                g0[j] += cx; g1[j] += cy; g2[j] += cz
        bc1 = 1 - b1 ** t
        bc2 = 1 - b2 ** t
        for i in range(n):
            for (mm, vv, gg, xx) in ((m0, v0, g0, X0), (m1, v1, g1, X1), (m2, v2, g2, X2)):
                gi = gg[i]
                mi = b1 * mm[i] + (1 - b1) * gi
                vi = b2 * vv[i] + (1 - b2) * gi * gi
                mm[i] = mi
                vv[i] = vi
                xx[i] -= lr * (mi / bc1) / (rt(vi / bc2) + eps)
    x = list(zip(X0, X1, X2))

    gaps = {}
    tot_gap = 0.0
    for i, j in edges:
        L = math.dist(x[i], x[j])
        v_ = max(0.0, L - (r[i] + r[j]))
        gaps[(i, j)] = v_
        tot_gap += v_
    pens = {}
    tot_pen = 0.0
    for i, j, tg in ne:
        L = math.dist(x[i], x[j])
        v_ = max(0.0, tg - L)
        pens[(i, j)] = v_
        tot_pen += v_
    return x, gaps, pens, tot_gap, tot_pen


def main():
    rng = random.Random(SEED)
    r = [1.0] * N
    E = int(N * Z_TARGET / 2)
    allp = [(i, j) for i in range(N) for j in range(i + 1, N)]
    # 起点：随机连通图
    rng.shuffle(allp)
    edges = set()
    parent = list(range(N))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i, j in allp:
        if find(i) != find(j):
            parent[find(i)] = find(j)
            edges.add((i, j))
    for p in allp:
        if len(edges) >= E:
            break
        edges.add(p)
    edges = set(tuple(sorted(e)) for e in edges)

    print("E5 闭环：%d 球，起点随机连通图 %d 边（Z=%.1f）" % (N, len(edges), 2 * len(edges) / N))
    print("  迭代  边数  总拉不着  总穿透  矛盾/球  转折点")
    x = None
    log = []
    for it in range(ITERS):
        x, gaps, pens, tg, tp = solve(N, edges, r, x0=x, steps=STEPS, seed=it)
        tot = tg + tp
        # 删：拉得最远的边
        worst_edge = max(gaps.items(), key=lambda kv: kv[1])
        # 加：穿得最深的非边
        worst_pen = max(pens.items(), key=lambda kv: kv[1])
        print("  %4d  %4d  %9.3f  %7.3f  %8.4f  %s" %
              (it, len(edges), tg, tp, tot / N,
               "删%s(%.2f) 加%s(%.2f)" % (worst_edge[0], worst_edge[1],
                                          worst_pen[0], worst_pen[1])))
        log.append({"it": it, "E": len(edges), "gap": tg, "pen": tp, "tot": tot,
                    "cut": list(worst_edge[0]), "cut_gap": worst_edge[1],
                    "born": list(worst_pen[0]), "born_pen": worst_pen[1]})
        if worst_edge[1] < 1e-3 and worst_pen[1] < 1e-3:
            print("\n  两个方向都没矛盾了，停在第 %d 步" % it)
            break
        edges.discard(worst_edge[0])
        if worst_pen[0] not in edges:
            edges.add(worst_pen[0])

    # 终局核验：从零重解，看是否真的是合法堆积
    x2, gaps2, pens2, tg2, tp2 = solve(N, edges, r, x0=None, steps=5000, seed=99)
    pen_cnt = sum(1 for k, v_ in pens2.items() if v_ > 1e-2)
    print("\n终局：边 %d，拉不着总 %.4f，穿透总 %.4f，穿透对数 %d"
          % (len(edges), tg2, tp2, pen_cnt))
    json.dump({"log": log, "final": {"E": len(edges), "gap": tg2, "pen": tp2,
                                     "pen_pairs": pen_cnt}},
              open("e5_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("e5_report.json 已写")


if __name__ == "__main__":
    main()