# -*- coding: utf-8 -*-
"""
param_sweep.py —— 尺寸到底被什么定住

N=500 固定（已证尺寸不跟 N 走），改两个东西：
    β     断裂率，0.001 → 0.016（16 倍）
    rate  生长节奏，0.001 → 0.008（8 倍）

如果最大块和 p99 跟着这两个东西按比例走，那尺寸还是环境给的，
只是换了个环境变量。如果它们被夹在一个带里，那就是过程自己定住的。
"""
from collections import Counter, defaultdict
from openspum_engine import SPUM

N, WARM, FRAMES, EVERY = 500, 5000, 200, 20


def run(beta, rate, seed, mode="closure", cap=6):
    e = SPUM(n=N, seed=seed, cap=cap, beta=beta, mode=mode, rate=rate)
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
    long_ids = [c for c, h in hist.items() if len(h) * EVERY >= 3000]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / m if m else 0)
    cvs.sort()
    return {"E": Esum // FRAMES, "deg": 2 * (Esum // FRAMES) / N,
            "blocks": len(e.components()),
            "max": sizes[-1] if sizes else 0,
            "p99": sizes[min(tot - 1, int(0.99 * tot))],
            "p90": sizes[int(0.9 * tot)], "p50": sizes[int(0.5 * tot)],
            "cv": cvs[len(cvs) // 2] if cvs else None,
            "pinned": sum(1 for c in cvs if c < 0.05),
            "mid_end": sum(1 for c, s in birth.items()
                           if 5 <= s <= 20 and len(hist[c]) == FRAMES)}


def show(title, rows, key):
    print("=" * 78)
    print(title)
    print("=" * 78)
    print(f"  {key:>8}{'平均度':>8}{'块数':>6}{'最大':>6}{'p99':>6}{'p90':>5}"
          f"{'p50':>5}{'CV':>6}{'钉住':>5}{'中间活满':>9}")
    print("  " + "-" * 58)
    for label, rs in rows:
        m = lambda k: sum(r[k] for r in rs) / len(rs)
        cvv = [r["cv"] for r in rs if r["cv"] is not None]
        print(f"  {label:>8}{m('deg'):>8.2f}{m('blocks'):>6.0f}{m('max'):>6.1f}"
              f"{m('p99'):>6.1f}{m('p90'):>5.1f}{m('p50'):>5.1f}"
              f"{(sum(cvv) / len(cvv) if cvv else 0):>6.2f}"
              f"{sum(r['pinned'] for r in rs):>5}"
              f"{sum(r['mid_end'] for r in rs):>9}")


rows = []
for beta in (0.001, 0.002, 0.004, 0.008, 0.016):
    rs = [run(beta, 0.002, s) for s in (20261208, 20261209)]
    rows.append((f"β={beta:g}", rs))
show("一、改断裂率 β（生长节奏固定 rate=0.002）", rows, "β")

rows = []
for rate in (0.001, 0.002, 0.004, 0.008):
    rs = [run(0.004, rate, s) for s in (20261208, 20261209)]
    rows.append((f"r={rate:g}", rs))
show("二、改生长节奏 rate（断裂率固定 β=0.004）", rows, "rate")