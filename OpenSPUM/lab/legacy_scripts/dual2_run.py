# -*- coding: utf-8 -*-
"""
dual2_run.py —— 面簇自己的寿命

上一跑看到：同一段守恒动力学里，顶点块成员一个不换（J=1.00），
而面簇数在 125 上下无方向地抖。如果面簇有它自己的 τ 和寿命，
那"晶子"就成立了 —— 只是它不在顶点坐标里，在面坐标里。

这里给面簇做身份跟踪：用三角集合的 50% 重叠配对。
同时用同一步数的顶点块做对照。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM
from dual_run import triangles, face_clusters, seams

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000
LAGS = (50, 100, 250, 500, 1000, 2000)


def match(prev, parts, nid):
    out, used = [], set()
    for g in parts:
        best, bov = None, 0
        for i, (pg, cid) in enumerate(prev):
            if i in used:
                continue
            ov = len(g & pg)
            if ov > bov:
                best, bov = i, ov
        if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
            out.append((g, prev[best][1]))
            used.add(best)
        else:
            out.append((g, nid))
            nid += 1
    return out, nid


def track(kind="face", steps=STEPS, place="local"):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure", place=place)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"

    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    counts, maxsz = [], []
    for f in range(steps):
        e.step()
        if kind == "face":
            cl = face_clusters(triangles(e))
            parts = [frozenset(c) for c in cl]
        else:
            parts = [frozenset(g) for g in e.components() if len(g) > 1]
        m, nid = match(prev, parts, nid)
        for g, cid in m:
            hist[cid][f] = g
            born.setdefault(cid, f)
        prev = m
        if f % 250 == 0:
            counts.append(len(parts))
            maxsz.append(max((len(g) for g in parts), default=0))

    print(f"\n  {kind}（place={place}，{steps} 步）")
    print(f"     个数轨迹 {' '.join(map(str, counts))}")
    print(f"     最大 轨迹 {' '.join(map(str, maxsz))}")

    curve = {}
    for lag in LAGS:
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        curve[lag] = (js[len(js) // 2] if js else float("nan"), len(js))
    print("     lag  " + "  ".join(f"{l:>6}" for l in LAGS))
    print("     J    " + "  ".join(f"{curve[l][0]:>6.2f}" for l in LAGS))
    print("     样本 " + "  ".join(f"{curve[l][1]:>6}" for l in LAGS))

    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)
    print(f"     轨道 {len(hist)}  寿命 中位 {lifes[len(lifes) // 2]}"
          f" p90 {lifes[int(0.9 * len(lifes))]} 最长 {lifes[-1]}"
          f"   完整轨道 {len(clean)}"
          f" 活过2000步 {sum(1 for x in clean if x > 2000)}")
    return {"kind": kind, "counts": counts, "max": maxsz,
            "curve": {str(k): v[0] for k, v in curve.items()},
            "life_med": lifes[len(lifes) // 2],
            "clean": len(clean),
            "long": sum(1 for x in clean if x > 2000)}


if __name__ == "__main__":
    print("=" * 92)
    print("面簇 vs 顶点块：同一段动力学，两种划法的寿命")
    print("=" * 92)
    out = {"face": track("face"), "vertex": track("vertex")}
    json.dump(out, open("dual2_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\ndual2_report.json 已写")