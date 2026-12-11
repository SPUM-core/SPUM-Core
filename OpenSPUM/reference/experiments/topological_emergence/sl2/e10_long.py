# -*- coding: utf-8 -*-
"""E10 四个暖起点都走 200 步：终点是否同一类

E8 只走了 60 步就判"不一致"，E9 证明 60 步太短（卡住的那个在 80 步逃出）。
这里把四个起点都推到 200 步，只看后 40 步的带与末值。
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e5_loop as E5

N = 24
Z = 6.0
ITERS = 200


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
    base = build_graph()
    print("E10 四个暖起点各走 %d 步" % ITERS)
    print("  起点  最后40步最低  最高  末值  末穿透  最大差距  最大穿透")
    out = []
    for k in range(4):
        edges = set(base)
        x, g, p, tg, tp = E5.solve(N, edges, r, x0=None, steps=2500, seed=500 + k)
        hist = []
        for it in range(ITERS):
            we = max(g.items(), key=lambda kv: kv[1])
            wp = max(p.items(), key=lambda kv: kv[1])
            edges.discard(we[0])
            edges.add(wp[0])
            x, g, p, tg, tp = E5.solve(N, edges, r, x0=x, steps=2500, seed=700 + (it % 60))
            hist.append((tg + tp) / N)
        tail = hist[-40:]
        mg = max(g.values())
        mp = max(p.values())
        print("  #%d  %12.4f  %6.4f  %6.4f  %7.4f  %8.4f  %8.4f"
              % (k, min(tail), max(tail), hist[-1], tp, mg, mp), flush=True)
        out.append({"seed": k, "tail_min": min(tail), "tail_max": max(tail),
                    "last": hist[-1], "pen": tp, "max_gap": mg, "max_pen": mp})

    lv = [o["last"] for o in out]
    print("\n  末值：%s   极差 %.4f" % (["%.4f" % v for v in lv], max(lv) - min(lv)))
    json.dump(out, open("e10_long.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("  e10_long.json 已写")


if __name__ == "__main__":
    main()