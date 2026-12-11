# -*- coding: utf-8 -*-
"""H4 加两个对照，才敢说"截断导致新生"

疑点一：新边离缺口中位 4.4，盒子边长 9.3，随机两点的典型距离也差不多 4。
        不加对照，"新边在缺口附近"这句话是空的。
        对照：取截断那一刻，全体接触点到缺口球的距离中位数。
        新边的这个数若与全体接触点接近 → 新边只是普通邻居，没有局域性。

疑点二：固定盒子时，每个事件把球缩小一点，系统在"漏气"，
        平均接触数 6.83→6.30 的下降可能只是体积减少，不是结构变化。
        对照：盒子跟着球总体积缩，保持 φ 不变。
"""
import json
import math

import h3_compress as H

SHRINK_R = 0.03
RELAX = 200
EVENTS = 12


def run(keep_phi):
    r, L, x = H.compress()
    C = H.overlaps(x, r, L)
    z0 = 2 * len(C) / H.N
    print("\n%s：起步 φ=%.3f 接触 %d 平均接触数 %.2f"
          % ("盒子跟着缩（φ 恒定）" if keep_phi else "盒子固定", H.phi_of(r, L), len(C), z0))
    print("  事件 断前 断后 新生 消失 | 新边中位  全体接触中位 | 平均接触数")
    log = []
    for e in range(EVENTS):
        if not C:
            break
        (i, j), ov = min(C.items(), key=lambda kv: kv[1])
        victim = i if r[i] <= r[j] else j
        # 对照：截断前，全体接触点到 victim 的距离中位
        base = sorted(min(H.pdist(x, a, victim, L), H.pdist(x, b, victim, L))
                      for (a, b) in C)
        base_med = base[len(base) // 2] if base else float("nan")

        vol_old = sum(q ** 3 for q in r)
        r[victim] *= (1 - SHRINK_R)
        if keep_phi:
            vol_new = sum(q ** 3 for q in r)
            k = (vol_new / vol_old) ** (1.0 / 3.0)
            for p in range(H.N):
                for q in range(3):
                    x[p][q] *= k
            L *= k
        x = H.relax(x, r, L, RELAX, lr=0.02)
        C2 = H.overlaps(x, r, L)
        new = sorted(set(C2) - set(C))
        gone = sorted(set(C) - set(C2))
        ds = sorted(min(H.pdist(x, a, victim, L), H.pdist(x, b, victim, L)) for (a, b) in new)
        med = ds[len(ds) // 2] if ds else float("nan")
        z = 2 * len(C2) / H.N
        print("  %4d %4d %4d %4d %4d | %7.2f  %10.2f | %8.2f"
              % (e, len(C), len(C2), len(new), len(gone), med, base_med, z))
        log.append({"e": e, "before": len(C), "after": len(C2), "new": len(new),
                    "gone": len(gone), "new_med": med, "base_med": base_med, "Z": z})
        C = C2
    return log, z0


A, z0a = run(False)
B, z0b = run(True)

json.dump({"fixbox": {"z0": z0a, "log": A}, "fixedphi": {"z0": z0b, "log": B}},
          open("h4_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("\n  h4_report.json 已写")