# -*- coding: utf-8 -*-
"""E3 结构涌现观测：slide only 的 20000 步里，结构趋于什么。

E2f 已证：边集持续变化、不停机。但“在变”不等于“在长结构”。
本实验只看一件事：微观持续换手的同时，宏观统计量会不会稳定下来？

观测（每 1000 步）：
    度分布：均值 / 方差 / 最大 / 最小
    三角面数、面簇数
    聚类系数（平均）
    块数、骨架桥、接缝

判据：
    后期（10k–20k）各统计量变异系数 < 5% → 统计稳态
    若还叠加 E2f 的“状态全不同”       → 统计稳态 + 微观混沌
"""

import json
import random
from collections import Counter

from observe import (blocks, bridges, face_clusters, seams,
                     skeleton_bridges, triangles)
from verdict import ESTABLISHED, PARTIAL, row, table
from e2d_slide import base_graph, slide

STEPS = 20000
SAMPLE = 1000
SEED = 20261208


def clustering(g):
    tri = poss = 0
    for v in range(g.n):
        nb = list(g.adj[v])
        k = len(nb)
        if k < 2:
            continue
        poss += k * (k - 1) // 2
        for i in range(k):
            for j in range(i + 1, k):
                if nb[j] in g.adj[nb[i]]:
                    tri += 1
    return tri / poss if poss else 0.0


def stats(g):
    degs = [g.degree(v) for v in range(g.n)]
    mean = sum(degs) / len(degs)
    var = sum((d - mean) ** 2 for d in degs) / len(degs)
    return {"mean_deg": round(mean, 3), "var_deg": round(var, 3),
            "max_deg": max(degs), "min_deg": min(degs),
            "triangles": len(triangles(g)),
            "face_clusters": len(face_clusters(g)),
            "cc": round(clustering(g), 4),
            "blocks": len(blocks(g)),
            "skel_bridges": len(skeleton_bridges(g)),
            "seams": len(seams(g))}


def cv(values):
    m = sum(values) / len(values)
    if m == 0:
        return 0.0
    sd = (sum((x - m) ** 2 for x in values) / len(values)) ** 0.5
    return sd / m


def main():
    print("=" * 92)
    print("E3 结构涌现：slide only 20000 步，统计量是否趋于稳态")
    print("=" * 92)

    g = base_graph()
    rng = random.Random(SEED + 8)
    trace = []
    for f in range(1, STEPS + 1):
        slide(g, rng, set(bridges(g)))
        if f % SAMPLE == 0:
            trace.append({"step": f, **stats(g)})

    print(f"  {'步':>6}{'均度':>7}{'方差':>7}{'最大':>5}{'三角':>5}"
          f"{'面簇':>5}{'聚类':>8}{'块':>4}{'骨架桥':>6}{'接缝':>5}")
    for t in trace:
        print(f"  {t['step']:>6}{t['mean_deg']:>7.2f}{t['var_deg']:>7.2f}"
              f"{t['max_deg']:>5}{t['triangles']:>5}{t['face_clusters']:>5}"
              f"{t['cc']:>8.3f}{t['blocks']:>4}{t['skel_bridges']:>6}{t['seams']:>5}")

    # 后期窗口：后一半采样
    late = trace[len(trace) // 2:]
    keys = ["mean_deg", "var_deg", "triangles", "face_clusters", "cc",
            "blocks", "skel_bridges", "seams"]
    cvs = {k: cv([t[k] for t in late]) for k in keys}
    stable = all(v < 0.05 for v in cvs.values())

    degs = [g.degree(v) for v in range(g.n)]
    hist = Counter(degs)

    print("\n末期度分布：")
    for d in sorted(hist):
        print(f"   deg={d:<3}{'█' * hist[d]:<40}{hist[d]}")

    print("\n后期统计量变异系数（阈值 5%）：")
    for k in keys:
        print(f"   {k:<16}{cvs[k]:>7.2%}  {'ok' if cvs[k] < 0.05 else 'NO'}")

    verdict = ESTABLISHED if stable else PARTIAL
    note = ("统计稳态 + 微观混沌（E2f 已证状态全不同）" if stable
            else "统计量未稳定，结构仍在漂移")

    rows = [
        row("均度 / 方差", f"{trace[-1]['mean_deg']} / {trace[-1]['var_deg']}",
            "ok", "度分布是否收敛"),
        row("三角 / 面簇", f"{trace[-1]['triangles']} / {trace[-1]['face_clusters']}", "ok", ""),
        row("聚类系数", f"{trace[-1]['cc']}", "ok", ""),
        row("结构涌现", f"{'stable' if stable else 'drifts'}", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"trace": trace, "cvs": cvs, "stable": stable,
               "deg_hist": dict(hist), "verdict": verdict},
              open("e3_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e3_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
