# -*- coding: utf-8 -*-
"""
seam_run.py —— 只验一件事：接缝被"造"和"吃"同时争夺时，会不会停在中间

前面证明：守恒重排只吃接缝不造接缝，接缝单调归零，块划分随后冻结。
那么两个动作同时在场（一步吃、一步造，不设任何参数）应该就够产生驻态。
如果不够，说明还缺别的东西。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 20000


EVERY = 1000


def seams(e):
    """不属于任何三角的关系数（共邻=0）。"""
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def measure(place, cut_rule="random", steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure",
             place=place, cut_rule=cut_rule)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    prev, nid = [], 0
    hist, birth, cnt, marks = defaultdict(list), {}, Counter(), {}
    sm = []
    for f in range(steps):
        e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        if f % 1000 == 0:
            marks[f] = len(parts)
            sm.append(seams(e))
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

    print(f"  place={place:<9} 块 {marks.get(0)}→{marks.get(steps - steps % 1000 - 1000)}"
          f"  接缝轨迹 {sm[0]}→{sm[-1]}  中位 {sorted(sm)[len(sm) // 2]}"
          f"  极差 {min(sm)}~{max(sm)}")
    print(f"      p50 {q(0.5)} p90 {q(0.9)} max {sizes[-1]} 种类 {len(cnt)}"
          f"  CV {cvs[len(cvs) // 2]:.2f}"
          f" 钉 {sum(1 for c in cvs if c < 0.05)}/{len(cvs)}"
          f" 净减 {100 * sum(1 for x in net if x < 0) / nw:.0f}%"
          f" 漏 {e.stats['fail']}")
    return {"place": place, "marks": marks, "seams": sm, "p50": q(0.5),
            "p90": q(0.9), "kinds": len(cnt), "cv": cvs[len(cvs) // 2],
            "pinned": sum(1 for c in cvs if c < 0.05), "long": len(cvs),
            "net": net, "stats": e.stats}


if __name__ == "__main__":
    print("=" * 92)
    print(f"一步吃接缝、一步造接缝（N={N}, {STEPS} 步，无参数）")
    print("=" * 92)
    out = [measure("alt"), measure("random"), measure("weakest")]
    json.dump(out, open("seam_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nseam_report.json 已写")