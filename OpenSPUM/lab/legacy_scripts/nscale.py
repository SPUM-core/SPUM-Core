# -*- coding: utf-8 -*-
"""
nscale.py —— 尺寸到底跟不跟容器走

容器从 200 放到 1500（7.5 倍）。看三件事：
    关系总数      该跟 N 一起长（extensive）
    块数          该跟 N 一起长
    最大块/上分位  如果也跟 N 长，尺寸就是容器给的
                  如果停住，尺寸是过程自己定的
两种模式都跑，看这是不是 closure 特有的。
"""
from collections import Counter, defaultdict
from openspum_engine import SPUM

WARM, FRAMES, EVERY = 5000, 200, 20


def run(n, beta, seed, mode, cap=6):
    e = SPUM(n=n, seed=seed, cap=cap, beta=beta, mode=mode)
    for _ in range(WARM):
        e.step()
    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Esum = 0
    for _ in range(FRAMES):
        for _ in range(EVERY):
            e.step()
        Esum += len(e.edges())
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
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
    p50 = sizes[int(0.5 * tot)]
    p90 = sizes[int(0.9 * tot)]
    p99 = sizes[min(tot - 1, int(0.99 * tot))]
    long_ids = [c for c, h in hist.items() if len(h) * EVERY >= 3000]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / m if m else 0)
    cvs.sort()
    mid_end = sum(1 for c, s in birth.items()
                  if 5 <= s <= 20 and len(hist[c]) == FRAMES)
    return {"E": Esum // FRAMES, "blocks": len(e.components()),
            "max": sizes[-1] if sizes else 0, "p50": p50, "p90": p90, "p99": p99,
            "width": len(cnt),
            "cv": cvs[len(cvs) // 2] if cvs else None,
            "pinned": sum(1 for c in cvs if c < 0.05),
            "mid_end": mid_end, "nlong": len(long_ids)}


for mode in ("closure", "cap"):
    print("=" * 92)
    print(f"模式 {mode}  —— β=0.004")
    print("=" * 92)
    print(f"  {'N':>6}{'关系数':>7}{'关系/N':>8}{'块数':>6}{'块/N':>8}"
          f"{'最大':>6}{'p99':>6}{'p90':>6}{'p50':>5}{'谱宽':>6}{'CV':>6}{'中间活满':>9}")
    print("  " + "-" * 74)
    for n in (200, 400, 700, 1000, 1500):
        for seed in (20261208, 20261209):
            r = run(n, 0.004, seed, mode)
            cvt = f"{r['cv']:.2f}" if r["cv"] is not None else "-"
            print(f"  {n:>6}{r['E']:>7}{r['E'] / n:>8.2f}{r['blocks']:>6}"
                  f"{r['blocks'] / n * 1000:>8.1f}{r['max']:>6}{r['p99']:>6}"
                  f"{r['p90']:>6}{r['p50']:>5}{r['width']:>6}{cvt:>6}"
                  f"{r['mid_end']:>9}")
    print("      （块/N 一栏是每千个节点的块数）\n")