# -*- coding: utf-8 -*-
"""M1 桥的截断与跨岛的新生绑成一步

阶段 4 的第一支。规则（新开，不改引擎）：

    1. 随机断一条桥。断后图分成两块 A1 | A2。
    2. 位子必须在别处被占用，且**不许落在 A1 与 A2 之间**——那只是桥位移。
    3. 落点：取两个都不属于 A1/A2 的分量，用它们各自"最松的节点"（度最小）
       相接，选度数之和最小的那一对。加一条边。
    4. 净效果：裂 +1、并 -1，边数与分量数都不变，但**成员重配**。

判据（先写死，事后不许改）：
    成功：分量数恒定、边数恒定；块成员重配率 > 0.3；χ=2 的岛数上升
    失败：重配率≈0 → 落点判据把系统锁住
          分量数单调升/降 → 规则不是守恒的
          E 单调膨胀     → 违反 E2b 的教训

为什么要换落点判据：跨岛的两点不可能有共同邻居（有共邻就同属一岛），
所以"共邻最少"在跨岛时对一切点对都取 0，等于没有判据。改用度数和——
与既有 place=weakest 同源，仍是纯组合量，无坐标、无自由参数。
"""

import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import blocks, bridges, components, jaccard
from openspum_engine import SPUM

N = 500
SEED = 20261208
WARM = 3000
STEPS = 6000
SAMPLE = 100


def label_map(g):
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


class MergeSPUM(SPUM):
    """在截断驱动上加一条：位子只能落在断裂两侧之外的分量之间。"""

    def merge_step(self):
        br = bridges(self)
        if not br:
            self.stats["fail"] += 1
            return False
        a, b = br[self.rng.randrange(len(br))]
        self._del(a, b)
        self.stats["cut"] += 1

        lab, k = label_map(self)
        ca, cb = lab[a], lab[b]
        if ca == cb:
            # 断的不是桥（不该发生），把边还回去
            self._add(a, b)
            self.stats["fail"] += 1
            return False

        # 每个分量的最松节点
        best = {}
        for x in range(self.n):
            L = lab[x]
            if L < 0:
                continue
            d = len(self.adj[x])
            if L not in best or d < best[L][0]:
                best[L] = (d, x)
        cands = [(d, x, L) for L, (d, x) in best.items() if L not in (ca, cb)]
        if not cands:
            self._add(a, b)
            self.stats["fail"] += 1
            return False

        # 选度数和最小的一对（不同分量）
        cands.sort()
        top = cands[:min(6, len(cands))]
        pairs = []
        for i in range(len(top)):
            for j in range(i + 1, len(top)):
                if top[i][2] != top[j][2]:
                    pairs.append((top[i][0] + top[j][0], top[i][1], top[j][1]))
        if not pairs:
            self._add(a, b)
            self.stats["fail"] += 1
            return False
        pairs.sort()
        lo = pairs[0][0]
        pool = [p for p in pairs if p[0] == lo]
        _, u, v = pool[self.rng.randrange(len(pool))]
        self._add(u, v)
        self.stats["new"] += 1
        return True


def comp_jaccard(prev, cur):
    """块划分的成员重配率：贪心最大重叠配对的平均 Jaccard。"""
    if not prev or not cur:
        return 0.0
    used, vals = set(), []
    for c in cur:
        bi, bo = None, 0
        for i, p in enumerate(prev):
            if i in used:
                continue
            ov = len(c & p)
            if ov > bo:
                bi, bo = i, ov
        if bi is not None and bo > 0:
            used.add(bi)
            vals.append(jaccard(c, prev[bi]))
    return sum(vals) / len(vals) if vals else 0.0


def chi2_count(g):
    from observe import triangles
    from collections import defaultdict
    lab, _ = label_map(g)
    fs = triangles(g)
    by = defaultdict(lambda: [0, 0, 0])
    for x in range(g.n):
        if lab[x] >= 0:
            by[lab[x]][0] += 1
            by[lab[x]][1] += len(g.adj[x])
    for x in range(g.n):
        if lab[x] >= 0:
            pass
    for t in fs:
        by[lab[t[0]]][2] += 1
    n2 = 0
    for L, (V, dsum, F) in by.items():
        if V > 2 and V - dsum // 2 + F == 2:
            n2 += 1
    return n2


def closed_islands(g):
    """无内部桥的岛数（2-边连通）。"""
    br = bridges(g)
    cs = [c for c in components(g) if len(c) > 2]
    out = 0
    for c in cs:
        if not any(x in c for x, _ in br):
            out += 1
    return out, len(cs)


def main():
    print("=" * 78)
    print("M1 桥的截断与跨岛新生绑成一步")
    print("=" * 78)

    g = MergeSPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM):
        g.step()

    prev = blocks(g)
    e0 = len(g.edges())
    c0 = len(components(g))
    print(f"  起点：边 {e0}，分量 {c0}，块 {len(prev)}，"
          f"闭合岛 {closed_islands(g)[0]}/{closed_islands(g)[1]}")
    print(f"\n  {'步':>6}{'边':>6}{'分量':>6}{'成员J':>8}{'χ=2岛':>7}{'闭合岛':>8}")

    trace = []
    for f in range(1, STEPS + 1):
        g.merge_step()
        if f % SAMPLE:
            continue
        cur = blocks(g)
        j = comp_jaccard(prev, cur)
        prev = cur
        ni, nt = closed_islands(g)
        n2 = chi2_count(g)
        trace.append({"step": f, "E": len(g.edges()),
                      "comp": len(components(g)), "j": j,
                      "chi2": n2, "closed": ni, "islands": nt})
        print(f"  {f:>6}{len(g.edges()):>6}{len(components(g)):>6}"
              f"{j:>8.2f}{n2:>7}{ni:>8}")

    js = [t["j"] for t in trace]
    E = [t["E"] for t in trace]
    cp = [t["comp"] for t in trace]
    print(f"\n  成员重配率 J：均 {sum(js)/len(js):.3f}，最低 {min(js):.2f}")
    print(f"  边：{E[0]} → {E[-1]}（振幅 {max(E)-min(E)}）")
    print(f"  分量：{cp[0]} → {cp[-1]}（范围 {min(cp)}–{max(cp)}）")
    print(f"  χ=2 岛：{trace[0]['chi2']} → {trace[-1]['chi2']}")
    print(f"  闭合岛：{trace[0]['closed']} → {trace[-1]['closed']}")
    print(f"  失败次数 {g.stats.get('fail', 0)}，截断 {g.stats.get('cut', 0)}")

    json.dump({"trace": trace, "fail": g.stats.get("fail", 0),
               "cut": g.stats.get("cut", 0)},
              open("m1_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  m1_report.json 已写")


if __name__ == "__main__":
    main()