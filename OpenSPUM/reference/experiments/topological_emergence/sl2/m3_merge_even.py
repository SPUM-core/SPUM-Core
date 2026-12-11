# -*- coding: utf-8 -*-
"""M3 断最均匀的桥：一次搬半个岛

M2 守恒成立（分量 54→54、边恒定、失败 0），但成员重配只有 0.08/200 步，
低于事前设定的 0.3。原因是骨架桥切下来的一侧常常很小，一次只搬一个角。

M3 只改断点选择：在骨架桥中挑"裂得最均匀"的那条——即两侧节点数之差最小，
等价于最大化较小一侧。落点规则与 M2 完全相同（第三个岛、排除叶子、度数和最小）。

判据（沿用 M2，事前写死，不改）：
    成功：分量数恒定（±3）、边数恒定、成员重配 > 0.3、闭合岛不减
    失败：重配仍低 → 断点不是瓶颈，瓶颈在落点
          出现巨岛（最大岛 > 2 倍起点）→ 合并侧无对偶，正在塌缩

桥两侧规模用一次 DFS 的子树大小算，O(V+E)，不逐桥 BFS。
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import blocks, components, jaccard, bridges
from openspum_engine import SPUM

N = 500
SEED = 20261208
WARM = 3000
STEPS = 8000
SAMPLE = 200


def bridge_sides(g):
    """返回 [(a,b,size_a,size_b)]，只含骨架桥（两侧各 >=2）。O(V+E)。"""
    tin, low, par, order = {}, {}, {}, []
    clock = [0]
    out = []
    for s in range(g.n):
        if s in tin or not g.adj[s]:
            continue
        tin[s] = low[s] = clock[0]
        clock[0] += 1
        par[s] = -1
        stack = [(s, iter(g.adj[s]))]
        order.append(s)
        while stack:
            v, it = stack[-1]
            adv = False
            for w in it:
                if w == par[v]:
                    continue
                if w in tin:
                    low[v] = min(low[v], tin[w])
                else:
                    tin[w] = low[w] = clock[0]
                    clock[0] += 1
                    par[w] = v
                    order.append(w)
                    stack.append((w, iter(g.adj[w])))
                    adv = True
                    break
            if not adv:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
    sub = {v: 1 for v in order}
    for v in reversed(order):
        if par[v] != -1:
            sub[par[v]] += sub[v]
    # 分量规模
    comp_size = {}
    for v in order:
        r = v
        while par[r] != -1:
            r = par[r]
        comp_size.setdefault(r, 0)
    for v in order:
        r = v
        while par[r] != -1:
            r = par[r]
        comp_size[r] += 1
    for v in order:
        u = par[v]
        if u == -1:
            continue
        if low[v] > tin[u]:
            r = v
            while par[r] != -1:
                r = par[r]
            tot = comp_size.get(r, sub[v])
            a, b = sub[v], tot - sub[v]
            if a >= 2 and b >= 2:
                out.append((u, v, a, b))
    return out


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


class Merge3(SPUM):
    def merge_step(self):
        cand = bridge_sides(self)
        if not cand:
            self.stats["fail"] += 1
            return False
        m = max(min(a, b) for _, _, a, b in cand)
        pool = [c for c in cand if min(c[2], c[3]) == m]
        a, b, sa, sb = pool[self.rng.randrange(len(pool))]
        self._del(a, b)
        self.stats["cut"] += 1
        self.stats.setdefault("moved", []).append(min(sa, sb))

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
            if d < 2:
                continue
            if L not in best or d < best[L][0]:
                best[L] = (d, x)
        picks = [(d, x, L) for L, (d, x) in best.items() if L not in (ca, cb)]
        if len(picks) < 2:
            self._add(a, b)
            self.stats["fail"] += 1
            return False
        picks.sort()
        top = picks[:min(8, len(picks))]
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
        q = [p for p in pairs if p[0] == lo]
        _, u, v = q[self.rng.randrange(len(q))]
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
    print("M3 断最均匀的桥")
    print("=" * 78)

    g = Merge3(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM):
        g.step()

    prev = blocks(g)
    ni, nt = closed_islands(g)
    sz0 = sorted((len(c) for c in blocks(g)), reverse=True)
    print(f"  起点：边 {len(g.edges())}，分量 {len(components(g))}，"
          f"闭合岛 {ni}/{nt}，岛尺寸 p50 {sz0[len(sz0)//2]} 最大 {sz0[0]}")
    print(f"\n  {'步':>6}{'边':>6}{'分量':>6}{'成员J':>8}{'最大岛':>7}"
          f"{'搬动中位':>9}{'闭合岛':>8}")

    trace = []
    for f in range(1, STEPS + 1):
        g.merge_step()
        if f % SAMPLE:
            continue
        cur = blocks(g)
        j = comp_jaccard(prev, cur)
        prev = cur
        ni, nt = closed_islands(g)
        mv = g.stats.get("moved", [])[-SAMPLE:]
        med = sorted(mv)[len(mv) // 2] if mv else 0
        mx = max((len(c) for c in cur), default=0)
        trace.append({"step": f, "E": len(g.edges()),
                      "comp": len(components(g)), "j": j,
                      "maxisle": mx, "moved": med, "closed": ni})
        print(f"  {f:>6}{len(g.edges()):>6}{len(components(g)):>6}{j:>8.2f}"
              f"{mx:>7}{med:>9}{ni:>8}")

    js = [t["j"] for t in trace]
    cp = [t["comp"] for t in trace]
    E = [t["E"] for t in trace]
    print(f"\n  分量：{cp[0]} → {cp[-1]}（范围 {min(cp)}–{max(cp)}）")
    print(f"  边：{E[0]} → {E[-1]}（振幅 {max(E)-min(E)}）")
    print(f"  成员 J：均 {sum(js)/len(js):.3f}，最低 {min(js):.2f}，"
          f"重配 {1-sum(js)/len(js):.3f}")
    print(f"  最大岛：{trace[0]['maxisle']} → {trace[-1]['maxisle']}")
    print(f"  闭合岛：{trace[0]['closed']} → {trace[-1]['closed']}")
    print(f"  失败 {g.stats.get('fail',0)}，截断 {g.stats.get('cut',0)}")

    json.dump({"trace": trace, "fail": g.stats.get("fail", 0)},
              open("m3_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  m3_report.json 已写")


if __name__ == "__main__":
    main()