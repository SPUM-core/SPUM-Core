# -*- coding: utf-8 -*-
"""E2c 创生-修剪对偶：能否同时做到不停机、不膨胀、结构仍在变。

E2b 结论：无限创生能不停机，但单调膨胀（E 每步 +2，n 每步 +1）。
本实验给创生配一个等量修剪，检验“边集重配置”能否稳态。

规则（每步）：
    1. fuse（骨架桥）优先，成功则本步结束
    2. 失败 → 新节点接入块内（+1 节点，+2 边）
    3. 本步若有创生，删 2 条冗余边（两端 deg > 2，避开刚加的边）

三条判据：
    空步率 < 5%     → 不停机
    E 波动 < ±10%   → 不膨胀
    修剪数 > 0      → 结构仍在变（不是冻结）
"""

import json
import random

from graph import Graph
from observe import blocks
from verdict import DEADLOCK, ESTABLISHED, PARTIAL, row, table
from e1a_conservation import fuse
from legacy_scripts.openspum_engine import SPUM

STEPS = 6000
SAMPLE = 1000
SEED = 20261208
N0 = 400


def base_graph():
    """400 节点 closure 稳态，转成 Graph。"""
    e = SPUM(n=N0, seed=SEED, beta=0.004, mode="closure")
    for _ in range(3000):
        e.step()
    g = Graph(N0)
    for a, b in e.edges():
        g.add(a, b)
    return g


def new_node(g, rng):
    """新节点接入块内两个节点，返回新加的两条边（供修剪豁免）。"""
    bl = blocks(g)
    if not bl:
        return None
    A = bl[rng.randrange(len(bl))]
    cand = list(A)
    if len(cand) < 2:
        return None
    v = g.n
    g.adj.append(set())
    g.n += 1
    rng.shuffle(cand)
    g.add(v, cand[0])
    g.add(v, cand[1])
    return {(min(v, cand[0]), max(v, cand[0])),
            (min(v, cand[1]), max(v, cand[1]))}


def prune(g, rng, protect, k=2):
    """删 k 条冗余边：两端 deg > 2，避开刚加的边。"""
    cand = [e for e in g.edges()
            if e not in protect and g.degree(e[0]) > 2 and g.degree(e[1]) > 2]
    if not cand:
        return 0
    rng.shuffle(cand)
    n = 0
    for x, y in cand[:k]:
        g.delete(x, y)
        n += 1
    return n


def step(g, rng):
    for _ in range(2):
        if fuse(g, rng, restore=True, skeleton_only=True) == "ok":
            return "fuse", 0
    added = new_node(g, rng)
    if added is None:
        return "idle", 0
    return "grow", prune(g, rng, added, 2)


def run(steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 4)
    idle, pruned, trace = 0, 0, []
    for f in range(1, steps + 1):
        a, r = step(g, rng)
        if a == "idle":
            idle += 1
        pruned += r
        if f % SAMPLE == 0:
            trace.append({"step": f, "E": g.edge_count(), "n": g.n,
                          "blocks": len(blocks(g)),
                          "idle_pct": round(100 * idle / SAMPLE, 1),
                          "pruned": pruned})
            idle = 0
            pruned = 0
    return {"trace": trace,
            "final": {"E": g.edge_count(), "n": g.n,
                      "blocks": len(blocks(g))}}


def main():
    print("=" * 84)
    print("E2c 创生-修剪对偶：不停机 · 不膨胀 · 结构在变")
    print("=" * 84)
    r = run()

    print("     步     E    n  块  空步%  修剪")
    for t in r["trace"]:
        print(f"     {t['step']:>5} {t['E']:>4} {t['n']:>4} {t['blocks']:>3} "
              f"{t['idle_pct']:>5}% {t['pruned']:>5}")

    Es = [t["E"] for t in r["trace"]]
    mean_E = sum(Es) / len(Es)
    spread = (max(Es) - min(Es)) / mean_E if mean_E else 9.0
    idle_last = r["trace"][-1]["idle_pct"]
    pruned_total = sum(t["pruned"] for t in r["trace"])

    no_stall = idle_last < 5
    no_grow = spread < 0.10
    changing = pruned_total > 0

    if no_stall and no_grow and changing:
        verdict = ESTABLISHED
        note = "三条判据同时成立：可持续且非平凡"
    elif no_stall and changing:
        verdict = PARTIAL
        note = f"不停机、结构在变，但 E 漂移 {spread:.0%}（修剪率不足）"
    else:
        verdict = DEADLOCK
        note = "对偶未成立"

    rows = [
        row("空步率", f"{idle_last}%", "ok" if no_stall else "stalls"),
        row("E 波动", f"{spread:.1%}（均值 {mean_E:.0f}）", "ok" if no_grow else "drifts"),
        row("修剪总数", f"{pruned_total}", "ok" if changing else "frozen"),
        row("对偶判决", f"{idle_last}% / {spread:.1%} / {pruned_total}",
            verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"trace": r["trace"], "final": r["final"],
               "mean_E": mean_E, "spread": spread,
               "idle_last": idle_last, "pruned_total": pruned_total,
               "verdict": verdict},
              open("e2c_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2c_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
