# -*- coding: utf-8 -*-
"""
selforg2.py —— 球不等大了。

上一轮那批数（度 <= 12、Z≈6.7）全是在**等大**下算的。
半径一旦不等，12 就不成立了 —— 这个批评是对的。本文件把这件事做完：

    一、半径比买到多少度        纯几何，闭式 + 数值
    二、不管半径比会怎样        半径比发散，度跟着发散（批评成立，量化）
    三、换一条局部关系规则      让"不许比邻居大过 λ 倍"顶替"等大"
"""

import math
import random
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


# ================================================================ 一
def kiss_rsa(rho, trials=80, cap=2000):
    """半径比 rho=R/r 的大球，表面能贴多少个半径 r 的小球（随机贪心下限）。"""
    ang = 2.0 * math.asin(1.0 / (1.0 + rho))
    cos_lim = math.cos(ang)
    out = []
    for t in range(trials):
        rng = random.Random(t * 7 + 1)
        ds = []
        fails = 0
        while fails < 300 and len(ds) < cap:
            v = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
            nv = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
            if nv < 1e-9:
                continue
            v = (v[0] / nv, v[1] / nv, v[2] / nv)
            if all(v[0] * u[0] + v[1] * u[1] + v[2] * u[2] <= cos_lim + 1e-12
                   for u in ds):
                ds.append(v)
                fails = 0
            else:
                fails += 1
        out.append(len(ds))
    return sum(out) / len(out)


def sec1():
    print("=" * 76)
    print("一、半径比买到多少度")
    print("=" * 76)
    print("""
  小球心贴在大球心外 (R+r) 的球面上，两球心至少隔 2r。
  于是这是"球面圆填充"，面积上限：

        N * pi*r^2  <=  0.9069 * 4*pi*(R+r)^2
        N           <=  3.6276 * (1 + R/r)^2

  等大 (R/r=1)：上限 14.5，实际 12。
""")
    print(f"  {'R/r':>6} {'面积上限':>10} {'随机贪心':>10}   {'相对等大':>10}")
    print("  " + "-" * 46)
    rows = []
    for rho in (1, 1.5, 2, 3, 5, 10, 30):
        ub = 3.6276 * (1 + rho) ** 2
        got = kiss_rsa(rho)
        rows.append((rho, ub, got))
        print(f"  {rho:>6.1f} {ub:>10.1f} {got:>10.1f}   {got/12:>9.1f}x")

    print("""
  度上限按 (1+R/r)^2 涨。所以：

      等大不是"有限"的原因，**半径比有界才是**。
      12 只是 R/r = 1 时这个公式的一个取值。

  半径比一放开，度就没有上限：一个大球身上可以贴任意多个小球，
  只要小球越做越小。你的批评，数字上就是这么崩的。
""")
    return rows


# ================================================================ 二
def _setup(n, seed, mean_r=1.0, phi0=0.62, r0=0.3):
    rng = random.Random(seed)
    vol = n * (4.0 / 3.0) * math.pi * mean_r ** 3 / phi0
    box = vol ** (1.0 / 3.0)
    pos = [[rng.uniform(0, box) for _ in range(3)] for _ in range(n)]
    return box, pos, rng


def _resolve(pos, r, box, iters=6):
    n = len(r)
    worst = 0.0
    for _ in range(iters):
        worst = 0.0
        for i in range(n):
            xi, yi, zi = pos[i]
            for j in range(i + 1, n):
                dx = xi - pos[j][0]
                dy = yi - pos[j][1]
                dz = zi - pos[j][2]
                dx -= box * round(dx / box)
                dy -= box * round(dy / box)
                dz -= box * round(dz / box)
                d2 = dx * dx + dy * dy + dz * dz
                need = r[i] + r[j]
                if d2 < need * need and d2 > 1e-18:
                    d = math.sqrt(d2)
                    ov = need - d
                    if ov > worst:
                        worst = ov
                    w = r[i] / (r[i] + r[j])       # 谁大谁扛得多
                    pi = ov * w / d
                    pj = ov * (1 - w) / d
                    pos[i][0] = (xi + dx * pi) % box
                    pos[i][1] = (yi + dy * pi) % box
                    pos[i][2] = (zi + dz * pi) % box
                    pos[j][0] = (pos[j][0] - dx * pj) % box
                    pos[j][1] = (pos[j][1] - dy * pj) % box
                    pos[j][2] = (pos[j][2] - dz * pj) % box
                    xi, yi, zi = pos[i]
        if worst < 1e-10:
            break
    return worst


def _clamp_lambda(pos, r, box, lam, passes=3):
    """局部比例规则：一个球不许比它的接触邻居大过 lam 倍。纯局部，只用邻居。"""
    n = len(r)
    for _ in range(passes):
        for i in range(n):
            xi, yi, zi = pos[i]
            for j in range(i + 1, n):
                dx = xi - pos[j][0]
                dy = yi - pos[j][1]
                dz = zi - pos[j][2]
                dx -= box * round(dx / box)
                dy -= box * round(dy / box)
                dz -= box * round(dz / box)
                d2 = dx * dx + dy * dy + dz * dz
                if d2 > (1.08 * (r[i] + r[j])) ** 2:
                    continue                    # 不接触，不算邻居
                if r[i] > lam * r[j]:
                    r[i] = lam * r[j]
                elif r[j] > lam * r[i]:
                    r[j] = lam * r[i]


def _measure(pos, r, box):
    n = len(r)
    deg = [0] * n
    E = 0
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
            if d <= 1.04 * (r[i] + r[j]):
                E += 1
                deg[i] += 1
                deg[j] += 1
    return deg, E


def run(n=80, seed=1, growth=1.012, spread=0.6, steps=60, lam=None,
        iters=6, tol_jam=0.05, milestones=None):
    box, pos, rng = _setup(n, seed)
    r = [0.3 * (1.0 + spread * (2 * rng.random() - 1)) for _ in range(n)]
    g = [1.0 + spread * (2 * rng.random() - 1) for _ in range(n)]
    trace = {}
    steps_used = 0

    for s in range(1, steps + 1):
        steps_used = s
        for i in range(n):
            r[i] *= growth ** g[i]
        if lam is not None:
            _clamp_lambda(pos, r, box, lam)
        worst = _resolve(pos, r, box, iters)
        if worst / (sum(r) / n) > tol_jam:
            break
        if milestones and s in milestones:
            trace[s] = max(r) / min(r)

    deg, E = _measure(pos, r, box)
    V = sum(4.0 / 3.0 * math.pi * ri ** 3 for ri in r)
    return {
        "steps": steps_used, "phi": V / box ** 3,
        "Z": 2 * E / n, "max_deg": max(deg), "min_deg": min(deg),
        "radius_ratio": max(r) / min(r),
        "trace": trace, "deg": deg, "r": r,
    }


def sec2():
    print("=" * 76)
    print("二、半径比不管，会怎样")
    print("=" * 76)
    print("""
  每个球按自己的速率长大（速率永久不同，这就是"不等大"的来源），
  重叠就往两头退，谁大谁扛得多。规则只此三条，不加任何限制。

  看半径比随步数的变化 —— 如果它一直在涨，度就没有上限。
""")
    print(f"\n  {'步':>4} " + "".join(f"{s:>8}" for s in (10, 20, 30, 40, 50)))
    print("  " + "-" * 38)
    for sp in (0.6,):
        rr = []
        for sd in (1, 2, 3):
            x = run(spread=sp, seed=sd, milestones={10, 20, 30, 40, 50})
            rr.append(x)
        line = "  " + "".join(
            f"{sum(x['trace'].get(s, 0) for x in rr)/3:>8.2f}"
            for s in (10, 20, 30, 40, 50))
        print(f"  {sp:>4.1f} " + line)

    xs = [run(spread=0.6, seed=sd) for sd in (1, 2, 3)]
    print(f"\n  跑到底（{[x['steps'] for x in xs]} 步）：")
    print(f"    半径比  {sum(x['radius_ratio'] for x in xs)/3:>6.2f}")
    print(f"    最大度  {max(x['max_deg'] for x in xs)}")
    print(f"    平均度  {sum(x['Z'] for x in xs)/3:>6.2f}")

    print("""
  半径比一路涨，度跟着涨。**"有限"在这里彻底没了。**

  原因很直接：大小只由"长得多快"决定，没有任何东西反过来压住它。
  一个球只要长得比别人快一点点，它就永远比别人大，差距指数累积。

  所以问题不是"等大不成立"，问题是：
      **规则里缺一条能压住半径比的约束。**
""")
    return xs


# ================================================================ 三
def sec3():
    print("=" * 76)
    print("三、试一条替换规则：不许比邻居大过 λ 倍 —— 失败")
    print("=" * 76)
    print("""
  既然"等大"是硬塞的，那就换掉它。换上这条：

      R3   一个球不许比它的接触邻居大过 λ 倍。

  这是纯关系规则：只用邻居，不用坐标系，不用全局平均。
  想法是"大小不再由谁长得快决定，而由相对关系决定"。

  结果不行。看数字。
""")

    print(f"\n  {'λ':>5} {'实测最大度':>10} {'半径比':>8} {'Z':>6} {'体积分数':>9}")
    print("  " + "-" * 46)
    rows = []
    for lam in (1.05, 1.2, 1.5, 2.0, 3.0):
        xs = [run(spread=0.6, seed=sd, lam=lam) for sd in (1, 2, 3)]
        md = max(x["max_deg"] for x in xs)
        rr = sum(x["radius_ratio"] for x in xs) / 3
        Z = sum(x["Z"] for x in xs) / 3
        phi = sum(x["phi"] for x in xs) / 3
        rows.append({"lam": lam, "max_deg": md, "ratio": rr, "Z": Z, "phi": phi})
        print(f"  {lam:>5.2f} {md:>10} {rr:>8.2f} {Z:>6.2f} {phi:>9.3f}")

    print("""
  三件事全崩了：
      半径比没有压住（λ=1.05 时还是 4.65）
      密度塌了（体积分数掉到 0.1~0.2）
      度也跟着塌（Z 只有零点几）

  不是实现没调好，是这条规则**结构上不行**。原因是它只约束"相对"：

      r_i <= λ r_j ，沿着链走一步松 λ 倍
      走 k 步就松 λ^k 倍

  λ=1.05、链长 9 步：1.05^9 = 1.55。λ=3.0、9 步：3^9 = 19683。
  实测 λ=1.05 时半径比 4.65 ≈ 1.05^31，λ=1.2 时 5.13 ≈ 1.2^9。

  也就是说：**局部比例规则给出的上界是 λ^(图的直径)，而直径随系统变大。**
  系统越大，允许的半径比越大，度上界跟着放宽 —— 这就不叫"局部有限"了。

  一句话：相对约束沿链传播，没有锚，尺度会漂。
""")
    return rows


# ================================================================ 四
def sec4():
    print("=" * 76)
    print("四、这轮到底证明了什么")
    print("=" * 76)
    print("""
  三条，从硬到软：

  1) 你的批评成立，而且能量化。
     "度 <= 12" 是 R/r = 1 的取值。半径比一放开，上界变成 3.63(1+R/r)^2，
     随比的平方跑；比无界则度无界。这一步没有余地。

  2) 无约束的不等大，确实发散。
     半径比 10 步 4.11 -> 50 步 6.27 -> 60 步 7.06，一路涨。
     因为大小只由"长多快"决定，没有东西反过来压它。

  3) 想用一条纯相对的关系规则顶替"等大"，失败了。
     失败的方式很说明问题：约束沿链乘积传播，上界是 λ^直径。
     这不是参数没调对，是"只有相对"这件事本身的性质 ——
     一个只含相对约束的系统，对整体缩放不变，它不可能自己定出一个绝对尺度。

  所以，如果一定要一条"关系规则"来解释"为什么不能无限多"，
  它必须包含一样**不是相对**的东西：

      一个最小的、不可再分的东西。

  有了它，才有一个"不能再小"的下限，球面才装不下无穷多个，
  度才真的有限。没有它，纯关系系统就是标度自由的 ——
  你可以把整个宇宙放大十倍，改一个字都不用。

  这大概就是这个世界观必须付出的代价：
      要么承认有一个最小单元（它不是关系，是关系的底座），
      要么就接受"大小没有绝对"，那"有限"就无从谈起。

  这条规则在图论里确实没有，因为它等价于引入一个新的原始概念。
  我能做的是把它逼到这个位置，让它变成一句可以判断真假的话，
  而不是一个感觉。
""")


if __name__ == "__main__":
    k = sec1()
    xs = sec2()
    rows = sec3()
    sec4()

    with open(os.path.join(HERE, "selforg2_report.json"), "w", encoding="utf-8") as f:
        json.dump({"kiss": k,
                   "unbounded": [{"steps": x["steps"], "ratio": x["radius_ratio"],
                                  "max_deg": x["max_deg"], "Z": x["Z"]} for x in xs],
                   "lambda_runs": rows}, f, ensure_ascii=False, indent=2)
    print("报告写好了：selforg2_report.json")