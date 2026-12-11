# -*- coding: utf-8 -*-
"""
fuse2_run.py —— 只挑"能被裂开"的块，跑长一点，盯尺寸漂移

上一版 80% 的步是空步：随机挑的两块里，融合体根本没有桥可断
（那种块是 2-连通的刚体，裂不开）。这不是物理失败，是挑选方式太粗。

这一版先把全图的桥算出来，只从"内部有桥"的块里挑。
块数、边数、接缝仍然严格守恒，每步校验。
另外每 1000 步记一次最大块，看尺寸谱是不是在往"一个巨块 + 一堆碎片"漂。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 20000


def live_blocks(e):
    return [g for g in e.components() if len(g) > 1]


def bridges_all(e, allowed=None):
    """全图（或指定点集内）的桥。"""
    idx, low, out, t = {}, {}, [], [0]
    nodes = allowed if allowed is not None else range(N)
    for s in nodes:
        if s in idx:
            continue
        nb = e.adj[s] if allowed is None else (e.adj[s] & allowed)
        if not nb:
            continue
        stack = [(s, -1, iter(nb))]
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
                    stack.append((w, v, iter(e.adj[w] if allowed is None
                                             else (e.adj[w] & allowed))))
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


def step(e):
    bl = live_blocks(e)
    if len(bl) < 2:
        return False
    br = bridges_all(e)
    if not br:
        return False
    have = defaultdict(int)
    where = {}
    for x, y in br:
        k = None
        for g in bl:
            if x in g:
                k = id(g)
                break
        if k is not None:
            have[k] += 1
            where.setdefault(k, g)
    pool = [where[k] for k in have if have[k] >= 1]
    if len(pool) < 2:
        return False

    A = pool[e.rng.randrange(len(pool))]
    B = pool[e.rng.randrange(len(pool))]
    if A is B:
        return False
    a = list(A)[e.rng.randrange(len(A))]
    b = list(B)[e.rng.randrange(len(B))]
    if not e._add(a, b):
        return False
    e.stats["new"] += 1

    merged = A | B
    cand = [p for p in bridges_all(e, merged)
            if p != (min(a, b), max(a, b))]
    # 裂在最松处：两端关系数之和最小
    cand.sort(key=lambda p: len(e.adj[p[0]]) + len(e.adj[p[1]]))
    for x, y in cand[:6]:
        e._del(x, y)
        if len(live_blocks(e)) == len(bl):
            e.stats["cut"] += 1
            return True
        e._add(x, y)
    e._del(a, b)
    e.stats["new"] -= 1
    return False


def run(steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    E0 = len(e.edges())
    B0 = len(live_blocks(e))
    S0 = seams(e)
    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    ok_n = fail_n = 0
    trace = []
    bad = None

    for f in range(steps):
        if step(e):
            ok_n += 1
        else:
            fail_n += 1
        E1, B1, S1 = len(e.edges()), len(live_blocks(e)), seams(e)
        if E1 != E0 or B1 != B0 or S1 != S0:
            bad = (f, E0, E1, B0, B1, S0, S1)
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
        if f % 1000 == 0:
            sz = sorted(len(g) for g, _ in m)
            trace.append((f, len(sz), sz[len(sz) // 2],
                          sz[int(0.9 * len(sz))], sz[-1]))

    print(f"\n  湮灭—创生（只挑有桥的块，{steps} 步）")
    if bad:
        print(f"     ！！守恒被破坏：{bad}")
        return {"bad": bad}
    print(f"     自检：边恒 {E0}  块恒 {B0}  接缝恒 {S0}")
    print(f"     有效 {ok_n}  空 {fail_n}")
    print("     步  " + "  ".join(f"{t[0]:>6}" for t in trace))
    for i, lab in enumerate(("块数", "p50", "p90", "max"), 1):
        print(f"     {lab}" + "  " + "  ".join(f"{t[i]:>6}" for t in trace))

    for lag in (50, 100, 250, 500, 1000, 2000, 4000):
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        med = js[len(js) // 2] if js else float("nan")
        print(f"     lag {lag:>5}  J {med:.2f}  样本 {len(js)}")

    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)
    print(f"     寿命 中位 {lifes[len(lifes) // 2]} p90 "
          f"{lifes[int(0.9 * len(lifes))]} 最长 {lifes[-1]}"
          f"  完整轨道 {len(clean)} 活过3000步 "
          f"{sum(1 for x in clean if x > 3000)}")
    return {"E": E0, "B": B0, "S": S0, "ok": ok_n, "fail": fail_n,
            "trace": trace, "life_med": lifes[len(lifes) // 2],
            "clean": len(clean),
            "long": sum(1 for x in clean if x > 3000)}


if __name__ == "__main__":
    print("=" * 92)
    print(f"湮灭—创生长跑（N={N}，三量守恒每步硬校验）")
    print("=" * 92)
    out = run()
    json.dump(out, open("fuse2_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nfuse2_report.json 已写")