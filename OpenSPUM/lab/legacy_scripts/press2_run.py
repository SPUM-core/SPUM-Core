# -*- coding: utf-8 -*-
"""
press2_run.py —— 撑断加抽样噪声，看它会不会有真正的驻态

上一轮撑断锁死是因为规则确定。这里每步抽 8 条边、断其中最挤的，
仍然"盯着密处断"，但不会原地打转。

关键看块数在 5000 / 10000 / 15000 / 20000 步之后还在不在降——
降就是合并，平就是驻态。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 20000


def measure(cut_rule, place):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure",
             place=place, cut_rule=cut_rule)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    marks = {}

    for f in range(STEPS):
        e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        if f in (0, 5000, 10000, 15000, STEPS - 1):
            marks[f] = len(parts)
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
    nw = max(1, STEPS // W)
    net = [bw[i] - dw[i] for i in range(nw)]

    print(f"  cut={cut_rule:<7} place={place:<8} "
          f"块@步 {marks.get(0)} / {marks.get(5000)} / {marks.get(10000)} / "
          f"{marks.get(15000)} / {marks.get(STEPS - 1)}")
    print(f"      p50 {q(0.5)} p90 {q(0.9)} max {sizes[-1]} 种类 {len(cnt)}"
          f"  CV {cvs[len(cvs) // 2]:.2f}"
          f"  钉 {sum(1 for c in cvs if c < 0.05)}/{len(cvs)}"
          f"  净减 {100 * sum(1 for x in net if x < 0) / nw:.0f}%"
          f"  漏 {e.stats['fail']}")
    return {"cut": cut_rule, "place": place, "marks": marks,
            "p50": q(0.5), "p90": q(0.9),
            "cv": cvs[len(cvs) // 2], "pinned": sum(1 for c in cvs if c < 0.05),
            "long": len(cvs), "net": net}


print("=" * 92)
print(f"撑断 + 抽样噪声（N={N}, {STEPS} 步）")
print("=" * 92)
out = [measure(c, p) for c in ("press", "random")
       for p in ("random", "weakest")]
json.dump(out, open("press2_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\npress2_report.json 已写")