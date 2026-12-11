# -*- coding: utf-8 -*-
"""E12c 闭合单元：尺子校准 + 锁死检验

三件事：

  C1 尺子校准。用已知的三个三角剖分球面（K4 正四面体 / 八面体 / 二十面体）
     喂给同一套判据，必须全部判闭合且 χ=2。
     —— 若八面体、二十面体判不过，说明判据只认 K4，那 e12b 的"闭合"是假阳性。

  C2 锁死检验。对基底里真实出现的闭合单元，枚举所有可加的非边，
     逐条试加后重判闭合。若一条也加不上，则"闭合即锁死"成立：
     每条边已经吃满 2 个面，任何新增边都会使某条边变 3 面。

  C3 尺寸上限。基底里出现的闭合单元尺寸分布。若全是 4，则
     子基底的生长规则（attach 把新节点连到 v、u 及 v 的部分邻居）
     天生会造出"带弦"的结构，而闭合曲面要求无弦。
"""

import json
from collections import defaultdict

from observe import triangles


class G:
    """最小图对象，只为喂 observe.triangles。"""

    def __init__(self, n, edges):
        self.n = n
        self.adj = [set() for _ in range(n)]
        for a, b in edges:
            self.adj[a].add(b)
            self.adj[b].add(a)

    def edges(self):
        return [(a, b) for a in range(self.n) for b in self.adj[a] if a < b]


def is_closed(g, verts=None):
    """每条边恰被 2 个三角共用。verts 给定时只看该点集诱导的子图。"""
    fs = triangles(g)
    vs = set(range(g.n)) if verts is None else set(verts)
    tri = [t for t in fs if all(x in vs for x in t)]
    es = [(x, y) for x in vs for y in g.adj[x] if x < y and y in vs]
    if not es:
        return False, 0, 0
    bad = 0
    for (x, y) in es:
        n = sum(1 for t in tri if x in t and y in t)
        if n != 2:
            bad += 1
    V, E, F = len(vs), len(es), len(tri)
    return bad == 0, V - E + F, F


def k4():
    return G(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])


def octa():
    # K_{2,2,2}：三对互不相邻，异对全连
    parts = [(0, 1), (2, 3), (4, 5)]
    es = []
    for i in range(3):
        for j in range(i + 1, 3):
            for a in parts[i]:
                for b in parts[j]:
                    es.append((min(a, b), max(a, b)))
    return G(6, es)


def icosa():
    import math
    p = (1 + 5 ** 0.5) / 2
    vs = []
    for a in (-1, 1):
        for b in (-p, p):
            vs += [(0, a, b), (a, b, 0), (b, 0, a)]
    es = [(i, j) for i in range(12) for j in range(i + 1, 12)
          if abs(math.dist(vs[i], vs[j]) - 2) < 0.3]
    return G(12, es)


def calib():
    print("  C1 尺子校准（已知三角剖分球面）")
    print(f"    {'对象':<10}{'V':>4}{'E':>4}{'F':>4}{'χ':>4}  闭合")
    ok = True
    for name, g in (("K4 四面体", k4()), ("八面体", octa()), ("二十面体", icosa())):
        cl, chi, F = is_closed(g)
        E = len(g.edges())
        print(f"    {name:<10}{g.n:>4}{E:>4}{F:>4}{chi:>4}  {'是' if cl else '否'}")
        ok = ok and cl and chi == 2
    print(f"    → 判据{'可用（能认 >4 的闭合面）' if ok else '只认 K4，不可用于大尺寸'}")
    return ok


def lock_test(g, verts):
    """对闭合单元 verts，枚举所有可加的非边，看加进去还能不能保持闭合。"""
    vs = list(verts)
    es = {(min(a, b), max(a, b)) for a in vs for b in g.adj[a] if a < b and b in verts}
    cand = [(a, b) for i, a in enumerate(vs) for b in vs[i + 1:]
            if (min(a, b), max(a, b)) not in es]
    keep = []
    for (a, b) in cand:
        g.adj[a].add(b)
        g.adj[b].add(a)
        cl, _, _ = is_closed(g, verts)
        g.adj[a].discard(b)
        g.adj[b].discard(a)
        if cl:
            keep.append((a, b))
    return len(cand), keep


def main():
    print("=" * 72)
    print("E12c 闭合单元：尺子校准与锁死检验")
    print("=" * 72)
    good = calib()

    from observe import components
    from legacy_scripts.openspum_engine import SPUM

    print("\n  C2/C3 基底里的闭合单元")
    out = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        comps = [c for c in components(g) if len(c) > 2]
        cells = []
        for c in comps:
            cl, chi, F = is_closed(g, c)
            if cl:
                cells.append((len(c), sorted(c), chi, F))
        cells.sort()
        sizes = [c[0] for c in cells]
        print(f"\n    [{mode}] 闭合单元 {len(cells)} 个，尺寸分布 {sizes or '无'}")
        for size, verts, chi, F in cells[:5]:
            nc, keep = lock_test(g, verts)
            print(f"      V={size} χ={chi} F={F}：可加非边 {nc} 条，"
                  f"加后仍闭合 {len(keep)} 条"
                  + ("" if nc else "  → 无边可加（锁死）"))
        out.append({"mode": mode, "cells": len(cells), "sizes": sizes,
                    "lock": [{"V": size, "addable": nc,
                              "keeps_closed": len(keep)}
                             for size, verts, chi, F in cells
                             for nc, keep in [lock_test(g, verts)]]})

    json.dump({"ruler_ok": good, "runs": out},
              open("e12c_lock.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e12c_lock.json 已写")


if __name__ == "__main__":
    main()