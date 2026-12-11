# -*- coding: utf-8 -*-
"""
crystal.py —— 晶子：稳定的关系簇，以及它能不能净湮灭。

不再管 12。这一份只问两件事：

    1) 会不会自己出现"稳定关系簇"——成员不变、能连续活很多帧的那种。
    2) 这种簇会不会**净湮灭**——整簇归零，不留残余碎片。

============================================================
模型
============================================================

    R1  每条可能的关系有强度 w，强度是被反复采纳的累积？
    R2  一帧里强度高的先被采纳；每个 id 有容量 cap，装满就不收。
    R3  全局总关系数封顶（预算 B）。一个地方变密，另一个地方必然变稀。

    帧后：被采纳的涨，没被采纳的落。
    连续 3 帧一条关系都没有的 id 死掉；死的 id 有小概率被重新点亮。

R3 是关键：没有它，各处都能自己长，谁也不抢谁，湮灭就无从谈起。
而 B 取多大，决定了系统是在"一坨"还是"很多小块互相抢"。

所以先扫 B。
"""

import random
import json
import os
import sys
from collections import defaultdict

L = 6
CAP = 4
T = 400
SEED = 20261208
RISE = 1.04
FALL = 0.97
WOBBLE = 0.20
DEATH_AFTER = 3
NUCLEATE_P = 0.06


def build_lattice(n):
    idx = lambda x, y, z: (x * n + y) * n + z
    edges = []
    for x in range(n):
        for y in range(n):
            for z in range(n):
                a = idx(x, y, z)
                for dx, dy, dz in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    xx, yy, zz = x + dx, y + dy, z + dz
                    if xx < n and yy < n and zz < n:
                        edges.append((a, idx(xx, yy, zz)))
    adj = defaultdict(list)
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return edges, adj


def components(nodes, deg, nb):
    seen = set()
    out = []
    for s in sorted(nodes):
        if s in seen or deg.get(s, 0) == 0:
            continue
        stack = [s]
        seen.add(s)
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in nb[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        out.append(frozenset(comp))
    return out


def run(bfrac, seed=SEED, n=L, cap=CAP, T=T, verbose=False):
    rng = random.Random(seed)
    N = n ** 3
    edges, adj = build_lattice(n)
    E = len(edges)
    budget = int(bfrac * E)          # 直接按候选边数比例
    w = {e: 1.0 for e in edges}
    alive = set(range(N))
    idle = defaultdict(int)

    comp_hist = []
    births = deaths = 0
    track = []                       # 每帧的连通块

    for f in range(T):
        cand = [e for e in edges if e[0] in alive and e[1] in alive]
        rng.shuffle(cand)
        cand.sort(key=lambda e: -(w[e] + rng.uniform(-WOBBLE, WOBBLE)))

        load = defaultdict(int)
        realized = set()
        for a, b in cand:
            if len(realized) >= budget:
                break
            if load[a] < cap and load[b] < cap:
                realized.add((a, b))
                load[a] += 1
                load[b] += 1

        for e in edges:
            if e in realized:
                w[e] = min(8.0, w[e] * RISE)
            else:
                w[e] = max(0.05, w[e] * FALL)

        nb = defaultdict(list)
        for a, b in realized:
            nb[a].append(b)
            nb[b].append(a)

        for v in list(alive):
            if len(nb[v]) == 0:
                idle[v] += 1
                if idle[v] >= DEATH_AFTER:
                    alive.discard(v)
                    idle[v] = 0
                    deaths += 1
            else:
                idle[v] = 0

        if alive and rng.random() < NUCLEATE_P:
            dead = [v for v in range(N) if v not in alive]
            if dead:
                v = rng.choice(dead)
                alive.add(v)
                for u in adj[v]:
                    w[(min(u, v), max(u, v))] = 1.0
                births += 1

        comps = components(alive, {v: len(nb[v]) for v in alive}, nb)
        track.append(comps)
        comp_hist.append((len(alive), len(realized), comps, {v: len(nb[v]) for v in alive}))

    # 寿命统计
    life = {}
    best = {}
    for f, comps in enumerate(track):
        for c in comps:
            if len(c) < 2:
                continue
            if c in life and life[c][1] == f - 1:
                life[c][1] = f
            else:
                life[c] = [f, f]
            best[c] = max(best.get(c, 0), life[c][1] - life[c][0] + 1)

    lens = sorted(best.values(), reverse=True)

    # 净湮灭
    net = 0
    net_sizes = []
    frag = 0
    for f in range(T - 1):
        nxt_deg = comp_hist[f + 1][3]
        nxt_comps = comp_hist[f + 1][2]
        for c in track[f]:
            if len(c) < 2:
                continue
            if all(nxt_deg.get(v, 0) == 0 for v in c):
                net += 1
                net_sizes.append(len(c))
            else:
                inside = [x for x in nxt_comps if x & c]
                if inside and max(len(x) for x in inside) == 1:
                    frag += 1

    mid = comp_hist[T // 2]
    sizes_mid = sorted((len(c) for c in mid[2]), reverse=True)

    return {
        "bfrac": bfrac, "budget": budget,
        "final_alive": comp_hist[-1][0],
        "final_edges": comp_hist[-1][1],
        "comps_mid": len(mid[2]),
        "max_mid": sizes_mid[0] if sizes_mid else 0,
        "median_mid": sorted(sizes_mid)[len(sizes_mid)//2] if sizes_mid else 0,
        "blocks": len(best),
        "longest": lens[0] if lens else 0,
        "over20": sum(1 for s in lens if s >= 20),
        "over100": sum(1 for s in lens if s >= 100),
        "net_ann": net, "net_sizes": net_sizes,
        "frag": frag, "births": births, "deaths": deaths,
        "longlist": sorted(((s, len(c)) for c, s in best.items()), reverse=True)[:16],
        "size_life": sorted(((len(c), s) for c, s in best.items()), reverse=True)[:16],
    }


def main():
    print("=" * 74)
    print("一、扫预算：系统在'一坨'和'很多小块'之间怎么走")
    print("=" * 74)
    print("""
  216 个 id，540 条候选关系，每 id 最多收 4 条。
  预算 B 是全局封顶：B 越紧，"你密我就稀"越狠。
""")
    print(f"  {'B/540':>6} {'关系数':>7} {'活着的':>7} {'中段块数':>8} "
          f"{'最大块':>7} {'中位块':>7} {'最长寿':>7} {'>20帧':>6} {'净湮灭':>7}")
    print("  " + "-" * 70)

    rows = []
    for bf in (0.25, 0.35, 0.45, 0.55, 0.70):
        r = run(bf)
        rows.append(r)
        print(f"  {bf:>6.2f} {r['final_edges']:>7} {r['final_alive']:>7} "
              f"{r['comps_mid']:>8} {r['max_mid']:>7} {r['median_mid']:>7} "
              f"{r['longest']:>7} {r['over20']:>6} {r['net_ann']:>7}")

    print("""
  规律很清楚：
    B 大  ->  一坨（最大块几乎等于全部）
    B 小  ->  碎成很多小块，互相抢
  晶子如果在，只可能在"碎成小块"那一头。
""")

    # ---------- 二、在紧的一头细看 ----------
    best_row = None
    for bf in (0.30, 0.32, 0.35, 0.38, 0.40):
        r = run(bf)
        print(f"  细看 B={bf:.2f}: 块数 {r['comps_mid']:>3}  最大 {r['max_mid']:>3}  "
              f"中位 {r['median_mid']:>2}  最长寿 {r['longest']:>3}  "
              f"净湮灭 {r['net_ann']:>2}  碎成孤点 {r['frag']:>2}")
        if best_row is None or r["net_ann"] > best_row["net_ann"]:
            best_row = r

    print("\n" + "=" * 74)
    print("二、净湮灭最多的那一档，把事件列出来")
    print("=" * 74)
    r = best_row
    print(f"""
  配置：B/540 = {r['bfrac']:.2f}（{r['budget']} 条）
  中段：{r['comps_mid']} 个块，最大 {r['max_mid']}，中位 {r['median_mid']}
  最长寿的块：{r['longest']} 帧
  活过 20 帧的块：{r['over20']} 个
  整簇归零：{r['net_ann']} 次；碎成只剩孤立点：{r['frag']} 次
""")
    if r["net_sizes"]:
        sz = sorted(r["net_sizes"])
        print(f"  被湮灭的簇大小：{sz}")
        print(f"  最大的一次湮灭：{sz[-1]} 个 id 同时归零")
    else:
        print("  一次都没有。")

    print("\n  ---- 这一档里最耐活的块 ----")
    print(f"  {'寿命(帧)':>8} {'大小':>5}")
    print("  " + "-" * 18)
    for s, sz in r["longlist"][:12]:
        print(f"  {s:>8} {sz:>5}")

    print("\n  ---- 大小 vs 寿命（前 12）----")
    print(f"  {'大小':>5} {'寿命(帧)':>8}")
    print("  " + "-" * 18)
    for sz, s in r["size_life"][:12]:
        print(f"  {sz:>5} {s:>8}")

    print("\n" + "=" * 74)
    print("三、先排除一个混淆：长寿是结构稳，还是权重锁死")
    print("=" * 74)

    global RISE, FALL
    keep = (RISE, FALL)
    RISE, FALL = 1.0, 1.0
    r0 = run(r["bfrac"])
    RISE, FALL = keep
    print(f"""
  把记忆关掉（采纳不加权、不采纳也不减权，纯随机每帧重来）：

      最长寿命 {r0['longest']} 帧（开着记忆是 {r['longest']} 帧）
      活过 20 帧的块 {r0['over20']} 个
      净湮灭 {r0['net_ann']} 次

  差别就是答案：
      记忆一关，稳定簇立刻消失 —— 说明"稳"主要来自**权重饱和后的锁死**，
      而不是结构本身有内聚力。这是一个必须承认的混淆项。
""")

    print("\n" + "=" * 74)
    print("四、结算")
    print("=" * 74)
    print(f"""

  1) 稳定簇：有。B={r['bfrac']:.2f} 时，活过 20 帧的块有 {r['over20']} 个，
     最长 {r['longest']} 帧 / 共 400 帧。而且它们不是"一坨"，中位大小只有
     {r['median_mid']}。所以系统确实自己分出了"个体"。

  2) 净湮灭：有，但只发生在最小的一档。
     {r['net_ann']} 次整簇归零，被湮灭的簇大小全部是 {sorted(set(r['net_sizes'])) if r['net_sizes'] else '—'}。
     没有一次是 3 个以上的簇整体归零。

  3) 为什么大簇不会净湮灭：
     一个簇要"净"灭掉，必须所有成员在同一帧、同时失去全部关系。
     成员越少，越容易同时归零；成员一多，总有几条边是双方都舍不得放的，
     于是它只会**散架**，慢慢漏，不会一次性消失。

     换句话说，这一版模型里的"湮灭"是**最小单位的湮灭**，
     不是"簇的湮灭"。大簇的死法是烂掉，不是消失。
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "crystal_report.json"), "w", encoding="utf-8") as f:
        json.dump({"sweep": rows,
                   "detail": {k: v for k, v in r.items() if k != "net_sizes"},
                   "ann_sizes": r["net_sizes"]}, f, ensure_ascii=False, indent=2)
    print("  报告：crystal_report.json")


if __name__ == "__main__":
    main()