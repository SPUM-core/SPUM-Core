# -*- coding: utf-8 -*-
"""E2b 阶段 4 前置核查：裂/并计数，以及"可相切的闭合体"到底有几个

三件事：
  1. cut 模式到底会不会合并分量（文档称永不合并，须实证）
  2. quantum place=alt 会不会合并（它随机选无共邻的点对，理论上能跨岛）
  3. χ=2 的岛有多少、随时间稳不稳 —— 合并落点若以"闭合度"为判据，
     就必须先知道有多少个闭合体可供相切

判据：
  合并次数 = 0  → 文档诊断成立，须改规则
  χ=2 的岛极少 → 即使能合并，也没有可相切的闭合体，阶段 4 与阶段 0 咬合
"""

import json
from collections import Counter, defaultdict

from observe import triangles
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
STEPS = 3000


def labels(g):
    lab = [-1] * g.n
    cur = 0
    for s in range(g.n):
        if lab[s] != -1 or not g.adj[s]:
            continue
        stack = [s]
        lab[s] = cur
        while stack:
            x = stack.pop()
            for y in g.adj[x]:
                if lab[y] == -1:
                    lab[y] = cur
                    stack.append(y)
        cur += 1
    return lab, cur


def events(prev, cur):
    """返回 (裂, 并)。裂: 一个旧块在新划分里分成多块；并: 多个旧块并成一块。"""
    fwd, back = defaultdict(set), defaultdict(set)
    for old, new in zip(prev, cur):
        # 两边都要跳过 -1：整块溶解成孤立点时全落到 -1，会被误算成合并
        if old < 0 or new < 0:
            continue
        fwd[old].add(new)
        back[new].add(old)
    split = sum(len(v) - 1 for v in fwd.values() if len(v) > 1)
    merge = sum(len(v) - 1 for v in back.values() if len(v) > 1)
    return split, merge


def chis(g):
    fs = triangles(g)
    owner = defaultdict(int)
    for a, b, c in fs:
        for e in ((a, b), (a, c), (b, c)):
            owner[e] += 1
    lab, k = labels(g)
    by = defaultdict(lambda: [0, 0, 0])
    seen = set()
    for x in range(g.n):
        if lab[x] >= 0:
            seen.add(x)
    for x in seen:
        by[lab[x]][0] += 1
    for x in seen:
        for y in g.adj[x]:
            if y in seen and x < y:
                by[lab[x]][1] += 1
    for t in fs:
        by[lab[t[0]]][2] += 1
    out = []
    for k2, (V, E, F) in by.items():
        if V > 2:
            out.append(V - E + F)
    return Counter(out)


def run(mode, place=None, steps=STEPS, tag=""):
    g = SPUM(n=N, seed=SEED, beta=0.004, mode=mode)
    if place:
        g.place = place
    prev, _ = labels(g)
    tot = [0, 0]
    for _ in range(steps):
        g.step()
        cur, _ = labels(g)
        s, m = events(prev, cur)
        tot[0] += s
        tot[1] += m
        prev = cur
    print(f"  {tag:<26}裂 {tot[0]:>5} 次   并 {tot[1]:>5} 次   "
          f"分量 {len(set(x for x in prev if x>=0)):>3}")
    return tot, prev


def main():
    print("=" * 78)
    print("E2b 阶段 4 前置核查")
    print("=" * 78)

    print("\n  [1] 裂 / 并计数（3000 步）")
    run("cut", None, STEPS, "cut（仅截断+同岛补位）")
    run("quantum", "local", STEPS, "quantum place=local")
    run("quantum", "weakest", STEPS, "quantum place=weakest")
    run("quantum", "alt", STEPS, "quantum place=alt（可跨岛）")
    run("closure", None, STEPS, "closure（无截断）")

    print("\n  [2] χ=2 的岛随时间（closure 稳态）")
    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(3000):
        g.step()
    hist = {}
    for f in range(1, 12001):
        g.step()
        if f % 2000 == 0:
            c = chis(g)
            v3 = sum(v for k, v in c.items() if True)
            print(f"    step {f+3000:>6}  3点以上岛 {v3:>3} 个，"
                  f"χ=2 的 {c.get(2,0):>2} 个，χ 分布 {dict(sorted(c.items()))}")
            hist[f] = dict(c)

    json.dump({"hist": {str(k): v for k, v in hist.items()}},
              open("e2b_merge.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e2b_merge.json 已写")


if __name__ == "__main__":
    main()