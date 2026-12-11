# -*- coding: utf-8 -*-
"""E2e 最小充分规则集：slide 与 fuse 谁是必要的。

E2d 结论：fuse + slide 0% 空步、E 恒定。
本实验拆开两条腿，检验能否砍掉一条：

    A  slide only      —— 只重配置，不融合
    B  fuse only       —— 只融合（E2 基线，38.5%）
    C  fuse + slide    —— E2d 基线（0%）

判据：
    A 空步 < 5%  → fuse 冗余，最小规则集 = {slide}
    A 空步 ≥ 5%  → fuse 与 slide 互补，两条都必要
"""

import json
import random

from graph import Graph
from observe import blocks, bridges
from e1a_conservation import fuse
from e2d_slide import slide
from legacy_scripts.openspum_engine import SPUM

STEPS = 6000
SEED = 20261208
N0 = 400


def base_graph():
    e = SPUM(n=N0, seed=SEED, beta=0.004, mode="closure")
    for _ in range(3000):
        e.step()
    g = Graph(N0)
    for a, b in e.edges():
        g.add(a, b)
    return g


def try_fuse(g, rng):
    for _ in range(2):
        if fuse(g, rng, restore=True, skeleton_only=True) == "ok":
            return True
    return False


def run_arm(arm, steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 6)
    idle = 0
    for _ in range(steps):
        if arm == "slide":
            ok = slide(g, rng, set(bridges(g)))
        elif arm == "fuse":
            ok = try_fuse(g, rng)
        else:
            ok = try_fuse(g, rng)
            if not ok:
                ok = slide(g, rng, set(bridges(g)))
        if not ok:
            idle += 1
    return {"arm": arm, "idle_pct": round(100 * idle / steps, 1),
            "E": g.edge_count(), "n": g.n, "blocks": len(blocks(g))}


def main():
    print("=" * 78)
    print("E2e 最小充分规则集：slide 与 fuse 谁是必要的")
    print("=" * 78)

    results = [run_arm("slide"), run_arm("fuse"), run_arm("both")]

    print(f"  {'臂':<8}{'空步%':>8}{'E':>6}{'n':>6}{'块':>6}")
    for r in results:
        print(f"  {r['arm']:<8}{r['idle_pct']:>8}{r['E']:>6}{r['n']:>6}{r['blocks']:>6}")

    a = results[0]
    if a["idle_pct"] < 5:
        verdict = "fuse 冗余"
        note = f"slide only 空步 {a['idle_pct']}%，最小规则集 = {{slide}}"
    else:
        verdict = "互补"
        note = f"slide only 空步 {a['idle_pct']}%，fuse 不可省"

    print("\n判决")
    print(f"  {verdict}：{note}")

    json.dump({"results": results, "verdict": verdict, "note": note},
              open("e2e_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2e_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
