# -*- coding: utf-8 -*-
"""E6 闭环（honest 版）：每步都从零重解，不许靠 warm start 的记忆

E5 的教训：warm start 会把矛盾读数一路压低到 0.056，但从零重解立刻回到 21.3。
所以每一步的"矛盾"必须由多个随机初值独立重解、取最好者来定，
否则读到的是投影路径的记忆，不是图本身。

规则不变：
    删：拉得最远的那条边（两球够不着 → 这条关系是虚的）
    加：穿得最深的那条非边（两球其实挨着 → 这条关系没记上）
"""
import json
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e5_loop as E5

N = 24
Z_TARGET = 6.0
STEPS = 2500
COLD = 3          # 每步从几个随机初值重解
ITERS = 40
SEED = 20261209


def cold_solve(n, edges, r, iters_seeds, steps=STEPS):
    best = None
    for s in range(iters_seeds):
        x, gaps, pens, tg, tp = E5.solve(n, edges, r, x0=None, steps=steps, seed=1000 + s)
        if best is None or tg + tp < best[3] + best[4]:
            best = (x, gaps, pens, tg, tp)
    return best


def main():
    rng = random.Random(SEED)
    r = [1.0] * N
    E = int(N * Z_TARGET / 2)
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
    edges = set(tuple(sorted(e)) for e in edges)

    print("E6 闭环（每步 %d 次从零重解）：%d 球 %d 边" % (COLD, N, len(edges)))
    print("  迭代  总拉不着  总穿透  矛盾/球   删(差距)          加(穿透)")
    log = []
    for it in range(ITERS):
        x, gaps, pens, tg, tp = cold_solve(N, edges, r, COLD)
        tot = tg + tp
        we = max(gaps.items(), key=lambda kv: kv[1])
        wp = max(pens.items(), key=lambda kv: kv[1])
        print("  %4d  %8.3f  %7.3f  %8.4f   %s(%.2f)   %s(%.2f)" %
              (it, tg, tp, tot / N, we[0], we[1], wp[0], wp[1]))
        log.append({"it": it, "gap": tg, "pen": tp, "tot": tot})
        if we[1] < 0.02 and wp[1] < 0.02:
            print("  两个方向都低于 0.02，停")
            break
        edges.discard(we[0])
        edges.add(wp[0])

    # 终局：5 次从零重解取最好
    x, gaps, pens, tg, tp = cold_solve(N, edges, r, 5, steps=6000)
    cnt = sum(1 for v in pens.values() if v > 1e-2)
    print("\n终局（5 次从零重解）：边 %d  拉不着 %.3f  穿透 %.3f  穿透对数 %d  矛盾/球 %.3f"
          % (len(edges), tg, tp, cnt, (tg + tp) / N))
    json.dump({"log": log, "final": {"E": len(edges), "gap": tg, "pen": tp,
                                     "pairs": cnt}},
              open("e6_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("e6_report.json 已写")


if __name__ == "__main__":
    main()