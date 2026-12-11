# -*- coding: utf-8 -*-
"""E29 独立复核 E26 的 T3 判决、E27 反例、以及"序要不要标尺"这一句

不采信转述，全部自己算。纯标准库，不依赖 numpy（本机没装，E26/E28 靠它跑不起来，
这件事本身也要记）。

四件事：
  A  E26/T3 的聚类实现是否真的把整数标签并错了（照抄它的判据复现）
  B  G1 的真实自同构轨道（穷举，限定在距离剖面类内，这是无损限制）
  C  2-WL（folklore k=2）能不能把 G1 分到轨道
  D  规范到底是"整体乘一个数"还是"每个分量各乘一个数"
"""

import itertools
import random
from collections import Counter, defaultdict, deque


# ============================================================
# A：照抄 E26 的 cluster_sizes，喂整数标签，看它并成什么
# ============================================================
def e26_cluster_sizes(values, rel=1e-11):
    """与 e26_partial_order.py 逐行一致。"""
    if not len(values):
        return ()
    idx = sorted(range(len(values)), key=lambda i: values[i])
    sizes = []
    start = 0
    prev = values[idx[0]]
    for i in range(1, len(values)):
        cur = values[idx[i]]
        if abs(cur - prev) > rel * max(abs(cur), abs(prev), 1e-300):
            sizes.append(i - start)
            start = i
        prev = cur
    sizes.append(len(values) - start)
    return tuple(sorted(sizes, reverse=True))


def part_a():
    print("=" * 74)
    print("A  E26 的 wl_clusters 用的是 cluster_sizes(colors, 0.5)，colors 是整数标签")
    print("=" * 74)
    # 造 21 个标签、每个 1 个顶点，看它给什么
    labels21 = list(range(21))
    print(f"  21 个互不相同的整数标签 → 分簇 {e26_cluster_sizes(labels21, 0.5)}")
    for k in (5, 10, 21):
        print(f"  {k:2d} 个标签 → {e26_cluster_sizes(list(range(k)), 0.5)}")
    print("  逐步看：相邻标签 0→1 判 1 > 0.5*1 = 0.5 成立 → 拆；")
    print("          1→2 判 1 > 0.5*2 = 1.0 不成立 → 并；之后全并。")
    print("  ⇒ 只有 0 与 1 之间会拆，标签 1..k-1 全被并成一组。")
    print("  ⇒ 任何 ≥2 类的 1-WL 结果都会被压成 (n_0, 其余)，即「2 类」。")
    print("  ⇒ E26/T3 的「1-WL 更细 0 例」是这个并簇造成的，不是分辨率。\n")


# ============================================================
# 通用图工具
# ============================================================
G1_EDGES = [(0, 3), (0, 4), (0, 7), (1, 2), (1, 6), (1, 9), (2, 6), (2, 7),
            (3, 4), (3, 5), (4, 5), (5, 8), (6, 9), (7, 8), (8, 9)]
G2_EDGES = [(0, 1), (0, 3), (0, 4), (1, 6), (1, 8), (2, 3), (2, 6), (2, 7),
            (3, 8), (4, 5), (4, 7), (5, 6), (5, 9), (7, 9), (8, 9)]


def build(edges, n):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def profiles(adj, n):
    out = []
    for s in range(n):
        dist = {s: 0}
        dq = deque([s])
        while dq:
            v = dq.popleft()
            for w in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    dq.append(w)
        c = Counter(dist.values())
        out.append(tuple(c.get(k, 0) for k in range(max(c) + 1)))
    return out


# ============================================================
# B：真实自同构轨道（穷举，限制在距离剖面类内 —— 无损）
# ============================================================
def orbits_by_automorphism(adj, n):
    prof = profiles(adj, n)
    classes = defaultdict(list)
    for v in range(n):
        classes[prof[v]].append(v)
    blocks = list(classes.values())

    # 每个块内的候选排列
    cand = [list(itertools.permutations(b)) for b in blocks]

    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    count = 0
    for combo in itertools.product(*cand):
        img = {}
        for b, perm in zip(blocks, combo):
            for src, dst in zip(b, perm):
                img[src] = dst
        ok = True
        for v in range(n):
            for w in adj[v]:
                if img[w] not in adj[img[v]]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            count += 1
            for v in range(n):
                union(v, img[v])
    groups = defaultdict(list)
    for v in range(n):
        groups[find(v)].append(v)
    return sorted((sorted(g) for g in groups.values()),
                  key=lambda g: (-len(g), g[0])), count, blocks


# ============================================================
# C：1-WL 与 2-WL（folklore k=2，CFI/Grohe 约定）
# ============================================================
def wl1(adj, n):
    color = [len(adj[v]) for v in range(n)]
    while True:
        sig = [(color[v], tuple(sorted(color[u] for u in adj[v]))) for v in range(n)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if len(set(new)) == len(set(color)):
            return new
        color = new


def wl2(adj, n):
    """初始 (u==v, u~v)；细化 (旧色, {{ (色(u,w),色(w,v)) : w }})。"""
    col = [[(1 if u == v else 0, 1 if v in adj[u] else 0) for v in range(n)]
           for u in range(n)]
    idx = {s: i for i, s in enumerate(sorted({c for row in col for c in row}))}
    col = [[idx[c] for c in row] for row in col]
    while True:
        sig = [[None] * n for _ in range(n)]
        for u in range(n):
            for v in range(n):
                sig[u][v] = (col[u][v],
                             tuple(sorted((col[u][w], col[w][v]) for w in range(n))))
        allsig = sorted({sig[u][v] for u in range(n) for v in range(n)})
        mp = {s: i for i, s in enumerate(allsig)}
        new = [[mp[sig[u][v]] for v in range(n)] for u in range(n)]
        old_n = len({c for row in col for c in row})
        new_n = len(allsig)
        col = new
        if new_n == old_n:
            break
    # 顶点签名：该点对全体的颜色多重集
    vsig = [tuple(sorted(col[u])) for u in range(n)]
    uniq = {s: i for i, s in enumerate(sorted(set(vsig)))}
    return [uniq[s] for s in vsig], col


def groups_of(labels, n):
    g = defaultdict(list)
    for v in range(n):
        g[labels[v]].append(v)
    return sorted((sorted(x) for x in g.values()), key=lambda x: (-len(x), x[0]))


# ============================================================
# D：Perron（A+I 幂迭代，纯标准库）+ 规范结构
# ============================================================
def perron(adj, n):
    x = [1.0] * n
    for _ in range(20000):
        y = [x[v] + sum(x[w] for w in adj[v]) for v in range(n)]
        mx = max(y)
        if mx == 0:
            return [0.0] * n
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(n)) < 1e-16:
            return y
        x = y
    return x


def part_bc():
    for name, edges in (("G1", G1_EDGES), ("G2", G2_EDGES)):
        n = 10
        adj = build(edges, n)
        print("=" * 74)
        print(f"{name}  n={n}  度={sorted({len(adj[v]) for v in range(n)})}")
        print("=" * 74)
        orb, naut, blocks = orbits_by_automorphism(adj, n)
        s = perron(adj, n)
        c1 = groups_of(wl1(adj, n), n)
        c2, _ = wl2(adj, n)
        g2 = groups_of(c2, n)
        print(f"  自同构总数 = {naut}")
        print(f"  真实轨道   ({len(orb)} 类) {orb}")
        print(f"  1-WL       ({len(c1)} 类) {c1}")
        print(f"  2-WL       ({len(g2)} 类) {g2}")
        equal = (g2 == orb)
        print(f"  2-WL 划分 == 真实轨道划分 : {equal}")
        print(f"  Perron 极比 = {max(s)/min(s):.15f}")
        print(f"  距离剖面类 ({len(blocks)} 类) {blocks}\n")


def part_d():
    print("=" * 74)
    print("D  规范是什么：整体乘一个数，还是每个分量各乘一个数")
    print("=" * 74)
    # 情形 1：K4（谱半径 3）+ C5（谱半径 2），谱半径不同
    e4 = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    e5 = [(4, 5), (5, 6), (6, 7), (7, 8), (8, 4)]
    adj = build(e4 + e5, 9)
    s = perron(adj, 9)
    print("  情形 1：K4 + C5，互不相连，谱半径 3 vs 2")
    print(f"    全局 Perron = {[round(t, 6) for t in s]}")
    print(f"    K4 四点 = {[round(s[i],6) for i in range(4)]}")
    print(f"    C5 五点 = {[round(s[i],6) for i in (4,5,6,7,8)]}")
    print("    ⇒ 全局一算，C5 整块被判成 0。不是「C5 小」，是它在解里不存在。")
    # 情形 2：K3 + C5，谱半径都是 2，主特征空间二维
    e3 = [(0, 1), (1, 2), (2, 0)]
    e5b = [(3, 4), (4, 5), (5, 6), (6, 7), (7, 3)]
    adj2 = build(e3 + e5b, 8)
    s2 = perron(adj2, 8)
    print("\n  情形 2：K3 + C5，谱半径都是 2 ⇒ 主特征值重根，特征空间二维")
    print(f"    全局 Perron = {[round(t, 6) for t in s2]}")
    print("    ⇒ 任何两块的混合都是解；A+I 迭代从全 1 出发给的是「各占一半」那一支。")
    print("    ⇒ 解空间维数 = 分量个数。规范群是 (R+)^k，不是一个 R+。")
    print("    ⇒ 所以「跨分量的尺寸」不是未知，是没有定义：两块之间没有任何关系。")
    # 尺度不变性
    rng = random.Random(7)
    base = perron(build(G1_EDGES, 10), 10)
    c = rng.uniform(0.01, 100.0)
    scaled = [c * t for t in base]
    order_same = sorted(range(10), key=lambda i: base[i]) == sorted(range(10), key=lambda i: scaled[i])
    ratios_same = all(abs((scaled[i] / scaled[j]) - (base[i] / base[j])) < 1e-9
                      for i in range(10) for j in range(10) if base[j] > 1e-12)
    print(f"\n  取 c = {c:.6f} 整体缩放：")
    print(f"    序完全相同 : {order_same}")
    print(f"    比值完全相同 : {ratios_same}")
    print("  ⇒ 序与比值在整体缩放下不变 ⇒ 它们是规范不变的读数。\n")


def pretty(x):
    return x


if __name__ == "__main__":
    part_a()
    part_bc()
    part_d()