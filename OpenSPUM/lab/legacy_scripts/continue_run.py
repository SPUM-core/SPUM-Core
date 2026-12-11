# -*- coding: utf-8 -*-
"""
continue_run.py —— 两个口子一起捅

A 初始态依赖：边数都钉在同一个值（密度一样），只改初始结构。
    closure 稳态 / 随机三角堆 / 随机散边 / 一个大团 + 散边
    如果最后谱都落在一处 → 驻态唯一，由密度定，不记得来路
    如果落在不同处 → 多稳态，晶子的尺寸是路径给的

B 容器：N 250/500/1000，密度钉在 E/N≈1.7，看 p50 跟不跟着 N 走
"""
import json
import random
from collections import Counter, defaultdict
from openspum_engine import SPUM
from piece_run import piece_step

STEPS = 10000


def build(kind, n, E, seed):
    e = SPUM(n=n, seed=seed, mode="closure")
    if kind == "closure":
        for _ in range(3000):
            e.step()
        return e
    e.adj = [set() for _ in range(n)]
    rng = random.Random(seed)
    e.rng = rng
    if kind == "triangles":
        while len(e.edges()) <= E - 3:
            a, b, c = rng.sample(range(n), 3)
            e._add(a, b); e._add(b, c); e._add(a, c)
    elif kind == "scatter":
        while len(e.edges()) < E:
            a, b = rng.sample(range(n), 2)
            e._add(a, b)
    elif kind == "clump":
        k = 40
        for i in range(k):
            for j in range(i + 1, k):
                e._add(i, j)
        while len(e.edges()) < E:
            a, b = rng.sample(range(n), 2)
            e._add(a, b)
    return e


def measure(e, steps):
    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Btr = []
    for f in range(steps):
        piece_step(e, "random")
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        Btr.append(len(parts))
        matched, used = {}, set()
        for g in parts:
            best, bov = None, 0
            for i, (pg, cid) in enumerate(prev):
                if i in used:
                    continue
                ov = len(g & pg)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
                cid = prev[best][1]
                used.add(best)
            else:
                cid = nid
                nid += 1
                birth[cid] = len(g)
            matched[cid] = g
            hist[cid].append(len(g))
        prev = [(g, cid) for cid, g in matched.items()]

    sizes = sorted(k for k, v in cnt.items() for _ in range(v))
    tot = len(sizes) or 1
    q = lambda p: sizes[min(tot - 1, int(p * tot))]
    long_ids = [c for c, h in hist.items() if len(h) >= steps // 3]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / m if m else 0)
    cvs.sort()
    W = 100
    bw, dw = Counter(), Counter()
    for c, bf in birth.items():
        bw[bf // W] += 1
    for c, h in hist.items():
        if len(h) - 1 < steps - 1:
            dw[(len(h) - 1) // W] += 1
    nw = max(1, steps // W)
    net = [bw[i] - dw[i] for i in range(nw)]
    return {"E": len(e.edges()), "blocks": Btr[0], "blocks_end": Btr[-1],
            "p50": q(0.5), "p90": q(0.9), "p99": q(0.99),
            "max": sizes[-1], "kinds": len(cnt),
            "cv": cvs[len(cvs) // 2] if cvs else None,
            "pinned": sum(1 for x in cvs if x < 0.05), "long": len(cvs),
            "net_neg": sum(1 for x in net if x < 0), "wins": nw}


print("=" * 86)
print("A、初始态：边数都钉在 854 附近，只改初始结构（N=500）")
print("=" * 86)
print(f"  {'初始结构':>12}{'起始边':>7}{'起始块':>7}{'末块':>6}{'p50':>5}{'p90':>5}"
      f"{'p99':>5}{'最大':>5}{'种类':>5}{'CV':>6}{'钉住':>6}{'净减窗':>7}")
print("  " + "-" * 76)
A = []
for kind, E in (("closure", 0), ("triangles", 854), ("scatter", 854), ("clump", 854)):
    e = build(kind, 500, E, 20261208)
    r = measure(e, STEPS)
    A.append((kind, r))
    print(f"  {kind:>12}{r['E']:>7}{r['blocks']:>7}{r['blocks_end']:>6}"
          f"{r['p50']:>5}{r['p90']:>5}{r['p99']:>5}{r['max']:>5}"
          f"{r['kinds']:>5}{(r['cv'] if r['cv'] is not None else 0):>6.2f}"
          f"{r['pinned']:>3}/{r['long']:<3}"
          f"{r['net_neg']:>4}/{r['wins']:<3}")

print()
print("=" * 86)
print("B、容器：密度钉在 E/N≈1.7（closure 起步 2500 步，再切块 8000 步）")
print("=" * 86)
print(f"  {'N':>6}{'边':>6}{'E/N':>6}{'末块':>6}{'p50':>5}{'p90':>5}{'p99':>5}"
      f"{'最大':>5}{'种类':>5}{'CV':>6}{'钉住':>7}")
print("  " + "-" * 60)
B = []
for n in (250, 500, 1000):
    e = build("closure", n, 0, 20261208)
    r = measure(e, 8000)
    B.append((n, r))
    print(f"  {n:>6}{r['E']:>6}{r['E'] / n:>6.2f}{r['blocks_end']:>6}"
          f"{r['p50']:>5}{r['p90']:>5}{r['p99']:>5}{r['max']:>5}{r['kinds']:>5}"
          f"{(r['cv'] if r['cv'] is not None else 0):>6.2f}"
          f"{r['pinned']:>3}/{r['long']:<3}")

json.dump({"A": A, "B": B}, open("continue_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\ncontinue_report.json 已写")