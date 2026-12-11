# -*- coding: utf-8 -*-
"""E1e "开口"到底指什么：内部张着口，还是对外有端口？

E1d 用"簇内边只被一个三角用"作开口度，结论是长存簇全都不开口。
但那种开口度只是表面破碎度，不是端口。一个粒子若要扰动别人，
它需要的不是内部松散，而是对外还有连接。

故本实验同时记四个量，看长存簇到底长什么样：
    in_open   簇内边只属于一个三角的比例   （表面破碎度，E1d 那个）
    ext_ratio 指向簇外的边 / 全部触及簇的边 （对外端口占比）
    density   簇内边 / 顶点可能边          （内部密实度）
    k         顶点数

交叉表：寿命 x ext_ratio。判据：
    长存簇集中在 ext_ratio 高端 → 永恒粒子 = 内密外连，端口型开口
    长存簇集中在 ext_ratio 低端 → 永恒粒子 = 封闭球，与外界隔绝（那它扰动不了别人）
"""

import json
from collections import defaultdict

from observe import face_clusters
from verdict import PARTIAL, row, table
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


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def profile(g, cluster, v):
    owner = defaultdict(int)
    for a, b, c in cluster:
        for e in ((a, b), (a, c), (b, c)):
            owner[e] += 1
    internal = set(owner)
    in_open = sum(1 for k in owner.values() if k == 1) / len(owner) if owner else 0.0
    ext = 0
    for x in v:
        for y in g.adj[x]:
            if y not in v:
                ext += 1
    touch = len(internal) + ext
    ext_ratio = ext / touch if touch else 0.0
    k = len(v)
    density = len(internal) / (k * (k - 1) / 2) if k > 1 else 0.0
    return in_open, ext_ratio, density


def main():
    print("=" * 78)
    print("E1e 开口 = 表面破碎，还是对外端口？")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    tracks, done, nid = [], [], 0
    for f in range(1, STEPS + 1):
        g.step()
        if f % SAMPLE:
            continue
        cur = []
        for c in face_clusters(g):
            v = vset(c)
            io, er, de = profile(g, c, v)
            cur.append((c, v, io, er, de))
        used = set()
        for c, v, io, er, de in cur:
            best, bv = None, 0.0
            for i, tr in enumerate(tracks):
                if i in used:
                    continue
                un = len(v | tr["v"])
                sc = len(v & tr["v"]) / un if un else 0.0
                if sc > bv:
                    best, bv = i, sc
            if best is not None and bv >= MATCH:
                used.add(best)
                tr = tracks[best]
                tr["v"] = v
                tr["last"] = f
                tr["io"].append(io)
                tr["er"].append(er)
                tr["de"].append(de)
                tr["k"].append(len(v))
            else:
                nid += 1
                tracks.append({"id": nid, "v": v, "birth": f, "last": f,
                               "io": [io], "er": [er], "de": [de], "k": [len(v)]})
        done.extend(tr for tr in tracks if tr["last"] != f)
        tracks = [tr for tr in tracks if tr["last"] == f]
    done.extend(tracks)

    for tr in done:
        tr["life"] = tr["last"] - tr["birth"]
        tr["m_io"] = sum(tr["io"]) / len(tr["io"])
        tr["m_er"] = sum(tr["er"]) / len(tr["er"])
        tr["m_de"] = sum(tr["de"]) / len(tr["de"])
        tr["m_k"] = sum(tr["k"]) / len(tr["k"])

    lives = sorted((t["life"] for t in done), reverse=True)
    print(f"\n  轨道 {len(done)}，寿命中位 {lives[len(lives)//2]}，"
          f"p90 {lives[len(lives)//10]}，最长 {lives[0]}")

    # 三档 x 三档
    lb = lambda L: "long" if L > LONG else ("mid" if L > 500 else "short")
    eb = lambda r: "外连>0.5" if r > 0.5 else ("0.2-0.5" if r > 0.2 else "封闭<0.2")
    grid = defaultdict(int)
    for t in done:
        grid[(lb(t["life"]), eb(t["m_er"]))] += 1
    print(f"\n  {'':<8}{'外连>0.5':>10}{'0.2-0.5':>10}{'封闭<0.2':>10}")
    for k in ("long", "mid", "short"):
        print(f"  {k:<8}{grid[(k,'外连>0.5')]:>10}{grid[(k,'0.2-0.5')]:>10}"
              f"{grid[(k,'封闭<0.2')]:>10}")

    print(f"\n  {'寿命档':<8}{'条数':>7}{'均内开口':>10}{'均外连':>9}"
          f"{'均密度':>9}{'均顶点':>9}")
    for k in ("long", "mid", "short"):
        sel = [t for t in done if lb(t["life"]) == k]
        if not sel:
            continue
        n = len(sel)
        print(f"  {k:<8}{n:>7}"
              f"{sum(t['m_io'] for t in sel)/n:>10.2f}"
              f"{sum(t['m_er'] for t in sel)/n:>9.2f}"
              f"{sum(t['m_de'] for t in sel)/n:>9.2f}"
              f"{sum(t['m_k'] for t in sel)/n:>9.1f}")

    top = sorted(done, key=lambda t: -t["life"])[:10]
    print("\n  最长十条：")
    print(f"  {'寿命':>6}{'顶点':>6}{'内开口':>8}{'外连':>7}{'密度':>7}  顶点集前十二")
    for t in top:
        print(f"  {t['life']:>6}{t['m_k']:>6.1f}{t['m_io']:>8.2f}"
              f"{t['m_er']:>7.2f}{t['m_de']:>7.2f}  {sorted(t['v'])[:12]}")

    long_sel = [t for t in done if t["life"] > LONG]
    open_long = [t for t in long_sel if t["m_er"] > 0.5]
    if long_sel and len(open_long) / len(long_sel) > 0.5:
        verdict = "established"
        note = "长存簇多数对外有端口：内密外连"
    elif long_sel:
        verdict = PARTIAL
        note = f"长存 {len(long_sel)} 条，其中外连>0.5 的 {len(open_long)} 条"
    else:
        verdict = "refuted"
        note = "无长存簇"

    table([
        row("长存簇数", str(len(long_sel)), "ok"),
        row("长存且外连>0.5", f"{len(open_long)}", verdict, note),
        row("长存簇均外连",
            f"{sum(t['m_er'] for t in long_sel)/max(1,len(long_sel)):.2f}", "info"),
        row("长存簇均密度",
            f"{sum(t['m_de'] for t in long_sel)/max(1,len(long_sel)):.2f}", "info"),
    ], "\n判决")

    json.dump({"tracks": len(done),
               "grid": {f"{k[0]}|{k[1]}": v for k, v in grid.items()},
               "long": len(long_sel), "long_open": len(open_long),
               "verdict": verdict,
               "top": [{"life": t["life"], "k": round(t["m_k"], 1),
                        "in_open": round(t["m_io"], 2), "ext": round(t["m_er"], 2),
                        "density": round(t["m_de"], 2), "verts": sorted(t["v"])}
                       for t in top]},
              open("e1e_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1e_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()