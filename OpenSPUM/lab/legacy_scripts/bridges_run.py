# -*- coding: utf-8 -*-
"""
bridges_run.py —— 盯住那个决定块划分的量

前几轮所有结果（冻结 / 合并 / 碎成等大块）看起来是三种不同结局，
但它们可能只是同一个量的不同走向。这个量就是：

  · 一条关系若不属于任何三角（共邻=0），它就是"块与块的接缝"的候选；
  · 块的分合只发生在这些接缝上，断三角内部的边对块划分毫无影响。

如果接缝数量在守恒重排下是单向漂移，那三种结局就是同一条斜线在不同位置的切面，
不需要三条解释。
"""
import json
from collections import Counter
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 20000
EVERY = 500


def bridges(e):
    """Tarjan 求桥。"""
    idx = {}
    low = {}
    out = []
    t = [0]
    adj = e.adj

    for s in range(N):
        if s in idx or not adj[s]:
            continue
        stack = [(s, -1, iter(adj[s]))]
        idx[s] = low[s] = t[0]
        t[0] += 1
        while stack:
            v, par, it = stack[-1]
            adv = False
            for w in it:
                if w == par:
                    continue
                if w in idx:
                    low[v] = min(low[v], idx[w])
                else:
                    idx[w] = low[w] = t[0]
                    t[0] += 1
                    stack.append((w, v, iter(adj[w])))
                    adv = True
                    break
            if adv:
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[v])
                if low[v] > idx[u]:
                    out.append((min(u, v), max(u, v)))
    return out


def seams(e):
    """不属于任何三角的关系数（共邻=0）。"""
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def run(name, mode, cut_rule="random", place="random", beta=0.004):
    # 预热一律用 closure 跑到稳态，再切目标模式——否则热身阶段就把图拆碎了
    e = SPUM(n=N, seed=SEED, beta=beta, mode="closure",
             place=place, cut_rule=cut_rule)
    for _ in range(BURN):
        e.step()
    e.mode = mode
    rows = []
    for f in range(STEPS + 1):
        if f % EVERY == 0:
            E = len(e.edges())
            parts = e.components()
            rows.append((f, len(parts), len(bridges(e)), seams(e), E))
        if f < STEPS:
            e.step()
    print(f"\n  {name}")
    print("     步  " + "  ".join(f"{r[0]:>6}" for r in rows))
    for i, lab in enumerate(("块数", "桥", "接缝", "关系"), 1):
        print(f"     {lab}" + "  " + "  ".join(f"{r[i]:>6}" for r in rows))
    b = [r[2] for r in rows]
    s = [r[3] for r in rows]
    print(f"     桥 {b[0]}→{b[-1]}  接缝 {s[0]}→{s[-1]}"
          f"  末段变化 桥 {b[-1] - b[len(b) // 2]:+d}"
          f" 接缝 {s[-1] - s[len(s) // 2]:+d}")
    return [{"step": r[0], "blocks": r[1], "bridges": r[2],
             "seams": r[3], "edges": r[4]} for r in rows]


out = {}
print("=" * 92)
print(f"接缝与桥的走向（N={N}, {STEPS} 步，每 {EVERY} 步采一次）")
print("=" * 92)
out["closure"] = run("closure（有生有灭，对照）", "closure")
for place in ("random", "weakest", "tightest"):
    out[f"conserved-{place}"] = run(f"守恒重排 cut=random place={place}",
                                   "quantum", "random", place)

json.dump(out, open("bridges_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\nbridges_report.json 已写")