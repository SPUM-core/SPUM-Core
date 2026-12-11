# -*- coding: utf-8 -*-
"""
witness_check.py —— 用新尺子（接缝、成员周转）重测 witness

当初 witness 被判不合适，用的是"寿命是否随尺寸单调上升"这把尺子。
但现在知道：守恒重排会吃光接缝，块就凝固成刚体；closure 的接缝在中间抖动。
witness 的规则是"一条关系失去第三方见证就被剪掉"，剪掉之后必须有别处补上——
这正是"一条边被截断，别处的边接着被截断"的连锁。

如果它在新尺子下给出中间接缝 + 成员周转，那当初的否定是尺子的问题，不是模型的问题。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
STEPS = 12000
LAG = 500


def seams(e):
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def match(prev, parts, nid):
    matched, used = [], set()
    for g in parts:
        best, bov = None, 0
        for i, (pg, cid) in enumerate(prev):
            if i in used:
                continue
            ov = len(g & pg)
            if ov > bov:
                best, bov = i, ov
        if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
            matched.append((g, prev[best][1]))
            used.add(best)
        else:
            matched.append((g, nid))
            nid += 1
    return matched, nid


def q(v, p):
    return v[min(len(v) - 1, int(p * len(v)))] if v else float("nan")


def measure(name, mode, init="edges", grace=0, burn=3000):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode=mode, init=init, grace=grace)
    for _ in range(burn):
        e.step()

    hist = defaultdict(list)
    prev, nid = [], 0
    blocks, sm = [], []
    for f in range(STEPS):
        e.step()
        parts = e.components()
        m, nid = match(prev, parts, nid)
        for g, cid in m:
            hist[cid].append((f, len(g), frozenset(g)))
        prev = m
        if f % LAG == 0:
            blocks.append(len(parts))
            sm.append(seams(e))

    jac, dsz = [], []
    for cid, h in hist.items():
        by = {t: (s, mem) for t, s, mem in h}
        for t in by:
            if t + LAG in by:
                s1, m1 = by[t]
                s2, m2 = by[t + LAG]
                jac.append(len(m1 & m2) / len(m1 | m2))
                dsz.append(abs(s2 - s1))
    sizes = sorted(len(g) for g, _ in prev)
    long_tracks = [c for c, h in hist.items() if len(h) >= STEPS // 3]
    cvs = []
    for c in long_tracks:
        h = [s for _, s, _ in hist[c]]
        mu = sum(h) / len(h)
        sd = (sum((x - mu) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / mu if mu else 0)
    cvs.sort()

    print(f"\n  {name}")
    print(f"     块 {' '.join(map(str, blocks))}")
    print(f"     接缝 {' '.join(map(str, sm))}")
    print(f"     Jaccard@{LAG} 中位 {q(sorted(jac), 0.5):.2f}"
          f" [{q(sorted(jac), 0.25):.2f}~{q(sorted(jac), 0.75):.2f}]"
          f"  尺寸变化中位 {q(sorted(dsz), 0.5)}"
          f"  轨道 {nid} 长存 {len(long_tracks)}"
          f"  CV 中位 {q(cvs, 0.5):.2f} 钉 {sum(1 for c in cvs if c < 0.05)}"
          f"/{len(cvs)}")
    print(f"     末态 p50 {q(sizes, 0.5)} p90 {q(sizes, 0.9)}"
          f" 种类 {len(Counter(sizes))}  关系 {len(e.edges())}"
          f"  平均度 {2 * len(e.edges()) / N:.2f}")
    return {"name": name, "blocks": blocks, "seams": sm,
            "jac": q(sorted(jac), 0.5), "cvs": cvs}


if __name__ == "__main__":
    print("=" * 92)
    print(f"用接缝 + 成员周转重测（N={N}, {STEPS} 步, lag={LAG}）")
    print("=" * 92)
    out = {}
    out["closure"] = measure("closure（对照）", "closure")
    out["witness"] = measure("witness g=0", "witness", init="triangles")
    out["witness20"] = measure("witness g=20", "witness",
                               init="triangles", grace=20)
    json.dump(out, open("witness_check.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nwitness_check.json 已写")