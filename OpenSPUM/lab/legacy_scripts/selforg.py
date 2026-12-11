# -*- coding: utf-8 -*-
"""selforg.py — 球球的自组织：没有优化器，只有局部规则。

三条局部规则
------------
1. 生长：每个球以自己的速率变大（可能性在扩张）
2. 排他：两个球重叠了，就各退一半（阻断是相互的，没有仲裁者）
3. 静止：退不动了就是锁死（结构是阻断积累出来的）

没有目标函数，没有全局调度，没有任何一个球知道整体长什么样。
然后看：它自己会长成什么。

对照的已知答案
--------------
随机密堆（RCP）在体积分数 ≈ 0.64 处锁死，平均接触数 Z ≈ 6。
这两个数**不写进代码**。如果跑出来了，说明局部规则是对的；
跑不出来，说明还缺一条规则。
"""

import math
import random


def build_box(n, phi=0.64, r=1.0):
    vol = n * (4.0 / 3.0) * math.pi * r ** 3 / phi
    return vol ** (1.0 / 3.0)


def run(n=100, seed=1, growth=1.004, resolve_iters=12, tol_jam=0.08, verbose=False):
    rng = random.Random(seed)
    box = build_box(n, 0.64, 1.0)
    r = 0.35
    pos = [[rng.uniform(0, box) for _ in range(3)] for _ in range(n)]

    steps = 0
    while r < 1.2:
        r *= growth
        steps += 1
        # 排他：重叠就各退一半，只看法向，不看全局
        worst = 0.0
        for _ in range(resolve_iters):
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
                    need = 2.0 * r
                    if d2 < need * need and d2 > 1e-18:
                        d = math.sqrt(d2)
                        ov = need - d
                        if ov > worst:
                            worst = ov
                        push = ov * 0.5 / d
                        pos[i][0] = (xi + dx * push) % box
                        pos[i][1] = (yi + dy * push) % box
                        pos[i][2] = (zi + dz * push) % box
                        pos[j][0] = (pos[j][0] - dx * push) % box
                        pos[j][1] = (pos[j][1] - dy * push) % box
                        pos[j][2] = (pos[j][2] - dz * push) % box
                        xi, yi, zi = pos[i]
            if worst < 1e-9:
                break
        if worst > tol_jam * r:
            break

    # 读数
    phi = n * (4.0 / 3.0) * math.pi * r ** 3 / box ** 3
    eps = 1.03 * 2 * r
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
            if dx * dx + dy * dy + dz * dz <= eps * eps:
                E += 1
                deg[i] += 1
                deg[j] += 1
    return {
        "seed": seed,
        "steps": steps,
        "r": r,
        "phi": phi,
        "Z": 2 * E / n,
        "maxdeg": max(deg),
        "deg": deg,
        "box": box,
        "worst": worst,
    }


def report_convergence():
    """两个旋钮：解重叠的能力 vs 判定锁死的容差。看密度被谁拉动。"""
    print()
    print("=" * 70)
    print("逼近极限：两个旋钮作用相反")
    print("=" * 70)

    print("A. 固定容差 0.05，只加解重叠的力气")
    print(f"{'解重叠迭代':>12}{'体积分数':>10}{'接触数 Z':>10}")
    print("-" * 34)
    for iters in (8, 20, 35):
        r = run(n=60, seed=1, resolve_iters=iters, tol_jam=0.05, growth=1.003)
        print(f"{iters:>12}{r['phi']:>10.3f}{r['Z']:>10.2f}")

    print()
    print("B. 固定力气 20，只收紧判定锁死的容差")
    print(f"{'残压容差':>12}{'体积分数':>10}{'接触数 Z':>10}")
    print("-" * 34)
    for tol in (0.10, 0.05, 0.02):
        r = run(n=60, seed=1, resolve_iters=20, tol_jam=tol, growth=1.003)
        print(f"{tol:>12.2f}{r['phi']:>10.3f}{r['Z']:>10.2f}")

    print()
    print("  两个旋钮方向相反：解重叠越强，能挤得越密；")
    print("  容差越严，越早认输（把『还能挤一挤』当成『锁死了』）。")
    print("  所以 0.64 不是靠调参调出来的，它要求两样都推到极限 ——")
    print("  而推到极限需要无穷多步。**模拟只能逼近，不能到达。**")


def main():
    print("=" * 70)
    print("球球自组织：只给生长 + 排他 + 静止，看它自己锁成什么样")
    print("=" * 70)
    print(f"{'种子':>6}{'长到 r':>9}{'体积分数':>10}{'接触数 Z':>10}{'最大度':>8}{'残压':>8}")
    print("-" * 52)

    rows = []
    for s in range(1, 7):
        r = run(seed=s)
        rows.append(r)
        print(f"{s:>6}{r['r']:>9.3f}{r['phi']:>10.3f}{r['Z']:>10.2f}"
              f"{r['maxdeg']:>8}{r['worst']:>8.3f}")

    phis = [r["phi"] for r in rows]
    Zs = [r["Z"] for r in rows]
    print()
    print(f"  体积分数：{min(phis):.3f} ~ {max(phis):.3f}  均值 {sum(phis)/len(phis):.3f}")
    print(f"  接触数 Z：{min(Zs):.2f} ~ {max(Zs):.2f}  均值 {sum(Zs)/len(Zs):.2f}")
    print(f"  对照组：随机密堆 RCP 的已知值 φ≈0.64、Z≈6 —— 这两个数没有写进代码。")
    print()

    # 度数分布
    deg = []
    for r in rows:
        deg.extend(r["deg"])
    hist = {}
    for x in deg:
        hist[x] = hist.get(x, 0) + 1
    print(f"  所有球的度数分布：{dict(sorted(hist.items()))}")
    print(f"  度数 ≥ 12 的球：{sum(1 for x in deg if x >= 12)} / {len(deg)}")
    print()

    # 不同初值锁到不同的结构吗
    import hashlib
    sigs = set()
    for r in rows:
        s = hashlib.md5(str(sorted(r["deg"])).encode()).hexdigest()[:8]
        sigs.add(s)
    print(f"  6 个初值 → {len(sigs)} 种不同的终态签名")
    print("  多于 1 种说明：自组织是**多稳态**的。同样的规则、同样的参数，")
    print("  不同的起点锁进不同的结构 —— 历史留在了几何里。")


if __name__ == "__main__":
    main()
    report_convergence()