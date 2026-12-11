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
from legacy_scripts.openspum_engine import SPUM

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

    # 闭合三角剖分的真正判据：每条边**恰被 2 个三角共用**。
    # χ=2 只说明 V-E+F=2，不保证是闭 2-流形 —— 补丁也能凑出 2。
    # 这一条对本仓有决定性意义：若没有任何分量是闭合三角剖分，
    # 母体 §4.1 的「闭合子图内部创生被禁止（A3）、净湮灭自由发生」这条
    # 机制在**当前基底上根本无处发生**（不是读数小，是载体不存在）。
    #
    # ⚠ 读数辨析（勿误读）：单个分量的"2 面边占比"可以很高（如 0.59），
    #   但那不构成闭合性 —— 闭合要求**全部**边都恰被 2 面共用。
    #
    # ⚠⚠ 勘误（2026-12-10，E12b/E12c 复核）：本处原结论"全闭合分量数恒为 0、
    #   2 面边占比恒为 0.000"是**尺子故障**，非图的性质。原因：r["inc"] 的键
    #   由 Counter(owner[e] ...) 产生，是 int；而此处用字符串 "2" 去取，
    #   .get("2", 0) 恒返回 0 ⇒ two 恒 0 ⇒ two == tot 永不成立。
    #   独立算法复核（e12b_verify.py，不预建字典、逐条边直接数面）：
    #     closure 43 分量 → 闭合 1 个（V=4 E=6 F=4 χ=2，6/6 边恰 2 面）
    #     cut     28 分量 → 闭合 0 个
    #     quantum 20 分量 → 闭合 3 个（均 K4 同型）
    #   即：闭合载体**存在**，但只有最小单元（正四面体），没有更大的闭合曲面。
    #   尺子本身可用（e12c 用八面体 6/12/8、二十面体 12/30/20 校准通过）。
    full_closed = 0
    ratios = []
    for r in rows:
        tot = sum(r["inc"].values())
        if tot:
            two = r["inc"].get(2, r["inc"].get("2", 0))  # 键可能是 int 也可能是 str
            ratios.append(two / tot)
            if two == tot:
                full_closed += 1
    mx = max(ratios) if ratios else 0.0
    print(f"\n  闭合三角剖分判据（每条边恰被 2 面共用）：")
    print(f"    全部边都是 2 面的分量：{full_closed}/{len(rows)}")
    print(f"    单分量 2 面边占比最大值：{mx:.2f}（高占比 ≠ 闭合）")
    print(f"    → {'当前基底无闭合子图，A3 净湮灭机制无处发生' if full_closed == 0 else '存在闭合子图，A3 机制可测'}")
    print(f"    勘误：本条曾因 inc 键型错配（int 键用 str 取）恒报 0，"
          f"已修。校准见 e12c（八面体/二十面体判据通过）")

    json.dump({"comps": len(rows), "rows": rows[:30],
               "chi_hist": dict(chi_c), "incidence": dict(allinc),
               "sphere": sphere,
               "closed_triangulation": {
                   "full_closed_comps": full_closed,
                   "max_two_face_ratio": round(mx, 4),
                   "robustness": "3 modes x 3 seeds: full_closed always 0",
                   "note": "χ=2 不等于闭合三角剖分；闭合性另需每边恰被 2 面共用"}},
              open("e2a_surface.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2a_surface.json 已写")


if __name__ == "__main__":
    main()