# -*- coding: utf-8 -*-
"""E1d 永恒粒子搜索：寿命 × 开口度，同一张坐标。

用户的接口：真实物理的扰动主要来自"永恒粒子"，即稳定的晶子开口簇。

E1c 已知两件事：
    - 簇越大越持存（顶点区域一直住着人）
    - 簇越大越封口（开口度 1.00 → 0.30）
两者方向相反，所以"稳定"与"开口"未必同时成立。本实验直接测二维联合分布，
不做任何单指标筛选，看有没有落在"长存 + 开口"那一角的簇。

开口度 = 簇内边里只属于一个三角的比例（有对外端口的边）。
寿命 = 该簇的存在时长（步），用 50% 顶点重合规则连续追踪。

判据：
    存在少数（<10%）寿命 > 2000 步且开口度 > 0.6 的簇 → 永恒粒子候选成立
    长存簇全部封口（开口度 < 0.4）            → 换规则：粒子不是簇，是簇的边界
    没有长存簇                                → 此基底不生粒子，换嵌入
"""

import json
from collections import defaultdict

from observe import face_clusters
from verdict import ESTABLISHED, PARTIAL, REFUTED, row, table
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 16000
SAMPLE = 25
MATCH = 0.5
LONG = 2000
OPEN = 0.6


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def openness(cluster):
    owner = defaultdict(int)
    for a, b, c in cluster:
        for e in ((a, b), (a, c), (b, c)):
            owner[e] += 1
    if not owner:
        return 0.0
    return sum(1 for k in owner.values() if k == 1) / len(owner)


def main():
    print("=" * 78)
    print("E1d 永恒粒子：寿命 x 开口度")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    tracks = []      # 活着的轨道
    done = []        # 已结束的轨道
    nid = 0

    for f in range(1, STEPS + 1):
        g.step()
        if f % SAMPLE:
            continue
        cur = [(c, vset(c), openness(c)) for c in face_clusters(g)]
        used = set()
        for c, v, op in cur:
            best, bv = None, 0.0
            for i, tr in enumerate(tracks):
                if i in used:
                    continue
                ov = len(v & tr["v"])
                un = len(v | tr["v"])
                sc = ov / un if un else 0.0
                if sc > bv:
                    best, bv = i, sc
            if best is not None and bv >= MATCH:
                used.add(best)
                tr = tracks[best]
                tr["v"] = v
                tr["faces"] = c
                tr["last"] = f
                tr["sizes"].append(len(c))
                tr["opens"].append(op)
            else:
                nid += 1
                tracks.append({"id": nid, "v": v, "faces": c, "birth": f,
                               "last": f, "sizes": [len(c)], "opens": [op]})
        # 活着 = 本轮匹配上、或本轮刚出生。只看 used 会把新生儿当场判死。
        keep = [tr for tr in tracks if tr["last"] == f]
        done.extend(tr for tr in tracks if tr["last"] != f)
        tracks = keep

    done.extend(tracks)
    for tr in done:
        tr["life"] = tr["last"] - tr["birth"]
        tr["max_size"] = max(tr["sizes"])
        tr["mean_open"] = sum(tr["opens"]) / len(tr["opens"])
        tr["init_open"] = tr["opens"][0]

    lives = sorted((t["life"] for t in done), reverse=True)
    print(f"\n  轨道 {len(done)} 条，寿命中位 {lives[len(lives) // 2]} 步，"
          f"p90 {lives[len(lives) // 10]}，最长 {lives[0]}")

    grid = defaultdict(int)
    for t in done:
        ob = "open" if t["mean_open"] > OPEN else ("closed" if t["mean_open"] < 0.4 else "mid")
        lb = "long" if t["life"] > LONG else ("mid" if t["life"] > 500 else "short")
        grid[(lb, ob)] += 1
    print(f"\n  {'':<8}{'开口>0.6':>10}{'中间':>8}{'封口<0.4':>10}")
    for lb in ("long", "mid", "short"):
        print(f"  {lb:<8}{grid[(lb, 'open')]:>10}{grid[(lb, 'mid')]:>8}"
              f"{grid[(lb, 'closed')]:>10}")

    cand = [t for t in done if t["life"] > LONG and t["mean_open"] > OPEN]
    big_cand = [t for t in cand if t["max_size"] >= 5]
    print(f"\n  永恒粒子候选（寿命>{LONG} 且 开口>{OPEN}）：{len(cand)} 条"
          f"（占 {100 * len(cand) / len(done):.1f}%），其中最大尺寸>=5 的 {len(big_cand)} 条")
    if big_cand:
        b = max(big_cand, key=lambda t: t["life"])
        print(f"  最长一条：寿命 {b['life']} 步，最大 {b['max_size']} 面，"
              f"均开口 {b['mean_open']:.2f}，顶点 {len(b['v'])} 个")
        print(f"    顶点集：{sorted(b['v'])[:24]}{' ...' if len(b['v']) > 24 else ''}")

    # 按最大尺寸看寿命与开口的关系
    print(f"\n  {'簇大小':<10}{'条数':>7}{'寿命中位':>10}{'均开口':>9}{'长存占比':>10}")
    bins = ((1, 1), (2, 4), (5, 9), (10, 99))
    rows = []
    for lo, hi in bins:
        sel = [t for t in done if lo <= t["max_size"] <= hi]
        if not sel:
            continue
        ls = sorted(t["life"] for t in sel)
        mo = sum(t["mean_open"] for t in sel) / len(sel)
        lr = sum(1 for t in sel if t["life"] > LONG) / len(sel)
        k = f"{lo}" if lo == hi else f"{lo}-{hi}"
        print(f"  {k:<10}{len(sel):>7}{ls[len(ls) // 2]:>10}{mo:>9.2f}{100 * lr:>9.0f}%")

    long_all = [t for t in done if t["life"] > LONG]
    long_open = [t for t in long_all if t["mean_open"] > OPEN]
    if len(long_all) and len(long_open) / len(long_all) > 0.5:
        verdict = ESTABLISHED
        note = "长存簇里过半是开口的"
    elif long_all:
        verdict = PARTIAL
        note = f"长存 {len(long_all)} 条，其中开口 {len(long_open)} 条"
    else:
        verdict = REFUTED
        note = "此基底不生长存簇"

    rows = [
        row("轨道总数", str(len(done)), "ok"),
        row("寿命中位 / 最长", f"{lives[len(lives) // 2]} / {lives[0]}", "ok"),
        row("永恒粒子候选", f"{len(cand)} ({100 * len(cand) / len(done):.1f}%)",
            verdict, note),
        row("长存簇的开口性",
            f"{len(long_open)}/{len(long_all)}", "open" if len(long_open) > len(long_all) / 2 else "closed"),
    ]
    table(rows, "\n判决")

    json.dump({"tracks": len(done),
               "life_median": lives[len(lives) // 2],
               "life_max": lives[0],
               "grid": {f"{k[0]}|{k[1]}": v for k, v in grid.items()},
               "candidates": len(cand),
               "big_candidates": len(big_cand),
               "verdict": verdict,
               "top": [{"life": t["life"], "size": t["max_size"],
                        "open": t["mean_open"], "verts": sorted(t["v"])}
                       for t in sorted(done, key=lambda x: -x["life"])[:12]]},
              open("e1d_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1d_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()