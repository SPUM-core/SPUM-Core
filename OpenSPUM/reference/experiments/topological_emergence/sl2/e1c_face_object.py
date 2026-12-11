# -*- coding: utf-8 -*-
"""E1c 面簇到底是什么：一批三角，还是一片一直有人住的地方？

E1b 判 "面死 ≈ 边死 × 1.4" 稳定 → artifact。但这个比值必然稳定：
三角由三条边组成，任一变化即生死，比值只在"一个三角平均挂几条边"附近浮动。
它是算术后果，不含信息，不能用来判独立性。

真正该问的是另一件事。一个面簇在 t 与 t+Δ 都出现，可能是两种完全不同的情形：

  (甲) 同一批三角还在           → 三角 Jaccard 高
  (乙) 同一片顶点区域还被致密关系占着，里面的三角全换了
                                 → 三角 Jaccard 趋零，但顶点 Jaccard 仍高

(乙) 才是"位置由关系不断确认而持存"。判据：

    顶点 J 高（>0.60）且 三角 J 低（<0.35）   → 位置持存、关系全换 = 晶子
    顶点 J ≈ 三角 J                            → 簇只是三角的打包 = 粒度伪影（E1b 对）

另附开口度：一个簇的边里只属于一个三角的比例。开口 = 有对外端口。
按簇大小分层，看长存的到底是开口簇还是封口簇。
"""

import json
from collections import defaultdict

from observe import face_clusters, sizes, triangles
from verdict import ARTIFACT, ESTABLISHED, PARTIAL, row, table
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000
LAG = 100
BUCKETS = ((1, 1), (2, 4), (5, 9), (10, 99))


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def openness(g, cluster):
    """开口度：簇内边中只属于一个三角的比例。"""
    owner = defaultdict(int)
    for a, b, c in cluster:
        for e in ((a, b), (a, c), (b, c)):
            owner[e] += 1
    if not owner:
        return 0.0, 0
    open_edges = sum(1 for e, k in owner.items() if k == 1)
    return open_edges / len(owner), len(owner)


def bucket(n):
    for lo, hi in BUCKETS:
        if lo <= n <= hi:
            return f"{lo}" if lo == hi else f"{lo}-{hi}"
    return ">=" + str(BUCKETS[-1][1])


def main():
    print("=" * 78)
    print("E1c 面簇：位置持存，还是三角打包？")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    hist = {}          # 步 -> [簇]
    for f in range(STEPS):
        g.step()
        if f % LAG == 0:
            cs = face_clusters(g)
            hist[f] = [(c, vset(c)) for c in cs]

    steps = sorted(hist)
    acc = defaultdict(lambda: {"vt": [], "ft": [], "op": [], "n": 0})
    alive = []

    for i, t in enumerate(steps):
        if t + 0 not in hist:
            continue
        cur = hist[t]
        # 与 t 自身比，看同一时刻的"位置 vs 组合"无意义，故用向后 lag
        t2 = t + 0
        # 真正的跨时比较：t 与 t + LAG*k，这里用相邻采样（相隔 LAG 步）
        if i + 1 >= len(steps):
            continue
        nxt = hist[steps[i + 1]]
        used = set()
        for c, v in cur:
            best, bv = None, 0.0
            for j, (c2, v2) in enumerate(nxt):
                if j in used:
                    continue
                inter = len(v & v2)
                uni = len(v | v2)
                sc = inter / uni if uni else 0
                if sc > bv:
                    best, bv = j, sc
            if best is None or bv < 0.5:
                continue
            used.add(best)
            c2 = nxt[best][0]
            fj = len(set(c) & set(c2)) / len(set(c) | set(c2))
            op, ne = openness(g, c)
            b = bucket(len(c))
            acc[b]["vt"].append(bv)
            acc[b]["ft"].append(fj)
            acc[b]["op"].append(op)
            acc[b]["n"] += 1
            alive.append((len(c), bv, fj, op))

    print(f"\n  {'簇大小':<8}{'样本':>7}{'顶点J':>9}{'三角J':>9}"
          f"{'开口度':>9}{'持存(顶点J>.6且三角J<.35)':>14}")
    rows = []
    tot_v = tot_f = 0.0
    cnt = 0
    for lo, hi in BUCKETS:
        k = f"{lo}" if lo == hi else f"{lo}-{hi}"
        d = acc.get(k)
        if not d or not d["n"]:
            continue
        mv = sum(d["vt"]) / d["n"]
        mf = sum(d["ft"]) / d["n"]
        mo = sum(d["op"]) / d["n"]
        keep = sum(1 for vt, ft in zip(d["vt"], d["ft"])
                   if vt > 0.60 and ft < 0.35) / d["n"]
        print(f"  {k:<8}{d['n']:>7}{mv:>9.2f}{mf:>9.2f}{mo:>9.2f}"
              f"{100 * keep:>13.0f}%")
        tot_v += mv * d["n"]
        tot_f += mf * d["n"]
        cnt += d["n"]
    mv, mf = tot_v / cnt, tot_f / cnt
    print(f"  {'合计':<8}{cnt:>7}{mv:>9.2f}{mf:>9.2f}")

    if mv > 0.60 and mf < 0.35:
        verdict = ESTABLISHED
        note = "同一片顶点区域一直住着，三角全换"
    elif abs(mv - mf) < 0.15:
        verdict = ARTIFACT
        note = "簇就是那批三角的打包，无额外结构"
    else:
        verdict = PARTIAL
        note = "介于两者之间，需按大小分层看"

    big = [x for x in alive if x[0] >= 5]
    big_keep = sum(1 for _, vt, ft, _ in big if vt > 0.6 and ft < 0.35)
    print(f"\n  大簇（>=5 个三角）：{len(big)} 个样本，其中 "
          f"{big_keep} 个是'位置持存、关系全换'（{100 * big_keep / max(1, len(big)):.0f}%）")
    if big:
        print(f"  大簇开口度均值 {sum(o for *_, o in big) / len(big):.2f}"
              f"   小簇开口度均值 "
              f"{sum(o for n, *_, o in alive if n < 5) / max(1, sum(1 for x in alive if x[0] < 5)):.2f}")

    rows = [
        row("顶点 Jaccard", f"{mv:.2f}", "high" if mv > 0.6 else "low"),
        row("三角 Jaccard", f"{mf:.2f}", "low" if mf < 0.35 else "high"),
        row("面簇是什么", f"顶点J {mv:.2f} vs 三角J {mf:.2f}", verdict, note),
        row("大簇持存占比",
            f"{big_keep}/{len(big)}",
            "yes" if big and big_keep > 0.5 * len(big) else "no"),
    ]
    table(rows, "\n判决")

    json.dump({"verdict": verdict,
               "layers": {k: {"n": v["n"],
                              "vj": sum(v["vt"]) / v["n"],
                              "fj": sum(v["ft"]) / v["n"],
                              "open": sum(v["op"]) / v["n"]}
                          for k, v in acc.items()},
               "big_keep": [big_keep, len(big)]},
              open("e1c_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1c_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()