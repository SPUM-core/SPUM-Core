# -*- coding: utf-8 -*-
"""
dual3_run.py —— 面簇的活性是不是靠接缝撑着的

place=local 让接缝停在 80 左右，面簇就一直在生灭（2214 条轨道）。
place=random/weakest/tightest 会把接缝压到 0。
如果那时面簇也停摆，那"接缝 → 面簇 → 活性"这条链就成立；
如果面簇照样在转，那我上面那套解释就错了，得重来。

同一步数、同一种子，只换落点律。
"""
import json
from collections import defaultdict
from openspum_engine import SPUM
from dual_run import triangles, face_clusters, seams
from dual2_run import match

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000
LAGS = (100, 250, 500, 1000)


def track(place, steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure", place=place)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    cnt, sm, mx = [], [], []
    for f in range(steps):
        e.step()
        cl = face_clusters(triangles(e))
        parts = [frozenset(c) for c in cl]
        m, nid = match(prev, parts, nid)
        for g, cid in m:
            hist[cid][f] = g
            born.setdefault(cid, f)
        prev = m
        if f % 500 == 0:
            cnt.append(len(parts))
            sm.append(seams(e))
            mx.append(max((len(g) for g in parts), default=0))

    curve = {}
    for lag in LAGS:
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        curve[lag] = js[len(js) // 2] if js else float("nan")
    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)

    print(f"\n  place={place}")
    print(f"     面簇 {' '.join(map(str, cnt))}")
    print(f"     接缝 {' '.join(map(str, sm))}")
    print(f"     最大 {' '.join(map(str, mx))}")
    print("     J    " + "  ".join(f"{curve[l]:>6.2f}" for l in LAGS)
          + f"   轨道 {len(hist)}  寿命中位 {lifes[len(lifes) // 2]}"
          f"  活过2000步 {sum(1 for x in clean if x > 2000)}/{len(clean)}")
    return {"place": place, "count": cnt, "seams": sm, "max": mx,
            "curve": {str(k): v for k, v in curve.items()},
            "tracks": len(hist), "life_med": lifes[len(lifes) // 2],
            "long": sum(1 for x in clean if x > 2000)}


if __name__ == "__main__":
    print("=" * 92)
    print("接缝归零时，面簇还活不活（N=500, 8000 步）")
    print("=" * 92)
    out = {}
    for p in ("local", "random", "weakest", "tightest"):
        out[p] = track(p)
    json.dump(out, open("dual3_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\ndual3_report.json 已写")