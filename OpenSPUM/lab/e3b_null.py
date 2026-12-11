# -*- coding: utf-8 -*-
"""E3b 零模型对照：slide 长出的结构，是不是随机图也能长出来的。

E3 已观测：slide 稳态均度 3.60、度方差 6.0、三角 383、聚类 0.374。
要判它非平凡，必须与两个零模型对照：

    ER       G(n,m)：n=400, m=719 随机连边
    config   配置模型：保留 slide 图的度序列，随机重连（stub matching）

为什么必须用配置模型：
    度异质性本身会抬高聚类系数。只有赢了“同度序列”的配置模型，
    才能说明局部聚集是规则长出来的，而不是度分布的副作用。

判据：
    cc_slide / cc_config > 1.5  → 存在超出度序列的局部聚集（非平凡）
    否则                        → 聚类只是度分布的投影（artifact）
"""

import json
import random

from graph import Graph
from observe import blocks, bridges, seams, skeleton_bridges, triangles
from verdict import ARTIFACT, ESTABLISHED, row, table
from e2d_slide import base_graph, slide
from e3_emergence import clustering

N0 = 400
STEPS = 20000
SEED = 20261208


def er_graph(n, m, rng):
    g = Graph(n)
    while g.edge_count() < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b and b not in g.adj[a]:
            g.add(a, b)
    return g


def config_model(deg_seq, rng, tries=200):
    """保留度序列的随机重连（stub matching）。"""
    stubs_base = []
    for v, d in enumerate(deg_seq):
        stubs_base.extend([v] * d)
    for _ in range(tries):
        stubs = stubs_base[:]
        rng.shuffle(stubs)
        g = Graph(len(deg_seq))
        ok = True
        for i in range(0, len(stubs) - 1, 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b or b in g.adj[a]:
                ok = False
                break
            g.add(a, b)
        if ok and g.edge_count() == len(stubs) // 2:
            return g
    return None


def profile(g, name):
    degs = [g.degree(v) for v in range(g.n)]
    mean = sum(degs) / len(degs)
    var = sum((d - mean) ** 2 for d in degs) / len(degs)
    return {"model": name, "mean_deg": round(mean, 3),
            "var_deg": round(var, 3),
            "triangles": len(triangles(g)),
            "cc": round(clustering(g), 4),
            "blocks": len(blocks(g)),
            "skel": len(skeleton_bridges(g)),
            "seams": len(seams(g))}


def main():
    print("=" * 92)
    print("E3b 零模型对照：slide 稳态 vs ER 随机图 vs 同度序列配置模型")
    print("=" * 92)

    # 初始图（未跑 slide，用于判断 42× 是 base 自带的还是 slide 长出来的）
    g0 = base_graph()

    # slide 稳态
    g = base_graph()
    rng = random.Random(SEED + 9)
    for _ in range(STEPS):
        slide(g, rng, set(bridges(g)))
    degs = [g.degree(v) for v in range(g.n)]
    m = g.edge_count()

    # 零模型
    rng2 = random.Random(SEED + 10)
    er = er_graph(g.n, m, rng2)
    cfg = config_model(degs, random.Random(SEED + 11))

    models = [profile(g0, "base"), profile(g, "slide"),
              profile(er, "ER"), profile(cfg, "config")]

    print(f"  {'模型':<8}{'均度':>7}{'方差':>7}{'三角':>6}{'聚类':>8}"
          f"{'块':>5}{'骨架桥':>6}{'接缝':>6}")
    for p in models:
        print(f"  {p['model']:<8}{p['mean_deg']:>7.2f}{p['var_deg']:>7.2f}"
              f"{p['triangles']:>6}{p['cc']:>8.4f}{p['blocks']:>5}"
              f"{p['skel']:>6}{p['seams']:>6}")

    cc_s = models[1]["cc"]
    cc_c = models[3]["cc"]
    ratio = cc_s / cc_c if cc_c else float("inf")
    cc_b = models[0]["cc"]
    var_s = models[1]["var_deg"]
    var_c = models[3]["var_deg"]
    tri_s = models[1]["triangles"]
    tri_c = models[3]["triangles"]

    nontrivial = ratio > 1.5
    verdict = ESTABLISHED if nontrivial else ARTIFACT
    note = (f"聚类超出同度序列 {ratio:.1f}×（base {cc_b} → slide {cc_s}）；"
            "高聚类由 base 自带，slide 净贡献见 note" if nontrivial
            else f"聚类仅为同度序列的 {ratio:.1f}×：度分布投影")

    rows = [
        row("base → slide 聚类", f"{cc_b} → {cc_s}",
            "ok", "slide 的净贡献"),
        row("聚类 vs config", f"{cc_s} / {cc_c} = {ratio:.2f}×",
            "ok" if nontrivial else "projection"),
        row("三角 vs config", f"{tri_s} / {tri_c}", "ok"),
        row("度方差 vs config", f"{var_s} / {var_c}", "ok"),
        row("零模型判决", f"{ratio:.2f}×", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"models": models, "cc_ratio": ratio,
               "verdict": verdict, "note": note},
              open("e3b_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e3b_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
