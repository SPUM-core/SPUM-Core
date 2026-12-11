# -*- coding: utf-8 -*-
"""E8 暖口径多起点：多个初值各自连续投影，终点是否落到同一类构型

裁定之后的口径：
    4 个不同的初始位置，同一张初始图，各自沿连续投影走 60 步（全程暖启动，不重置）。
    问：终点是不是同一类构型？

"同一类"不能要求同构（球是有编号的，边集必然不同），所以比：
    终局矛盾/球、度分布、三角数、最大度、是否全部球都有接触
并且每个终点都从"该路径最后一帧"再深解（暖、6000 步），确认不是求解没走完。
"""
import json
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e5_loop as E5

N = 24
Z = 6.0
ITERS = 60
SEED_G = 20261209


def build_graph():
    rng = random.Random(SEED_G)
    E = int(N * Z / 2)
    allp = [(i, j) for i in range(N) for j in range(i + 1, N)]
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
    return set(tuple(sorted(e)) for e in edges)


def stats(edges, n):
    deg = [0] * n
    adj = [set() for _ in range(n)]
    for i, j in edges:
        deg[i] += 1
        deg[j] += 1
        adj[i].add(j)
        adj[j].add(i)
    tri = 0
    for i in range(n):
        for j in adj[i]:
            if j > i:
                tri += len(adj[i] & adj[j])
    return {"deg_hist": [deg.count(d) for d in range(0, max(deg) + 2)],
            "max_deg": max(deg), "min_deg": min(deg),
            "tri": tri // 3, "tri_per_edge": (tri // 3) / max(1, len(edges))}


def main():
    r = [1.0] * N
    base = build_graph()
    print("E8 暖口径多起点：同一初始图 %d 边，4 个不同初始位置，各走 %d 步" % (len(base), ITERS))
    print("  起点  终局矛盾/球  深解后  度分布(0..max)        三角数  最大度  接触0的球")
    res = []
    for k in range(4):
        edges = set(base)
        # 不同初始位置：用不同 seed 冷起一次作为第 0 帧，之后全程暖启动
        x, g, p, tg, tp = E5.solve(N, edges, r, x0=None, steps=2500, seed=500 + k)
        for it in range(ITERS):
            we = max(g.items(), key=lambda kv: kv[1])
            wp = max(p.items(), key=lambda kv: kv[1])
            edges.discard(we[0])
            edges.add(wp[0])
            x, g, p, tg, tp = E5.solve(N, edges, r, x0=x, steps=2500, seed=700 + it)
        # 深解：仍暖启动，只是跑得更深
        x2, g2, p2, tg2, tp2 = E5.solve(N, edges, r, x0=x, steps=6000, seed=901)
        st = stats(edges, N)
        iso = st["deg_hist"][0]
        print("  #%d   %11.4f  %6.4f  %-20s %5d  %5d  %6d"
              % (k, (tg + tp) / N, (tg2 + tp2) / N, st["deg_hist"], st["tri"],
                 st["max_deg"], iso))
        res.append({"seed": k, "final": (tg + tp) / N, "deep": (tg2 + tp2) / N,
                    "stats": st, "edges": [list(e) for e in sorted(edges)]})

    fins = [x_["final"] for x_ in res]
    print("\n  终局矛盾/球：%s" % ["%.4f" % v for v in fins])
    print("  极差 %.4f，噪声底（E7 实测）约 0.19" % (max(fins) - min(fins)))
    same = (max(fins) - min(fins)) < 0.05
    print("  判定：%s" % ("四个终点落在同一类（都趋近自洽）" if same else "四个终点不一致"))
    json.dump(res, open("e8_multistart.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("  e8_multistart.json 已写")


if __name__ == "__main__":
    main()