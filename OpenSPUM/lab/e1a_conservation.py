# -*- coding: utf-8 -*-
"""E1a 守恒的消融判决。

问题：上一轮"边 854→854、块 54→54、接缝 193→193"是规则涌现，还是
      "断一补一"写进规则后必然的同义反复？

两臂，同一初始图、同一随机种子：
    A（原始）：融合两块 + 删一条桥使块数恢复
    B（消融）：融合两块 + 删一条随机非桥边（不恢复块数）

判据：
    A 恒定 且 B 单调递减  → 守恒 = TRIVIAL（构造性，不是发现）
    A 恒定 且 B 仍恒定    → 另有机制维持守恒（才值得追）
"""

import json
import random

from graph import Graph
from observe import blocks, bridges, seams, skeleton_bridges
from verdict import TRIVIAL, ESTABLISHED, row, table
from legacy_scripts.openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 3000
SAMPLE = 250


def base_graph(seed=SEED):
    """用上一轮 closure 规则跑到稳态，再转成 Graph。不改任何规则。"""
    e = SPUM(n=N, seed=seed, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()
    g = Graph(N)
    for a, b in e.edges():
        g.add(a, b)
    return g


def fuse(g, rng, restore=True, skeleton_only=False):
    """融合两块；restore=True 时删一条桥把块数还回去。"""
    bl = blocks(g)
    if len(bl) < 2:
        return "stop"
    br = bridges(g)
    if not br:
        return "stop"

    where = {}
    for x, y in br:
        for blk in bl:
            if x in blk:
                where.setdefault(blk, blk)
                break
    pool = list(where.keys())
    if len(pool) < 2:
        return "stop"

    A = pool[rng.randrange(len(pool))]
    B = pool[rng.randrange(len(pool))]
    if A is B:
        return "same"
    a = list(A)[rng.randrange(len(A))]
    b = list(B)[rng.randrange(len(B))]
    ab = (min(a, b), max(a, b))
    if not g.add(a, b):
        return "fail"

    if restore:
        origin = len(bl)
        pool_br = skeleton_bridges(g, A | B) if skeleton_only else bridges(g, A | B)
        cand = [p for p in pool_br if p != ab]
        cand.sort(key=lambda p: g.degree(p[0]) + g.degree(p[1]))
        for x, y in cand[:6]:
            g.delete(x, y)
            if len(blocks(g)) == origin:
                return "ok"
            g.add(x, y)
        g.delete(a, b)
        return "fail"

    bs = set(bridges(g))
    others = [e for e in g.edges() if e not in bs and e != ab]
    if not others:
        g.delete(a, b)
        return "fail"
    x, y = others[rng.randrange(len(others))]
    g.delete(x, y)
    return "ok"


def run(restore):
    g = base_graph()
    rng = random.Random(SEED + 1)
    E0, B0, S0 = g.edge_count(), len(blocks(g)), len(seams(g))
    trace, ok = [], 0
    stopped = None
    for f in range(1, STEPS + 1):
        r = fuse(g, rng, restore)
        if r == "ok":
            ok += 1
        elif r == "stop" and stopped is None:
            stopped = f
        if f % SAMPLE == 0:
            trace.append({"step": f, "E": g.edge_count(), "blocks": len(blocks(g)),
                          "seams": len(seams(g)), "ok": ok})
            ok = 0
    return {"arm": "restore" if restore else "ablate",
            "start": {"E": E0, "blocks": B0, "seams": S0},
            "stopped_at": stopped, "trace": trace,
            "final": {"E": g.edge_count(), "blocks": len(blocks(g)),
                      "seams": len(seams(g))}}


def main():
    print("=" * 78)
    print("E1a 守恒消融：断一补一 是涌现，还是写死的")
    print("=" * 78)
    a = run(True)
    b = run(False)
    for r in (a, b):
        print(f"\n  臂 {r['arm']:<8} 起始 E={r['start']['E']} "
              f"块={r['start']['blocks']} 接缝={r['start']['seams']}"
              f"  停摆@{r['stopped_at']}")
        print("     步    E    块   接缝")
        for t in r["trace"]:
            print(f"     {t['step']:>4} {t['E']:>5} {t['blocks']:>5} {t['seams']:>5}")
        print(f"     末：E={r['final']['E']} 块={r['final']['blocks']} "
              f"接缝={r['final']['seams']}")

    a_flat = a["final"]["blocks"] == a["start"]["blocks"] and \
        a["final"]["E"] == a["start"]["E"]
    b_drop = b["final"]["blocks"] < b["start"]["blocks"]
    verdict = TRIVIAL if (a_flat and b_drop) else ESTABLISHED

    rows = [
        row("A 原始", f"E {a['start']['E']}→{a['final']['E']}  "
                      f"块 {a['start']['blocks']}→{a['final']['blocks']}",
            "invariant"),
        row("B 消融", f"E {b['start']['E']}→{b['final']['E']}  "
                      f"块 {b['start']['blocks']}→{b['final']['blocks']}",
            "drops" if b_drop else "flat"),
        row("守恒结论", "A 恒定且 B 递减" if (a_flat and b_drop) else "见上",
            verdict,
            "守恒由'删一条桥'构造给出" if verdict == TRIVIAL else "另有机制"),
    ]
    table(rows, "\n判决")
    json.dump({"A": a, "B": b, "verdict": verdict},
              open("e1a_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1a_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
