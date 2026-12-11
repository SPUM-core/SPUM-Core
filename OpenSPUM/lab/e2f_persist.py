# -*- coding: utf-8 -*-
"""E2f 长跑稳定性：slide only 会不会越跑越僵、是不是在原地打转。

E2e 结论：slide only 6000 步 0% 空步、E/n/块恒定。
两个未验证的边界：
    1. slide 是否正把图推向刚性构型？空步率会随时间上升吗？
    2. 边集是在“真变化”，还是收敛到短周期循环（打转）？

做法：slide only 跑 20000 步，每 1000 步记一次：
    空步率、边集哈希、累计不同状态数。

判据：
    空步率不随步数上升        → 不趋于僵化
    状态数持续增长（无重复）   → 非周期循环
"""

import hashlib
import json
import random

from observe import bridges
from verdict import ARTIFACT, DEADLOCK, ESTABLISHED, PARTIAL, row, table
from e2d_slide import base_graph, slide

STEPS = 20000
SAMPLE = 1000
SEED = 20261208


def edge_hash(g):
    es = sorted(g.edges())
    s = ";".join(f"{a}-{b}" for a, b in es)
    return hashlib.md5(s.encode()).hexdigest()


def run(steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 7)
    idle, seen, trace = 0, set(), []
    for f in range(1, steps + 1):
        if not slide(g, rng, set(bridges(g))):
            idle += 1
        if f % SAMPLE == 0:
            seen.add(edge_hash(g))
            trace.append({"step": f, "E": g.edge_count(),
                          "idle_pct": round(100 * idle / SAMPLE, 1),
                          "states": len(seen)})
            idle = 0
    return {"trace": trace, "final": {"E": g.edge_count(), "n": g.n,
                                      "states": len(seen)}}


def main():
    print("=" * 78)
    print("E2f 长跑稳定性：slide only 20000 步")
    print("=" * 78)
    r = run()

    print("     步     E   空步%  累计状态")
    for t in r["trace"]:
        print(f"     {t['step']:>5} {t['E']:>4} {t['idle_pct']:>6}% {t['states']:>7}")

    idle_series = [t["idle_pct"] for t in r["trace"]]
    first, last = idle_series[0], idle_series[-1]
    trend = last - first
    states = r["trace"][-1]["states"]
    samples = len(r["trace"])

    no_stall = last < 5 and trend < 2
    no_cycle = states >= samples  # 每个采样点都是新状态

    if no_stall and no_cycle:
        verdict = ESTABLISHED
        note = "不僵化、非周期：边集持续变化"
    elif no_stall and not no_cycle:
        verdict = ARTIFACT
        note = f"未停摆，但 {samples - states} 次采样重复 → 短周期打转"
    elif last >= 5:
        verdict = DEADLOCK
        note = f"空步率升至 {last}%：图正在变刚"
    else:
        verdict = PARTIAL
        note = f"空步率上升 {trend:+.1f}%，存在僵化趋势"

    rows = [
        row("空步率", f"首段 {first}% → 末段 {last}%", "ok" if no_stall else "rising"),
        row("状态多样性", f"{states} / {samples} 个采样点", "ok" if no_cycle else "repeats"),
        row("E", f"{r['final']['E']}", "ok"),
        row("长跑判决", f"{last}% / {states}/{samples}", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"trace": r["trace"], "final": r["final"],
               "idle_first": first, "idle_last": last,
               "trend": trend, "states": states, "samples": samples,
               "verdict": verdict},
              open("e2f_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2f_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
