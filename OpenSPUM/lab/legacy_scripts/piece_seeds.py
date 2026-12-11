# -*- coding: utf-8 -*-
"""
piece_seeds.py —— 换种子确认"切块接合 + 随机落点"不是撞运气
"""
import sys
from collections import Counter, defaultdict
from openspum_engine import SPUM
from piece_run import piece_step

N = 500
BURN = 3000
STEPS = 8000

for seed in (20261209, 20261210, 20261211):
    e = SPUM(n=N, seed=seed, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()
    E0 = len(e.edges())
    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Btr = []
    for f in range(STEPS):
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
    long_ids = [c for c, h in hist.items() if len(h) >= STEPS // 3]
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
        if len(h) - 1 < STEPS - 1:
            dw[(len(h) - 1) // W] += 1
    nw = STEPS // W
    net = [bw[i] - dw[i] for i in range(nw)]
    print(f"seed {seed}: 边 {E0}→{len(e.edges())}  "
          f"块 {Btr[0]}→{Btr[-1]}（稳定值 {Btr[-1]}）  "
          f"p50 {q(0.5)} p90 {q(0.9)} max {sizes[-1]} 种类 {len(cnt)}")
    print(f"          长存 {len(cvs)}  CV 中位 {cvs[len(cvs) // 2]:.2f} "
          f"钉住 {sum(1 for x in cvs if x < 0.05)} "
          f"净减少窗 {sum(1 for x in net if x < 0)}/{nw}")