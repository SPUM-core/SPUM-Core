# -*- coding: utf-8 -*-
"""E11 几何律 vs 设定：度数上限与刚性阈值，能不能从投影里自己长出来

背景：A4/A5 的裁定里，A4-3（度数上限）被判为"真正的设定"，理由是
"度数上限只来自 cap/wallk，无拓扑导出的上限"。这条推理把
"本装置未导出" 当成了 "不可导出"，且用了错误的语言（拓扑）去问一个几何问题。

本实验不含任何 cap、wallk、拓扑阈值。两枪：

  T1 吻数：不加任何度数上限，把球压实到卡住（标准压实协议，与 h3 同），
     看最大接触数自己停在哪、跨种子是否越过 12。
     若越不过 12，则"上限 12"就是开普勒吻数，不是设定。

  T2 刚性：对卡住态每个球做接触法向的线性分析（精确，无迭代）。
     球只有 3 个平动自由度（转动不改接触），所以：
       - rank(normals)=3  → 位置被定死（3 个接触 = 3 个约束），k>=3 是"决定"阈值
       - 正张成(positively span) → 真的被困住；三维至少需要 4 个法向才能正张成
     于是 k=3 决定但可逃（沿法向锥外走），k>=4 才困住。
     这两条都由投影几何给出，与任何拓扑规则无关。

输出：e11_report.json + 屏幕表
"""

import json
import math
import random

import h3_compress as H

SEEDS = [20261209, 20261210, 7]


def unit_dirs(n=4000):
    """球面上的斐波那契格点，用于测"是否存在同时远离所有接触的方向"。"""
    out = []
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        z = 1.0 - 2.0 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1.0 - z * z))
        th = ga * i
        out.append((rr * math.cos(th), rr * math.sin(th), z))
    return out


DIRS = unit_dirs(4000)


def minimum_image(x, i, j, L):
    d = [x[i][k] - x[j][k] for k in range(3)]
    h = L / 2.0
    for k in range(3):
        if d[k] > h:
            d[k] -= L
        elif d[k] < -h:
            d[k] += L
    return d


def normals_of(x, i, nbrs, L):
    out = []
    for j in nbrs:
        d = minimum_image(x, i, j, L)
        L2 = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) + 1e-15
        out.append((d[0] / L2, d[1] / L2, d[2] / L2))
    return out


def rank3(vs):
    """Gram-Schmidt 数秩，3 维够用。"""
    basis = []
    for v in vs:
        w = list(v)
        for b in basis:
            s = w[0] * b[0] + w[1] * b[1] + w[2] * b[2]
            w = [w[k] - s * b[k] for k in range(3)]
        ln = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2)
        if ln > 1e-7:
            basis.append([w[k] / ln for k in range(3)])
    return len(basis)


def escape_gain(vs):
    """max over 方向 的 min over 接触 的 (delta·n)。

    > 0 表示存在一个方向同时远离所有接触——球能走出去，没被困住。
    正张成的法向集合，这个值必然 <= 0。
    """
    best = -9.0
    for d in DIRS:
        m = 9.0
        for v in vs:
            t = d[0] * v[0] + d[1] * v[1] + d[2] * v[2]
            if t < m:
                m = t
                if m <= best:
                    break
        if m > best:
            best = m
    return best


def degrees(C, n):
    deg = [0] * n
    for (i, j) in C:
        deg[i] += 1
        deg[j] += 1
    return deg


def analyse(seed):
    r, L, x = H.compress(seed=seed)
    C = H.overlaps(x, r, L)
    n = len(x)
    phi = H.phi_of(r, L)
    ov = H.overlaps(x, r, L)
    ovmax = max(ov.values()) if ov else 0.0
    deg = degrees(C, n)
    adj = [[] for _ in range(n)]
    for (i, j) in C:
        adj[i].append(j)
        adj[j].append(i)

    hist = {}
    for d in deg:
        hist[d] = hist.get(d, 0) + 1

    rows = []
    for i in range(n):
        k = len(adj[i])
        if k == 0:
            rows.append({"i": i, "k": 0, "rank": 0, "gain": None, "trapped": None})
            continue
        vs = normals_of(x, i, adj[i], L)
        rk = rank3(vs)
        g = escape_gain(vs) if k <= 6 else None  # k 大时必被困，省时间
        trapped = None if g is None else (g <= 1e-9)
        rows.append({"i": i, "k": k, "rank": rk, "gain": g, "trapped": trapped})

    byk = {}
    for row in rows:
        k = row["k"]
        b = byk.setdefault(k, {"n": 0, "rank_lt3": 0, "rank3": 0, "trapped": 0, "escapable": 0})
        b["n"] += 1
        if row["rank"] >= 3:
            b["rank3"] += 1
        else:
            b["rank_lt3"] += 1
        if row["trapped"] is True:
            b["trapped"] += 1
        elif row["trapped"] is False:
            b["escapable"] += 1

    res = {"seed": seed, "n": n, "phi": phi, "ov_max": ovmax,
           "contacts": len(C), "Z": 2.0 * len(C) / n,
           "deg_max": max(deg), "deg_hist": {str(k): v for k, v in sorted(hist.items())},
           "by_k": {str(k): v for k, v in sorted(byk.items())}}
    return res


def run():
    out = []
    for s in SEEDS:
        print("\n===== seed %d =====" % s)
        out.append(analyse(s))
        r = out[-1]
        print("  φ=%.4f 接触 %d Z=%.2f 最大接触数 %d 最大过盈 %.4f"
              % (r["phi"], r["contacts"], r["Z"], r["deg_max"], r["ov_max"]))
        print("  度数分布: %s" % r["deg_hist"])

    print("\n================ 汇总 ================")
    print("种子   φ       Z     最大度数  超过12的球")
    gmax = 0
    over12 = 0
    tot = 0
    for r in out:
        gmax = max(gmax, r["deg_max"])
        over12 += sum(v for k, v in r["deg_hist"].items() if int(k) > 12)
        tot += r["n"]
        print("%6d  %.4f  %5.2f  %6d  %8d" % (r["seed"], r["phi"], r["Z"], r["deg_max"],
                                              sum(v for k, v in r["deg_hist"].items() if int(k) > 12)))
    print("\n%d 个球、%d 次压实，全程无任何度数上限" % (tot, len(out)))
    print("  见过的最大接触数: %d" % gmax)
    print("  接触数 > 12 的球: %d 个" % over12)

    print("\n---- k → 秩 / 可逃 的联合分布（合并全部种子）----")
    print(" k   球数   rank<3  rank=3   困住  可逃")
    agg = {}
    for r in out:
        for k, b in r["by_k"].items():
            a = agg.setdefault(int(k), {"n": 0, "rank_lt3": 0, "rank3": 0, "trapped": 0, "escapable": 0})
            for key in ("n", "rank_lt3", "rank3", "trapped", "escapable"):
                a[key] += b[key]
    for k in sorted(agg):
        a = agg[k]
        print("%2d  %5d  %6d  %6d  %5d  %4d" % (k, a["n"], a["rank_lt3"], a["rank3"],
                                                a["trapped"], a["escapable"]))

    print("\n判据：rank=3 → 位置被定死；困住 → 法向正张成（三维至少 4 个法向）")
    kmin_rank3 = min([k for k in agg if agg[k]["rank3"] > 0]) if agg else None
    kmin_trap = min([k for k in agg if agg[k]["trapped"] > 0]) if agg else None
    loopy = [k for k in agg if agg[k]["rank_lt3"] > 0]
    print("  出现 rank=3 的最小 k: %s" % kmin_rank3)
    print("  出现\"困住\"的最小 k: %s" % kmin_trap)
    print("  仍有 rank<3（可滑移）的 k: %s" % loopy)

    json.dump({"seeds": SEEDS, "runs": out, "deg_max_all": gmax,
               "balls_over_12": over12, "balls_total": tot, "agg_by_k": {str(k): v for k, v in agg.items()}},
              open("e11_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n  e11_report.json 已写")


if __name__ == "__main__":
    run()