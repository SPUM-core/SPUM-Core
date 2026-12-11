# -*- coding: utf-8 -*-
"""E9 卡住的那个到底是慢，还是出不去

E8 里起点 #0 走到 0.465 就停住了（深解也不动）。从同一路径接着走 200 步，
每 20 步报一次。若中途某个时刻陡降 → 是慢；若一路平 → 是局部极小。
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e5_loop as E5

N = 24
Z = 6.0


def build_graph():
    rng = random.Random(20261209)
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


def main():
    r = [1.0] * N
    edges = build_graph()
    x, g, p, tg, tp = E5.solve(N, edges, r, x0=None, steps=2500, seed=500)
    hist = []
    for it in range(260):
        we = max(g.items(), key=lambda kv: kv[1])
        wp = max(p.items(), key=lambda kv: kv[1])
        edges.discard(we[0])
        edges.add(wp[0])
        x, g, p, tg, tp = E5.solve(N, edges, r, x0=x, steps=2500, seed=700 + (it % 60))
        hist.append((it, tg, tp, (tg + tp) / N))
        if it % 20 == 19:
            print("  第 %3d 步  拉不着 %7.3f  穿透 %7.3f  矛盾/球 %7.4f"
                  % (it + 1, tg, tp, (tg + tp) / N), flush=True)

    fins = [h[3] for h in hist[60:]]
    print("\n  60 步之后：最低 %.4f  最高 %.4f  末值 %.4f" %
          (min(fins), max(fins), fins[-1]))
    json.dump([{"it": a, "gap": b, "pen": c, "tot": d} for a, b, c, d in hist],
              open("e9_escape.json", "w", encoding="utf-8"))
    print("  e9_escape.json 已写")


if __name__ == "__main__":
    main()