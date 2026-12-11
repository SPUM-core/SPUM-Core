# -*- coding: utf-8 -*-
"""
fuse_run.py —— 湮灭与创生绑成一件事

规则（无参数、无容量；边数与块数都严格守恒，每步硬校验）：

  1. 随便取两个彼此不相连的块 A、B（两个"晶子"），各取一点连一条边 → 融合。
     这就是湮灭：两个晶子合成一个。
  2. 融合体现在是一整块。从它内部找桥（不属于任何环的关系），
     断掉"最松"的那一条（两端关系数之和最小）→ 裂成两块。
     这就是创生：一个晶子析出。
  3. 裂出来的不是原来的 A、B，位置换了。下一步从新位置重来。

为什么这算"桥的截断与跨块新生绑成一件事"：
  融合用的那条边本身就是一条桥，它一出现就把两块焊住；
  而它一出现，块就变大，变大之后原来还能撑住的最松处撑不住了，于是被截断。
  截断又制造出新的两块，新的两块又要去找新的邻居 —— 循环不靠外加参数。

硬校验：每步之后边数必须不变、块数必须不变。任何一步不满足，直接报错停。
"""
import json
import sys
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 9000
LAGS = (50, 100, 250, 500, 1000, 2000, 4000)


def live_blocks(e):
    """有关系的连通块（孤立点不算晶子）。"""
    return [g for g in e.components() if len(g) > 1]


def bridges_in(e, nodes):
    """在 nodes 这个点集内部求桥（只走 nodes 内部的边）。"""
    idx, low, out, t = {}, {}, [], [0]
    for s in nodes:
        if s in idx or not (e.adj[s] & nodes):
            continue
        stack = [(s, -1, iter(e.adj[s] & nodes))]
        idx[s] = low[s] = t[0]
        t[0] += 1
        while stack:
            v, par, it = stack[-1]
            adv = False
            for w in it:
                if w == par:
                    continue
                if w in idx:
                    low[v] = min(low[v], idx[w])
                else:
                    idx[w] = low[w] = t[0]
                    t[0] += 1
                    stack.append((w, v, iter(e.adj[w] & nodes)))
                    adv = True
                    break
            if adv:
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[v])
                if low[v] > idx[u]:
                    out.append((min(u, v), max(u, v)))
    return out


def seams(e):
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def step(e, rule="loose"):
    """返回 (是否成功, 说明)。成功时边数、块数都不变。"""
    bl = live_blocks(e)
    if len(bl) < 2:
        return False, "只剩一块"
    i = e.rng.randrange(len(bl))
    j = e.rng.randrange(len(bl) - 1)
    if j >= i:
        j += 1
    A, B = bl[i], bl[j]

    a = list(A)[e.rng.randrange(len(A))]
    b = list(B)[e.rng.randrange(len(B))]
    if not e._add(a, b):
        return False, "连不上"
    e.stats["new"] += 1

    # 融合体
    merged = A | B
    cand = [p for p in bridges_in(e, merged) if p != (min(a, b), max(a, b))]
    if rule == "loose":
        cand.sort(key=lambda p: len(e.adj[p[0]]) + len(e.adj[p[1]]))
    else:
        cand.sort(key=lambda p: -(len(e.adj[p[0]]) + len(e.adj[p[1]])))
    for x, y in cand[:6]:
        e._del(x, y)
        parts = live_blocks(e)
        if len(parts) == len(bl) + 0:      # 断开后块数回到原值
            e.stats["cut"] += 1
            return True, (x, y)
        e._add(x, y)                       # 没裂开就撤回
    # 融合体里找不到能裂开的桥 → 撤销这次融合
    e._del(a, b)
    e.stats["new"] -= 1
    return False, "无桥可断（融合体太紧）"


def run(name, rule, steps=STEPS, verify_every=1):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    E0 = len(e.edges())
    B0 = len(live_blocks(e))
    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    blocks, sm, edges = [], [], []
    ok_n = fail_n = 0
    bad = None

    for f in range(steps):
        ok, info = step(e, rule)
        if ok:
            ok_n += 1
        else:
            fail_n += 1
        if f % verify_every == 0:
            E1, B1 = len(e.edges()), len(live_blocks(e))
            if E1 != E0 or B1 != B0:
                bad = (f, E0, E1, B0, B1, info)
                break
        parts = live_blocks(e)
        used, m = set(), []
        for g in parts:
            best, bov = None, 0
            for i, (pg, cid) in enumerate(prev):
                if i in used:
                    continue
                ov = len(g & pg)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
                m.append((g, prev[best][1]))
                used.add(best)
            else:
                m.append((g, nid))
                nid += 1
        for g, cid in m:
            hist[cid][f] = frozenset(g)
            born.setdefault(cid, f)
        prev = m
        if f % 500 == 0:
            blocks.append(len(parts))
            sm.append(seams(e))
            edges.append(len(e.edges()))

    print(f"\n  {name}（{steps} 步）")
    if bad:
        print(f"     ！！自检失败 {bad}")
        return {"name": name, "bad": bad}
    print(f"     自检通过：边数恒 {E0}，块数恒 {B0}")
    print(f"     有效步 {ok_n}  空步 {fail_n}"
          f"  截断 {e.stats['cut']}  新边 {e.stats['new']}")
    print(f"     块 {' '.join(map(str, blocks))}")
    print(f"     接缝 {' '.join(map(str, sm))}")

    curve = {}
    for lag in LAGS:
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        curve[lag] = js[len(js) // 2] if js else float("nan")
    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)
    sizes = sorted(len(g) for g, _ in prev)
    med = lambda v: v[len(v) // 2] if v else float("nan")

    print("     lag " + "  ".join(f"{l:>6}" for l in LAGS))
    print("     J   " + "  ".join(f"{curve[l]:>6.2f}" for l in LAGS))
    print(f"     寿命 中位 {med(lifes)} p90 {lifes[int(0.9 * len(lifes))]}"
          f" 最长 {lifes[-1]}  完整轨道 {len(clean)}"
          f" 活过3000步 {sum(1 for x in clean if x > 3000)}")
    print(f"     末态 p50 {med(sizes)} p90 {sizes[int(0.9 * len(sizes))]}"
          f" max {sizes[-1]} 种类 {len(Counter(sizes))}")
    return {"name": name, "E": E0, "B": B0, "ok": ok_n, "fail": fail_n,
            "blocks": blocks, "seams": sm, "curve": curve,
            "life_med": med(lifes),
            "clean": len(clean), "long": sum(1 for x in clean if x > 3000),
            "p50": med(sizes), "p90": sizes[int(0.9 * len(sizes))],
            "max": sizes[-1], "kinds": len(Counter(sizes)),
            "stats": e.stats}


if __name__ == "__main__":
    print("=" * 92)
    print(f"湮灭—创生配对（N={N}，块数、边数每步硬校验）")
    print("=" * 92)
    out = {}
    out["loose"] = run("裂在最松处", "loose")
    out["tight"] = run("裂在最紧处", "tight")
    json.dump(out, open("fuse_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nfuse_report.json 已写")