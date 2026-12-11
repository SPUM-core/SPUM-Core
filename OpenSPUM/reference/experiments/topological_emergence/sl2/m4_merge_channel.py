# -*- coding: utf-8 -*-
"""M4 换通道：切非桥边放位子，位子落到别的岛上

M2/M3 的教训：桥切下来的一侧中位只有 4 个节点（全是岛上短枝），
"断桥"这个通道只能搬挂件，搬不动体。再怎么挑桥也没用，这不是选点问题。

M4 换通道，两步交替，每步仍是一断一接：

    R  合并：断一条**非桥边**（岛内，不裂），把位子落到另外两个岛之间
              → 分量 -1，边数不变，两个体并成一个
    R' 裂解：断一条**跨岛桥**（裂），把位子落到某个岛内部（不并）
              → 分量 +1，边数不变

两者交替 → 分量守恒、边数守恒，但岛的内容与大小真在换。
这是"截断释放位子、位子在别处被占用"的直接实现，只是把
"别处"取成另一侧，而不是断口自己那一侧。

判据（事前写死）：
    成功：分量数 54±3、边数恒定、成员 J < 0.80（重配 > 0.2）、无巨岛
    失败：J 仍 > 0.95 → 通道仍不够宽
          最大岛 > 60 → 合并侧失控
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from observe import bridges, components, jaccard, blocks
from openspum_engine import SPUM

N = 500
SEED = 20261208
WARM = 3000
STEPS = 6000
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


class Merge4(SPUM):
    def _loose(self, lab):
        """每个分量里度为最小的非叶节点。"""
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
        return best

    def merge_body(self):
        """R：断岛内非桥边，位子落到两个岛之间。"""
        br = set(bridges(self))
        inner = [(x, y) for x, y in self.edges() if (min(x, y), max(x, y)) not in br]
        if len(inner) < 10:
            self.stats["fail"] += 1
            return False
        a, b = inner[self.rng.randrange(len(inner))]
        self._del(a, b)
        self.stats["cut"] += 1

        lab, k = label_map(self)
        if k < 2:
            self._add(a, b)
            self.stats["fail"] += 1
            return False
        best = self._loose(lab)
        picks = sorted((d, x, L) for L, (d, x) in best.items())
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

    def split_body(self):
        """R'：断一条把岛分成两个体的骨架桥，位子落到某个岛内部。

        注意：不存在"跨岛桥"——一条边的两端必然同属一个连通体。
        这里要的是"删掉后能把岛裂成两个体"的桥（两侧各 >=2 节点）。
        """
        cand = [(x, y) for x, y in bridges(self)
                if side_ok(self, x, y) and side_ok(self, y, x)]
        if not cand:
            self.stats["fail"] += 1
            return False
        a, b = cand[self.rng.randrange(len(cand))]
        self._del(a, b)
        self.stats["cut"] += 1

        lab, k = label_map(self)
        # 在最大的几个岛里挑一个，补一条"最松"的内部边（两端无共邻）
        sizes = {}
        for x in range(self.n):
            if lab[x] >= 0:
                sizes[lab[x]] = sizes.get(lab[x], 0) + 1
        big = sorted(sizes.items(), key=lambda t: -t[1])[:6]
        best = None
        for _ in range(80):
            L = big[self.rng.randrange(len(big))][0]
            nodes = [x for x in range(self.n) if lab[x] == L and len(self.adj[x]) >= 2]
            if len(nodes) < 4:
                continue
            u = nodes[self.rng.randrange(len(nodes))]
            v = nodes[self.rng.randrange(len(nodes))]
            if u == v or v in self.adj[u]:
                continue
            nc = len(self.adj[u] & self.adj[v])
            if nc == 0:
                self._add(u, v)
                self.stats["new"] += 1
                return True
            if best is None or nc < best[0]:
                best = (nc, u, v)
        if best is not None:          # 退一步：取共邻最少的那一对
            self._add(best[1], best[2])
            self.stats["new"] += 1
            return True
        self._add(a, b)
        self.stats["fail"] += 1
        return False

    def merge_step(self):
        ok = (self.merge_body() if self.stats.get("ops", 0) % 2 == 0
              else self.split_body())
        if ok:
            self.stats["ops"] = self.stats.get("ops", 0) + 1
        return ok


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
    return sum(1 for c in cs if not any(x in c for x, _ in br)), len(cs)


def main():
    print("=" * 78)
    print("M4 切非桥边放位子，位子落到别的岛上")
    print("=" * 78)

    g = Merge4(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(WARM):
        g.step()

    prev = blocks(g)
    ni, nt = closed_islands(g)
    sz = sorted((len(c) for c in blocks(g)), reverse=True)
    print(f"  起点：边 {len(g.edges())}，分量 {len(components(g))}，"
          f"闭合岛 {ni}/{nt}，p50 {sz[len(sz)//2]} 最大 {sz[0]}")
    print(f"\n  {'步':>6}{'边':>6}{'分量':>6}{'成员J':>8}{'最大岛':>7}{'闭合岛':>8}")

    trace = []
    for f in range(1, STEPS + 1):
        g.merge_step()
        if f % SAMPLE:
            continue
        cur = blocks(g)
        j = comp_jaccard(prev, cur)
        prev = cur
        ni, nt = closed_islands(g)
        mx = max((len(c) for c in cur), default=0)
        trace.append({"step": f, "E": len(g.edges()),
                      "comp": len(components(g)), "j": j,
                      "maxisle": mx, "closed": ni})
        print(f"  {f:>6}{len(g.edges()):>6}{len(components(g)):>6}{j:>8.2f}"
              f"{mx:>7}{ni:>8}")

    js = [t["j"] for t in trace]
    cp = [t["comp"] for t in trace]
    E = [t["E"] for t in trace]
    print(f"\n  分量：{cp[0]} → {cp[-1]}（范围 {min(cp)}–{max(cp)}）")
    print(f"  边：{E[0]} → {E[-1]}（振幅 {max(E)-min(E)}）")
    print(f"  成员 J：均 {sum(js)/len(js):.3f}，重配 {1-sum(js)/len(js):.3f}")
    print(f"  最大岛：{trace[0]['maxisle']} → {max(t['maxisle'] for t in trace)}")
    print(f"  闭合岛：{trace[0]['closed']} → {trace[-1]['closed']}")
    print(f"  失败 {g.stats.get('fail',0)}，操作 {g.stats.get('cut',0)}")

    json.dump({"trace": trace, "fail": g.stats.get("fail", 0)},
              open("m4_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  m4_report.json 已写")


if __name__ == "__main__":
    main()