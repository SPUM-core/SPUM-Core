# -*- coding: utf-8 -*-
"""M2 只动骨架：排除叶子的合并

M1 的失败诊断：
    (a) 随机挑桥 → 绝大多数是度 1 的叶子挂点，断掉只掉一片叶子；
        叶子不进分量计数，于是每步净 -1，54 岛并成 2 岛后停摆。
    (b) 落点取"最松节点"= 度最小 = 叶子，合并从没发生在两个体之间。

M2 只改这两处，规则其余不动：
    只断骨架桥（两侧各 ≥2 节点），断后分量数真 +1
    落点排除度为 1 的节点（叶子不是体），其余仍取度数和最小
    目标岛排除刚裂出来的两侧

判据与 M1 相同，另加"有效节点数"以暴露叶子蒸发：
    成功：分量数大体恒定（±3）、边数恒定、成员重配 > 0.3、闭合岛不减
    失败：分量仍单调降 → 判据本身在消耗岛
          3 步内回到 2 个岛 → 塌缩
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import blocks, bridges, components, jaccard
from openspum_engine import SPUM

N = 500
SEED = 20261208
WARM = 3000
STEPS = 8000
SAMPLE = 200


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


def side_ok(g, x, y, need=2):
    """删掉 (x,y) 后，从 x 出发能否走到至少 need 个节点。"""
    seen, stack, cnt = {x}, [x], 1
    while stack and cnt < need:
        v = stack.pop()
        for w in g.adj[v]:
            if (v, w) in ((x, y), (y, x)):
                continue
            if w not in seen:
                seen.add(w)
                stack.append(w)
                cnt += 1
                if cnt >= need:
                    break
    return cnt >= need


class Merge2(SPUM):
    def skeleton_bridges(self):
        out = []
        for x, y in bridges(self):
            if side_ok(self, x, y) and side_ok(self, y, x):
                out.append((x, y))
        return out

    def merge_step(self):
        br = self.skeleton_bridges()
        if not br:
            self.stats["fail"] += 1
            return False
        a, b = br[self.rng.randrange(len(br))]
        self._del(a, b)
        self.stats["cut"] += 1

        lab, k = label_map(self)
        ca, cb = lab[a], lab[b]
        if ca == cb:
            self._add(a, b)
            self.stats["fail"] += 1
            return False

        best = {}
        for x in range(self.n):
            L = lab[x]
            if L < 0:
                continue
            d = len(self.adj[x])
            if d < 2:            # 叶子不是体
                continue
            if L not in best or d < best[L][0]:
                best[L] = (d, x)
        cands = [(d, x, L) for L, (d, x) in best.items() if L not in (ca, cb)]
        if len(cands) < 2:
            self._add(a, b)
            self.stats["fail"] += 1
            return False

        cands.sort()
        top = cands[:min(8, len(cands))]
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


def closed_islands(g):
    br = bridges(g)
    cs = [c for c in components(g) if len(c) > 2]
    out = sum(1 for c in cs if not any(x in c for x, _ in br))
    return out, len(cs)


def main():
    print("=" * 78)
    print("M2 只动骨架的合并")
    print("=" * 78)

    g = Merge2(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM):
        g.step()

    prev = blocks(g)
    ni, nt = closed_islands(g)
    act = sum(1 for x in range(N) if g.adj[x])
    print(f"  起点：边 {len(g.edges())}，分量 {len(components(g))}，"
          f"闭合岛 {ni}/{nt}，有效节点 {act}")
    print(f"\n  {'步':>6}{'边':>6}{'分量':>6}{'有效节点':>9}{'成员J':>8}{'闭合岛':>8}")

    trace = []
    for f in range(1, STEPS + 1):
        g.merge_step()
        if f % SAMPLE:
            continue
        cur = blocks(g)
        j = comp_jaccard(prev, cur)
        prev = cur
        ni, nt = closed_islands(g)
        act = sum(1 for x in range(N) if g.adj[x])
        trace.append({"step": f, "E": len(g.edges()),
                      "comp": len(components(g)), "act": act,
                      "j": j, "closed": ni, "islands": nt})
        print(f"  {f:>6}{len(g.edges()):>6}{len(components(g)):>6}{act:>9}"
              f"{j:>8.2f}{ni:>8}")

    js = [t["j"] for t in trace]
    cp = [t["comp"] for t in trace]
    E = [t["E"] for t in trace]
    print(f"\n  分量：{cp[0]} → {cp[-1]}（范围 {min(cp)}–{max(cp)}）")
    print(f"  边：{E[0]} → {E[-1]}（振幅 {max(E)-min(E)}）")
    print(f"  成员 J：均 {sum(js)/len(js):.3f}，最低 {min(js):.2f}")
    print(f"  闭合岛：{trace[0]['closed']} → {trace[-1]['closed']}")
    print(f"  失败 {g.stats.get('fail',0)}，截断 {g.stats.get('cut',0)}")

    json.dump({"trace": trace, "fail": g.stats.get("fail", 0)},
              open("m2_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  m2_report.json 已写")


if __name__ == "__main__":
    main()