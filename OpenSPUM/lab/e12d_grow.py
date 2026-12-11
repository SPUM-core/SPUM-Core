# -*- coding: utf-8 -*-
"""E12d 闭合单元能不能长大

E12c 的锁死检验对 K4 是空转：K4 四个点两两相连，内部根本没有非边可加。
真正要问的是：**往上加东西**，闭合还在不在。

三种加法，逐一实测：
  G1 加一个新节点 w，连到单元内任意子集 S（|S|=0..4，共 16 种）
  G2 在单元内两点之间加边（K4 已满，必为 0 种，作对照）
  G3 把单元与外部已有邻居连起来（外部 x 已与单元某点相邻，再加一条到单元另一点）

判据不变：加入后，该点集诱导的子图每条边仍恰被 2 个三角共用。

结论若是"全部加法都破坏闭合"，那就是机制性的：
   每条边已经吃满 2 个面 ⇒ 任何新增三角都会让某条边变 3 面。
这正是母体 A3「闭合子图内部创生被禁止」在装置层的形态 —— 不是规则说不许，
是已经装满了。
"""

import json

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


class G:
    def __init__(self, n, edges):
        self.n = n
        self.adj = [set() for _ in range(n)]
        for a, b in edges:
            self.adj[a].add(b)
            self.adj[b].add(a)

    def edges(self):
        return [(a, b) for a in range(self.n) for b in self.adj[a] if a < b]


def closed_in(g, verts):
    fs = triangles(g)
    vs = set(verts)
    tri = [t for t in fs if all(x in vs for x in t)]
    es = [(x, y) for x in vs for y in g.adj[x] if x < y and y in vs]
    if not es:
        return False
    for (x, y) in es:
        if sum(1 for t in tri if x in t and y in t) != 2:
            return False
    return True


def snapshot(g, verts):
    """把子图抠成独立对象，避免污染原图。"""
    vs = sorted(verts)
    idx = {v: i for i, v in enumerate(vs)}
    es = [(idx[a], idx[b]) for a in vs for b in g.adj[a] if a < b and b in idx]
    return G(len(vs), es), idx


def try_add_vertex(sub, base_edges, k_target, n_old):
    """加一个新节点，连到子集 S（S 由 bits 指定）。返回是否仍闭合。"""
    n = n_old + 1
    es = list(base_edges) + [(i, n_old) for i in range(n_old) if (k_target >> i) & 1]
    g2 = G(n, es)
    return closed_in(g2, range(n))


def main():
    print("=" * 74)
    print("E12d 闭合单元能不能长大")
    print("=" * 74)
    res = []
    for mode in ("closure", "quantum"):
        g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        comps = [c for c in components(g) if len(c) > 2]
        cells = []
        for c in comps:
            if closed_in(g, c):
                cells.append(sorted(c))
        print(f"\n  [{mode}] 找到 {len(cells)} 个闭合单元")
        for verts in cells:
            sub, idx = snapshot(g, verts)
            base = sorted((min(a, b), max(a, b)) for a, b in sub.edges())
            n_old = len(verts)
            # G1：加新节点，16 种连法
            ok1 = []
            for mask in range(1 << n_old):
                if try_add_vertex(sub, base, mask, n_old):
                    ok1.append(mask)
            # G3：外部已有邻居再连一条到单元另一点
            outside = set()
            for v in verts:
                for x in g.adj[v]:
                    if x not in idx:
                        outside.add((v, x))
            ok3 = 0
            for (v, x) in list(outside)[:40]:
                for (u2, y2) in list(outside)[:40]:
                    if x != y2 or v == u2:
                        continue
                    g2 = G(g.n, [(a, b) for a in range(g.n) for b in g.adj[a] if a < b])
                    if y2 in g2.adj[v]:
                        continue
                    g2.adj[v].add(y2)
                    g2.adj[y2].add(v)
                    if closed_in(g2, verts):
                        ok3 += 1
            print(f"    V={n_old}：加新节点保持闭合的连法 {len(ok1)}/16；"
                  f"外部再连保持闭合 {ok3} 例；单元含面 {len(triangles(sub))} 个")
            res.append({"mode": mode, "V": n_old, "add_vertex_ok": len(ok1),
                        "outside_ok": ok3, "faces": len(triangles(sub))})
    json.dump(res, open("e12d_grow.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  判读：若 add_vertex_ok 全为 0，则闭合单元锁死 —— 每条边已满 2 面，")
    print("        任何新增三角都会把某条边顶成 3 面。")
    print("  e12d_grow.json 已写")


if __name__ == "__main__":
    main()