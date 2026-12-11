# -*- coding: utf-8 -*-
"""E20b 审计 E20 里那 3 个 net 恰好 0 的点双连通块

E20 报：closure 147 个点双块里，37 块 net≥0，
其中 3 块 net 恰好 0（覆盖 49 节点），最大一块 V=24 E=66。
3·24−6 = 66 —— 恰好等静定。

这一块要是闭合三角面体，那它就是第一个比 K4 大的"闭合载体"。
必须查：F 多少、χ 多少、每条边几个面、边界环几条、账多少。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

import sys
sys.setrecursionlimit(100000)


def edge_faces(g):
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def biconnected(g, nodes):
    nodes = set(nodes)
    idx, low, out = {}, {}, []
    stack = []
    timer = [0]

    def dfs(root):
        idx[root] = low[root] = timer[0]
        timer[0] += 1
        for w in g.adj[root]:
            if w not in nodes:
                continue
            e = (min(root, w), max(root, w))
            if w not in idx:
                stack.append(e)
                dfs(w)
                low[root] = min(low[root], low[w])
                if low[w] >= idx[root]:
                    blk = []
                    while True:
                        x = stack.pop()
                        blk.append(x)
                        if x == e:
                            break
                    if blk:
                        out.append(blk)
            elif idx[w] < idx[root]:
                stack.append(e)
                low[root] = min(low[root], idx[w])

    for v in nodes:
        if v not in idx:
            dfs(v)
            if stack:
                out.append(stack[:])
                stack.clear()
    return out


def audit(g2, vs, es, tris):
    V, E, F = len(vs), len(es), len(tris)
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    over = sum(1 for k in inc.values() if k >= 3)
    bare = sum(1 for e in es if inc.get(e, 0) == 0)
    hist = Counter(inc.get(e, 0) for e in es)
    out = {"V": V, "E": E, "F": F, "chi": V - E + F, "net": E - (3 * V - 6),
           "face_hist": dict(sorted(hist.items())), "over3": over, "bare": bare}
    # 边界环
    bed = {e for e, k in inc.items() if k == 1}
    deg = Counter()
    nb = {}
    for a, b in bed:
        deg[a] += 1
        deg[b] += 1
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    out["boundary_edges"] = len(bed)
    out["boundary_bad_deg"] = sum(1 for v, k in deg.items() if k != 2)
    loops = []
    if bed and out["boundary_bad_deg"] == 0:
        seen = set()
        for e0 in list(bed):
            if e0 in seen:
                continue
            a, b = e0
            seen.add(e0)
            ln, prev, cur = 1, a, b
            while True:
                nxt = [x for x in nb.get(cur, []) if x != prev]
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
    out["loops"] = loops
    out["bill"] = sum(b - 3 for b in loops) if loops else (0 if not bed else None)
    return out


def main():
    g = SPUM(n=500, seed=20261208, beta=0.004, mode="closure")
    for _ in range(7000):
        g.step()
    all_e = g.edges()
    comps = components(g)
    print("=" * 74)
    print("E20b 审计 net 恰好 0 的点双块：它们是不是闭合载体")
    print("=" * 74)

    allt = triangles(g)
    cands = []
    for c in comps:
        for blk in biconnected(g, c):
            vs = {v for e in blk for v in e}
            E = len(blk)
            net = E - (3 * len(vs) - 6) if len(vs) >= 3 else None
            if net == 0 and len(vs) >= 6:
                cands.append((vs, blk))

    print(f"\n  找到 {len(cands)} 个 V≥6 且 net 恰好 0 的点双块\n")
    out = []
    for vs, blk in sorted(cands, key=lambda x: -len(x[0])):
        tris = [t for t in allt if all(x in vs for x in t)]
        r = audit(None, vs, blk, tris)
        out.append(r)
        print(f"  V={r['V']}  E={r['E']}  F={r['F']}  χ={r['chi']}  net={r['net']:+d}")
        print(f"    面数分布 {r['face_hist']}｜超面边 {r['over3']}｜裸边 {r['bare']}")
        print(f"    边界边 {r['boundary_edges']}｜边界点度≠2 的 {r['boundary_bad_deg']}"
              f"｜边界环 {r['loops']}｜账 {r['bill']}")
        if r["over3"] == 0 and r["bare"] == 0 and not r["loops"]:
            print("    ★ 闭合三角面体 —— 第一个比 K4 大的闭合载体")
        elif r["over3"] == 0 and r["bare"] == 0:
            print("    2-流形带开口，账 = " + str(r["bill"]))
        else:
            print("    非流形，不是闭合载体")
        print()
    json.dump(out, open("e20b_iso_blocks.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("  e20b_iso_blocks.json 已写")


if __name__ == "__main__":
    main()