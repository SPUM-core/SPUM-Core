# -*- coding: utf-8 -*-
"""E2a 岛是不是一块闭合曲面：χ = V - E + F

在加几何之前，先问一句：图里是不是已经藏着几何。
一张三角剖分闭曲面的判据是硬的，不需要任何参数：
    每条边恰被 2 个三角共用      → 闭 2-流形
    χ = V - E + F = 2            → 球面
    χ = 0                        → 环面
    χ < 0                        → 高亏格
另用组合 Gauss-Bonnet 交叉验算：Σ(6 - deg) = 6χ。
两条路算出的 χ 必须一致，否则是我代码错，不是图的性质。

若多数岛 χ≈2 且边被两面共用 → 几何在内部已经存在，缺的只是把岛摆进空间。
若有大量只被一面共用的边 → 岛是补丁不是闭合体，χ 无几何意义。
"""

import json
from collections import Counter, defaultdict

from observe import components, triangles
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 4000


def main():
    print("=" * 78)
    print("E2a 岛是不是闭合曲面")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN + STEPS):
        g.step()

    comps = [c for c in components(g) if len(c) > 2]
    fs = triangles(g)
    print(f"\n  节点 {g.n}，边 {len(g.edges())}，三角面 {len(fs)}，"
          f"3 点以上分量 {len(comps)}")

    # 每个分量的 V / E / F
    owner = defaultdict(int)
    for a, b, c in fs:
        for e in ((a, b), (a, c), (b, c)):
            owner[e] += 1

    rows = []
    for c in comps:
        es = [(x, y) for x in c for y in g.adj[x] if x < y]
        tri = sum(1 for t in fs if t[0] in c)
        V, E, F = len(c), len(es), tri
        chi = V - E + F
        gb = sum(6 - len(g.adj[x]) for x in c) / 6
        hist = Counter(owner[e] for e in es)
        rows.append({"V": V, "E": E, "F": F, "chi": chi, "gb": gb,
                     "inc": dict(sorted(hist.items()))})
    rows.sort(key=lambda r: -r["V"])

    print(f"\n  最大的十二个分量：")
    print(f"  {'V':>4}{'E':>5}{'F':>5}{'χ':>5}{'χ(GB)':>7}  边被1/2/3+面共用")
    for r in rows[:12]:
        inc = r["inc"]
        s = " ".join(f"{k}面:{inc.get(k, 0)}" for k in sorted(inc))
        print(f"  {r['V']:>4}{r['E']:>5}{r['F']:>5}{r['chi']:>5}{r['gb']:>7.1f}  {s}")

    chi_c = Counter(r["chi"] for r in rows[:])
    print(f"\n  χ 分布（全部 {len(rows)} 个分量）："
          f"{dict(sorted(chi_c.items()))}")
    bad = [r for r in rows if abs(r["chi"] - r["gb"]) > 0.51]
    print(f"  V-E+F 与 Σ(6-deg)/6 不一致的分量：{len(bad)}"
          f"（不一致说明是补丁或代码有问题）")

    # 边面共用率的全局统计
    allinc = Counter()
    for r in rows:
        for k, v in r["inc"].items():
            allinc[k] += v
    tot = sum(allinc.values())
    print(f"\n  全体分量内边共 {tot} 条，按被几个面共用：")
    for k in sorted(allinc):
        print(f"    被 {k} 个面共用：{allinc[k]:>5}（{100*allinc[k]/tot:.1f}%）")

    sphere = sum(1 for r in rows if r["chi"] == 2)
    print(f"\n  χ=2（球面）的分量：{sphere}/{len(rows)}")

    json.dump({"comps": len(rows), "rows": rows[:30],
               "chi_hist": dict(chi_c), "incidence": dict(allinc),
               "sphere": sphere},
              open("e2a_surface.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2a_surface.json 已写")


if __name__ == "__main__":
    main()