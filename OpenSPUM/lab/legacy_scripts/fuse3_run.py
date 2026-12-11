# -*- coding: utf-8 -*-
"""
fuse3_run.py —— 换刀口：从中间裂

前两版：裂在最松处 = 剪枝，剪到最后只剩刚体，动力学停摆；
        裂在最紧处 = 打碎，什么都留不住。
这两个都不是"被撑断"该有的样子。被撑到极限的东西是从中间裂的。

规则（仍然无参数，三量守恒，每步硬校验）：
  1. 两块融合（湮灭）；
  2. 在融合体里挑那条"裂得最均匀"的桥——断掉之后两半大小最接近；
  3. 断在中间，两块都不至于被剪成碎屑，也不至于一方吞掉另一方。

看它会不会既不巨块化、也不粉碎，而是停在中间。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM
from fuse2_run import live_blocks, bridges_all, seams

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000


def side_size(e, x, y):
    """断掉 (x,y) 之后 x 那一侧有多少点。"""
    seen = {x}
    stack = [x]
    while stack:
        v = stack.pop()
        for w in e.adj[v]:
            if w == y or w in seen:
                continue
            seen.add(w)
            stack.append(w)
    return len(seen)


def step(e, rule="balanced"):
    bl = live_blocks(e)
    if len(bl) < 2:
        return False
    br = bridges_all(e)
    if not br:
        return False

    # 融合：随便两块
    i = e.rng.randrange(len(bl))
    j = e.rng.randrange(len(bl) - 1)
    if j >= i:
        j += 1
    A, B = bl[i], bl[j]
    a = list(A)[e.rng.randrange(len(A))]
    b = list(B)[e.rng.randrange(len(B))]
    if not e._add(a, b):
        return False
    e.stats["new"] += 1
    merged = A | B

    cand = [p for p in bridges_all(e, merged) if p != (min(a, b), max(a, b))]
    if not cand:
        e._del(a, b)
        e.stats["new"] -= 1
        return False

    if rule == "balanced":
        scored = []
        for x, y in cand:
            s = side_size(e, x, y)
            scored.append((min(s, len(merged) - s), x, y))
        scored.sort(reverse=True)          # 小侧越大越均匀
        cand = [(x, y) for _, x, y in scored]
    elif rule == "loose":
        cand.sort(key=lambda p: len(e.adj[p[0]]) + len(e.adj[p[1]]))

    for x, y in cand[:8]:
        e._del(x, y)
        if len(live_blocks(e)) == len(bl):
            e.stats["cut"] += 1
            return True
        e._add(x, y)
    e._del(a, b)
    e.stats["new"] -= 1
    return False


def run(name, rule, steps=STEPS):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    E0, B0, S0 = len(e.edges()), len(live_blocks(e)), None
    S0 = seams(e)
    B0 = len(live_blocks(e))
    hist = defaultdict(dict)
    born, prev, nid = {}, [], 0
    ok = 0
    bad = None
    trace = []
    for f in range(steps):
        if step(e, rule):
            ok += 1
        E1, B1, S1 = len(e.edges()), len(live_blocks(e)), seams(e)
        if (E1, B1, S1) != (E0, B0, S0):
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
        if f % 500 == 0:
            sz = sorted(len(g) for g, _ in m)
            br = bridges_all(e)
            trace.append((f, len(sz), sz[len(sz) // 2], sz[-1], len(br)))

    print(f"\n  {name}")
    if bad:
        print(f"     ！！守恒被破坏 {bad}")
        return {"bad": bad}
    print(f"     自检：边恒 {E0} 块恒 {B0} 接缝恒 {S0}  有效 {ok}/{steps}")
    print("     步  " + "  ".join(f"{t[0]:>5}" for t in trace))
    for i, lab in enumerate(("块", "p50", "max", "桥"), 1):
        print(f"     {lab}" + "  " + "  ".join(f"{t[i]:>5}" for t in trace))

    out = {}
    for lag in (50, 100, 250, 500, 1000, 2000, 4000):
        js = []
        for cid, d in hist.items():
            for t, mem in d.items():
                if t + lag in d:
                    js.append(len(mem & d[t + lag]) / len(mem | d[t + lag]))
        js.sort()
        out[lag] = js[len(js) // 2] if js else float("nan")
    print("     lag " + "  ".join(f"{l:>5}" for l in out))
    print("     J   " + "  ".join(f"{v:>5.2f}" for v in out.values()))

    lifes = sorted(max(d) - born[c] + 1 for c, d in hist.items())
    clean = sorted(max(d) - born[c] + 1 for c, d in hist.items()
                   if born[c] > 100 and max(d) < steps - 100)
    print(f"     寿命 中位 {lifes[len(lifes) // 2]} p90 "
          f"{lifes[int(0.9 * len(lifes))]} 最长 {lifes[-1]}"
          f"  完整轨道 {len(clean)}"
          f" 活过3000步 {sum(1 for x in clean if x > 3000)}")
    return {"name": name, "E": E0, "B": B0, "S": S0, "ok": ok,
            "trace": trace, "curve": {str(k): v for k, v in out.items()},
            "life_med": lifes[len(lifes) // 2], "clean": len(clean),
            "long": sum(1 for x in clean if x > 3000)}


if __name__ == "__main__":
    print("=" * 92)
    print(f"从中间裂（N={N}, {STEPS} 步，三量守恒每步硬校验）")
    print("=" * 92)
    out = {"balanced": run("裂在最均匀处", "balanced"),
           "loose": run("裂在最松处（对照）", "loose")}
    json.dump(out, open("fuse3_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\nfuse3_report.json 已写")