# -*- coding: utf-8 -*-
"""E14 闭合体的清单：为什么只到 K4

原理往下推一步。等距 + 不重叠 ⇒ 每条边一个长度 ⇒ 面是等边三角形。
闭合三角剖分上 Σ(6 − deg) = 12（离散 Gauss–Bonnet，χ=2）。

由此得一条纯算术的判决：
  若所有节点都是 3 度，则 6V − 3V = 3V = 12 ⇒ V = 4。
  ⇒ **全 3 度的闭合体唯一就是 K4（正四面体）。**

而 K4 正是唯一"只要求最低协调度"的闭合体：一个节点只需 3 个邻居，
且这 3 个邻居互邻。别的闭合体都要 4 度或 5 度节点：
  八面体 全 4 度（V=6）；二十面体 全 5 度（V=12）；
  三角双锥 2×3度 + 3×4度（V=5）。
它们都要求"多度节点的邻居精确成环"，是全局协调，不是局部条件。

本脚本量两件：
  D1 基底里 3 度节点中，邻居恰好两两互邻的比例 —— 这是"局部闭合"的自然发生率。
  D2 各闭合体的度序列，验证 Σ(6−deg)=12 与"全 3 度唯一是 K4"。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


def degs(g, verts=None):
    vs = range(g.n) if verts is None else verts
    return {v: len(g.adj[v]) for v in vs}


def d1():
    print("  D1 3 度节点：邻居是否恰好两两互邻（局部闭合的自然发生率）")
    out = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        dg = degs(g)
        tri_set = {frozenset(t) for t in triangles(g)}
        d3 = [v for v, k in dg.items() if k == 3]
        hit = 0
        for v in d3:
            nb = list(g.adj[v])
            # 三个邻居两两互邻 ⇔ 以 v 为顶的 3 个三角全在（三点团，不是两点）
            if sum(1 for t in [(v, nb[0], nb[1]), (v, nb[0], nb[2]),
                               (v, nb[1], nb[2])]
                   if frozenset(t) in tri_set) == 3:
                hit += 1
        ratio = hit / len(d3) if d3 else 0.0
        print(f"    [{mode}] 3 度节点 {len(d3)}/{g.n}"
              f"（{len(d3) / g.n:.1%}）｜邻居全互邻 {hit}｜占比 {ratio:.3%}")
        out.append({"mode": mode, "deg3": len(d3), "hit": hit, "ratio": ratio})
    return out


def d2():
    print("\n  D2 闭合体的度序列（Σ(6−deg) 必须 = 12）")
    cases = {
        "K4 正四面体": [3, 3, 3, 3],
        "三角双锥": [3, 3, 4, 4, 4],
        "正八面体": [4] * 6,
        "五角双锥": [5, 5, 4, 4, 4, 4, 4],
        "正二十面体": [5] * 12,
    }
    for name, ds in cases.items():
        s = sum(6 - d for d in ds)
        print(f"    {name:<10} V={len(ds):>2}  Σ(6−deg)={s:>3}"
              f"{'  ✓' if s == 12 else '  ✗'}")
    print("    全 3 度：3V = 12 ⇒ V=4，唯一 K4。所以 K4 是唯一"
          "「一个节点只要 3 个互邻邻居即可闭合」的闭合体。")


def main():
    print("=" * 74)
    print("E14 闭合体的清单：为什么只到 K4")
    print("=" * 74)
    r = d1()
    d2()
    json.dump(r, open("e14_deg3.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  读法：D1 的比例是'随手就能闭合'的概率；"
          "它小，说明 K4 不是靠生长攒出来的，是碰巧凑齐的。")


if __name__ == "__main__":
    main()