# -*- coding: utf-8 -*-
"""
ceiling.py —— 有没有更大的晶子

前面每个配置的最大块都在 20–40 上下，无论 β、rate、N 怎么变。
现在把容器放大到 2000、跑更久，专门记"历史上出现过的最大块"和
尺寸 20 以上的分布。如果大块只是稀客，跑久了就该冒出来；
如果一直被夹在 40 附近，那就是真有一条天花板。
"""
import sys
from collections import Counter
from openspum_engine import SPUM

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
BETA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.004
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 8000
SEEDS = (20261208, 20261209)
SAMPLE = 20

for seed in SEEDS:
    e = SPUM(n=N, seed=seed, beta=BETA, mode="closure")
    for _ in range(STEPS // 2):
        e.step()
    hist = Counter()
    fmax = []
    for _ in range(SAMPLE):
        for _ in range(STEPS // (2 * SAMPLE)):
            e.step()
        sizes = [len(g) for g in e.components()]
        hist.update(sizes)
        fmax.append(max(sizes) if sizes else 0)
    big = {k: v for k, v in sorted(hist.items()) if k >= 15}
    tail = sum(v for k, v in hist.items() if k >= 25)
    total = sum(hist.values())
    print(f"N={N} β={BETA} seed={seed}")
    print(f"  每帧最大块：min {min(fmax)} 中位 {sorted(fmax)[len(fmax) // 2]} "
          f"max {max(fmax)}")
    print(f"  历史最大块：{max(hist) if hist else 0}；"
          f"≥25 的占 {100 * tail / max(1, total):.2f}%")
    print(f"  尺寸≥15 的分布：{big}")
    print()