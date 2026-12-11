# -*- coding: utf-8 -*-
"""E17 开口账本：边界环 + 每个环的背景账 b−3

这是 E16 判据的落地。E16 说：净约束 E−(3V−6) 就是"有没有背景"。
现在把它拆到"开口"上，因为背景不是均匀铺在整块上的，是挂在边界上的。

一、数据结构（不引入任何坐标）

    开口 = 一个边界环 = 一串首尾相接的边，每条边只被 1 个三角共用。
    账   = b − 3，b 是环长。

为什么是 b−3：带边界 b 的三角面片满足 3F = 2E − b 与 V − E + F = χ，
联立得 E = 3V − b − 3χ，于是

    净约束 = E − (3V − 6) = 6 − 3χ − b

对"球面挖 k 个洞"（χ = 2 − k），上式化成 net = 3k − b = −Σ(b_i − 3)。
所以：

    每个环的账 = b_i − 3，整块净约束 = −Σ(b_i − 3)

读法：
    b_i > 3  账为正 ⇒ 这个开口欠关系 ⇒ 背景自由度
    b_i = 3  账为零 ⇒ 三角开口，恰好，不带背景
    b_i < 3  账为负 ⇒ 开口太短，缝合不上 ⇒ 矛盾

二、校验（这一步不能省）

  (1) 结构式 −Σ(b_i−3) 必须等于直接数出来的 E−(3V−6)。两者由不同路径算出，
      不等就说明我数错了 —— 这是外部校准，不是自证。
  (2) 用已知形状校准：闭合四面体（b=0）、缺一面的四面体（b=3）、
      六扇三角面片（b=6）→ 账应为 0 / 0 / 3。
  (3) 非流形（有边被 ≥3 个三角共用）不硬算账，标"不可判"并记过约束量。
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


def incidences(g, tris):
    """每条边被几个三角共用。"""
    inc = defaultdict(int)
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def boundary_loops(g, verts, tris):
    """把 1 面的边串成环。返回 (环长列表, 是否可判, 原因)。"""
    inc = incidences(g, tris)
    vs = set(verts)
    bed = {(a, b) for (a, b), k in inc.items() if k == 1 and a in vs and b in vs}
    if not bed:
        return [], True, None
    deg = Counter()
    for a, b in bed:
        deg[a] += 1
        deg[b] += 1
    bad = [v for v, k in deg.items() if k != 2]
    if bad:
        return [], False, f"边界点度不均（{len(bad)} 个点度≠2，如 {bad[:3]}）"
    # 每个边界点恰 2 条边 ⇒ 沿环走
    nb = defaultdict(list)
    for a, b in bed:
        nb[a].append(b)
        nb[b].append(a)
    seen = set()
    loops = []
    for e0 in list(bed):
        if e0 in seen:
            continue
        a, b = e0
        seen.add(e0)
        ln = 1
        prev, cur = a, b
        closed = False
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
                closed = True
                break
        if closed:
            loops.append(ln)
    return loops, True, None


def audit_component(g, verts, tris):
    vs = set(verts)
    es = [(a, b) for a in vs for b in g.adj[a] if a < b and b in vs]
    inc = incidences(g, tris)
    over = [k for (a, b), k in inc.items() if k >= 3 and a in vs and b in vs]
    bare = [1 for (a, b) in es if inc.get((a, b), 0) == 0]
    V, E, F = len(vs), len(es), len(tris)
    # 净约束：V=2 时整体运动只有 5 个自由度，3V−6 不适用；V≥3 可用
    net = E - (3 * V - 6) if V >= 3 else None
    rec = {"V": V, "E": E, "F": F, "net": net, "over3": len(over),
           "bare": len(bare), "chi": V - E + F, "kind": None,
           "loops": [], "bill": None}
    if not tris:
        rec["kind"] = "无面（只是一条线或点）"
        return rec
    if over:
        rec["kind"] = "非流形（有边被≥3面共用）"
        return rec
    if bare:
        # 3F = 2E − b 只有在"每条边至少 1 个面"时才成立；裸边在就不算面片
        rec["kind"] = f"非面片（有 {len(bare)} 条 0 面边/裸边）"
        return rec
    loops, ok, why = boundary_loops(g, verts, tris)
    if not ok:
        rec["kind"] = f"开口不可判：{why}"
        return rec
    if not loops:
        rec["kind"] = "闭合"
        rec["bill"] = 0
        return rec
    rec["kind"] = "带开口"
    rec["loops"] = loops
    rec["bill"] = sum(b - 3 for b in loops)
    # 校验：结构式 −Σ(b−3) 应等于 net
    if net is not None and -rec["bill"] != net:
        rec["kind"] += "｜口径不一致"
        rec["mismatch"] = (-rec["bill"], net)
    return rec


def calibrate():
    print("  校准（已知形状，先证明尺子是好的）")
    cases = {}
    # 闭合四面体：账应为 0
    cases["闭合四面体 b=0"] = G(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    # K4 去掉一条棱：边界变成 4 边形，账应为 +1
    cases["K4 去一棱 b=4"] = G(4, [(0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
    # 六扇三角面片：b=6，账应为 +3
    es = [(0, i) for i in range(1, 7)] + [(i, i % 6 + 1) for i in range(1, 7)]
    cases["六扇面片 b=6"] = G(7, es)
    # 单个三角形：b=3，账应为 0
    cases["单三角 b=3"] = G(3, [(0, 1), (1, 2), (0, 2)])
    # 环带（两个边界环，各 6）：b=12，账应为 +6
    es = []
    for i in range(6):
        j = (i + 1) % 6
        es += [(i, j), (6 + i, 6 + j), (i, 6 + i), (j, 6 + i)]
    cases["环带 双环 b=6+6"] = G(12, es)
    out = {}
    for name, g in cases.items():
        tris = triangles(g)
        r = audit_component(g, range(g.n), tris)
        out[name] = r
        print(f"    {name:<20} V={r['V']} E={r['E']} F={r['F']} "
              f"χ={r['chi']} 开口={r['loops']} 账={r['bill']} "
              f"net={r['net']}  判定={r['kind']}")
    return out


def run_modes():
    print("\n  基底开口账本")
    out = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        kinds = Counter()
        bills = []
        rows = []
        for c in components(g):
            tris = [t for t in triangles(g) if all(x in set(c) for x in t)]
            r = audit_component(g, c, tris)
            kinds[r["kind"].split("｜")[0]] += 1
            if r["bill"]:
                bills.append(r["bill"])
            rows.append(r)
        rows.sort(key=lambda r: (r["kind"], -(r["bill"] or 0)))
        closed = kinds.get("闭合", 0)
        print(f"\n    [{mode}] 分量 {len(rows)} 个")
        for k, v in kinds.most_common():
            print(f"      {k:<26}{v:>4}")
        if bills:
            print(f"      带开口分量的账：合计 {sum(bills):+d}｜单块最大 {max(bills):+d}"
                  f"｜单块最小 {min(bills):+d}")
        # 列出闭合与带开口的前几个
        shown = 0
        for r in rows:
            if r["kind"].startswith("闭合") or r["kind"].startswith("带开口"):
                if shown < 5:
                    print(f"      · V={r['V']:<3} E={r['E']:<3} F={r['F']:<3} "
                          f"χ={r['chi']:<3} 开口={r['loops']} 账={r['bill']}  {r['kind']}")
                    shown += 1
        out.append({"mode": mode, "kinds": dict(kinds),
                    "bill_sum": sum(bills) if bills else 0,
                    "rows": [r for r in rows if r["bill"] is not None][:20]})
    return out


def main():
    print("=" * 76)
    print("E17 开口账本：边界环 + 每环的 b−3")
    print("=" * 76)
    cal = calibrate()
    res = run_modes()
    json.dump({"calib": cal, "runs": res},
              open("e17_openings.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e17_openings.json 已写")
    print("  口径：账>0 欠关系（背景）；账=0 三角开口（恰好）；账<0 缝不上（矛盾）。")


if __name__ == "__main__":
    main()