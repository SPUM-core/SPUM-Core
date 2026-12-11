# -*- coding: utf-8 -*-
"""
cut_run.py —— 截断驱动的 openSPUM

本体换成用户给的那条：
    关系不是生出来的。三角形解体 → 断口 → 断口上的边失去约束 →
    新边被迫长出来（必然、局部）→ 新边又改变别处的约束 → 继续。

于是动力学只剩一条：截断。没有 β、没有容量、没有附着。
边数应该守恒（截断 −1、补位 +1），只有"接不上"时才会真少一条。

跑三件事：
    1. 边数守恒吗（cut / new / gone 三个计数器对不对得上）
    2. 从 closure 稳态出发，晶子还在不在（谱、持存、波动）
    3. 净湮灭：每 200 步一个窗口，有多少窗口是净减少
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 1000
SEED = 20261208
BURN = 4000        # 先用 closure 跑到稳态，当初始态
STEPS = 20000      # 截断驱动的步数
SAMPLE = 20


def spectrum_line(tag, e, cnt_hist=None):
    parts = e.components()
    sizes = sorted(len(g) for g in parts)
    if not sizes:
        print(f"    {tag}: 空")
        return {}
    q = lambda p: sizes[min(len(sizes) - 1, int(p * len(sizes)))]
    print(f"    {tag}: 块 {len(sizes)}  "
          f"尺寸 p50 {q(0.5)} p90 {q(0.9)} p99 {q(0.99)} max {sizes[-1]}  "
          f"关系 {len(e.edges())}")
    return {"blocks": len(sizes), "p50": q(0.5), "p90": q(0.9),
            "p99": q(0.99), "max": sizes[-1], "E": len(e.edges())}


e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(BURN):
    e.step()
print("=" * 76)
print(f"初始态：closure 跑 {BURN} 步（N={N}）")
print("=" * 76)
base = spectrum_line("稳态", e)
E0 = base["E"]

print()
print("=" * 76
      )
print(f"换成截断驱动，跑 {STEPS} 步（无 β，无容量，无附着）")
print("=" * 76)

prev, nid = [], 0
hist = defaultdict(list)
birth = {}
cnt = Counter()
splits, merges = [], []
Estep = []

for f in range(STEPS):
    e.cut_step()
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
    Estep.append(len(e.edges()))

st = e.stats
print(f"  截断 {st['cut']} 次，新边 {st['new']} 条，真断 {st['gone']} 条")
print(f"  边数：初始 {E0} → 末 {len(e.edges())}；"
      f"账：{E0} − {st['cut']} + {st['new']} − {st['gone']} = "
      f"{E0 - st['cut'] + st['new'] - st['gone']}")
print(f"  边数轨迹（每 {STEPS // 10} 步采样）："
      f"{[Estep[i] for i in range(0, STEPS, STEPS // 10)]}")
print()
after = spectrum_line("末态", e)

sizes = sorted(k for k, v in cnt.items() for _ in range(v))
tot = len(sizes) or 1
q = lambda p: sizes[min(tot - 1, int(p * tot))]
print(f"  全程尺寸谱：p50 {q(0.5)}  p90 {q(0.9)}  p99 {q(0.99)}  "
      f"max {sizes[-1]}  种类 {len(cnt)}")
print(f"  谱系 {nid} 个（{STEPS} 步内），平均寿命 {STEPS / max(1, nid):.0f} 步")

print()
print("=" * 76)
print("持存与波动")
print("=" * 76)
long_ids = [c for c, h in hist.items() if len(h) >= STEPS // 3]
cvs = []
for c in long_ids:
    h = hist[c]
    m = sum(h) / len(h)
    sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
    cvs.append((sd / m if m else 0, c, m, max(h), h))
cvs.sort()
print(f"  活过 {STEPS // 3} 步的簇 {len(cvs)} 个（占谱系 "
      f"{100 * len(cvs) / max(1, nid):.0f}%）")
if cvs:
    cs = [c[0] for c in cvs]
    print(f"  CV：中位 {cs[len(cs) // 2]:.2f}  高 {cs[-1]:.2f}  "
          f"钉住(<0.05) {sum(1 for x in cs if x < 0.05)}/{len(cs)}")
    for tag, idx in (("最静", 0), ("中位", len(cvs) // 2), ("最动", -1)):
        cvv, c, m, mx, h = cvs[idx]
        print(f"    {tag}：均值 {m:.1f} 峰 {mx} CV {cvv:.2f}  "
              f"轨迹 {h[::max(1, len(h) // 16)][:16]}")

print()
print("=" * 76)
print("净湮灭（每 200 步一窗）")
print("=" * 76)
W = 200
bw = Counter()
dw = Counter()
for c, bf in birth.items():
    bw[bf // W] += 1
for c, h in hist.items():
    ef = len(h) - 1
    if ef < STEPS - 1:
        dw[ef // W] += 1
nw = STEPS // W
net = [bw[i] - dw[i] for i in range(nw)]
neg = sum(1 for x in net if x < 0)
print(f"  窗口 {nw} 个，净减少 {neg} 个（{100 * neg / nw:.0f}%），"
      f"最负 {min(net)}，最正 {max(net)}")
print(f"  前 20 个窗口净值：{net[:20]}")

json.dump({"base": base, "after": after, "stats": st,
           "spectrum": {"p50": q(0.5), "p90": q(0.9), "p99": q(0.99),
                        "max": sizes[-1], "kinds": len(cnt)},
           "lineages": nid,
           "long": len(cvs),
           "cv_med": cvs[len(cvs) // 2][0] if cvs else None,
           "cv_max": cvs[-1][0] if cvs else None,
           "net_windows": net},
          open("cut_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\n  cut_report.json 已写")