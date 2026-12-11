# -*- coding: utf-8 -*-
"""
stall_run.py —— 它到底是真停摆，还是只是慢

切块动力学要有"桥"才能启动：桥在稀疏的枝上，没有桥就没有可切的地方。
这里直接数每步有没有桥、切了几刀，再看 41 块那个平台是真平衡还是慢死。
"""
import random
from collections import Counter
from openspum_engine import SPUM
from piece_run import piece_step, bridges

STEPS = 30000


def build(kind, E, seed=20261208, n=500):
    e = SPUM(n=n, seed=seed, mode="closure")
    if kind == "closure":
        for _ in range(3000):
            e.step()
        return e
    e.adj = [set() for _ in range(n)]
    e.rng = random.Random(seed)
    rng = e.rng
    if kind == "triangles":
        while len(e.edges()) <= E - 3:
            a, b, c = rng.sample(range(n), 3)
            e._add(a, b); e._add(b, c); e._add(a, c)
    elif kind == "scatter":
        while len(e.edges()) < E:
            a, b = rng.sample(range(n), 2)
            e._add(a, b)
    elif kind == "clump":
        for i in range(40):
            for j in range(i + 1, 40):
                e._add(i, j)
        while len(e.edges()) < E:
            a, b = rng.sample(range(n), 2)
            e._add(a, b)
    return e


def go(kind, E, steps, label):
    e = build(kind, E)
    ok = stall = 0
    Btr, Etr = [], []
    for f in range(steps):
        if piece_step(e, "random"):
            ok += 1
        else:
            stall += 1
        if f % 500 == 0:
            Btr.append(len(e.components()))
            Etr.append(len(e.edges()))
    print(f"  {label:<14} 切成功 {ok:>6}  卡住 {stall:>6}"
          f"（{100 * stall / steps:.0f}%）  末块 {Btr[-1]}  末边 {Etr[-1]}")
    print(f"                 块数轨迹（每 3000 步）："
          f"{[Btr[i] for i in range(0, len(Btr), 6)]}")
    return ok, stall, Btr


print("=" * 80)
print("一、各初始结构的可切性")
print("=" * 80)
go("closure", 0, STEPS, "closure 稳态")
go("triangles", 854, STEPS, "随机三角堆")
go("scatter", 854, STEPS, "随机散边")
go("clump", 854, STEPS, "大团+散边")

print()
print("=" * 80)
print("二、closure 起步跑 30000 步：41 块那个平台稳不稳")
print("=" * 80)
e = build("closure", 0)
ok = stall = 0
trace = []
for f in range(STEPS):
    if piece_step(e, "random"):
        ok += 1
    else:
        stall += 1
    if f % 1000 == 0:
        trace.append(len(e.components()))
print(f"  切成功 {ok}  卡住 {stall}（{100 * stall / STEPS:.1f}%）")
print(f"  块数（每 1000 步）：{trace}")
print(f"  末态边数 {len(e.edges())}，块 {len(e.components())}，"
      f"最大块 {max((len(g) for g in e.components()), default=0)}")
sizes = sorted(len(g) for g in e.components())
print(f"  尺寸：{sizes}")