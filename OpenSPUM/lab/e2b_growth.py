# -*- coding: utf-8 -*-
"""E2b 创生能否解死锁。

E2 结论：fuse 的瓶颈是骨架桥只减不增（11→6），守恒重排有寿命。
本实验在骨架桥耗尽后接管，测两种创生方式：

    臂 cross  跨块加边：新边必是骨架桥（两侧都 >= 2），但块数 -1
    臂 new    新节点接入：n 无上限增长，节点连到块内两个已有节点

判据：
    new  空步率 < 5%  → 无限创生可永动（代价是图无界膨胀）
    cross 块数降到 2 后停 → 块数递减不可持续
    两臂都停          → 创生也救不了，需容量约束之外的新算子
"""

import json
import random

from graph import Graph
from observe import blocks, bridges, skeleton_bridges
from verdict import DEADLOCK, ESTABLISHED, row, table
from e1a_conservation import fuse
from legacy_scripts.openspum_engine import SPUM

STEPS = 6000
SAMPLE = 1000
SEED = 20261208
N0 = 400


def base_graph():
    """400 节点的 closure 稳态，转成 Graph（容量即 400，无游离池）。"""
    e = SPUM(n=N0, seed=SEED, beta=0.004, mode="closure")
    for _ in range(3000):
        e.step()
    g = Graph(N0)
    for a, b in e.edges():
        g.add(a, b)
    return g


def cross(g, rng):
    """在两个块之间加一条边。新边是骨架桥（两侧 >= 2），块数 -1。"""
    bl = blocks(g)
    if len(bl) < 2:
        return False
    A = bl[rng.randrange(len(bl))]
    B = bl[rng.randrange(len(bl))]
    if A is B:
        return False
    a = list(A)[rng.randrange(len(A))]
    b = list(B)[rng.randrange(len(B))]
    return g.add(a, b)


def new_node(g, rng):
    """生成一个新节点，连到块内两个已有节点。n 无上限。"""
    bl = blocks(g)
    if not bl:
        return False
    A = bl[rng.randrange(len(bl))]
    cand = list(A)
    if len(cand) < 2:
        return False
    v = g.n
    g.adj.append(set())
    g.n += 1
    rng.shuffle(cand)
    g.add(v, cand[0])
    g.add(v, cand[1])
    return True


def step(g, rng, arm):
    for _ in range(2):
        if fuse(g, rng, restore=True, skeleton_only=True) == "ok":
            return "fuse"
    if arm == "cross" and cross(g, rng):
        return "cross"
    if arm == "new" and new_node(g, rng):
        return "new"
    return "idle"


def run(arm, steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 3)
    idle, trace, last = 0, [], None
    for f in range(1, steps + 1):
        a = step(g, rng, arm)
        if a == "idle":
            idle += 1
        else:
            last = f
        if f % SAMPLE == 0:
            trace.append({"step": f, "E": g.edge_count(), "blocks": len(blocks(g)),
                          "alive": len(g.alive()), "n": g.n,
                          "bridges": len(bridges(g)),
                          "skel": len(skeleton_bridges(g)),
                          "idle_pct": round(100 * idle / SAMPLE, 1)})
            idle = 0
    return {"arm": arm, "trace": trace, "last": last,
            "final": {"E": g.edge_count(), "blocks": len(blocks(g)),
                      "alive": len(g.alive()), "n": g.n,
                      "bridges": len(bridges(g)),
                      "skel": len(skeleton_bridges(g))}}


def main():
    print("=" * 84)
    print("E2b 创生能否解死锁：跨块加边 vs 新节点接入")
    print("=" * 84)
    arms = [run(a) for a in ("cross", "new")]

    for r in arms:
        print(f"\n  臂 {r['arm']:<7} 最后有效操作 @ {r['last']}")
        print("     步     E   块  存活    n   桥 骨架 空步%")
        for t in r["trace"]:
            print(f"     {t['step']:>5} {t['E']:>4} {t['blocks']:>4} "
                  f"{t['alive']:>5} {t['n']:>5} {t['bridges']:>3} "
                  f"{t['skel']:>4} {t['idle_pct']:>5}%")
        f = r["final"]
        print(f"     末：E={f['E']} 块={f['blocks']} 存活={f['alive']} "
              f"n={f['n']} 桥={f['bridges']} 骨架桥={f['skel']}")

    c_idle = arms[0]["trace"][-1]["idle_pct"]
    n_idle = arms[1]["trace"][-1]["idle_pct"]

    if n_idle < 5:
        verdict = ESTABLISHED
        note = "无限创生可永动；代价 = 图无界膨胀"
    else:
        verdict = DEADLOCK
        note = "创生也未能把空步率压到 5% 以下"

    rows = [
        row("cross 跨块加边", f"{c_idle}%  块 {arms[0]['final']['blocks']}",
            "stalls" if c_idle > 20 else "ok"),
        row("new 新节点接入", f"{n_idle}%  n {N0}→{arms[1]['final']['n']}",
            "ok" if n_idle < 5 else "stalls"),
        row("判决", f"cross/new = {c_idle}/{n_idle}%", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"arms": {r["arm"]: r for r in arms}, "verdict": verdict},
              open("e2b_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2b_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
