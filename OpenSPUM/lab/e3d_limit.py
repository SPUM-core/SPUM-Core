# -*- coding: utf-8 -*-
"""E3d 底部堆积的极限：deg=2 堆积会不会把图碎成链。

E3c 结论：异质化来自底部堆积（deg=2 占 44.5%）+ 长尾。
追问：如果继续跑 50000 步，底部会不会堆到 100%，图退化成 2-正则（全链/环）然后停摆？

观测（每 5000 步）：
    deg=1 数、deg=2 占比、活跃节点（deg≥3）
    最大块大小、块数、三角数、聚类系数、骨架桥

判据：
    deg2 > 90% 且三角 < 10   → 退化为 2-正则（极限崩溃）
    deg2 稳定在 50–80%       → 收敛，不崩溃
    idle 上升                → 活跃池耗尽
"""

import json
import random

from observe import blocks, bridges, sizes, skeleton_bridges, triangles
from verdict import ESTABLISHED, PARTIAL, row, table
from e2d_slide import base_graph, slide
from e3_emergence import clustering

STEPS = 50000
SAMPLE = 5000
SEED = 20261208


def snapshot(g, step, idle, idle_window):
    degs = [g.degree(v) for v in range(g.n)]
    n = g.n
    mean = sum(degs) / n
    var = sum((d - mean) ** 2 for d in degs) / n
    bl = blocks(g)
    return {
        "step": step,
        "deg1": sum(1 for d in degs if d == 1),
        "deg2_pct": round(100 * sum(1 for d in degs if d == 2) / n, 1),
        "active": sum(1 for d in degs if d >= 3),
        "max_deg": max(degs),
        "var": round(var, 2),
        "blocks": len(bl),
        "max_block": max(sizes(bl)) if bl else 0,
        "triangles": len(triangles(g)),
        "cc": round(clustering(g), 3),
        "skel": len(skeleton_bridges(g)),
        "idle_pct": round(100 * idle / idle_window, 1),
    }


def main():
    print("=" * 96)
    print("E3d 底部堆积的极限：slide only 50000 步")
    print("=" * 96)

    g = base_graph()
    rng = random.Random(SEED + 13)
    idle, trace = 0, []
    for f in range(1, STEPS + 1):
        if not slide(g, rng, set(bridges(g))):
            idle += 1
        if f % SAMPLE == 0:
            trace.append(snapshot(g, f, idle, SAMPLE))
            idle = 0

    print(f"  {'步':>6}{'deg=1':>7}{'deg=2%':>8}{'活跃':>5}{'最大度':>6}"
          f"{'方差':>6}{'三角':>5}{'聚类':>7}{'块':>4}{'最大块':>6}{'空闲%':>6}")
    for t in trace:
        print(f"  {t['step']:>6}{t['deg1']:>7}{t['deg2_pct']:>8}{t['active']:>5}"
              f"{t['max_deg']:>6}{t['var']:>6}{t['triangles']:>5}"
              f"{t['cc']:>7}{t['blocks']:>4}{t['max_block']:>6}{t['idle_pct']:>6}")

    last = trace[-1]
    collapse = last["deg2_pct"] > 90 and last["triangles"] < 10
    near = last["deg2_pct"] > 80
    stable = last["idle_pct"] < 5

    if collapse:
        verdict = PARTIAL
        note = "deg=2 堆积到 >90% 且三角消失：退化为 2-正则（极限崩溃）"
    elif near:
        verdict = PARTIAL
        note = f"deg=2 占 {last['deg2_pct']}%，接近 2-正则"
    elif stable:
        verdict = ESTABLISHED
        note = f"deg=2 稳定在 {last['deg2_pct']}%，不崩溃"
    else:
        verdict = PARTIAL
        note = f"空闲率 {last['idle_pct']}%：活跃池在耗尽"

    rows = [
        row("deg=2 占比", f"{trace[0]['deg2_pct']}% → {last['deg2_pct']}%",
            "ok" if not collapse else "collapse"),
        row("活跃节点", f"{trace[0]['active']} → {last['active']}", "ok"),
        row("三角 / 聚类", f"{last['triangles']} / {last['cc']}", "ok"),
        row("最大块", f"{trace[0]['max_block']} → {last['max_block']}", "ok"),
        row("空闲率", f"{last['idle_pct']}%", "ok" if stable else "draining"),
        row("底部堆积极限", f"{last['deg2_pct']}% / tri {last['triangles']}",
            verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"trace": trace, "verdict": verdict, "note": note},
              open("e3d_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e3d_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
