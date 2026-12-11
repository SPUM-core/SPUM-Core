# -*- coding: utf-8 -*-
"""
press_run.py —— 撑断

前几轮的教训：均匀随机断（β）是外加参数；不断的话网会一路合并到无桥停摆。
这里让断裂自己找地方：**最挤的那条边先断**（压 = 两端关系数之和），
断下来的位子再按规则落到别处。边数严格守恒。

问的是：断裂盯着"合并"反着使劲，能不能在不引入任何参数的情况下
把网维持在一个既不一坨、也不碎成渣的状态。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000


def measure(cut_rule, place, steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure",
             place=place, cut_rule=cut_rule)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Btr, Dtr = [], []

    for f in range(steps):
        e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        Btr.append(len(parts))
        Dtr.append(2 * len(e.edges()) / N)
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

    st = e.stats
    print(f"  cut={cut_rule:<8} place={place:<8}"
          f"  块 {Btr[0]}→{Btr[-1]}  平均度 {Dtr[-1]:.2f}"
          f"  p50 {q(0.5)} p90 {q(0.9)} max {sizes[-1]}"
          f"  CV {cvs[len(cvs) // 2]:.2f}  钉 {sum(1 for c in cvs if c < 0.05)}/{len(cvs)}"
          f"  净减 {100 * sum(1 for x in net if x < 0) / nw:.0f}%")
    print(f"      块轨迹 {' '.join(str(x) for x in Btr[::steps // 8])}"
          f"   截断 {st['cut']} 补位 {st['new']} 漏 {st['fail']}")
    return {"cut": cut_rule, "place": place, "blocks": Btr[::200],
            "p50": q(0.5), "p90": q(0.9), "max": sizes[-1],
            "cv": cvs[len(cvs) // 2], "pinned": sum(1 for c in cvs if c < 0.05),
            "long": len(cvs), "net": net, "stats": st}


print("=" * 92)
print(f"撑断 × 落点（N={N}, {STEPS} 步；先 closure 跑到稳态再换）")
print("=" * 92)
out = []
for cut in ("densest", "random"):
    for place in ("weakest", "random", "tightest"):
        out.append(measure(cut, place))

json.dump(out, open("press_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\npress_report.json 已写")