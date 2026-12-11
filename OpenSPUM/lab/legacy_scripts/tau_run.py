# -*- coding: utf-8 -*-
"""
tau_run.py —— 把"波动持存"变成一个可量的数

持存不是"不变"。一个块如果成员从来不变（Jaccard=1）是凝固；
如果 500 步就换光（Jaccard=0.2）那等于不存在，只是瞬时图案。
真正的持存应该有一个时间尺度 τ：成员以固定速率轮换，块本身还在。

这里对每个模型测两件事：
  τ  —— 成员重合度随滞后时间衰减的特征时间（Jaccard 落到 1/e 的 lag）
  寿命—— 一条轨道从出现到消失能活多久（中位／p90）
"""
import json
from collections import defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
STEPS = 16000
LAGS = (50, 100, 250, 500, 1000, 2000, 4000)


def match(prev, parts, nid):
    matched, used = [], set()
    for g in parts:
        best, bov = None, 0
        for i, (pg, cid) in enumerate(prev):
            if i in used:
                continue
            ov = len(g & pg)
            if ov > bov:
                best, bov = i, ov
        if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
            matched.append((g, prev[best][1]))
            used.add(best)
        else:
            matched.append((g, nid))
            nid += 1
    return matched, nid


def q(v, p):
    return v[min(len(v) - 1, int(p * len(v)))] if v else float("nan")


def measure(name, mode, init="edges", grace=0, burn=3000):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode=mode, init=init, grace=grace)
    for _ in range(burn):
        e.step()

    hist = defaultdict(dict)       # 轨道 -> {步: 成员集}
    born, died = {}, {}
    prev, nid = [], 0
    for f in range(STEPS):
        e.step()
        parts = e.components()
        m, nid = match(prev, parts, nid)
        for g, cid in m:
            hist[cid][f] = frozenset(g)
            born.setdefault(cid, f)
        prev = m
    for cid, d in hist.items():
        died[cid] = max(d)

    # Jaccard 随 lag 衰减
    curve = {}
    for lag in LAGS:
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        curve[lag] = q(sorted(js), 0.5)

    # 寿命（步）
    lifes = sorted(died[c] - born[c] + 1 for c in hist)
    # 只统计"没被观测窗口截断"的轨道：出生不在开头、死亡不在结尾
    clean = sorted(died[c] - born[c] + 1 for c in hist
                   if born[c] > 100 and died[c] < STEPS - 100)

    tau = None
    for lag in LAGS:
        if curve[lag] <= 0.368:
            tau = lag
            break

    print(f"\n  {name}")
    print("     lag " + "  ".join(f"{l:>6}" for l in LAGS))
    print("     J   " + "  ".join(f"{curve[l]:>6.2f}" for l in LAGS))
    print(f"     τ≈{tau} 步   寿命 中位 {q(lifes, 0.5)} p90 {q(lifes, 0.9)}"
          f" 最长 {lifes[-1]}"
          f"   完整观测的轨道 {len(clean)} 条，其中活过 3000 步"
          f" {sum(1 for x in clean if x > 3000)} 条")
    return {"name": name, "curve": curve, "tau": tau,
            "life_med": q(lifes, 0.5), "life_p90": q(lifes, 0.9),
            "life_max": lifes[-1], "tracks": len(hist),
            "clean": len(clean),
            "long": sum(1 for x in clean if x > 3000)}


if __name__ == "__main__":
    print("=" * 92)
    print(f"持存的时间尺度（N={N}, {STEPS} 步）")
    print("=" * 92)
    out = {}
    out["closure"] = measure("closure（生灭并存）", "closure")
    out["witness20"] = measure("witness g=20", "witness",
                               init="triangles", grace=20)
    out["local"] = measure("守恒本地再生", "quantum", burn=3000)
    json.dump(out, open("tau_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\ntau_report.json 已写")