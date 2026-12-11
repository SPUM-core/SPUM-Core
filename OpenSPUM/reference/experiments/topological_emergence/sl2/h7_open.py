# -*- coding: utf-8 -*-
"""H7 单开口：d0 个等球围成的环，能不能被一个等球补上？

H6 读数说明命题4 讲的是"单开口 + 边缘曲率容量"，不是随机多孔损伤。
本支把单开口还原成可检验的最简形式——

    d0 个等球，全部与中心等球相切（球心距 2），首尾相接成闭合环
    （相邻两球也相切）。问 d0 = 3…14 里哪些能无过盈闭合。

【2026-12-09 修订，按 AGT-001 复核意见】
  1. 范围从 3–9 扩到 3–14，把 d0=10–12 可闭合、13/14 过盈的读数纳入可复现路径；
  2. 冠环纬度（min/max）写入报告，不再只在正文转述；
  3. 解析判定的浮点比较加容差（0.5/sin(π/6) 会算出 1.0000000000000002，
     原先被 s<=1 误判为无解）。

【层级声明（复核意见的核心）】
  本脚本测的是**嵌入量**（L1：球心坐标、环能否在三维闭合并保持球心距 ≥2）。
  命题4 的 κ_g 是**组合量**（引理4：由边界面角与外角决定）。
  因此本读数不能回判命题4；它只说明"等球环的嵌入上限是 12"这一独立事实。
"""
import json
import math
import random

R = 2.0
TANGENT = 2.0
TOL = 5e-3
D0_RANGE = range(3, 15)


def energy_grad(P, w_rep=12.0):
    n = len(P)
    e = 0.0
    g = [[0.0, 0.0, 0.0] for _ in range(n)]
    for i in range(n):
        j = (i + 1) % n
        d = [P[i][k] - P[j][k] for k in range(3)]
        dist = math.sqrt(sum(c * c for c in d)) + 1e-12
        diff = dist - TANGENT
        e += diff * diff
        f = 2 * diff / dist
        for k in range(3):
            g[i][k] += f * d[k]
            g[j][k] -= f * d[k]
    for i in range(n):
        for j in range(i + 1, n):
            if j == (i + 1) % n or i == (j + 1) % n:
                continue
            d = [P[i][k] - P[j][k] for k in range(3)]
            dist = math.sqrt(sum(c * c for c in d)) + 1e-12
            ov = TANGENT - dist
            if ov > 0:
                e += w_rep * ov * ov
                f = -2 * w_rep * ov / dist
                for k in range(3):
                    g[i][k] += f * d[k]
                    g[j][k] -= f * d[k]
    return e, g


def project(P):
    for p in P:
        s = math.sqrt(sum(c * c for c in p))
        p[0] *= R / s
        p[1] *= R / s
        p[2] *= R / s


def relax(P, iters=6000, lr=0.01):
    for _ in range(iters):
        e, g = energy_grad(P)
        for i in range(len(P)):
            for k in range(3):
                P[i][k] -= lr * g[i][k]
        project(P)
    return energy_grad(P)[0]


def measure(P):
    n = len(P)

    def dist(i, j):
        return math.sqrt(sum((P[i][k] - P[j][k]) ** 2 for k in range(3)))

    cyc = [dist(i, (i + 1) % n) for i in range(n)]
    ov = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            if j == (i + 1) % n or i == (j + 1) % n:
                continue
            ov = max(ov, TANGENT - dist(i, j))
    lat = [math.degrees(math.asin(max(-1.0, min(1.0, P[i][2] / R)))) for i in range(n)]
    return max(cyc), min(cyc), max(0.0, ov), lat


def seed_config(k, tilt, rg):
    P = []
    for i in range(k):
        th = 2 * math.pi * i / k
        P.append([R * math.sin(tilt) * math.cos(th),
                  R * math.sin(tilt) * math.sin(th),
                  R * math.cos(tilt)])
    for p in P:
        p[0] += rg.uniform(-0.03, 0.03)
        p[1] += rg.uniform(-0.03, 0.03)
    project(P)
    return P


def main():
    print("=" * 78)
    print("H7 单开口：d0 个等球绕中心球闭合成环（嵌入量，非组合量）")
    print("=" * 78)
    print("  d0   环边min   环边max   非邻过盈   冠环纬度区间       判定")
    rows = []
    for k in D0_RANGE:
        best = None
        for tilt in (math.pi / 2, 1.2, 0.9, 0.6, 0.3):
            for seed in range(3):
                P = seed_config(k, tilt, random.Random(seed * 10 + k))
                relax(P)
                lmax, lmin, ov, lat = measure(P)
                score = abs(lmax - 2) + abs(lmin - 2) + ov
                if best is None or score < best[0]:
                    best = (score, lmax, lmin, ov, lat)
        _, lmax, lmin, ov, lat = best
        feasible = (ov < TOL and abs(lmax - 2) < TOL and abs(lmin - 2) < TOL)
        rows.append({"d0": k, "cycle_min": round(lmin, 4),
                     "cycle_max": round(lmax, 4), "overlap": round(ov, 4),
                     "lat_min": round(min(lat), 1), "lat_max": round(max(lat), 1),
                     "feasible": feasible})
        print("  %2d  %8.4f  %8.4f  %8.4f   %6.1f° ~ %6.1f°   %s"
              % (k, lmin, lmax, ov, min(lat), max(lat),
                 "可闭合" if feasible else "补不上"))

    print("\n  解析对照（平面解）：sinρ = 0.5/sin(π/d0) ≤ 1（容差 1e-9）⟹ d0 ≤ 6")
    for k in (5, 6, 7, 12, 13):
        s = 0.5 / math.sin(math.pi / k)
        print("    d0=%2d  sinρ=%.10f  %s" % (k, s, "有解" if s <= 1 + 1e-9 else "无解（>1）"))

    ok = [r["d0"] for r in rows if r["feasible"]]
    bad = [r["d0"] for r in rows if not r["feasible"]]
    print("\n  嵌入量读数：可闭合 d0 = %s；补不上 d0 = %s" % (ok, bad))
    print("  平面解上界 6；三维（冠环）上界 %s" % (max(ok) if ok else "—"))
    print("\n  层级声明：本读数属 L1 嵌入量，不可回判命题4 的组合量 κ_g。")

    json.dump({"note": "L1 嵌入量；κ_g 为组合量，不可互判",
               "rows": rows, "feasible": ok, "infeasible": bad},
              open("h7_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  h7_report.json 已写（含冠环纬度与 d0=3–14 全段）")


if __name__ == "__main__":
    main()