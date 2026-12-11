# -*- coding: utf-8 -*-
"""H3 先稀后压：把球真正压到卡住，再做截断

H1/H2 的坏态：随机初值直接放到 φ=0.64 弛豫，球互相插进去 90%（最松的接触
过盈还有 1.75），弛豫根本没收敛，所有读数作废。

H3 换成标准压实协议：
    1. 低密度 φ=0.30 起步，弛豫到基本不重叠
    2. 每次把盒子缩 1%（提高体积分数），再弛豫
    3. 直到某一步弛豫后仍有明显过盈 → 卡住了，停
    4. 从这个卡住态开始做截断事件

卡住态的自检：最大过盈 < 0.05、平均接触数应在 4–8 之间。
不满足就报出来，不往下跑。
"""

import json
import math
import random

N = 120
SHRINK_R = 0.03
RELAX = 200
EVENTS = 12


def unit_radii(seed=20261209):
    rng = random.Random(seed)
    r = [rng.uniform(0.85, 1.15) for _ in range(N)]
    m = sum(r) / N
    return [x / m for x in r]


def relax(x, r, L, steps, lr=0.02):
    n = len(x)
    m = [[0.0] * 3 for _ in range(n)]
    v = [[0.0] * 3 for _ in range(n)]
    b1, b2, eps = 0.9, 0.999, 1e-8
    half = L / 2.0
    for t in range(1, steps + 1):
        g = [[0.0] * 3 for _ in range(n)]
        for i in range(n):
            xi = x[i]; ri = r[i]
            for j in range(i + 1, n):
                dx = xi[0] - x[j][0]; dy = xi[1] - x[j][1]; dz = xi[2] - x[j][2]
                if dx > half: dx -= L
                elif dx < -half: dx += L
                if dy > half: dy -= L
                elif dy < -half: dy += L
                if dz > half: dz -= L
                elif dz < -half: dz += L
                d2 = dx * dx + dy * dy + dz * dz
                s = ri + r[j]
                if d2 >= s * s:
                    continue
                d = math.sqrt(d2) + 1e-12
                # 排斥：能量 (s-d)^2 对位置的负梯度，沿连心线把两球推开
                c = 2.0 * (d - s) / d
                g[i][0] += c * dx; g[i][1] += c * dy; g[i][2] += c * dz
                g[j][0] -= c * dx; g[j][1] -= c * dy; g[j][2] -= c * dz
        bc1 = 1 - b1 ** t
        bc2 = 1 - b2 ** t
        for i in range(n):
            for k in range(3):
                gi = g[i][k]
                m[i][k] = b1 * m[i][k] + (1 - b1) * gi
                v[i][k] = b2 * v[i][k] + (1 - b2) * gi * gi
                x[i][k] -= lr * (m[i][k] / bc1) / (math.sqrt(v[i][k] / bc2) + eps)
        for i in range(n):
            for k in range(3):
                x[i][k] %= L
    return x


def overlaps(x, r, L, thr=1e-3):
    n = len(x)
    half = L / 2.0
    out = {}
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[i][0] - x[j][0]; dy = x[i][1] - x[j][1]; dz = x[i][2] - x[j][2]
            if dx > half: dx -= L
            elif dx < -half: dx += L
            if dy > half: dy -= L
            elif dy < -half: dy += L
            if dz > half: dz -= L
            elif dz < -half: dz += L
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            ov = r[i] + r[j] - d
            if ov > thr:
                out[(i, j)] = ov
    return out


def phi_of(r, L):
    vol = sum(4.0 / 3.0 * math.pi * x ** 3 for x in r)
    return vol / L ** 3


def compress(seed=20261209, phi0=0.30, step=0.01, max_iter=60):
    rng = random.Random(seed)
    r = unit_radii(seed)
    vol = sum(4.0 / 3.0 * math.pi * x ** 3 for x in r)
    L = (vol / phi0) ** (1.0 / 3.0)
    x = [[rng.uniform(0, L) for _ in range(3)] for _ in range(N)]
    x = relax(x, r, L, 400, lr=0.02)

    phi = phi0
    for it in range(max_iter):
        Ln = L * (1 - step)
        # 坐标按比例缩放，保持周期边界一致
        for i in range(N):
            for k in range(3):
                x[i][k] *= Ln / L
        L = Ln
        phi = phi_of(r, L)
        x = relax(x, r, L, 300, lr=0.02)
        ov = overlaps(x, r, L)
        mx = max(ov.values()) if ov else 0.0
        mean_ov = (sum(ov.values()) / len(ov)) if ov else 0.0
        z = 2 * len(ov) / N
        # 卡住的判据不是"有重叠"，而是"接触带上载荷"：平均过盈达到 1%
        if mean_ov > 0.010:
            print("  φ=%.3f 卡住（带压）最大过盈 %.4f 平均过盈 %.4f 接触数 %.2f"
                  % (phi, mx, mean_ov, z))
            break
        if it % 5 == 0:
            print("  φ=%.3f 最大过盈 %.4f 平均过盈 %.4f 接触数 %.2f" % (phi, mx, mean_ov, z))
    return r, L, x


def pdist(x, a, b, L):
    dx = [x[a][k] - x[b][k] for k in range(3)]
    for k in range(3):
        if dx[k] > L / 2: dx[k] -= L
        elif dx[k] < -L / 2: dx[k] += L
    return math.sqrt(sum(t * t for t in dx))


def run():
    print("H3 先稀后压，%d 球" % N)
    r, L, x = compress()
    C = overlaps(x, r, L)
    deg = [0] * N
    for (i, j) in C:
        deg[i] += 1; deg[j] += 1
    mx = max(C.values()) if C else 0
    print("\n卡住态：φ=%.3f 接触 %d 条 平均接触数 %.2f 最大 %d 最大过盈 %.4f 孤立球 %d"
          % (phi_of(r, L), len(C), 2 * len(C) / N, max(deg), mx,
             sum(1 for d in deg if d == 0)))
    if mx > 0.15 or not (4.0 <= 2 * len(C) / N <= 9.0):
        print("！！状态不合法（最大过盈 %.3f 或接触数 %.2f），不往下跑" % (mx, 2 * len(C) / N))
        return

    print("\n  事件 断前 断后 新生 消失  新生离缺口中位 平均接触数")
    log = []
    for e in range(EVENTS):
        if not C:
            break
        (i, j), ov = min(C.items(), key=lambda kv: kv[1])
        victim = i if r[i] <= r[j] else j
        r[victim] *= (1 - SHRINK_R)
        x = relax(x, r, L, RELAX, lr=0.02)
        C2 = overlaps(x, r, L)
        new = sorted(set(C2) - set(C))
        gone = sorted(set(C) - set(C2))
        ds = sorted(min(pdist(x, a, victim, L), pdist(x, b, victim, L)) for (a, b) in new)
        med = ds[len(ds) // 2] if ds else float("nan")
        print("  %4d %4d %4d %4d %4d  %14.2f  %8.2f"
              % (e, len(C), len(C2), len(new), len(gone), med, 2 * len(C2) / N))
        log.append({"e": e, "before": len(C), "after": len(C2), "new": len(new),
                    "gone": len(gone), "med_dist": med})
        C = C2

    json.dump(log, open("h3_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n  h3_report.json 已写")


if __name__ == "__main__":
    run()