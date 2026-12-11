# -*- coding: utf-8 -*-
"""
closure_test.py —— 第三种模式：关系只在闭合时出生

cap 是"位子有限"，witness 是"事后没人见证就剪"。
这条是第三种读法：关系不能先单独出生，它一出生就得带着见证
（新节点同时连上两个人）。于是既不需要容量，也不需要事后回收。

它能不能同时给出三件事：
    谱连续 / 寿命随尺寸上升 / 有波动持存且不钉住
"""
import json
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
    sizes = [k for k, v in cnt.items() for _ in range(v)]
    sizes.sort()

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
            "E": Esum // FRAMES, "deg": 2 * (Esum // FRAMES) / N,
            "blocks": len(e.components()), "max": mx, "smode": smode,
            "nid": nid, "rows": rows, "sizes": len(set(sizes)),
            "cv_med": cvs[len(cvs) // 2] if cvs else None,
            "cv_max": cvs[-1] if cvs else None,
            "n_long": len(long_ids),
            "mid_end": sum(r["end"] for r in rows if r["lo"] >= 5)}


def cv(r):
    return f"{r['cv_med']:.2f}" if r["cv_med"] is not None else "-"


SEEDS = (20261208, 20261209, 20261210)

print("=" * 86)
print("closure 模式：换 β（没有容量这个输入）")
print("=" * 86)
print(f"  {'β':>7}{'关系数':>7}{'平均度':>7}{'块数':>6}{'最大':>6}{'谱宽度':>7}"
      f"{'众数':>10}{'CV':>7}{'中间活满':>9}")
print("  " + "-" * 66)
out = []
for beta in (0.001, 0.002, 0.004, 0.008, 0.016):
    rs = [measure("closure", beta, s) for s in SEEDS]
    out.append(rs)
    print(f"  {beta:>7.3f}{sum(r['E'] for r in rs) // 3:>7}"
          f"{sum(r['deg'] for r in rs) / 3:>7.2f}"
          f"{sum(r['blocks'] for r in rs) // 3:>6}"
          f"{sum(r['max'] for r in rs) // 3:>6}"
          f"{sum(r['sizes'] for r in rs) // 3:>7}"
          f"{'/'.join(str(r['smode']) for r in rs):>10}"
          f"{(sum(r['cv_med'] for r in rs if r['cv_med']) / max(1, sum(1 for r in rs if r['cv_med']))):>7.2f}"
          f"{sum(r['mid_end'] for r in rs):>9}")

print()
print("=" * 86)
print("closure 寿命表（中位步数 / 活满个数）")
print("=" * 86)
for i, beta in enumerate((0.001, 0.002, 0.004, 0.008, 0.016)):
    print(f"  β={beta:.3f}")
    for r in out[i]:
        line = f"    s{r['seed'] % 100:>3}  "
        for b in BINS:
            row = next((x for x in r["rows"] if x["lo"] == b[0]), None)
            tag = f"{b[0]}+" if b[1] > 10 ** 8 else f"{b[0]}-{b[1]}"
            line += (f"{tag}:{row['med']}/{row['end']}  " if row else f"{tag}:—  ")
        print(line + f"  CV {cv(r)}")

best = out[2]
json.dump([{k: v for k, v in r.items() if k != "sizes"} for r in best],
          open("closure_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\n  closure_report.json 已写")