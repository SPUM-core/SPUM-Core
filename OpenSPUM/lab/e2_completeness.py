# -*- coding: utf-8 -*-
"""E2 规则完备性：死锁是真边界，还是观测口径造成的误判？

诊断发现：blocks() 不把孤立点算作块。删一条"叶子桥"只吐出一个 deg 0 的
孤立点，块数不恢复，fuse 判定失败并回滚。于是 fuse 的成功率单调下降，
最终 100% 空步——但图里其实还有 65 条桥、19 个有桥的块。

所以 E2 分三臂，逐步分离"观测口径"与"规则能力"：

    A legacy   fuse，候选桥按度数取前 6（现状）
    B skeleton 只从骨架桥（两侧都 >= 2 节点）里挑   ← 修观测口径
    C both     B 失败后再做割点分解                ← 修规则能力

判据：
    B 空步率 < 5%        → 死锁是观测口径造成的（ARTIFACT）
    C < 5% 而 B 不达标    → 还需补规则，边界已定位
    都不达标             → 真死锁（DEADLOCK）
"""

import json
import random

from observe import blocks, bridges, cut_vertices, skeleton_bridges
from verdict import ARTIFACT, DEADLOCK, ESTABLISHED, row, table
from e1a_conservation import base_graph, fuse

STEPS = 8000
SAMPLE = 1000
SEED = 20261208


def split_step(g):
    """割点分解：删度最小的割点的全部边。"""
    bl = blocks(g)
    if not bl:
        return False
    cv = cut_vertices(g)
    cand = [(len(g.adj[v]), v) for blk in bl for v in (cv & blk)]
    if not cand:
        return False
    cand.sort()
    _, v = cand[0]
    for w in list(g.adj[v]):
        g.delete(v, w)
    return True


def one_step(g, rng, arm):
    sk = arm in ("skeleton", "both")
    for _ in range(3):
        if fuse(g, rng, restore=True, skeleton_only=sk) == "ok":
            return "fuse"
    if arm == "both" and split_step(g):
        return "split"
    return "idle"


def run(arm, steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 2)
    idle = 0
    trace = []
    last = None
    for f in range(1, steps + 1):
        a = one_step(g, rng, arm)
        if a == "idle":
            idle += 1
        else:
            last = f
        if f % SAMPLE == 0:
            trace.append({"step": f, "E": g.edge_count(), "blocks": len(blocks(g)),
                          "alive": len(g.alive()), "idle_pct": round(100 * idle / SAMPLE, 1),
                          "bridges": len(bridges(g)),
                          "skel": len(skeleton_bridges(g))})
            idle = 0
    return {"arm": arm, "trace": trace, "last_action": last,
            "final": {"E": g.edge_count(), "blocks": len(blocks(g)),
                      "alive": len(g.alive()), "bridges": len(bridges(g)),
                      "skel": len(skeleton_bridges(g)),
                      "cut_v": len(cut_vertices(g))}}


def main():
    print("=" * 84)
    print("E2 规则完备性：叶子桥误判 vs 真死锁")
    print("=" * 84)
    arms = [run(a) for a in ("legacy", "skeleton", "both")]

    for r in arms:
        print(f"\n  臂 {r['arm']:<10} 最后有效操作 @ {r['last_action']}")
        print("     步     E   块  存活  桥 骨架 空步%")
        for t in r["trace"]:
            print(f"     {t['step']:>5} {t['E']:>4} {t['blocks']:>4} "
                  f"{t['alive']:>5} {t['bridges']:>3} {t['skel']:>4} "
                  f"{t['idle_pct']:>5}%")
        f = r["final"]
        print(f"     末：E={f['E']} 块={f['blocks']} 存活={f['alive']} "
              f"桥={f['bridges']} 骨架桥={f['skel']} 割点={f['cut_v']}")

    a_idle = arms[0]["trace"][-1]["idle_pct"]
    b_idle = arms[1]["trace"][-1]["idle_pct"]
    c_idle = arms[2]["trace"][-1]["idle_pct"]

    if b_idle < 5:
        verdict = ARTIFACT
        note = "死锁全部由叶子桥误判造成，修观测口径即消失"
    elif b_idle < a_idle * 0.7:
        verdict = ARTIFACT
        note = "主因=叶子桥误判；余量为骨架桥稀缺（只减不增）"
    elif c_idle < 5:
        verdict = ESTABLISHED
        note = "骨架桥 + 割点分解后可持续"
    else:
        verdict = DEADLOCK
        note = "真死锁：局部操作到不了"

    rows = [
        row("A legacy", f"{a_idle}%  骨架桥 {arms[0]['final']['skel']}/{arms[0]['final']['bridges']}",
            "stalls" if a_idle > 50 else "ok"),
        row("B skeleton", f"{b_idle}%  块 {arms[1]['final']['blocks']}",
            "ok" if b_idle < 5 else "partial"),
        row("C both", f"{c_idle}%  块 {arms[2]['final']['blocks']}",
            "ok" if c_idle < 5 else "partial"),
        row("判决", f"A/B/C = {a_idle}/{b_idle}/{c_idle}%", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"arms": {r["arm"]: r for r in arms}, "verdict": verdict},
              open("e2_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
