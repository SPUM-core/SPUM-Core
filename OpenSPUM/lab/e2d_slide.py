# -*- coding: utf-8 -*-
"""E2d 局部守恒重配置：fuse + 三角滑动（slide）。

E2c 教训：对偶不能靠全局扫描找冗余边——稀疏图里“两端 deg>2”的边只有 10%。
本实验把守恒写进局部操作：删一条非桥边、加一条新边，E 恒不变、n 不变。

规则（每步）：
    1. fuse（骨架桥）优先，成功则本步结束
    2. 失败 → slide：选 deg≥3 的 a 与非桥边 (a,b)，
       把 (a,b) 改接为 (c,b)，c 是 a 的另一邻居且 c-b 尚不存在

为什么守恒是构造的：
    a 度 −1+0，b 度 −1+1，c 度 +1，E 净变化 0；
    只动非桥边，块划分不变。

三条判据：
    空步率 < 5%   → 不停机
    E 波动 < 1%   → 严格不膨胀
    slide 次数 > 0 → 结构在变（不是冻结）
"""

import json
import random

from graph import Graph
from observe import blocks, bridges
from verdict import DEADLOCK, ESTABLISHED, PARTIAL, row, table
from e1a_conservation import fuse
from legacy_scripts.openspum_engine import SPUM

STEPS = 6000
SAMPLE = 1000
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


def slide(g, rng, bridges_set):
    """删一条非桥边、加一条新边；E 与 n 不变。"""
    nodes = [v for v in range(g.n) if g.degree(v) >= 3]
    if not nodes:
        return False
    rng.shuffle(nodes)
    for a in nodes[:60]:
        nb = [b for b in g.adj[a]
              if (min(a, b), max(a, b)) not in bridges_set]
        rng.shuffle(nb)
        for b in nb:
            cand = [c for c in g.adj[a] if c != b and c not in g.adj[b]]
            if not cand:
                continue
            c = cand[rng.randrange(len(cand))]
            g.delete(a, b)
            g.add(c, b)
            return True
    return False


def step(g, rng):
    for _ in range(2):
        if fuse(g, rng, restore=True, skeleton_only=True) == "ok":
            return "fuse"
    if slide(g, rng, set(bridges(g))):
        return "slide"
    return "idle"


def run(steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 5)
    idle, slides, fuse_n, trace = 0, 0, 0, []
    for f in range(1, steps + 1):
        a = step(g, rng)
        if a == "idle":
            idle += 1
        elif a == "slide":
            slides += 1
        else:
            fuse_n += 1
        if f % SAMPLE == 0:
            trace.append({"step": f, "E": g.edge_count(), "n": g.n,
                          "blocks": len(blocks(g)),
                          "idle_pct": round(100 * idle / SAMPLE, 1),
                          "slides": slides, "fuse": fuse_n})
            idle = 0
            slides = 0
            fuse_n = 0
    return {"trace": trace,
            "final": {"E": g.edge_count(), "n": g.n,
                      "blocks": len(blocks(g))}}


def main():
    print("=" * 84)
    print("E2d 局部守恒重配置：fuse + 三角滑动（E 恒不变）")
    print("=" * 84)
    r = run()

    print("     步     E    n  块  空步%  slide  fuse")
    for t in r["trace"]:
        print(f"     {t['step']:>5} {t['E']:>4} {t['n']:>4} {t['blocks']:>3} "
              f"{t['idle_pct']:>5}% {t['slides']:>5} {t['fuse']:>5}")

    Es = [t["E"] for t in r["trace"]]
    mean_E = sum(Es) / len(Es)
    spread = (max(Es) - min(Es)) / mean_E if mean_E else 9.0
    idle_last = r["trace"][-1]["idle_pct"]
    slide_total = sum(t["slides"] for t in r["trace"])
    fuse_total = sum(t["fuse"] for t in r["trace"])

    no_stall = idle_last < 5
    no_grow = spread < 0.01
    changing = slide_total > 0

    if no_stall and no_grow and changing:
        verdict = ESTABLISHED
        note = "三条判据同时成立：守恒写进操作，可持续且非平凡"
    elif no_stall and changing:
        verdict = PARTIAL
        note = f"不停机、结构在变，但 E 漂移 {spread:.1%}"
    else:
        verdict = DEADLOCK
        note = "滑动也未解开停摆"

    rows = [
        row("空步率", f"{idle_last}%", "ok" if no_stall else "stalls"),
        row("E 波动", f"{spread:.2%}（均值 {mean_E:.0f}）",
            "ok" if no_grow else "drifts"),
        row("slide 次数", f"{slide_total}（fuse {fuse_total}）",
            "ok" if changing else "frozen"),
        row("局部对偶", f"{idle_last}% / {spread:.2%} / {slide_total}",
            verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"trace": r["trace"], "final": r["final"],
               "mean_E": mean_E, "spread": spread,
               "idle_last": idle_last, "slide_total": slide_total,
               "fuse_total": fuse_total, "verdict": verdict},
              open("e2d_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2d_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
