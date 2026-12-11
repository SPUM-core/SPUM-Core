# -*- coding: utf-8 -*-
"""H7b feasible 边界稳健性：d0=9…14 各跑 30 个随机起点

复核意见（断点 2）："12 可闭合、13 补不上"目前是每档 15 起点取最优的单点判定，
局部极小非唯一已由 overlap 从 0.0157 漂到 0.0273 证明。这里统计 feasible 频率。

判定口径不变：环边全部 ∈ 2±5e-3 且 非邻过盈 < 5e-3。
"""
import json
import math
import random

import h7_open as H

STARTS = 30
ITERS = 5000
TOL = 5e-3


def main():
    print("=" * 78)
    print("H7b 边界稳健性：d0=9…14，各 %d 个随机起点" % STARTS)
    print("=" * 78)
    print("  d0   可行次数/起点   最优过盈   最差过盈")
    rows = []
    for k in range(9, 15):
        ok = 0
        oks = []
        bads = []
        for s in range(STARTS):
            rg = random.Random(90210 + s * 31 + k)
            tilt = rg.uniform(0.1, math.pi / 2)
            P = H.seed_config(k, tilt, rg)
            H.relax(P, iters=ITERS)
            lmax, lmin, ov, lat = H.measure(P)
            good = (ov < TOL and abs(lmax - 2) < TOL and abs(lmin - 2) < TOL)
            (oks if good else bads).append(ov)
            ok += good
        rows.append({"d0": k, "feasible": ok, "starts": STARTS,
                     "best_overlap": round(min(oks + bads), 4),
                     "worst_overlap": round(max(oks + bads), 4)})
        print("  %2d   %2d/%2d            %.4f     %.4f"
              % (k, ok, STARTS, min(oks + bads), max(oks + bads)))
    print("\n  口径：频率 100%/0% → 边界可写成硬判定；否则必须写成带条件的。")
    json.dump({"starts": STARTS, "iters": ITERS, "tol": TOL, "rows": rows,
               "note": "feasible 频率为多起点统计；单点最优值不代表可复现读数"},
              open("h7b_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("  h7b_report.json 已写")


if __name__ == "__main__":
    main()