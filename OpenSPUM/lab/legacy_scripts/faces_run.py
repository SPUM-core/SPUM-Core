# -*- coding: utf-8 -*-
"""
faces_run.py —— 先看"谁被撑着"，再按真正的撑断来断

前面几轮断"度最大"的边，把稠密核拆碎了，不是撑断，是拆核。
真正被撑的是一条边同时被几个三角夹住（共邻数 ≥ 2）。

第一节：closure 稳态里每条边到底被几个三角共用？分布是什么？
第二节：按共邻数最大来断，落点三种，看有没有驻态。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 20000


def face_profile(n=N, seed=SEED, burn=BURN):
    e = SPUM(n=n, seed=seed, beta=0.004, mode="closure")
    for _ in range(burn):
        e.step()
    c = Counter()
    for a, b in e.edges():
        c[len(e.adj[a] & e.adj[b])] += 1
    tot = sum(c.values())
    parts = e.components()
    deg = Counter(len(e.adj[i]) for i in range(n))
    print(f"  稳态：{tot} 条关系，{len(parts)} 块，平均度 {2 * tot / n:.2f}")
    for k in sorted(c):
        print(f"    共邻 {k}：{c[k]:5d} 条  {100 * c[k] / tot:5.1f}%")
    print(f"    度分布 {dict(sorted(deg.items()))}")
    print(f"    悬挂端点（度1）{deg[1]}  孤立点 {deg[0]}")
    return {"faces": dict(c), "edges": tot, "blocks": len(parts),
            "deg": dict(deg)}


def measure(cut_rule, place, steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure",
             place=place, cut_rule=cut_rule)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    prev, nid = [], 0
    hist, birth, cnt, marks = defaultdict(list), {}, Counter(), {}
    for f in range(steps):
        e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        if f in (0, 5000, 10000, 15000, steps - 1):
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

    print(f"  cut={cut_rule:<7} place={place:<8} "
          f"块@步 {marks.get(0)}/{marks.get(5000)}/{marks.get(10000)}/"
          f"{marks.get(15000)}/{marks.get(steps - 1)}")
    print(f"      p50 {q(0.5)} p90 {q(0.9)} max {sizes[-1]} 种类 {len(cnt)}"
          f"  CV {cvs[len(cvs) // 2]:.2f}"
          f" 钉 {sum(1 for c in cvs if c < 0.05)}/{len(cvs)}"
          f" 净减 {100 * sum(1 for x in net if x < 0) / nw:.0f}%"
          f" 漏 {e.stats['fail']}")
    return {"cut": cut_rule, "place": place, "marks": marks, "p50": q(0.5),
            "p90": q(0.9), "kinds": len(cnt),
            "cv": cvs[len(cvs) // 2],
            "pinned": sum(1 for c in cvs if c < 0.05), "long": len(cvs),
            "net": net, "stats": e.stats}


print("=" * 92)
print("一、稳态里每条关系被几个三角共用")
print("=" * 92)
prof = face_profile()

print()
print("=" * 92)
print(f"二、按共邻数最大来断（N={N}, {STEPS} 步）")
print("=" * 92)
out = []
for cut in ("faces", "faces8", "random"):
    for place in ("random", "weakest", "tightest"):
        out.append(measure(cut, place))

json.dump({"profile": prof, "runs": out},
          open("faces_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\nfaces_report.json 已写")