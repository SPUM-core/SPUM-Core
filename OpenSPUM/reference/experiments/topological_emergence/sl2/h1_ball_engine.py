# -*- coding: utf-8 -*-
"""H1 球引擎：几何就是规则，断开与新生是同一次弛豫

状态只有三样：球的位置、半径、盒子（周期边界）。
关系不是存下来的，是每帧从"是否相切/过盈"里读出来的。

一次事件：
    1. 读出当前接触表（过盈 > 0 的对）
    2. 找"最松"的那条接触（过盈最小）—— 几何决定断哪条，不掷骰子
    3. 把这对球沿连心线互推 eps
    4. 全体按软球排斥弛豫到静止
    5. 再读接触表：断掉的、新生的，各是谁

问的是：断开之后，新边是不是必然出现？出现在哪里？
如果新边总是贴着断开处出现 → 截断确实是创生的来源
如果新边随机散落 → 这个模型里没有"截断→创生"的链条
"""

import json
import math
import random

N = 120
PHI = 0.64          # 体积分数，高于单分散的随机密堆阈值才会卡住
EPS_PUSH = 0.06     # 推开的位移
RELAX = 300         # 每次事件的弛豫步数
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


def relax(x, r, L, steps=300, lr=0.02):
    """软球排斥 + Adam，周期边界最小像"""
    n = len(x)
    m = [[0.0] * 3 for _ in range(n)]
    v = [[0.0] * 3 for _ in range(n)]
    b1, b2, eps = 0.9, 0.999, 1e-8
    half = L / 2.0
    for t in range(1, steps + 1):
        g = [[0.0] * 3 for _ in range(n)]
        for i in range(n):
            xi = x[i]
            ri = r[i]
            for j in range(i + 1, n):
                dx = xi[0] - x[j][0]
                dy = xi[1] - x[j][1]
                dz = xi[2] - x[j][2]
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


def run():
    r, L, x = build()
    print("球 %d 个，盒子边长 %.3f，体积分数 %.3f" % (N, L, PHI))
    x = relax(x, r, L, steps=600, lr=0.03)
    C = contacts(x, r, L)
    deg = [0] * N
    for (i, j) in C:
        deg[i] += 1; deg[j] += 1
    print("弛豫后接触 %d 条，平均接触数 %.2f，最大 %d，孤立球 %d 个"
          % (len(C), 2 * len(C) / N, max(deg), sum(1 for d in deg if d == 0)))

    print("\n  事件  断前  断后  新生  消失  新生最近距离(球径)  平均接触数")
    log = []
    for e in range(EVENTS):
        if not C:
            print("  接触全没了，停")
            break
        # 最松的接触
        weak = min(C.items(), key=lambda kv: kv[1])
        (i, j), ov = weak
        # 沿连心线互推
        dx = [x[i][k] - x[j][k] for k in range(3)]
        for k in range(3):
            if dx[k] > L / 2: dx[k] -= L
            elif dx[k] < -L / 2: dx[k] += L
        d = math.sqrt(sum(t * t for t in dx)) + 1e-12
        u = [t / d for t in dx]
        for k in range(3):
            x[i][k] = (x[i][k] + EPS_PUSH * u[k]) % L
            x[j][k] = (x[j][k] - EPS_PUSH * u[k]) % L
        x = relax(x, r, L, steps=RELAX, lr=0.02)
        C2 = contacts(x, r, L)
        new = set(C2) - set(C)
        gone = set(C) - set(C2)
        # 新边离断开处的距离
        dists = []
        for (a, b) in new:
            dd = min(math.dist([x[a][k] - x[i][k] for k in range(3)],
                               [0, 0, 0]),
                     math.dist([x[a][k] - x[j][k] for k in range(3)],
                               [0, 0, 0]))
            dists.append(dd)
        near = min(dists) if dists else float("nan")
        deg2 = [0] * N
        for (a, b) in C2:
            deg2[a] += 1; deg2[b] += 1
        print("  %4d  %4d  %4d  %4d  %4d  %17.2f  %8.2f"
              % (e, len(C), len(C2), len(new), len(gone), near, 2 * len(C2) / N))
        log.append({"e": e, "before": len(C), "after": len(C2),
                    "new": len(new), "gone": len(gone), "near": near})
        C = C2

    json.dump(log, open("h1_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n  h1_report.json 已写")


if __name__ == "__main__":
    run()