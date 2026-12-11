# -*- coding: utf-8 -*-
"""
place_law.py —— 位子落点律决定一切

同一个位子守恒的动力学，只改"位子落到哪里"：
    weakest   最没见证的地方（修复倾向）
    tightest  最有见证的地方（挤压：新边顶掉别处的边）
    random    随便落（自由扩散）

三种落点律，看谁给出"持存 + 波动 + 净湮灭"三件事同时成立。
N 缩到 500 以便三种律各跑足够长。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 12000


def run(place):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure", place=place)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Btr, Mtr = [], []

    for f in range(STEPS):
        e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        Btr.append(len(parts))
        Mtr.append(max((len(g) for g in parts), default=0))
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
        cvs.append((sd / m if m else 0, c, m, max(h)))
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

    st = e.stats
    print("=" * 74)
    print(f"落点 {place}   （N={N}, {STEPS} 步, 截断 {st['cut']} 补位 {st['new']} 漏 {st['fail']}）")
    print("=" * 74)
    print(f"  块数：{' → '.join(str(x) for x in Btr[::STEPS // 8])}")
    print(f"  最大块：{' → '.join(str(x) for x in Mtr[::STEPS // 8])}")
    print(f"  谱：p50 {q(0.5)} p90 {q(0.9)} p99 {q(0.99)} max {sizes[-1]} 种类 {len(cnt)}")
    print(f"  谱系 {nid}；长存 {len(cvs)}；CV 中位 {cvs[len(cvs) // 2][0]:.2f} "
          f"高 {cvs[-1][0]:.2f} 钉住 {sum(1 for c in cvs if c[0] < 0.05)}/{len(cvs)}")
    print(f"  净湮灭：{sum(1 for x in net if x < 0)}/{nw} 窗净减少"
          f"（{100 * sum(1 for x in net if x < 0) / nw:.0f}%），最负 {min(net)}")
    return {"place": place, "blocks": Btr[::200], "max": Mtr[::200],
            "p50": q(0.5), "p90": q(0.9), "cv_med": cvs[len(cvs) // 2][0],
            "cv_max": cvs[-1][0],
            "pinned": sum(1 for c in cvs if c[0] < 0.05),
            "long": len(cvs), "net": net, "stats": st}


out = [run(p) for p in ("weakest", "tightest", "random")]
json.dump(out, open("place_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\nplace_report.json 已写")