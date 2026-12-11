# -*- coding: utf-8 -*-
"""
turnover_run.py —— 换一个角度：块的大小稳不稳，和块的成员稳不稳，是两件事

前面所有判据都在看尺寸谱和尺寸 CV。但"波动持存"可能不是尺寸不动，
而是块作为划分一直在，里面的人一直在换。这两件事在数据上完全不同：

  尺寸稳 + 成员稳  → 冻结（刚体）
  尺寸稳 + 成员换  → 持存（有流动，但边界在）
  尺寸乱 + 成员换  → 崩解

周转率口径：把 t 时刻的块和 t+500 时刻按 50% 重叠配对，
Jaccard = |交| / |并|。1 表示成员一点没变，0 表示全换了。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 12000
LAG = 500


def seams(e):
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def match(prev, parts, nid):
    """把新的块配到旧轨道上；配不上的开新轨道。返回 (轨道列表, 新 nid)。"""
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


def measure(place, mode="quantum", beta=0.004):
    e = SPUM(n=N, seed=SEED, beta=beta, mode="closure",
             place=place, cut_rule="random")
    for _ in range(BURN):
        e.step()
    e.mode = mode

    hist = defaultdict(list)       # 轨道 -> [(步, 尺寸, 成员集)]
    snap = {}                      # 步 -> {轨道: 成员集}
    prev, nid = [], 0
    sm = []
    for f in range(STEPS):
        e.step()
        parts = e.components()
        m, nid = match(prev, parts, nid)
        for g, cid in m:
            hist[cid].append((f, len(g), frozenset(g)))
        prev = [(g, cid) for g, cid in m]
        if f % LAG == 0:
            snap[f] = {cid: g for g, cid in m}
            sm.append(seams(e))

    # 每条轨道在 lag 前后都在，就算一次
    jac, dsz = [], []
    for cid, h in hist.items():
        by = {t: (s, mem) for t, s, mem in h}
        for t in list(by):
            if t + LAG in by:
                s1, m1 = by[t]
                s2, m2 = by[t + LAG]
                jac.append(len(m1 & m2) / len(m1 | m2))
                dsz.append(abs(s2 - s1))
    jac.sort()
    dsz.sort()
    sizes = sorted(len(g) for g, _ in prev)

    def q(v, p):
        return v[min(len(v) - 1, int(p * len(v)))] if v else float("nan")

    print(f"  {place:<9} 块 {len(snap[0]) if snap.get(0) else '-'}→{len(prev)}"
          f"  接缝 {sm[0]}→{sm[-1]}"
          f"  轨道总数 {nid}"
          f"  Jaccard@{LAG} 中位 {q(jac, 0.5):.2f}"
          f" [{q(jac, 0.25):.2f}~{q(jac, 0.75):.2f}]"
          f"  同 lag 尺寸变化 {q(dsz, 0.5)}"
          f"  p50 {sizes[len(sizes) // 2] if sizes else '-'}"
          f" p90 {sizes[int(0.9 * len(sizes))] if sizes else '-'}")
    print(f"            尺寸分布 {sorted(Counter(sizes).items())[:12]}")
    return {"place": place, "jac_med": q(jac, 0.5), "tracks": nid,
            "dsz_med": q(dsz, 0.5), "seams": sm, "blocks": len(prev)}


if __name__ == "__main__":
    print("=" * 92)
    print(f"尺寸稳 vs 成员稳（N={N}, {STEPS} 步, lag={LAG}）")
    print("=" * 92)
    out = {}
    for place in ("local", "random", "weakest", "tightest"):
        out[place] = measure(place)
    out["closure"] = measure("random", mode="closure")
    json.dump(out, open("turnover_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nturnover_report.json 已写")