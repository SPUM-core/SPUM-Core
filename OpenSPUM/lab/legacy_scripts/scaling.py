# -*- coding: utf-8 -*-
"""scaling.py — 波前随规模怎么长：这决定 GPU 到底有没有用。

如果 n 从 40 长到 2000，锥和波前也跟着线性长，那 GPU 是对的方向。
如果它们基本不动，说明系统是"极其局部"的 —— 那并行不是瓶颈，
真正的结论会跟直觉相反：不需要分布式，需要的是承认局部性。

固定平均度 ≈ 6（p = 6/n），κ=2，其余不变。
"""

import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bench_criteria import k_min_deg
from cone import Frame
from possibility import PossibilityNetwork


def random_potential(n, avg_deg, seed=1):
    p = avg_deg / (n - 1)
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def run(n, avg_deg=6, kappa=2, injections=120):
    t0 = time.time()
    net = PossibilityNetwork(n, random_potential(n, avg_deg), kappa=kappa)
    E = len(net.edges_all())
    f = Frame(net, k_min_deg)
    f.collapse_all()
    t_build = time.time() - t0

    rng = random.Random(7)
    touched, changed, peak, absorbed = [], [], [], 0
    t1 = time.time()
    for _ in range(injections):
        v = rng.randrange(n)
        f.kappa[v] += 1
        res = f.frame(list(f.inc[v]))
        touched.append(res["touched"])
        changed.append(res["changed"])
        peak.append(res["peak_front"])
        if res["changed"] == 0:
            absorbed += 1
    t_frame = (time.time() - t1) / injections

    return {
        "n": n,
        "E": E,
        "cone_med": statistics.median(touched),
        "cone_max": max(touched),
        "cone_pct": statistics.median(touched) / E,
        "front_med": statistics.median(peak),
        "front_max": max(peak),
        "changed_med": statistics.median(changed),
        "absorb": absorbed / injections,
        "t_frame_ms": t_frame * 1000,
        "t_build": t_build,
    }


def main():
    print(f"{'n':>6}{'边数':>7}{'锥·中位':>9}{'锥/全图':>9}{'波前·中位':>10}"
          f"{'波前·最大':>10}{'实际改变':>9}{'吸收率':>8}{'单帧 ms':>9}")
    print("-" * 80)
    rows = []
    for n in (40, 100, 200, 500, 1000, 2000):
        r = run(n)
        rows.append(r)
        print(f"{r['n']:>6}{r['E']:>7}{r['cone_med']:>9.0f}{r['cone_pct']:>8.1%}"
              f"{r['front_med']:>10.0f}{r['front_max']:>10}{r['changed_med']:>9.0f}"
              f"{r['absorb']:>8.0%}{r['t_frame_ms']:>9.2f}")
    print()
    print("看两列：『锥/全图』如果随 n 下降，说明扰动的影响范围是亚线性的；")
    print("『波前·中位』如果基本不涨，说明同一时刻真正在动的只有很少几条边 ——")
    print("那 GPU 的并行度用不上，瓶颈不在这里。")

    # 反例：把 κ 拉大，看锥会不会炸
    print()
    print("对照：κ 变大以后（n=200, 平均度 6）")
    print(f"{'κ':>4}{'边数':>7}{'锥·中位':>9}{'锥/全图':>9}{'波前·中位':>10}{'实际改变':>9}")
    print("-" * 56)
    for k in (2, 3, 5, 8):
        r = run(200, kappa=k, injections=60)
        print(f"{k:>4}{r['E']:>7}{r['cone_med']:>9.0f}{r['cone_pct']:>8.1%}"
              f"{r['front_med']:>10.0f}{r['changed_med']:>9.0f}")


if __name__ == "__main__":
    main()