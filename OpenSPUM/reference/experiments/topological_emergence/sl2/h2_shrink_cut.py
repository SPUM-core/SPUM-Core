# -*- coding: utf-8 -*-
"""H2 截断 = 球缩小，不是把球推开

H1 的教训：在固定体积的软球堆积里，把一对球推开只是弹性形变，
弛豫后接触表一条不变（435→435）。扰动被完全抹平。

所以截断必须在物质层面发生：球失去一点体积，那个位置的表面就没了。
缺口出现 → 周围的球必须塌进来 → 新接触是被迫的，不是另外加的规则。

事件：
    1. 读接触表
    2. 取过盈最小的那条（最松，几何决定）
    3. 把该边一端半径缩小 SHRINK 比例  ← 真正的截断
    4. 弛豫
    5. 读新接触表：新生的在哪、离缺口多远

判据（事前写死）：
    若新接触集中出现在缺口附近（距离 < 2 球径）→ 截断确实是创生源
    若新接触随机散落或为 0 → 不成立
"""

import json
import math
import random

N = 120
PHI = 0.64
SHRINK = 0.04
RELAX = 250
EVENTS = 12


def build(seed=20261209):
    rng = random.Random(seed)
    r = [rng.uniform(0.85, 1.15) for _ in range(N)]
    m = sum(r) / N
    r = [x / m for x in r]
    vol = sum(4.0 / 3.0 * math.pi * x ** 3 for x in r)
    L = (vol / PHI) ** (1.0 / 3.0)
    x = [[rng.uniform(0, L) for _ in range(3)] for _ in range(N)]
    return r, L, x


def relax(x, r, L, steps=250, lr=0.02):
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
                c = 2.0 * (s - d) / d / n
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


def contacts(x, r, L):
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
            if ov > 1e-3:
                out[(i, j)] = ov
    return out


def pdist(x, a, b, L):
    dx = [x[a][k] - x[b][k] for k in range(3)]
    for k in range(3):
        if dx[k] > L / 2: dx[k] -= L
        elif dx[k] < -L / 2: dx[k] += L
    return math.sqrt(sum(t * t for t in dx))


def run():
    r, L, x = build()
    print("球 %d，盒子 %.3f，体积分数 %.3f，每次截断缩 %.0f%%" % (N, L, PHI, SHRINK * 100))
    x = relax(x, r, L, steps=600, lr=0.03)
    C = contacts(x, r, L)
    print("弛豫后：接触 %d 条，平均接触数 %.2f\n" % (len(C), 2 * len(C) / N))

    print("  事件 断前 断后 新生 消失  新生离缺口中位(球径)  最远  平均接触数")
    log = []
    for e in range(EVENTS):
        if not C:
            break
        (i, j), ov = min(C.items(), key=lambda kv: kv[1])
        # 缩小的那一端：两球中半径较小的（材料少，截断代价小）
        victim = i if r[i] <= r[j] else j
        r[victim] *= (1 - SHRINK)
        x = relax(x, r, L, steps=RELAX, lr=0.02)
        C2 = contacts(x, r, L)
        new = sorted(set(C2) - set(C))
        gone = sorted(set(C) - set(C2))
        ds = []
        for (a, b) in new:
            d1 = pdist(x, a, victim, L)
            d2 = pdist(x, b, victim, L)
            ds.append(min(d1, d2))
        ds.sort()
        med = ds[len(ds) // 2] if ds else float("nan")
        far = ds[-1] if ds else float("nan")
        print("  %4d %4d %4d %4d %4d  %20.2f  %5.2f  %8.2f"
              % (e, len(C), len(C2), len(new), len(gone), med, far, 2 * len(C2) / N))
        log.append({"e": e, "before": len(C), "after": len(C2),
                    "new": len(new), "gone": len(gone),
                    "med_dist": med, "max_dist": far,
                    "new_pairs": [list(p) for p in new]})
        C = C2

    json.dump(log, open("h2_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n  h2_report.json 已写")


if __name__ == "__main__":
    run()