# -*- coding: utf-8 -*-
"""
run_compare.py —— 两种模式摆一起

    mode="cap"      容量是输入（cap=6）
    mode="witness"  没有容量，靠"关系必须有第三方见证"

问四件事：
    1. witness 模式下网长什么样
    2. 还有没有"波动持存"
    3. 特征尺度动不动（换 β 看它跟不跟）
    4. 宽限期 grace 是不是在当"隐形容量"用

python run_compare.py
"""
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
WARM = 5000
FRAMES, EVERY = 200, 20
BINS = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 10 ** 9)]


def measure(mode, beta, seed, cap=6, init="edges", grace=0):
    e = SPUM(n=N, seed=seed, cap=cap, beta=beta, mode=mode,
             init=init, grace=grace)
    for _ in range(WARM):
        e.step()

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Esum = 0

    for _ in range(FRAMES):
        for _ in range(EVERY):
            e.step()
        Esum += len(e.edges())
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

    tail = {k: v for k, v in cnt.items() if k >= 3}
    smode = max(tail, key=tail.get) if tail else 2
    mx = max(cnt) if cnt else 0

    rows = []
    for lo, hi in BINS:
        ids = [c for c, s in birth.items() if lo <= s <= hi]
        if not ids:
            continue
        spans = sorted((len(hist[c]) - 1) * EVERY for c in ids)
        ends = sum(1 for c in ids if len(hist[c]) == FRAMES)
        rows.append({"lo": lo, "hi": hi, "n": len(ids),
                     "med": spans[len(spans) // 2], "end": ends})

    long_ids = [c for c, h in hist.items() if len(h) * EVERY >= 3000]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / m if m else 0)
    cvs.sort()

    return {"mode": mode, "beta": beta, "seed": seed, "grace": grace,
            "E": Esum // FRAMES, "blocks": len(e.components()), "max": mx,
            "smode": smode, "nid": nid, "rows": rows,
            "cv_med": cvs[len(cvs) // 2] if cvs else None,
            "n_long": len(long_ids),
            "mid_end": sum(r["end"] for r in rows if r["lo"] >= 5)}


def cv(r):
    return f"{r['cv_med']:.2f}" if r["cv_med"] is not None else "-"


print("=" * 80)
print("一、cap 模式 vs witness 模式（witness 从三角形初始态起步）")
print("=" * 80)
print(f"  {'配置':>18}{'关系数':>8}{'块数':>6}{'最大':>6}{'谱众数':>8}"
      f"{'长存CV':>8}{'中间活满':>10}")
print("  " + "-" * 72)

res = {}
for seed in (20261208, 20261209, 20261210):
    for mode, kw in (("cap", dict(init="edges")),
                     ("witness", dict(init="triangles", grace=0)),
                     ("witness-g20", dict(init="triangles", grace=20))):
        m = "witness" if mode.startswith("witness") else "cap"
        r = measure(m, 0.004, seed, **kw)
        res[(mode, seed)] = r
        print(f"  {mode + '/' + str(seed)[-2:]:>18}{r['E']:>8}{r['blocks']:>6}"
              f"{r['max']:>6}{r['smode']:>8}{cv(r):>8}{r['mid_end']:>10}")

print()
print("  寿命表（中位步数）：")
names = ["cap", "witness", "witness-g20"]
head = f"  {'出生尺寸':>10}"
for nm in names:
    for s in (20261208, 20261209, 20261210):
        head += f"{nm[:7] + str(s)[-2:]:>14}"
print(head)
for b in BINS:
    line = f"  {(f'{b[0]}-{b[1]}' if b[1] < 10 ** 9 else f'{b[0]}+'):>10}"
    for nm in names:
        for s in (20261208, 20261209, 20261210):
            row = next((x for x in res[(nm, s)]["rows"] if x["lo"] == b[0]), None)
            line += f"{(row['med'] if row else 0):>14}"
    print(line)

print("=" * 80)
print("二、witness 下换 β（三种子）")
print("=" * 80)
print(f"  {'β':>8}{'关系数':>8}{'块数':>6}{'最大':>6}{'谱众数':>8}"
      f"{'长存CV':>8}{'中间活满':>10}")
print("  " + "-" * 54)
for beta in (0.001, 0.002, 0.004, 0.008):
    rs = [measure("witness", beta, s, init="triangles") for s in
          (20261208, 20261209, 20261210)]
    print(f"  {beta:>8.3f}"
          + f"{sum(r['E'] for r in rs) // 3:>8}"
          + f"{sum(r['blocks'] for r in rs) // 3:>6}"
          + f"{sum(r['max'] for r in rs) // 3:>6}"
          + f"{rs[0]['smode']}/{rs[1]['smode']}/{rs[2]['smode']:>6}"
          + f"{(sum(r['cv_med'] for r in rs if r['cv_med']) / max(1, sum(1 for r in rs if r['cv_med']))):>8.2f}"
          + f"{sum(r['mid_end'] for r in rs):>10}")

print("=" * 80)
print("三、宽限期 grace 是不是在偷偷当容量用")
print("=" * 80)
print(f"  {'grace':>8}{'关系数':>8}{'块数':>6}{'最大':>6}{'谱众数':>8}"
      f"{'长存CV':>8}{'中间活满':>10}")
print("  " + "-" * 54)
for g in (0, 5, 20, 50, 200):
    rs = [measure("witness", 0.004, s, init="triangles", grace=g) for s in
          (20261208, 20261209, 20261210)]
    print(f"  {g:>8}"
          + f"{sum(r['E'] for r in rs) // 3:>8}"
          + f"{sum(r['blocks'] for r in rs) // 3:>6}"
          + f"{sum(r['max'] for r in rs) // 3:>6}"
          + f"{rs[0]['smode']}/{rs[1]['smode']}/{rs[2]['smode']:>6}"
          + f"{(sum(r['cv_med'] for r in rs if r['cv_med']) / max(1, sum(1 for r in rs if r['cv_med']))):>8.2f}"
          + f"{sum(r['mid_end'] for r in rs):>10}")