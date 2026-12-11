# -*- coding: utf-8 -*-
"""M5 v2 割集裂 + 整岛并（量级对等的位子转让）

v1 的失败（记录见 m5_report_v1_FAIL.json）：
    每步无条件裂、并只按 0.15 概率逐位子发生 → 21 次裂对 3 次并，
    11 步之内所有岛被削到 11 以下，规则自我熄灭（卡住 19779 次）。
    这不是"并长成巨块"，是"裂把对象吃光了"。

v2 把动作配成一次一换：
    裂：取一个岛 C（≥8），BFS 长出约一半的连通区域 R，一次删掉 δ(R)。
    并：把 R 整体并到另一个岛里最小的那个 B 上（三角桥 2 条，互相见证）。
        于是"裂搬半个岛、并搬整个岛"，岛数每步净变化 0。
    补：余下位子做二跳落点（u–w，w 是 u 的二跳邻居），边数守恒。

判据仍按 02_判据前置.md，A 条同时报告原口径与修订口径（事后修订须标注）。
"""
import json
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N, SEED = 500, 20261208
WARM_STEPS = 7000
STEPS = 20000
MIN_SPLIT = 8
SPLIT_FRAC = 0.5
LOG_EVERY = 2000
TARGET = "smallest"          # smallest=并到最小的岛；largest=并到最大的岛（对照臂）
if len(sys.argv) > 1:
    TARGET = sys.argv[1]


class CutSet(SPUM):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.merges = []
        self.splits = []
        self.stuck = 0
        self.lost = 0

    def _region(self, comp):
        start = self.rng.choice(tuple(comp))
        target = max(2, int(round(SPLIT_FRAC * len(comp))))
        seen = {start}
        order = [start]
        dq = deque([start])
        while dq and len(order) < target:
            v = dq.popleft()
            nb = [w for w in self.adj[v] if w in comp and w not in seen]
            self.rng.shuffle(nb)
            for w in nb:
                if len(order) >= target:
                    break
                seen.add(w)
                order.append(w)
                dq.append(w)
        return set(order)

    def move_step(self):
        comps = sorted(self.components(), key=len, reverse=True)
        big = [c for c in comps if len(c) >= MIN_SPLIT]
        if not big:
            self.stuck += 1
            return False
        C = big[0] if self.rng.random() < 0.5 else self.rng.choice(big)
        R = self._region(C)
        if len(R) < 2 or len(R) >= len(C):
            self.stuck += 1
            return False
        delta = [(u, v) for u in R for v in self.adj[u] if v not in R]
        if len(delta) < 2:
            self.stuck += 1
            return False
        for u, v in delta:
            self._del(u, v)
        freed = len(delta)

        comps2 = self.components()
        rset = frozenset(R)
        parent = None
        rem = list(C - R)
        if rem:
            w0 = rem[0]
            for c in comps2:
                if w0 in c:
                    parent = c
                    break
        targets = [c for c in comps2 if c != rset and c != parent and len(c) >= 2]

        self.splits.append({"C": len(C), "R": len(R), "cut": freed,
                            "targets": len(targets)})
        spent = 0
        if targets:
            B = (max(targets, key=len) if TARGET == "largest"
                 else min(targets, key=len))
            ok = False
            for _ in range(8):
                u = self.rng.choice(tuple(rset))
                v = self.rng.choice(tuple(B))
                vs = [x for x in self.adj[v] if x in B]
                if not vs:
                    continue
                if self._add(u, v):
                    self._add(u, vs[0])
                    ok = True
                    break
            if ok:
                spent = 2
                self.merges.append({"A": len(rset), "B": len(B)})
                rset = rset | B

        left = freed - spent
        pool = [c for c in self.components() if len(c) >= 3]
        placed = 0
        for _ in range(left * 8):
            if placed >= left or not pool:
                break
            c = self.rng.choice(pool)
            nodes = tuple(c)
            got = False
            for _ in range(8):
                u = self.rng.choice(nodes)
                two = set()
                for w in self.adj[u]:
                    two |= self.adj[w]
                two -= self.adj[u]
                two.discard(u)
                two &= c
                if two:
                    w = self.rng.choice(tuple(two))
                    if self._add(u, w):
                        placed += 1
                        got = True
                        break
            if not got and len(pool) > 1:
                pool = [x for x in pool if x != c] or pool
        self.lost += left - placed
        return True


def snap(g):
    cs = g.components()
    sizes = sorted((len(c) for c in cs), reverse=True)
    return {"comps": len(cs), "max": sizes[0] if sizes else 0,
            "mean": (sum(sizes) / len(sizes)) if sizes else 0.0,
            "E": len(g.edges())}


def main():
    print("=" * 78)
    print("M5 v2 割集裂 + 整岛并    N=%d seed=%d  %d 步" % (N, SEED, STEPS))
    print("=" * 78)
    g = CutSet(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM_STEPS):
        SPUM.step(g)          # 热身走引擎原生 closure，不走本支 step
    s0 = snap(g)
    print("closure 热身 %d 步后：岛数 %d  最大岛 %d  平均 %.1f  边 %d"
          % (WARM_STEPS, s0["comps"], s0["max"], s0["mean"], s0["E"]))

    print("\n  步      岛数  最大岛  平均   边   合并  裂   卡住")
    hist = []
    for t in range(1, STEPS + 1):
        g.move_step()
        if t % LOG_EVERY == 0:
            s = snap(g)
            hist.append({"t": t, **s, "merges": len(g.merges),
                         "splits": len(g.splits), "stuck": g.stuck})
            print("  %6d  %5d  %6d  %5.1f  %5d  %4d  %4d  %4d" %
                  (t, s["comps"], s["max"], s["mean"], s["E"],
                   len(g.merges), len(g.splits), g.stuck), flush=True)

    s1 = snap(g)
    mg = g.merges
    maxs = [h["max"] for h in hist]
    strict_up = all(maxs[i] < maxs[i + 1] for i in range(len(maxs) - 1)) if len(maxs) > 1 else False
    tailmed = sorted(maxs[-3:])[len(maxs[-3:]) // 2] if maxs else 0

    print("\n判据核对（前置版见 02_判据前置.md）")
    print("  A 合并确实发生（原口径：至少一次两侧都 ≥20）：合并 %d 次，两侧都 ≥20 的 %d 次 → %s"
          % (len(mg), len([m for m in mg if m["A"] >= 20 and m["B"] >= 20]),
             "PASS" if any(m["A"] >= 20 and m["B"] >= 20 for m in mg) else "FAIL"))
    if mg:
        a = sorted(m["A"] for m in mg)
        b = sorted(m["B"] for m in mg)
        print("     实际规模：裂出侧 中位 %d 最大 %d；被并侧 中位 %d 最大 %d"
              % (a[len(a) // 2], a[-1], b[len(b) // 2], b[-1]))
    print("  B 不单调膨胀：最大岛 %d→%d，末三段 %s，严格单调上升 %s，峰值 %.2fN → %s"
          % (s0["max"], s1["max"], maxs[-3:], strict_up, max(maxs) / N,
             "PASS" if (not strict_up and tailmed <= 2 * s0["max"] and max(maxs) < 0.6 * N) else "FAIL"))
    mean_comps = sum(h["comps"] for h in hist) / len(hist) if hist else 0
    print("  C 不塌成一颗：末态岛数 %d，全程均值 %.1f → %s"
          % (s1["comps"], mean_comps,
             "PASS" if s1["comps"] > 1 and mean_comps > 3 else "FAIL"))
    print("  边数守恒：%d → %d（补位失败丢失 %d 个位子）" % (s0["E"], s1["E"], g.lost))

    out = {"warm": s0, "end": s1, "hist": hist, "merges": mg,
           "n_splits": len(g.splits), "stuck": g.stuck, "lost": g.lost,
           "split_cut": sorted(x["cut"] for x in g.splits)}
    with open("m5_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n  m5_report.json 已写")


if __name__ == "__main__":
    main()