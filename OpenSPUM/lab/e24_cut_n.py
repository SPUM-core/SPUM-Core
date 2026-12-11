# -*- coding: utf-8 -*-
"""E24 n 在 cut 模式里到底算不算数

E23 的结论：拆掉 n，凡是"关系可创生"的模式都失控（爆或塌），
因为生出率 ∝ V、死亡 ∝ E，都是乘法项，局部容量又都是常数上界，产生不了饱和。

但 cut 模式的本体不一样：那里关系不创生 —— 只有截断，和断口上被迫接线。
断一条长一条，总数守恒，节点从不新生。所以按道理 n 在那里只是初始化参数。

验法最直接：同一个种子，换 n，看稳态结构变不变。
  n=200 / 500 / 1000，各跑 7000 步，比 E、分量数、闭合体数、边面数分布。
如果结构随 n 变，n 在承重；如果不变，n 是纯初始化。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


def audit(g):
    tris = triangles(g)
    es = g.edges()
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    hist = dict(sorted(Counter(inc.get(e, 0) for e in es).items()))
    # 闭合：每条边恰 2 面且分量无边界
    closed = 0
    for c in components(g):
        cs = set(c)
        ct = [t for t in tris if all(x in cs for x in t)]
        if not ct:
            continue
        c2 = Counter()
        for t in ct:
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                c2[(min(a, b), max(a, b))] += 1
        if all(k == 2 for k in c2.values()):
            closed += 1
    return {"V_used": sum(1 for v in range(g.n) if g.adj[v]),
            "E": len(es), "F": len(tris), "comps": len(components(g)),
            "face_hist": hist, "closed": closed}


def main():
    print("=" * 70)
    print("E24 cut 模式：n 到底算不算数")
    print("=" * 70)

    # 第一组：初始化跟着 n 走（原样），看结构怎么随 n 变
    print("\n  [一组] 原样初始化 init_edges = n//4 —— 初始关系数跟着 n 走")
    out = {}
    for n in (200, 500, 1000):
        g = SPUM(n=n, seed=20261208, beta=0.004, mode="cut")
        for _ in range(7000):
            g.step()
        a = audit(g)
        out[f"n={n}"] = a
        print(f"    n={n:<5} 用了 {a['V_used']:>4}/{n}｜E={a['E']:>4}"
              f" F={a['F']:>3} 分量={a['comps']:>3} 闭合={a['closed']}")

    # 第二组：初始关系数写死 125，只换 n
    print("\n  [二组] 初始关系数写死 125，只换 n —— n 是纯池子大小")
    out2 = {}
    for n in (200, 500, 1000):
        g = SPUM(n=n, seed=20261208, beta=0.004, mode="cut", init_edges=125)
        for _ in range(7000):
            g.step()
        a = audit(g)
        out2[f"n={n}"] = a
        print(f"    n={n:<5} 用了 {a['V_used']:>4}/{n}｜E={a['E']:>4}"
              f" F={a['F']:>3} 分量={a['comps']:>3} 闭合={a['closed']}"
              f" 面数分布 {a['face_hist']}")

    e2 = [out2[f"n={n}"]["E"] for n in (200, 500, 1000)]
    c2 = [out2[f"n={n}"]["closed"] for n in (200, 500, 1000)]
    print(f"\n  E = {e2}　闭合 = {c2}")
    same = len(set(e2)) == 1
    print(f"  → {'换 n 结果完全一样：n 在 cut 里不起作用' if same else '仍随 n 变'}")
    json.dump({"by_n": out, "fixed_init": out2},
              open("e24_cut_n.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("  e24_cut_n.json 已写")


if __name__ == "__main__":
    main()