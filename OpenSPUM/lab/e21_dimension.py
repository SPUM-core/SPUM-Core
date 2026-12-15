# -*- coding: utf-8 -*-
"""E21 升维：判据从"边←面"换成"面←体"

E19–E20 的死结：面是导出物，删不掉。K4 六条边各已吃满 2 面，
所以任何加边式生长都破，闭合体长不大。

升维的算术：
    边 ← 面（2-单纯形），几何上限 5（已验，实测顶到 5）
    面 ← 体（3-单纯形 K4），几何上限 2

于是"这个三角还是不是边界"改问：**它属于几个体（K4）**。
    0 体 → 纯面片（薄壳，没有厚度）
    1 体 → 边界
    2 体 → 内部（被两侧的体夹住）
    ≥3 体 → 装不进三维（K6 及以上）

本脚本做两件事：
  A 装置现状：三个模式里有多少体（K4）、多少个 K5+、三角按"属于几体"怎么分、
    边界壳闭不闭
  B 盖面式生长：拿一个 K4，每次把一个新球盖在一个边界面上（连它的 3 个角），
    看关系一条不删的情况下，壳能不能一路长大、两本账还平不平
     —— 这正是"关系还在那里，没有被切断"的操作化
"""

import json
from collections import Counter, defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


# ---------- 单纯形枚举 ----------
def edge_common(g):
    cn = {}
    for a in range(g.n):
        for b in g.adj[a]:
            if a < b:
                cn[(a, b)] = g.adj[a] & g.adj[b]
    return cn


def enum_simplices(g):
    """返回 (K4 列表, K5 及以上列表)。K4 = 3-单纯形 = 体。"""
    cn = edge_common(g)
    k4 = set()
    for (a, b), C in cn.items():
        cl = sorted(C)
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                c, d = cl[i], cl[j]
                if d in g.adj[c]:
                    k4.add(tuple(sorted((a, b, c, d))))
    k4 = [set(t) for t in k4]
    big = []
    for body in k4:
        base = set(body)
        cand = None
        for v in base:
            cand = g.adj[v] if cand is None else (cand & g.adj[v])
        for e in cand - base:
            big.append(tuple(sorted(base | {e})))
    big = sorted(set(big))
    # 合并成极大团
    maxim = []
    for t in sorted(big, key=len, reverse=True):
        s = set(t)
        if not any(s <= set(m) for m in maxim):
            maxim.append(t)
    return k4, [set(m) for m in maxim]


def face_body_count(g, k4s):
    """每个三角属于几个体。"""
    cnt = Counter()
    for body in k4s:
        v = sorted(body)
        for i in range(4):
            for j in range(i + 1, 4):
                for k in range(j + 1, 4):
                    cnt[(v[i], v[j], v[k])] += 1
    return cnt


def shell_audit(tris, label):
    """把一组三角当壳，查它闭不闭：每条边在这组三角里恰 2 面 + 无边界环。"""
    if not tris:
        return {"F": 0, "kind": "空壳", "edge_hist": {}}
    inc = Counter()
    vs = set()
    for t in tris:
        vs |= set(t)
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    E = len(inc)
    hist = Counter(inc.values())
    bed = {e for e, k in inc.items() if k == 1}
    deg = Counter()
    nb = defaultdict(list)
    for a, b in bed:
        deg[a] += 1
        deg[b] += 1
        nb[a].append(b)
        nb[b].append(a)
    bad = [v for v, k in deg.items() if k != 2]
    loops = 0
    if bed and not bad:
        seen = set()
        for e0 in list(bed):
            if e0 in seen:
                continue
            a, b = e0
            seen.add(e0)
            prev, cur = a, b
            while True:
                nxt = [x for x in nb.get(cur, []) if x != prev]
                if len(nxt) != 1:
                    break
                nxt = nxt[0]
                e = (min(cur, nxt), max(cur, nxt))
                if e in seen:
                    break
                seen.add(e)
                prev, cur = cur, nxt
                if cur == a:
                    loops += 1
                    break
    closed = (not bed) and hist.get(2, 0) == len(inc)
    return {"V": len(vs), "E": E, "F": len(tris),
            "chi": len(vs) - E + len(tris), "edge_hist": dict(sorted(hist.items())),
            "boundary_edges": len(bed), "loops": loops,
            "kind": "闭合球面" if closed else (
                f"带 {loops} 个边界环" if not bad else f"边界点度≠2 的有 {len(bad)} 个")}


# ---------- A 装置现状 ----------
def part_a(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    allt = triangles(g)
    k4s, bigs = enum_simplices(g)
    fbc = face_body_count(g, k4s)
    print(f"\n{'=' * 68}\n  [{mode}] V={sum(1 for v in range(g.n) if g.adj[v])} "
          f"E={len(g.edges())} 三角={len(allt)}\n{'=' * 68}")
    print(f"  体（K4）{len(k4s)} 个｜K5+ {len(bigs)} 个"
          f"{'（' + ', '.join('K' + str(len(b)) for b in bigs) + '）' if bigs else ''}")
    by = Counter(fbc.get(norm(t), 0) for t in allt)
    print(f"  三角按'属于几个体'分：{dict(sorted(by.items()))}")
    for n, name in ((0, "0 体=薄壳"), (1, "1 体=边界"), (2, "2 体=内部")):
        tri = [t for t in allt if fbc.get(norm(t), 0) == n]
        if n >= 1:
            r = shell_audit(tri, name)
            print(f"    {name}：{len(tri)} 个三角 → 边上面数分布 {r['edge_hist']}"
                  f"｜{r['kind']}")
    tri1 = [t for t in allt if fbc.get(norm(t), 0) == 1]
    over = [t for t in allt if fbc.get(norm(t), 0) >= 3]
    print(f"    ≥3 体：{len(over)} 个三角（装不进三维的位置）")
    return {"mode": mode, "k4": len(k4s), "big": [len(b) for b in bigs],
            "face_by_bodies": dict(sorted(by.items()))}


def norm(t):
    return tuple(sorted(t))


# ---------- B 盖面式生长 ----------
def grow_by_covering(steps=12):
    """从 K4 起，每次一个新球盖在一个边界面上（连它的 3 个角）。
    关系一条不删 —— 被盖住的那个三角还在表里，只是它属于 2 个体，成了内部。
    """
    adj = defaultdict(set)

    def add(a, b):
        if a != b and b not in adj[a]:
            adj[a].add(b)
            adj[b].add(a)

    for i in range(4):
        for j in range(i + 1, 4):
            add(i, j)
    nxt = 4
    rows = []

    def triangles_now():
        nodes = list(adj)
        tris = set()
        for a in nodes:
            for b in adj[a]:
                if a < b:
                    for c in adj[a] & adj[b]:
                        if b < c:
                            tris.add((a, b, c))
        return sorted(tris)

    def bodies_now(tris):
        bodies = set()
        for a, b, c in tris:
            for d in (adj[a] & adj[b] & adj[c]):
                if d > c:
                    bodies.add((a, b, c, d))
        return sorted(bodies)

    for step in range(steps + 1):
        tris = triangles_now()
        bodies = bodies_now(tris)
        fbc = Counter()
        for body in bodies:
            for i in range(4):
                for j in range(i + 1, 4):
                    for k in range(j + 1, 4):
                        fbc[(body[i], body[j], body[k])] += 1
        boundary = [t for t in tris if fbc.get(t, 0) == 1]
        interior = [t for t in tris if fbc.get(t, 0) == 2]
        r = shell_audit(boundary, "boundary")
        E = sum(len(adj[v]) for v in adj) // 2
        V = sum(1 for v in adj if adj[v])
        rows.append({"step": step, "V": V, "E": E, "F_all": len(tris),
                     "bodies": len(bodies), "boundary_F": len(boundary),
                     "interior_F": len(interior), "chi_shell": r.get("chi"),
                     "shell": r["kind"], "edge_hist": r.get("edge_hist", {})})
        # 下一步：挑一个边界面盖住
        if not boundary:
            break
        f = boundary[len(boundary) // 2]
        new = nxt
        nxt += 1
        for x in f:
            add(new, x)
    return rows


def main():
    print("=" * 74)
    print("E21 升维判据：三角属于几个体（K4）")
    print("=" * 74)
    rows = [part_a(m) for m in ("closure", "cut", "quantum")]

    print(f"\n{'=' * 74}")
    print("B 盖面式生长：新球盖在旧面上，关系一条不删")
    print("=" * 74)
    print(f"  {'步':>3}{'V':>5}{'E':>5}{'三角':>6}{'体':>5}{'边界':>6}"
          f"{'内部':>6}{'χ':>5}  壳的判读")
    grow = grow_by_covering(12)
    for r in grow:
        print(f"  {r['step']:>3}{r['V']:>5}{r['E']:>5}{r['F_all']:>6}"
              f"{r['bodies']:>5}{r['boundary_F']:>6}{r['interior_F']:>6}"
              f"{r['chi_shell']:>5}  {r['shell']}")
    json.dump({"modes": rows, "growth": grow},
              open("e21_dimension.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e21_dimension.json 已写")


if __name__ == "__main__":
    main()
# E39 重新定位：K4 clique 是候选 3-cell 的组合判据，不是网络内部的填充读数。
# 本脚本的盖面过程是显式构造；边界/空腔以 ∂2 读，见实验报告-E39。
