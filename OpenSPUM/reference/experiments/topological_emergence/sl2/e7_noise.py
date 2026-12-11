# -*- coding: utf-8 -*-
"""E7 噪声底：同一张图、同一个暖启动位置，读数能漂多少

裁定：位置连续、判据连续、求解器每帧重解但必须暖启动，不得随机重置。
那么每一步的"读数"其实是一个有不确定度的观测值：
    同一张图、同一个初值，只是求解器跑得深一点浅一点，读数就会变。

要回答的问题：闭环里那些"矛盾在下降"的步，下降幅度有没有超过这个底？

三组：
    A 步数不同（1500/2500/4000/6000），都从同一位置暖启动
    B 同一位置加微扰（1e-4 / 1e-3 / 1e-2）后暖启动 2500 步
    C 随机重置（冷）—— 只作对照，说明"随机重置"会把读数推到多远

测的量：总拉不着、总穿透、最大差距（删边判据）、最大穿透（加边判据）。
判据信号就是后两个，它们的抖动才决定"删哪条/加哪条"是不是被噪声带着走。
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e5_loop as E5

N = 24
Z = 6.0
SEED = 20261209


def build_start():
    rng = random.Random(SEED)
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


def meas(x):
    return x


def main():
    r = [1.0] * N
    edges = build_start()
    x = None
    print("先沿连续投影走到第 30 步，取那张图作为被测对象")
    for it in range(30):
        x, gaps, pens, tg, tp = E5.solve(N, edges, r, x0=x, steps=2500, seed=it)
        we = max(gaps.items(), key=lambda kv: kv[1])
        wp = max(pens.items(), key=lambda kv: kv[1])
        edges.discard(we[0])
        edges.add(wp[0])
    x, gaps, pens, tg, tp = E5.solve(N, edges, r, x0=x, steps=2500, seed=99)
    print("被测图：%d 边，读数 拉不着 %.3f 穿透 %.3f\n" % (len(edges), tg, tp))

    def run(x0, steps, tag):
        xx, g, p, a, b = E5.solve(N, edges, r, x0=x0, steps=steps, seed=7)
        mg = max(g.values())
        mp = max(p.values())
        print("  %-22s 拉不着 %7.3f  穿透 %7.3f  最大差距 %5.3f  最大穿透 %5.3f"
              % (tag, a, b, mg, mp))
        return (a, b, mg, mp)

    print("A 组：同一位置暖启动，步数不同")
    A = [run(x, s, "steps=%d" % s) for s in (1500, 2500, 4000, 6000)]

    print("\nB 组：同一位置加微扰后暖启动 2500 步")
    B = []
    for eps in (1e-4, 1e-3, 1e-2):
        rng = random.Random(int(eps * 1e6))
        xp = [[c + rng.uniform(-eps, eps) for c in row] for row in x]
        B.append(run(xp, 2500, "eps=%.0e" % eps))

    print("\nC 组：随机重置（冷，仅作对照，裁定禁止）")
    C = [run(None, 2500, "cold") for _ in range(3)]

    def spread(rows, i):
        vals = [r_[i] for r_ in rows]
        return max(vals) - min(vals)

    names = ["总拉不着", "总穿透", "最大差距", "最大穿透"]
    print("\n  量           A组极差   B组极差   暖口径底 | C组极差（冷）")
    out = {}
    for i, nm in enumerate(names):
        a, b, c = spread(A, i), spread(B, i), spread(C, i)
        print("  %-10s %9.4f  %8.4f  %8.4f | %8.4f" % (nm, a, b, max(a, b), c))
        out[nm] = {"A": a, "B": b, "warm_floor": max(a, b), "cold": c}

    json.dump(out, open("e7_noise.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n  e7_noise.json 已写")


if __name__ == "__main__":
    main()