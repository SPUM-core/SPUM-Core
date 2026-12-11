# -*- coding: utf-8 -*-
"""E19 不切断，只标定：把同一张表投影成三层

E18 的错：两臂都动了表。
  拒绝式 —— 改变历史，少长出来的关系永远没有了；
  删裸边 —— 真的删掉关系。
两者都是在改对象，不是在做投影。

作者的口径：关系还在那里，没有被切断。可区分性不是靠删除得到的，
是靠一个判据把关系**标定**到不同的层上。

所以本脚本一条边都不删。同一张表（closure 基底 960 条关系），按
"这条边被几个三角共用"标成三层：

    0 面  → 背景层：关系在，但不落在任何面上
    1–2 面 → 面层：关系落在面上，这一层才有"开口 / 内外 / 闭合"
    ≥3 面 → 矛盾层：一条边被三个以上面共用，几何上挤不下

面层不是"表的一部分"，是从表**投影**出来的结构：
  取面层的边，再把三条边全在面层里的三角取出来，重新算面数。
  —— 一条边在完整表里是 2 面，若其中一个三角带了矛盾层的边，它在面层里就只剩 1 面，
     自动成为面层的边界。这不是被切断，是它在这一层投影里只到这儿。

然后看：面层自己成不成流形、有多少块、多少闭合、账多少、还有多少掐点。
"""

import json
from collections import Counter, defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


class G:
    def __init__(self, n, edges):
        self.n = n
        self.adj = [set() for _ in range(n)]
        for a, b in edges:
            self.adj[a].add(b)
            self.adj[b].add(a)


def edge_faces(g):
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def boundary_loops(g, verts, tris):
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    vs = set(verts)
    bed = {(a, b) for (a, b), k in inc.items() if k == 1 and a in vs and b in vs}
    if not bed:
        return [], True, None
    deg = Counter()
    nb = defaultdict(list)
    for a, b in bed:
        deg[a] += 1
        deg[b] += 1
        nb[a].append(b)
        nb[b].append(a)
    bad = [v for v, k in deg.items() if k != 2]
    if bad:
        return [], False, f"{len(bad)} 个边界点度≠2"
    seen, loops = set(), []
    for e0 in list(bed):
        if e0 in seen:
            continue
        a, b = e0
        seen.add(e0)
        ln = 1
        prev, cur = a, b
        while True:
            nxt = [x for x in nb[cur] if x != prev]
            if len(nxt) != 1:
                break
            nxt = nxt[0]
            e = (min(cur, nxt), max(cur, nxt))
            if e in seen:
                break
            seen.add(e)
            ln += 1
            prev, cur = cur, nxt
            if cur == a:
                loops.append(ln)
                break
    return loops, True, None


def audit_surface(g2, verts, tris):
    vs = set(verts)
    es = [(a, b) for a in vs for b in g2.adj[a] if a < b and b in vs]
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    over = sum(1 for k in inc.values() if k >= 3)
    bare = sum(1 for (a, b) in es if inc.get((a, b), 0) == 0)
    V, E, F = len(vs), len(es), len(tris)
    net = E - (3 * V - 6) if V >= 3 else None
    rec = {"V": V, "E": E, "F": F, "chi": V - E + F, "over3": over,
           "bare": bare, "net": net, "kind": None, "loops": [], "bill": None}
    if not tris:
        rec["kind"] = "无面"
        return rec
    if over or bare:
        rec["kind"] = f"非流形（超面 {over}｜裸边 {bare}）"
        return rec
    loops, ok, why = boundary_loops(g2, verts, tris)
    if not ok:
        rec["kind"] = f"掐点：{why}"
        return rec
    if not loops:
        rec["kind"] = "闭合"
        rec["bill"] = 0
        return rec
    rec["kind"] = "带开口"
    rec["loops"] = loops
    rec["bill"] = sum(b - 3 for b in loops)
    if net is not None and -rec["bill"] != net:
        rec["kind"] += "｜口径不一致"
        rec["mismatch"] = (-rec["bill"], net)
    return rec


def fan_bound():
    """一条边周围最多能站几个球？

    两个球 a、b 已相触（距离 ℓ）。第三个球要同时触到 a 和 b，
    球心必须落在"到 a、b 距离都是 ℓ"的圆上：该圆半径 R = √3/2 · ℓ。
    这一圈上能放几个且彼此不碰？相邻弦长 = 2R sin(π/n) ≥ ℓ
      ⇒ sin(π/n) ≥ 1/√3 = 0.5774 ⇒ π/n ≥ 0.6155 ⇒ n ≤ 5.10
    ⇒ **最多 5 个**。第 6 个的弦长只有 0.866ℓ < ℓ，会互相压进去。
    """
    import math
    R = math.sqrt(3) / 2
    best = 0
    for n in range(3, 9):
        chord = 2 * R * math.sin(math.pi / n)
        ok = chord >= 1.0 - 1e-12
        if ok:
            best = n
        print(f"    n={n}：相邻弦长 {chord:.4f}ℓ  {'≥ ℓ 可放' if ok else '< ℓ 会互碰，不行'}")
    print(f"    ⇒ 一条边的面扇上限 = **{best}**")


def run(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    inc = edge_faces(g)
    all_e = g.edges()
    bg = [(a, b) for (a, b) in all_e if inc.get((a, b), 0) == 0]
    surf = [(a, b) for (a, b) in all_e if 1 <= inc.get((a, b), 0) <= 2]
    con = [(a, b) for (a, b) in all_e if inc.get((a, b), 0) >= 3]
    print(f"\n  [{mode}] 表未改动：{len(all_e)} 条关系全部保留")
    hist = Counter(inc.get(e, 0) for e in all_e)
    print(f"    面数分布 {dict(sorted(hist.items()))}"
          f"｜最大面扇 {max(hist) if hist else 0}")
    print(f"    背景层 0 面 {len(bg)}｜面层 1–2 面 {len(surf)}"
          f"｜超面层 ≥3 面 {len(con)}")

    # 面层投影：只取面层的边，三角自动只剩三条边都在面层里的那些
    g2 = G(g.n, surf)
    tris2 = triangles(g2)
    comps = components(g2)
    kinds = Counter()
    bills = []
    closed = 0
    for c in comps:
        cs = set(c)
        ct = [t for t in tris2 if all(x in cs for x in t)]
        r = audit_surface(g2, c, ct)
        kinds[r["kind"].split("：")[0]] += 1
        if r["kind"] == "闭合":
            closed += 1
        if r["bill"] is not None:
            bills.append(r["bill"])
    # 面层里有面的分量数
    with_faces = sum(1 for c in comps
                     if any(all(x in set(c) for x in t) for t in tris2))
    print(f"    面层投影：{len(surf)} 条边、{len(tris2)} 个三角、"
          f"{len(comps)} 个分量（其中有面的 {with_faces} 个）")
    for k, v in kinds.most_common():
        print(f"      {k:<20}{v:>4}")
    print(f"    闭合 {closed}｜账合计 {sum(bills):+d}"
          f"｜单块账 最大 {max(bills) if bills else 0:+d}")
    V_s = len({v for a, b in surf for v in (a, b)})
    E_s = len(surf)
    print(f"    面层净约束 E−(3V−6)：{E_s}−({3 * V_s}−6) = "
          f"{E_s - (3 * V_s - 6):+d}（负=柔性=还有自由距离）")
    return {"mode": mode, "E_all": len(all_e), "bg": len(bg),
            "surf": len(surf), "con": len(con), "F2": len(tris2),
            "comps": len(comps), "with_faces": with_faces,
            "closed": closed, "bill": sum(bills), "kinds": dict(kinds),
            "net_surface": E_s - (3 * V_s - 6)}


def main():
    print("=" * 78)
    print("E19 不切断，只标定：同一张表投影成三层")
    print("=" * 78)
    print("\n  先算几何：一条边周围最多几个面")
    fan_bound()
    rows = [run(m) for m in ("closure", "cut", "quantum")]
    json.dump(rows, open("e19_layers.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  读法：关系一条没少。面层是投影，不是删剩下的。")
    print("  背景层就是那些在表里、但不在任何面上的关系 —— 它不参与构成开口。")
    print("  e19_layers.json 已写")


if __name__ == "__main__":
    main()