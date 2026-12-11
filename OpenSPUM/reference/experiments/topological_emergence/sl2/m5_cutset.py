# -*- coding: utf-8 -*-
"""M5 割集裂 + 删后补位

判据前置：见 02_判据前置.md（先落盘，后跑，不事后补）。

前作 M1–M4 的共同结论：
    并可以任意选（想连哪两个岛就连哪两个），裂只能发生在桥上；而桥切下来的
    一侧中位只有 4 个节点 → 并 >> 裂，任何允许跨岛加边的规则都长成巨块。

本支把两边都改成"整块搬运"：
    裂：取一个大岛，BFS 长出约半个岛的连通区域 R，一次删掉 R 的全部边界边
        δ(R)（割集，不是边）。删完之后才判分量——这是"删后补位"。
    并：释放出的位子 2 条一组，给 R 与另一个岛做三角桥（u–v 与 u–v′ 互相见证，
        不制造悬空边）。
    补：余下位子做二跳落点（u–w，w 是 u 的二跳邻居，天然被共同邻居见证），
        总边数守恒。

与引擎的关系：不改 openspum_engine.py（与 lab 共用、MD5 已核），只在此处继承。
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
MIN_SPLIT = 12
SPLIT_FRAC = 0.5
P_MERGE = 0.15
LOG_EVERY = 2000


class CutSet(SPUM):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.merges = []
        self.splits = []
        self.stuck = 0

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

    def split_step(self):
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
        self.splits.append({"C": len(C), "R": len(R), "cut": freed})

        comps2 = self.components()
        rset = frozenset(R)
        rem = list(C - R)
        parent = None
        if rem:
            w0 = rem[0]
            for c in comps2:
                if w0 in c:
                    parent = c
                    break
        targets = [c for c in comps2
                   if c != rset and c != parent and len(c) >= 2]

        added = 0
        while freed - added >= 2 and targets and self.rng.random() < P_MERGE:
            B = self.rng.choice(targets)
            ok = False
            for _ in range(6):
                u = self.rng.choice(tuple(rset))
                v = self.rng.choice(tuple(B))
                vs = [x for x in self.adj[v] if x in B]
                if not vs:
                    continue
                if self._add(u, v):
                    self._add(u, vs[0])
                    ok = True
                    break
            if not ok:
                break
            added += 2
            self.merges.append({"A": len(rset), "B": len(B)})
            rset = rset | B
            targets = [c for c in targets if c != B]

        left = freed - added
        pool = [c for c in self.components() if len(c) >= 3]
        placed = 0
        for _ in range(left * 6):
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
        return True

    def step(self):
        self.split_step()


def snap(g):
    cs = g.components()
    sizes = sorted((len(c) for c in cs), reverse=True)
    return {"comps": len(cs), "max": sizes[0] if sizes else 0,
            "mean": (sum(sizes) / len(sizes)) if sizes else 0.0,
            "E": len(g.edges())}


def main():
    print("=" * 78)
    print("M5 割集裂 + 删后补位    N=%d seed=%d  %d 步" % (N, SEED, STEPS))
    print("=" * 78)
    g = CutSet(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM_STEPS):
        SPUM.step(g)          # 热身必须走引擎原生的 closure 规则，不能走本支的 step()
    s0 = snap(g)
    print("closure 热身 %d 步后：" % WARM_STEPS)
    print("  岛数 %d  最大岛 %d  平均 %.1f  边 %d" %
          (s0["comps"], s0["max"], s0["mean"], s0["E"]))
    if s0["max"] < MIN_SPLIT:
        print("  最大岛 < %d，没有可裂对象，退出" % MIN_SPLIT)
        return

    print("\n  步      岛数  最大岛  平均   边   合并  裂   卡住")
    hist = []
    for t in range(1, STEPS + 1):
        g.split_step()
        if t % LOG_EVERY == 0:
            s = snap(g)
            hist.append({"t": t, **s, "merges": len(g.merges),
                         "splits": len(g.splits), "stuck": g.stuck})
            print("  %6d  %5d  %6d  %5.1f  %5d  %4d  %4d  %4d" %
                  (t, s["comps"], s["max"], s["mean"], s["E"],
                   len(g.merges), len(g.splits), g.stuck), flush=True)

    s1 = snap(g)
    mg = g.merges
    big_merges = [m for m in mg if m["A"] >= 20 and m["B"] >= 20]
    maxs = [h["max"] for h in hist]
    monotone = all(maxs[i] <= maxs[i + 1] for i in range(len(maxs) - 1))
    tail = maxs[-3:] if len(maxs) >= 3 else maxs

    print("\n判据核对（前置版见 02_判据前置.md）")
    print("  A 合并确实发生：合并 %d 次，其中两侧都 ≥20 的 %d 次 → %s" %
          (len(mg), len(big_merges), "PASS" if mg and big_merges else "FAIL"))
    print("  B 不单调膨胀：最大岛 %d→%d，末三段 %s，单调上升 %s，峰值 %.2fN → %s" %
          (s0["max"], s1["max"], tail, monotone, max(maxs) / N,
           "PASS" if (not monotone and max(maxs) < 0.6 * N) else "FAIL"))
    mean_comps = sum(h["comps"] for h in hist) / len(hist) if hist else 0
    print("  C 不塌成一颗：末态岛数 %d，全程均值 %.1f → %s" %
          (s1["comps"], mean_comps,
           "PASS" if s1["comps"] > 1 and mean_comps > 3 else "FAIL"))
    if mg:
        print("  合并两侧规模：%s" %
              [(m["A"], m["B"]) for m in mg[:12]])
    if g.splits:
        cut = sorted(x["cut"] for x in g.splits)
        print("  裂的边界边数：中位 %d  最大 %d  共 %d 次" %
              (cut[len(cut) // 2], cut[-1], len(cut)))

    out = {"warm": s0, "end": s1, "hist": hist,
           "merges": mg, "splits_meta": {"n": len(g.splits),
                                         "median_cut": (sorted(x["cut"] for x in g.splits)[len(g.splits) // 2] if g.splits else 0)},
           "stuck": g.stuck}
    with open("m5_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n  m5_report.json 已写")


if __name__ == "__main__":
    main()