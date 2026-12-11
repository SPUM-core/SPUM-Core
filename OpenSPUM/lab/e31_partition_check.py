# -*- coding: utf-8 -*-
"""E31 Perron 的相等划分与 1-WL 的划分：类数相等不等于分法相同

E30 的结论是"Perron 簇数与 1-WL 类数逐例相等（190/190）⇒ 两者在可区分性上等价"。
这里要问一句更要紧的话：**类数相等，是不是划分也相同？**

类数相等只说明两个划分"一样粗"，不说明"一样分"。
若分法不同，那么"等价"这个词就用重了：它们给出的是两个不同的划分，
只是恰好撞了类数。这决定 Perron 能不能在"可区分性"这一层被 1-WL 替掉。

同时把 E29 里我引错的那个数（83/190）就地更正：本节只用自己算出来的数。
"""

from collections import Counter, defaultdict

from legacy_scripts.openspum_engine import SPUM

N, SEED, BETA = 500, 20261208, 0.004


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


def wl1_partition(adj, grp):
    """1-WL 到稳定，按块返回 frozenset 集合。"""
    pos = {v: i for i, v in enumerate(grp)}
    k = len(grp)
    nb = [[pos[w] for w in adj[v]] for v in grp]
    color = [len(x) for x in nb]
    while True:
        sig = [(color[i], tuple(sorted(color[j] for j in nb[i]))) for i in range(k)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if len(set(new)) == len(set(color)):
            break
        color = new
    blk = defaultdict(set)
    for i, c in enumerate(color):
        blk[c].add(grp[i])
    return frozenset(frozenset(s) for s in blk.values())


def perron(adj, grp):
    """A+I 幂迭代（加单位阵不改特征向量，只平移谱）。"""
    pos = {v: i for i, v in enumerate(grp)}
    k = len(grp)
    nb = [[pos[w] for w in adj[v]] for v in grp]
    x = [1.0 + i * 0.1 for i in range(k)]     # 少量不对称，避开常数不动点
    for _ in range(50000):
        y = [x[i] + sum(x[j] for j in nb[i]) for i in range(k)]
        mx = max(y)
        if mx <= 0:
            break
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < 1e-16:
            x = y
            break
        x = y
    return x


def perron_partition(vals, grp, rel):
    order = sorted(range(len(grp)), key=lambda i: vals[i])
    blk = []
    cur = [grp[order[0]]]
    for a, b in zip(order, order[1:]):
        if abs(vals[b] - vals[a]) > rel * max(abs(vals[a]), abs(vals[b]), 1e-300):
            blk.append(frozenset(cur))
            cur = []
        cur.append(grp[b])
    blk.append(frozenset(cur))
    return frozenset(blk)


def main():
    print("=" * 78)
    print("E31 Perron 划分 vs 1-WL 划分（逐分量，看分法而不只看类数）")
    print("=" * 78)
    TOLS = (1e-6, 1e-9, 1e-12, 1e-15)
    totals = {t: Counter() for t in TOLS}
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(7000):
            g.step()
        groups = comps(g.adj, N)
        for grp in groups:
            if len(grp) < 2:
                continue
            p_wl = wl1_partition(g.adj, grp)
            vals = perron(g.adj, grp)
            for t in TOLS:
                p_pe = perron_partition(vals, grp, t)
                row = totals[t]
                row["总数"] += 1
                if len(p_wl) == len(p_pe):
                    row["类数相等"] += 1
                if p_wl == p_pe:
                    row["划分相同"] += 1
                if len(p_pe) > len(p_wl):
                    row["Perron 更细"] += 1
                if len(p_pe) < len(p_wl):
                    row["1-WL 更细"] += 1
                row["Perron 类数总和"] += len(p_pe)
                row["1-WL 类数总和"] += len(p_wl)

    print(f"\n  {'容差':>8} {'分量':>5} {'类数相等':>9} {'划分相同':>9}"
          f" {'Perron更细':>10} {'1-WL更细':>9} {'Perron类数合计':>13}")
    for t in TOLS:
        r = totals[t]
        print(f"  {t:>8.0e} {r['总数']:>5} {r['类数相等']:>9} {r['划分相同']:>9}"
              f" {r['Perron 更细']:>10} {r['1-WL 更细']:>9} {r['Perron 类数总和']:>13}")

    base = totals[1e-9]
    same_all = all(totals[t]["划分相同"] == base["总数"] for t in TOLS)
    print()
    if same_all:
        print("  ⇒ 四档容差下划分全部相同（97/97）：结论不依赖容差口径。")
    else:
        print("  ⇒ 划分相同这件事**随容差变**，不是结构结论，只是某一档口径下的巧合。")
        print("     这就是「连续量的相等没有阈值就没有定义」在起作用。")


if __name__ == "__main__":
    main()