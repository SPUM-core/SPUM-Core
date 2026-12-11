# -*- coding: utf-8 -*-
"""
closure_check.py —— 把最好看的那组多跑，并且换容器

part A：五个种子，看"谱连续 + 中间活满"是不是撞运气
part B：N 200/500/1000，看尺寸谱跟不跟着容器走
        —— 跟 N 走，尺度就是容器给的；不跟 N 走，尺度是内生
"""
from collections import Counter, defaultdict
from openspum_engine import SPUM

BINS = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 10 ** 9)]


def measure(n, beta, seed, mode="closure", cap=6, warm=5000, frames=200, every=20):
    e = SPUM(n=n, seed=seed, cap=cap, beta=beta, mode=mode)
    for _ in range(warm):
        e.step()
    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Esum = 0
    for _ in range(frames):
        for _ in range(every):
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

    E = Esum // frames
    tail = {k: v for k, v in cnt.items() if k >= 3}
    smode = max(tail, key=tail.get) if tail else 2
    rows = []
    for lo, hi in BINS:
        ids = [c for c, s in birth.items() if lo <= s <= hi]
        if not ids:
            continue
        spans = sorted((len(hist[c]) - 1) * every for c in ids)
        rows.append({"lo": lo, "n": len(ids), "med": spans[len(spans) // 2],
                     "end": sum(1 for c in ids if len(hist[c]) == frames)})
    long_ids = [c for c, h in hist.items() if len(h) * every >= 3000]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append(sd / m if m else 0)
    cvs.sort()
    return {"E": E, "deg": 2 * E / n, "blocks": len(e.components()),
            "max": max(cnt) if cnt else 0, "smode": smode,
            "width": len(cnt), "rows": rows,
            "n_long": len(long_ids),
            "cv_med": cvs[len(cvs) // 2] if cvs else None,
            "pinned": sum(1 for c in cvs if c < 0.05),
            "mid_end": sum(r["end"] for r in rows if r["lo"] >= 5),
            "maxsize": max((len(g) for g in e.components()), default=0)}


def cvs(r):
    return f"{r['cv_med']:.2f}" if r["cv_med"] is not None else "-"


print("=" * 84)
print("A、closure 模式 β=0.004，五个种子")
print("=" * 84)
print(f"  {'seed':>10}{'关系数':>7}{'平均度':>7}{'块数':>6}{'最大':>6}{'谱宽':>6}"
      f"{'众数':>6}{'CV':>6}{'钉住':>5}{'中间活满':>9}")
print("  " + "-" * 60)
A = []
for seed in (20261208, 20261209, 20261210, 20261211, 20261212):
    r = measure(500, 0.004, seed)
    A.append(r)
    print(f"  {seed:>10}{r['E']:>7}{r['deg']:>7.2f}{r['blocks']:>6}{r['max']:>6}"
          f"{r['width']:>6}{r['smode']:>6}{cvs(r):>6}{r['pinned']:>5}{r['mid_end']:>9}")

print("\n  五种的寿命（中位/活满）：")
for r, seed in zip(A, (20261208, 20261209, 20261210, 20261211, 20261212)):
    line = f"    {seed % 100:>3}  "
    for b in BINS:
        row = next((x for x in r["rows"] if x["lo"] == b[0]), None)
        tag = f"{b[0]}+" if b[1] > 10 ** 8 else f"{b[0]}-{b[1]}"
        line += f"{tag}:{row['med']}/{row['end']}  " if row else f"{tag}:—  "
    print(line + f" CV {cvs(r)}")

print()
print("=" * 84)
print("B、换容器：N = 200 / 500 / 1000（β=0.004，两种子）")
print("=" * 84)
print(f"  {'N':>6}{'关系数':>7}{'平均度':>7}{'块数':>6}{'最大':>6}{'谱宽':>6}"
      f"{'众数':>6}{'CV':>6}{'中间活满':>9}")
print("  " + "-" * 58)
for n in (200, 500, 1000):
    for seed in (20261208, 20261209):
        r = measure(n, 0.004, seed)
        print(f"  {n:>6}{r['E']:>7}{r['deg']:>7.2f}{r['blocks']:>6}{r['max']:>6}"
              f"{r['width']:>6}{r['smode']:>6}{cvs(r):>6}{r['mid_end']:>9}")

print("""
  ⇒ 如果最大块、谱宽随 N 一起长大，那尺寸是容器给的（N 是另一个隐藏的输入）。
    如果它们在一个区间上停住，那尺度是过程自己定的。
""")