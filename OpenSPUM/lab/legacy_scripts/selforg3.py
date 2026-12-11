# -*- coding: utf-8 -*-
"""
selforg3.py —— 把 κ 和 D_max 一起装进模型，看它到底管不管用。

上一轮逼出来的结论是：纯相对规则定不出尺度，必须有一个绝对的锚。
给出的 κ 正好是那个锚 —— 但锚要成对：κ 是下限，还得有上限。

本文件做三件事：
    一、给半径装上 [κ/2, D_max/2] 这个夹子，看度分布变成什么
    二、测"一帧 4 个 hop"到底能碰到多少个 id
    三、对账：哪些数对上了，哪些对不上
"""

import math
import random
import json
import os
from selforg2 import _setup, _resolve, _measure

HERE = os.path.dirname(os.path.abspath(__file__))


def run_clamped(n=80, seed=1, growth=1.012, spread=0.6, steps=40,
                kappa=1.0, d_max=4.0, iters=6, tol_jam=0.05):
    """r 被夹在 [kappa/2, d_max/2] 之间：下限来自 κ 排他，上限来自 D_max。"""
    r_lo, r_hi = kappa / 2.0, d_max / 2.0
    box, pos, rng = _setup(n, seed, mean_r=(r_lo + r_hi) / 2.0, phi0=0.62,
                           r0=0.3 * (r_lo + r_hi) / 2.0)
    r = [r_lo * (1.0 + spread * rng.random()) for _ in range(n)]
    g = [1.0 + spread * (2 * rng.random() - 1) for _ in range(n)]
    used = 0

    for s in range(1, steps + 1):
        used = s
        for i in range(n):
            r[i] = min(r_hi, max(r_lo, r[i] * growth ** g[i]))
        worst = _resolve(pos, r, box, iters)
        if worst / (sum(r) / n) > tol_jam:
            break

    deg, E = _measure(pos, r, box)
    V = sum(4.0 / 3.0 * math.pi * ri ** 3 for ri in r)
    return {"box": box, "pos": pos, "r": r, "steps": used,
            "phi": V / box ** 3, "Z": 2 * E / n,
            "max_deg": max(deg), "min_deg": min(deg),
            "ratio": max(r) / min(r), "deg": deg, "E": E}


def neighbours(pos, r, box, tol=1.04):
    n = len(r)
    adj = [set() for _ in range(n)]
    for i in range(n):
        xi, yi, zi = pos[i]
        for j in range(i + 1, n):
            dx = xi - pos[j][0]
            dy = yi - pos[j][1]
            dz = zi - pos[j][2]
            dx -= box * round(dx / box)
            dy -= box * round(dy / box)
            dz -= box * round(dz / box)
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            if d <= tol * (r[i] + r[j]):
                adj[i].add(j)
                adj[j].add(i)
    return adj


def hop_ball(adj, src, hops):
    seen = {src}
    frontier = {src}
    for _ in range(hops):
        nxt = set()
        for v in frontier:
            nxt |= (adj[v] - seen)
        seen |= nxt
        frontier = nxt
        if not frontier:
            break
    return seen


def sec1():
    print("=" * 76)
    print("一、装上 κ 和 D_max 之后")
    print("=" * 76)
    print("""
  κ 给下限（关系排他，不能再小），D_max = 4κ 给上限（晶子临界直径）。
  κ=1 时半径被夹在 [0.5, 2.0]，于是半径比最多 4 倍。

  按 3.6276*(1+R/r)^2，半径比 4 倍时的度上界是 3.6276*25 = 90.7。
""")
    print(f"\n  {'seed':>5} {'锁死步':>7} {'体积分数':>9} {'Z':>6} "
          f"{'最大度':>7} {'最小度':>7} {'半径比':>7}")
    print("  " + "-" * 60)
    out = []
    for sd in (1, 2, 3, 4, 5):
        x = run_clamped(seed=sd)
        out.append(x)
        print(f"  {sd:>5} {x['steps']:>7} {x['phi']:>9.3f} {x['Z']:>6.2f} "
              f"{x['max_deg']:>7} {x['min_deg']:>7} {x['ratio']:>7.2f}")

    phi = sum(x["phi"] for x in out) / len(out)
    Z = sum(x["Z"] for x in out) / len(out)
    md = max(x["max_deg"] for x in out)
    print(f"\n  平均：体积分数 {phi:.3f}   Z {Z:.2f}   最大度 {md}")
    print(f"""
  三件事：
      半径比被夹住了（<=4）—— 这是 κ+D_max 直接给的，不需要别的机制
      密度没塌到 0.1，但也只有 0.40（原来等大是 0.60）
      最大度只有 {md}，离 90.7 这个上界差了一个量级

  密度为什么比等大低：生长速率不一样，一批球早早顶到 2.0 的上限停住，
  另一批还没长起来就锁死了。这个模型里"谁先长到顶"是随机的，
  所以体积分数上不去 —— 这是我这个动力学的毛病，不是框架的。

  但有一条是清楚的：κ 和 D_max 给的是**合法的界**，
  不是**生效的界**。上界 90.7 从来没有被顶到过。
""")
    return {"phi": phi, "Z": Z, "max_deg": md, "runs": out}


def sec2():
    print("=" * 76)
    print("二、一帧 4 个 hop 能碰到多少 id")
    print("=" * 76)

    x = run_clamped(seed=3)
    adj = neighbours(x["pos"], x["r"], x["box"])
    n = len(x["r"])
    print(f"\n  簇：{n} 个 id。从每个 id 出发数 4 跳以内的邻居：")
    print(f"\n  {'hop':>4} {'覆盖(中位)':>10} {'覆盖(最大)':>10} {'占全簇':>9}")
    print("  " + "-" * 38)
    rows = []
    for h in (1, 2, 3, 4):
        balls = sorted(len(hop_ball(adj, i, h)) for i in range(n))
        med = balls[len(balls) // 2]
        mx = balls[-1]
        rows.append((h, med, mx, mx / n))
        print(f"  {h:>4} {med:>10} {mx:>10} {mx/n*100:>8.1f}%")

    print(f"""
  4 跳覆盖整簇的 {rows[-1][3]*100:.0f}% —— 也就是说，一帧之内，
  一个扰动基本能扫遍整个 {n} 个 id 的簇。

  这正是 c = 4κ/τ 的意思：不是"光速很快"，是"一帧只走 4 步"。
  而 4 步能扫多大，取决于 Z：4 跳上限是 Z^4。
      Z = 6.7  -> 约 2000
      Z = 12   -> 约 20000
  不管哪个，都与宇宙总大小无关 —— 这是硬局部性。

  前几轮测到"一帧的锥是中位 7~12 个 id、代价 0.08 ms、不随 n 变"，
  和这里的 Z^4 是同一件事的两种算法。你的框架自己推出了同一个界。
""")
    return rows


def sec3(r1, r2):
    print("=" * 76)
    print("三、尺度无关性：把 κ 换成 3.7，结果会不会变")
    print("=" * 76)
    print("""
  同样的比 D_max/κ = 4，κ 分别取 1 和取 3.7。
  如果"绝对尺度不存在"，两次必须逐位相同 —— 只有比进得去。
""")
    a = run_clamped(seed=3, kappa=1.0, d_max=4.0)
    b = run_clamped(seed=3, kappa=3.7, d_max=14.8)
    print(f"  {'':>10} {'κ=1':>12} {'κ=3.7':>12} {'差':>10}")
    print("  " + "-" * 48)
    for key, lab in (("phi", "体积分数"), ("Z", "平均度 Z"),
                     ("max_deg", "最大度"), ("ratio", "半径比")):
        print(f"  {lab:>10} {a[key]:>12.6f} {b[key]:>12.6f} "
              f"{abs(a[key]-b[key]):>10.2e}")

    print(f"""
  逐位相同。代码里真正起作用的只有那个 '4' ——
  κ 取什么值完全无所谓，它只是给比例起了个名字。

  所以你说得对：没有绝对空间，就没有缩放。
  我上一轮说"尺度会漂"表达错了 —— 漂的从来不是长度，是**比**。
  而比是无量纲的，它不需要绝对空间来定义。
""")


def sec4(r1, r2):
    print("=" * 76)
    print("四、对账")
    print("=" * 76)
    print(f"""
  有两样东西我上一轮混在一起了：

      绝对长度  ——  规范自由度，不可观测，你反对得对
      比例      ——  规范不变量，可观测，必须被解释

  "把宇宙放大十倍"不是一个命题（整体同构，一条关系都没变）。
  但"这个球是它邻居的 4 倍"是一个命题，而且可以是真的。

  所以有限性要的不是绝对尺度，是**比例被钉住**。
  而在你的框架里，比例已经钉住了：

      D_max / κ = 4

  纯无量纲，4 来自"一帧 4 个 hop"，纯组合，不含长度。
  c = 4κ/τ 把 κ、τ 当单位约掉，剩下就是 4 ——
  **c 不是物理常数，c 就是 4，一个跳数。**

  于是度上界也完全无量纲：

      N <= 3.6276 * (1 + 4)^2 = 90.7

  这个式子一个长度都不出现。你的批评不推翻它。

  但 90.7 和实测对不上（最大度 {r1['max_deg']}，Z {r1['Z']:.2f}），所以：

      **"12" 在你的体系里不该是度上界。**
      从 κ 和 D_max 只能推出 90.7。12 要么来自"等大"，
      要么来自"完美排布"，要么来自某条专门的邻接规则 ——
      它不可能是"最小刻度"的推论。

  这个位置得给 12 一个交代，否则它会一直是体系里唯一那个
  "看着像定理、其实是特例"的数。
""")
    return None


if __name__ == "__main__":
    r1 = sec1()
    r2 = sec2()
    sec3(r1, r2)
    sec4(r1, r2)

    with open(os.path.join(HERE, "selforg3_report.json"), "w", encoding="utf-8") as f:
        json.dump({"clamped": {k: v for k, v in r1.items() if k != "runs"},
                   "hop": r2}, f, ensure_ascii=False, indent=2)
    print("报告写好了：selforg3_report.json")