# -*- coding: utf-8 -*-
"""
quantum_run.py —— 位子守恒，但位子可以转让

cut 模式冻住了：补位只在断口那块内完成，而"每边都有见证"的网没有桥，
剪不断，簇划分成了守恒量。

这里改一件事：截断释放的位子，在网的别的落点被占用。
    落点 weakest —— 补在最没见证的地方（位子流向最松处）
    落点 random  —— 随便落（位子自由扩散）
边数严格守恒：截断一条、补一条。

看它还会不会冻住，以及会不会出现净湮灭。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 1000
SEED = 20261208
BURN = 4000
STEPS = 20000


def run(place, seed=SEED):
    e = SPUM(n=N, seed=seed, beta=0.004, mode="closure", place=place)
    for _ in range(BURN):
        e.step()
    e.mode = "quantum"
    e0_parts = e.components()
    e0 = len(e0_parts)

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Etr, Btr = [], []

    for f in range(STEPS):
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
                birth[cid] = len(g)
            matched[cid] = g
            hist[cid].append(len(g))
        prev = [(g, cid) for cid, g in matched.items()]
        Etr.append(len(e.edges()))
        Btr.append(len(e.components()))

    sizes = sorted(k for k, v in cnt.items() for _ in range(v))
    tot = len(sizes) or 1
    q = lambda p: sizes[min(tot - 1, int(p * tot))]
    long_ids = [c for c, h in hist.items() if len(h) >= STEPS // 3]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append((sd / m if m else 0, c, m, max(h), h))
    cvs.sort()

    W = 200
    bw, dw = Counter(), Counter()
    for c, bf in birth.items():
        bw[bf // W] += 1
    for c, h in hist.items():
        ef = len(h) - 1
        if ef < STEPS - 1:
            dw[ef // W] += 1
    nw = STEPS // W
    net = [bw[i] - dw[i] for i in range(nw)]

    st = e.stats
    print("=" * 78)
    print(f"落点 = {place}   （N={N}, seed={seed}）")
    print("=" * 78)
    print(f"  截断 {st['cut']}，补位 {st['new']}，放不下 {st['fail']}；"
          f"边数 {Etr[0]} → {Etr[-1]}")
    print(f"  块数轨迹（每 {STEPS // 10} 步）："
          f"{[Btr[i] for i in range(0, STEPS, STEPS // 10)]}")
    print(f"  末态谱：p50 {q(0.5)} p90 {q(0.9)} p99 {q(0.99)} max {sizes[-1]}"
          f"  种类 {len(cnt)}")
    print(f"  谱系 {nid}，活过 {STEPS // 3} 步的 {len(cvs)} 个；"
          f"CV 中位 {cvs[len(cvs) // 2][0]:.2f} 高 {cvs[-1][0]:.2f}"
          f"  钉住 {sum(1 for c in cvs if c[0] < 0.05)}/{len(cvs)}")
    for tag, idx in (("最静", 0), ("中位", len(cvs) // 2), ("最动", -1)):
        cvv, c, m, mx, h = cvs[idx]
        print(f"    {tag}：均值 {m:.1f} 峰 {mx} CV {cvv:.2f}  "
              f"轨迹 {h[::max(1, len(h) // 14)][:14]}")
    print(f"  净湮灭窗口：{nw} 个里净减少 {sum(1 for x in net if x < 0)} 个"
          f"（{100 * sum(1 for x in net if x < 0) / nw:.0f}%），"
          f"最负 {min(net)} 最正 {max(net)}")
    return {"place": place, "stats": st, "blocks": Btr[::50],
            "p50": q(0.5), "p90": q(0.9), "max": sizes[-1],
            "lineages": nid, "long": len(cvs),
            "cv_med": cvs[len(cvs) // 2][0],
            "cv_max": cvs[-1][0],
            "pinned": sum(1 for c in cvs if c[0] < 0.05),
            "net": net}


out = [run("weakest"), run("random")]
json.dump(out, open("quantum_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\nquantum_report.json 已写")