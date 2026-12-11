# -*- coding: utf-8 -*-
"""
slide_run.py —— 生直接导致死：三角的滑动

前面所有模型里，"生"和"死"都是分开的两个机制（closure 生靠闭合、死靠 β；
witness 生靠附着、死靠剪枝）。用户的说法是同一个事件：新边一出现，
它就把某条旧边挤成冗余，那条旧边于是被截断。

规则（无参数、无容量、边数守恒）：
  1. 找一个开放二角 a—b—c（缺 a—c），补上 a—c；
  2. 三角成形，三条边互相可推，其中"冗余度"最高的一条被截断
     （冗余度 = 两端共同邻居数，越大越可由第三点代替）；
  3. 截断留下新的开放二角，下一步从那里继续。

看它会不会滑出中间带：接缝不归零、成员在换、但块不散。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 16000
LAGS = (50, 100, 250, 500, 1000, 2000, 4000)


def seams(e):
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def wedge(e, tries=40):
    """随机找一个开放二角：b 的两个邻居 a、c 互不相连。"""
    for _ in range(tries):
        b = e.rng.randrange(N)
        if len(e.adj[b]) < 2:
            continue
        ns = list(e.adj[b])
        a = ns[e.rng.randrange(len(ns))]
        c = ns[e.rng.randrange(len(ns))]
        if a == c or c in e.adj[a]:
            continue
        if not e._fits(a, c):
            continue
        return a, b, c
    return None


def slide_step(e, rule="redundant"):
    w = wedge(e)
    if w is None:
        e.stats["fail"] += 1
        return
    a, b, c = w
    if not e._add(a, c):
        e.stats["fail"] += 1
        return
    e.stats["new"] += 1

    tri = [(a, b), (b, c), (a, c)]
    if rule == "redundant":
        # 冗余度最高的一条被挤掉，但不动刚补上的那条
        pool = [p for p in tri if p != (a, c) and p != (c, a)]
        pool = pool or tri
        x, y = max(pool, key=lambda p: len(e.adj[p[0]] & e.adj[p[1]]))
    else:  # rule="oldest"：直接断原来那条桥 a—b
        x, y = a, b
    e._del(x, y)
    e.stats["cut"] += 1


def measure(name, rule, steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    blocks, sm, edges = [], [], []
    for f in range(steps):
        slide_step(e, rule)
        parts, used, m = e.components(), set(), []
        for g in parts:
            best, bov = None, 0
            for i, (pg, cid) in enumerate(prev):
                if i in used:
                    continue
                ov = len(g & pg)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
                m.append((g, prev[best][1]))
                used.add(best)
            else:
                m.append((g, nid))
                nid += 1
        for g, cid in m:
            hist[cid][f] = frozenset(g)
            born.setdefault(cid, f)
        prev = m
        if f % 500 == 0:
            blocks.append(len(parts))
            sm.append(seams(e))
            edges.append(len(e.edges()))

    curve = {}
    for lag in LAGS:
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        curve[lag] = js[len(js) // 2] if js else float("nan")

    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)
    sizes = sorted(len(g) for g, _ in prev)
    med = lambda v: v[len(v) // 2] if v else float("nan")

    print(f"\n  {name}")
    print(f"     块 {' '.join(map(str, blocks))}")
    print(f"     接缝 {' '.join(map(str, sm))}   关系 {' '.join(map(str, edges))}")
    print("     lag " + "  ".join(f"{l:>6}" for l in LAGS))
    print("     J   " + "  ".join(f"{curve[l]:>6.2f}" for l in LAGS))
    print(f"     寿命 中位 {med(lifes)} p90 {lifes[int(0.9 * len(lifes))]}"
          f" 最长 {lifes[-1]}  完整轨道 {len(clean)}"
          f" 活过3000步 {sum(1 for x in clean if x > 3000)}"
          f"  末态 p50 {med(sizes)} p90 {sizes[int(0.9 * len(sizes))]}"
          f" 种类 {len(Counter(sizes))}  漏 {e.stats['fail']}")
    return {"name": name, "blocks": blocks, "seams": sm, "edges": edges,
            "curve": curve, "life_med": med(lifes),
            "clean": len(clean), "long": sum(1 for x in clean if x > 3000),
            "p50": med(sizes), "p90": sizes[int(0.9 * len(sizes))],
            "kinds": len(Counter(sizes)), "stats": e.stats}


if __name__ == "__main__":
    print("=" * 92)
    print(f"三角滑动（生导致死，N={N}, {STEPS} 步）")
    print("=" * 92)
    out = {"redundant": measure("冗余最高者被挤掉", "redundant"),
           "oldest": measure("原来那条被挤掉", "oldest")}
    json.dump(out, open("slide_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nslide_report.json 已写")