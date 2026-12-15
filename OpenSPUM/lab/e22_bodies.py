# -*- coding: utf-8 -*-
"""E22 体连成片了吗：K4 的"体团"分析 + 盖面生长撞到哪堵墙

E21 诊断：cut 缺体、quantum 超体、closure 体散。
本脚本把"散"量出来，并把"长大"逼到极限，看它在哪儿停。

A 体团：把 K4 按"共享一个面"连起来，看 closure 的 66 个体是 66 个孤岛
  还是连成了片。每个体团算 V/E/F/T、边界壳闭不闭、χ₃ = V−E+F−T。
  —— 3-ball 的 χ₃ 必须是 1。这是"连成实体"的硬指标。

B 盖面生长到顶：在真实基底上，从种子 K4 起，每次用一个**自由节点**
  盖一个边界面，一直盖到自由节点用尽。看它长多大、每步合不合法。
  —— 顺带逼出一个躲不掉的事实：n 固定，就是最后一个容器。
"""

import json
from collections import Counter, defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


def build(mode="closure", steps=7000):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(steps):
        g.step()
    return g


def enum_k4(g):
    k4 = set()
    for a in range(g.n):
        for b in g.adj[a]:
            if a < b:
                for c in (g.adj[a] & g.adj[b]):
                    if b < c:
                        for d in (g.adj[a] & g.adj[b] & g.adj[c]):
                            if c < d:
                                k4.add((a, b, c, d))
    return sorted(k4)


def face_of(body):
    v = sorted(body)
    return [tuple(sorted((v[i], v[j], v[k])))
            for i in range(4) for j in range(i + 1, 4) for k in range(j + 1, 4)]


def body_components(k4s):
    """K4 按共享面连成分量。"""
    face_owner = defaultdict(list)
    for i, b in enumerate(k4s):
        for f in face_of(b):
            face_owner[f].append(i)
    par = list(range(len(k4s)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def uni(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            par[rx] = ry

    for f, owners in face_owner.items():
        for i in range(1, len(owners)):
            uni(owners[0], owners[i])
    groups = defaultdict(list)
    for i in range(len(k4s)):
        groups[find(i)].append(i)
    return list(groups.values()), face_owner


def audit_group(g, k4s, idxs):
    bodies = [k4s[i] for i in idxs]
    vs = set()
    for b in bodies:
        vs |= set(b)
    es = [(a, b) for a in vs for b in g.adj[a] if a < b and b in vs]
    tris = set()
    for t in triangles(g):
        if all(x in vs for x in t):
            tris.add(t)
    cnt = Counter()
    for b in bodies:
        for f in face_of(b):
            cnt[f] += 1
    boundary = [f for f in tris if cnt.get(f, 0) == 1]
    interior = [f for f in tris if cnt.get(f, 0) == 2]
    over = [f for f in tris if cnt.get(f, 0) >= 3]
    # 边界壳
    inc = Counter()
    for t in boundary:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    closed = bool(boundary) and all(k == 2 for k in inc.values())
    V, E, F, T = len(vs), len(es), len(tris), len(bodies)
    return {"V": V, "E": E, "F": F, "T": T, "chi3": V - E + F - T,
            "boundary_F": len(boundary), "interior_F": len(interior),
            "over_F": len(over), "shell_closed": closed,
            "boundary_edges": len(inc),
            "shell_chi2": (len(vs) - len(inc) + len(boundary)) if boundary else None}


def part_a(g):
    k4s = enum_k4(g)
    groups, face_owner = body_components(k4s)
    print(f"\n  体（K4）{len(k4s)} 个 → 按共享面连成 {len(groups)} 个体团")
    sizes = sorted((len(x) for x in groups), reverse=True)
    print(f"  体团大小分布 {dict(Counter(sizes))}")
    rows = []
    for idxs in sorted(groups, key=len, reverse=True)[:8]:
        r = audit_group(g, k4s, idxs)
        rows.append(r)
        print(f"    T={r['T']:<3} V={r['V']:<3} E={r['E']:<3} F={r['F']:<3}"
              f" χ₃={r['chi3']:+d}｜边界 {r['boundary_F']} 内部 {r['interior_F']}"
              f" 越界 {r['over_F']}｜壳{'闭合' if r['shell_closed'] else '不闭合'}")
    multi = [x for x in groups if len(x) > 1]
    print(f"  → 连成片的体团 {len(multi)} 个，最大 {sizes[0]} 个体"
          f"｜孤立单个体团 {len(groups) - len(multi)} 个")
    return {"k4": len(k4s), "groups": len(groups), "sizes": sizes[:10],
            "multi": len(multi)}


def part_b(g):
    """在真实基底上用自由节点盖面生长，盖到用尽为止。"""
    adj = [set(x) for x in g.adj]
    free = [v for v in range(g.n) if not adj[v]]
    k4s = enum_k4(g)
    face_owner = Counter()
    for b in k4s:
        for f in face_of(b):
            face_owner[f] += 1
    all_tris = triangles(g)

    def bodies_all():
        out = set()
        for a in range(g.n):
            for b in adj[a]:
                if a < b:
                    for c in (adj[a] & adj[b]):
                        if b < c:
                            for d in (adj[a] & adj[b] & adj[c]):
                                if c < d:
                                    out.add((a, b, c, d))
        return out

    def tris_all():
        out = set()
        for a in range(g.n):
            for b in adj[a]:
                if a < b:
                    for c in (adj[a] & adj[b]):
                        if b < c:
                            out.add((a, b, c))
        return out

    # 找种子：孤立 K4（4 个面各只属 1 体）
    seed = None
    for b in k4s:
        if all(face_owner[f] == 1 for f in face_of(b)):
            seed = b
            break
    if seed is None:
        print("  没有孤立 K4 做种子")
        return None
    print(f"\n  种子 K4 {seed}（4 个面各只属 1 体，孤立）")
    print(f"  自由节点 {len(free)} 个｜n=500 是写死的")

    rows = []
    fi = 0
    for step in range(len(free) + 1):
        tris = tris_all()
        bodies = bodies_all()
        cnt = Counter()
        for b in bodies:
            for f in face_of(b):
                cnt[f] += 1
        boundary = [t for t in tris if cnt.get(t, 0) == 1]
        interior = [t for t in tris if cnt.get(t, 0) == 2]
        over = [t for t in tris if cnt.get(t, 0) >= 3]
        inc = Counter()
        for t in boundary:
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                inc[(min(a, b), max(a, b))] += 1
        closed = bool(boundary) and all(k == 2 for k in inc.values())
        V = sum(1 for v in range(g.n) if adj[v])
        E = sum(len(adj[v]) for v in range(g.n)) // 2
        rows.append({"step": step, "V": V, "E": E, "tri": len(tris),
                     "bodies": len(bodies), "boundary": len(boundary),
                     "interior": len(interior), "over": len(over),
                     "chi2": (len({x for t in boundary for x in t})
                              - len(inc) + len(boundary)) if boundary else None,
                     "chi3": V - E + len(tris) - len(bodies),
                     "closed": closed})
        if step % 10 == 0 or step == len(free):
            r = rows[-1]
            print(f"    步{r['step']:>3} V={r['V']} E={r['E']} 三角={r['tri']}"
                  f" 体={r['bodies']} 边界={r['boundary']} 内部={r['interior']}"
                  f" 越界={r['over']} χ₃={r['chi3']:+d}"
                  f" 壳{'闭合' if r['closed'] else '不闭合'}")
        if not boundary or fi >= len(free):
            break
        f = boundary[len(boundary) // 2]
        v = free[fi]
        fi += 1
        for x in f:
            adj[v].add(x)
            adj[x].add(v)
    print(f"\n  → 长了 {fi} 步后停住：自由节点用尽（{len(free)} 个用掉 {fi} 个）")
    print(f"  → 越界面（属于 ≥3 体的三角）{rows[-1]['over']} 个"
          f"｜壳{'始终闭合' if all(r['closed'] for r in rows[1:]) else '曾破'}")
    return rows


def main():
    print("=" * 74)
    print("E22 体连成片了吗；长大撞在哪堵墙")
    print("=" * 74)
    g = build()
    a = part_a(g)
    b = part_b(g)
    json.dump({"a": a, "b": b}, open("e22_bodies.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e22_bodies.json 已写")


if __name__ == "__main__":
    main()
# E39 重新定位：本脚本的体团和 χ3 依赖 K4→3-cell 的解释约定；
# 盖面段是显式构造，不作为既有 L0 动力学发生"填充"的证据。边界/空腔以 ∂2 读。
