# -*- coding: utf-8 -*-
"""
final_check.py —— 大容器上把"波动持存"和"净湮灭"量扎实

N=500 时长存的簇只有几十个，CV 和寿命都缺样本。放到 2000 再看：
    1. 谱的主体重心（p50/p90）在不在同一个位置
    2. 长存簇有多少、CV 分布长什么样、有没有钉住的
    3. 典型轨迹（挑一个中位 CV 的、一个高的）
    4. 净湮灭：每 200 步记一次"新生簇数 − 消亡簇数"，
       有多少个窗口是净减少的，幅度多大
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 2000
BETA = 0.004
WARM = 4000
FRAMES, EVERY = 400, 25
WINDOW = 8          # 每 8 帧 = 200 步算一个窗口


def run(seed):
    e = SPUM(n=N, seed=seed, beta=BETA, mode="closure")
    for _ in range(WARM):
        e.step()

    prev, nid = [], 0
    hist = defaultdict(list)
    birth_frame = {}
    death_frame = {}
    cnt = Counter()
    births, deaths = [], []

    for f in range(FRAMES):
        for _ in range(EVERY):
            e.step()
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        matched, used = {}, set()
        for g in parts:
            best, bov = None, 0
            for i, (pg, cid) in enumerate(prev):
                if i in used:
                    continue
                ov = len(g & pg)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
                cid = prev[best][1]
                used.add(best)
            else:
                cid = nid
                nid += 1
                birth_frame[cid] = f
                births.append(f)
            matched[cid] = g
            hist[cid].append(len(g))
        for i, (pg, cid) in enumerate(prev):
            if i not in used:
                death_frame[cid] = f
                deaths.append(f)
        prev = [(g, cid) for cid, g in matched.items()]

    sizes = sorted(k for k, v in cnt.items() for _ in range(v))
    tot = len(sizes)
    q = lambda p: sizes[min(tot - 1, int(p * tot))]

    long_ids = [c for c, h in hist.items() if len(h) * EVERY >= 3000]
    recs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        recs.append((sd / m if m else 0, c, m, max(h), h))
    recs.sort()

    print(f"N={N} β={BETA} seed={seed}  观察 {FRAMES * EVERY} 步")
    print(f"  谱：块数 {len(e.components())}  尺寸种类 {len(cnt)}  "
          f"p50 {q(0.5)}  p90 {q(0.9)}  p99 {q(0.99)}  max {sizes[-1]}")
    print(f"  谱系总数 {nid}，其中活过 3000 步 {len(recs)} 个"
          f"（占 {100 * len(recs) / max(1, nid):.0f}%）")
    if recs:
        cvs = sorted(r[0] for r in recs)
        pinned = sum(1 for x in cvs if x < 0.05)
        print(f"  长存簇 CV：中位 {cvs[len(cvs) // 2]:.2f}  "
              f"低位 {cvs[len(cvs) // 10]:.2f}  高位 {cvs[-1]:.2f}  "
              f"钉住(<0.05) {pinned}/{len(cvs)}")
        for tag, idx in (("最小波动", 0), ("中位", len(recs) // 2), ("最大波动", -1)):
            cvv, c, m, mx, h = recs[idx]
            print(f"  {tag} 簇：均值尺寸 {m:.1f}  峰 {mx}  CV {cvv:.2f}")
            print(f"    轨迹 {h[::10][:20]}")

    # 净湮灭
    bw = [0] * (FRAMES // WINDOW + 1)
    dw = [0] * (FRAMES // WINDOW + 1)
    for f in births:
        bw[f // WINDOW] += 1
    for f in deaths:
        dw[f // WINDOW] += 1
    net = [b - d for b, d in zip(bw, dw)]
    neg = sum(1 for x in net if x < 0)
    print(f"  净湮灭：{len(net)} 个窗口（每窗 {WINDOW * EVERY} 步），"
          f"其中净减少 {neg} 个（{100 * neg / len(net):.0f}%），"
          f"窗口净值 {net}")
    print(f"  总新生 {len(births)}，总消亡 {len(deaths)}，"
          f"净 {len(births) - len(deaths):+d}")
    print()
    return {"seed": seed, "p50": q(0.5), "p90": q(0.9), "p99": q(0.99),
            "max": sizes[-1], "kinds": len(cnt), "nid": nid,
            "long": len(recs),
            "cv_med": recs[len(recs) // 2][0] if recs else None,
            "cv_max": recs[-1][0] if recs else None,
            "pinned": sum(1 for r in recs if r[0] < 0.05),
            "window_net": net, "births": len(births), "deaths": len(deaths)}


out = [run(s) for s in (20261208, 20261209, 20261210)]
json.dump(out, open("final_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("final_report.json 已写")