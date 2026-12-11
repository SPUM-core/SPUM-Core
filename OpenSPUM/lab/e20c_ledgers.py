# -*- coding: utf-8 -*-
"""E20c 两本账：关系账和面账是两件事

E20b 的教训：V=24 E=66 F=23 的块，net=E−(3V−6)=0 账平，
但闭合成三角球面需要 F=2V−4=44，它只有 23。所以它不是闭合载体。

⇒ net=0 是"关系数刚好"，不是"面刚好"。两本账必须分开算：

    关系账  net  = E − (3V−6)     等静定：无冗余、无自由距离
    面账    fnet = F − (2V−4)     闭合三角剖分：面数刚好够把壳封起来

闭合三角面体两本账都平（E16 已证 E=3V−6 恒成立的那一支）。反过来不成立。
本脚本把两本账一起算，看三个模式里到底有几个东西两本都平。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


def edge_faces(g):
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def ledger(g, vs, tris):
    V = len(vs)
    es = [(a, b) for a in vs for b in g.adj[a] if a < b and b in vs]
    E, F = len(es), len(tris)
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    over = sum(1 for k in inc.values() if k >= 3)
    bare = sum(1 for e in es if inc.get(e, 0) == 0)
    return {"V": V, "E": E, "F": F,
            "net": E - (3 * V - 6) if V >= 3 else None,
            "fnet": F - (2 * V - 4) if V >= 3 else None,
            "over3": over, "bare": bare}


def run(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    allt = triangles(g)
    comps = components(g)
    print(f"\n{'=' * 68}\n  [{mode}] 分量 {len(comps)} 个\n{'=' * 68}")
    print(f"  {'V':>4}{'E':>5}{'F':>5}{'net':>7}{'fnet':>7}  判读")
    both_zero = closed = 0
    for c in comps:
        cs = set(c)
        tris = [t for t in allt if all(x in cs for x in t)]
        r = ledger(g, cs, tris)
        if r["V"] < 3:
            continue
        tag = ""
        if r["net"] == 0 and r["fnet"] == 0:
            both_zero += 1
            tag = "两本账都平"
            if r["over3"] == 0 and r["bare"] == 0:
                closed += 1
                tag = "★ 两本账都平 + 流形 = 闭合载体"
        elif r["net"] == 0:
            tag = f"关系账平、面账差 {r['fnet']:+d}（面不够封壳）"
        elif r["fnet"] == 0:
            tag = f"面账平、关系账差 {r['net']:+d}"
        if tag:
            print(f"  {r['V']:>4}{r['E']:>5}{r['F']:>5}{r['net']:>+7}"
                  f"{r['fnet']:>+7}  {tag}")
    print(f"  → 两本账都平 {both_zero} 个｜其中真闭合载体（流形）{closed} 个")
    return {"mode": mode, "comps": len(comps), "both_zero": both_zero,
            "closed": closed}


def main():
    print("=" * 74)
    print("E20c 两本账分开算：关系账 E−(3V−6)　面账 F−(2V−4)")
    print("=" * 74)
    rows = [run(m) for m in ("closure", "cut", "quantum")]
    json.dump(rows, open("e20c_ledgers.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  结论：net=0 只是关系数刚好，封不住壳。要闭合必须面账也平。")
    print("  e20c_ledgers.json 已写")


if __name__ == "__main__":
    main()