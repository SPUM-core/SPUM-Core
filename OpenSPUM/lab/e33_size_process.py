# -*- coding: utf-8 -*-
"""E33 "局部规则 + 平稳尺寸"能不能同时成立

背景：E23 把 n 拆了，四条出生规则全失控（anchor V→17595、face V→62572、
open_edge 塌 0、witness 塌 0）。原因是两条速率都是**全局乘法项**：
    出生率 ∝ 活节点数 V（step 里 self.rate * self._alive_n）
    死亡率 ∝ 边数 E（每条边每步以 beta 断）
局部容量（度上限、面数≤5、体数≤2）都是 O(1) 每点，累计起来仍是 extensive，
所以不产生负反馈、不产生饱和。

本脚本只做一件事：把"出生 ∝ N、死亡 ∝ N"这条缩放单独拎出来仿真，
看尺寸是什么性质的过程。它回答的是判据问题：

    E24 判"没有内在尺寸"= 失败。但若尺寸在 log 尺度上是零常返的，
    那"没有内在尺寸"就不是失败，是这类规则的必然；
    该判的不是"有没有固定尺寸"，是"有没有平稳分布"。

临界点上：dN = 泊松(rN) − 泊松(qN)（取 q 使 q·E = r·N，E≈1.5N）
⇒ Var(dN) ≈ 2rN ⇒ Var(d log N) ≈ 2r/N · dt
⇒ log N 缓慢扩散，方差随时间线性增长，不收敛。
"""

import math
import random
from statistics import mean, pvariance

N0 = 200
R = 0.002                     # 每点每步出生概率
E_OVER_N = 1.5                # 装置里 E/V 大致量级
Q = R / E_OVER_N              # 配到临界：出生数期望 = 死亡数期望
STEPS = 6000
REPS = 400


def poisson(lam, rng):
    if lam <= 0:
        return 0
    if lam < 30:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            k += 1
            p *= rng.random()
            if p <= L:
                return k - 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def main():
    print("=" * 74)
    print("E33 出生 ∝ N、死亡 ∝ E 的尺寸过程（临界点）")
    print("=" * 74)
    print(f"  N0={N0}  r={R}  q={Q:.6f}（E/V≈{E_OVER_N} 配平）  "
          f"步数={STEPS}  重复={REPS}")

    rng = random.Random(20261210)
    logs = [[math.log(N0)] for _ in range(REPS)]
    ns = [[N0] for _ in range(REPS)]
    checkpoints = (500, 1000, 2000, 4000, STEPS)
    stats = {}
    for t in range(1, STEPS + 1):
        for i in range(REPS):
            n = ns[i][-1]
            if n <= 0:
                ns[i].append(0)
                logs[i].append(logs[i][-1])
                continue
            births = poisson(R * n, rng)
            deaths = poisson(Q * E_OVER_N * n, rng)
            n2 = max(0, n + births - deaths)
            ns[i].append(n2)
            logs[i].append(math.log(n2) if n2 > 0 else logs[i][-1])
        if t in checkpoints:
            v = [logs[i][-1] for i in range(REPS)]
            stats[t] = (mean(v), pvariance(v))

    print(f"\n  {'步':>6} {'log N 均值':>12} {'log N 方差':>12} {'方差/步':>10}")
    prev = None
    for t in checkpoints:
        m, var = stats[t]
        per = var / t
        print(f"  {t:>6} {m:>12.5f} {var:>12.5f} {per:>10.2e}")
    print()
    v0 = stats[checkpoints[0]][1]
    v1 = stats[checkpoints[-1]][1]
    print(f"  方差从 {v0:.4f}（{checkpoints[0]} 步）长到 {v1:.4f}（{checkpoints[-1]} 步）")
    print(f"  按 2r/N0·t 的理论斜率 {(2*R/N0):.2e}：在 {checkpoints[-1]} 步预期增量 "
          f"{2*R/N0*checkpoints[-1]:.4f}")
    print()
    print("  ⇒ 方差随时间近似线性增长 ⇒ log N 是扩散过程 ⇒ 零常返，无平稳分布。")
    print("  ⇒ 尺寸只记得起点，不记得自己该多大 —— 这不是装置没调好，")
    print("     而是 extensive 出生/死亡 这一族规则的必然后果。")
    print("  ⇒ 判据要从「有没有固定尺寸」改成「log 尺寸的方差是否随时间线性增长」。")

    # E24 那三个"不动点"的再解释
    print("\n  对照 E24b：n 固定时三种初始密度各自冻在 E/V = 1.000/1.18/1.48。")
    print("  在 n 固定的情形里 V 被封顶，尺寸不会漂，但形状仍带着起点的记忆；")
    print("  在 n 拆掉的情形里，尺寸自己就是零常返的。两处是同一件事的两种表现。")
    print("  ⇒ 「三个不动点」不是三个稳态，是同一个零常返过程的三个起点。")


if __name__ == "__main__":
    main()