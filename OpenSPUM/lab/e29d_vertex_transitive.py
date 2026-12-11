# -*- coding: utf-8 -*-
"""E29d 装置里到底有没有"正则但真不可区分"的分量——用顶点传递性判，不用纯团当代理

E29c 的一个发现："装置内所有正则分量都是纯团"是**假的**：
closure 在 10000 步与 12000 步各出现一个 4 点 2-正则 4 边的分量，即 C4。

但这不构成 E27 型反例，因为 C4 是顶点传递的（每个点在自同构下等价）。
"纯团"只是"顶点传递"的充分条件，不是必要条件。
所以这里换正确判据：对每个正则分量，穷举自同构群，看轨道数是否为 1。
"""

import itertools
from collections import Counter
from sys import setrecursionlimit

from legacy_scripts.openspum_engine import SPUM

setrecursionlimit(10000)
N = 500
SEED = 20261208
BETA = 0.004
STEPS = 14000
SNAP = 1000


def comps(adj, n):
    seen, out = set(), []
    for s in range(n):
        if s in seen or not adj[s]:
            continue
        stack, group = [s], []
        seen.add(s)
        while stack:
            v = stack.pop()
            group.append(v)
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(group)
    return out


def is_vertex_transitive(adj, grp, limit=500000):
    k = len(grp)
    if k == 1:
        return True, 1
    pos = {v: i for i, v in enumerate(grp)}
    M = [[1 if (grp[j] in adj[grp[i]]) else 0 for j in range(k)] for i in range(k)]
    degs = [sum(r) for r in M]
    byd = {}
    for i, d in enumerate(degs):
        byd.setdefault(d, []).append(i)
    blocks = list(byd.values())
    cand = [list(itertools.permutations(b)) for b in blocks]
    count = 0
    parent = list(range(k))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for combo in itertools.product(*cand):
        img = [0] * k
        for b, perm in zip(blocks, combo):
            for s, d in zip(b, perm):
                img[s] = d
        ok = True
        for i in range(k):
            row = M[i]
            irow = M[img[i]]
            for j in range(k):
                if row[j] and not irow[img[j]]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            count += 1
            for i in range(k):
                ra, rb = find(i), find(img[i])
                if ra != rb:
                    parent[rb] = ra
        if count > limit:
            break
    roots = {find(i) for i in range(k)}
    return len(roots) == 1, count


def main():
    hit = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        print(f"\n[{mode}]")
        kinds = Counter()
        for step in range(1, STEPS + 1):
            g.step()
            if step % SNAP:
                continue
            groups = comps(g.adj, N)
            for grp in groups:
                degs = {len(g.adj[v]) for v in grp}
                if len(degs) != 1:
                    continue
                k = len(grp)
                m = sum(len(g.adj[v]) for v in grp) // 2
                clique = (m == k * (k - 1) // 2)
                cycle = (k >= 3 and m == k and degs == {2})
                vt, naut = is_vertex_transitive(g.adj, grp)
                tag = "团" if clique else ("环" if cycle else "其它")
                kinds[(tag, vt)] += 1
                if not clique:
                    print(f"  步{step:>6}  正则非团：V={k} 度={degs.pop()} E={m}"
                          f"  自同构={naut}  顶点传递={vt}  类别={tag}")
                if not vt:
                    hit.append((mode, step, k, sorted(grp)))
        print(f"  正则分量按类别/顶点传递统计：{dict(sorted(kinds.items()))}")
    print("\n" + "=" * 70)
    if hit:
        print(f"⚠ 出现「正则但不顶点传递」的分量 {len(hit)} 个（真正的 E27 型反例）：")
        for h in hit[:6]:
            print("   ", h)
    else:
        print("零例外：装置内每个正则分量都是顶点传递的 ⇒ 没有 E27 型反例。")
        print("但理由必须换成「顶点传递」，不能写「纯团」（C4 已证伪纯团那条）。")


if __name__ == "__main__":
    main()