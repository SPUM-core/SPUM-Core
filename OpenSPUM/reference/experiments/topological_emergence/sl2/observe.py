# -*- coding: utf-8 -*-
"""E0 唯一观测层：只读图，绝不写图。

所有函数接受任意带 .adj / .n 的对象（Graph、legacy SPUM 均可）。
legacy 78 个脚本里重复实现的块 / 桥 / 接缝 / 面，从此只在这里有一份。

约定：
    deg 0 的节点不算"块"（不存在），但仍占 n。
    "位置" = 三条关系围出的三角面；面与面相邻 = 共享一条边。
"""


def components(g):
    """连通分量，跳过 deg 0 的孤立点。"""
    seen = [False] * g.n
    out = []
    for s in range(g.n):
        if seen[s] or not g.adj[s]:
            seen[s] = True
            continue
        seen[s] = True
        stack = [s]
        part = set()
        while stack:
            v = stack.pop()
            part.add(v)
            for w in g.adj[v]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        out.append(frozenset(part))
    return out


def blocks(g):
    """关系块：至少两个节点的连通分量。"""
    return [b for b in components(g) if len(b) > 1]


def bridges(g, nodes=None):
    """桥：删除后分量数增加。Tarjan。

    nodes 给定时只在该子集内求桥（跨子集边视为不存在）。
    注意：这是全局算子，规则若依赖它即违反局部性，须在 verdict 里标注。
    """
    allowed = set(nodes) if nodes is not None else None
    idx, low, out, clock = {}, {}, [], [0]

    def nb(v):
        return g.adj[v] if allowed is None else (g.adj[v] & allowed)

    order = sorted(allowed) if allowed is not None else range(g.n)
    for s in order:
        if s in idx or not nb(s):
            continue
        idx[s] = low[s] = clock[0]
        clock[0] += 1
        stack = [(s, -1, iter(nb(s)))]
        while stack:
            v, par, it = stack[-1]
            pushed = False
            for w in it:
                if w == par:
                    continue
                if w in idx:
                    low[v] = min(low[v], idx[w])
                else:
                    idx[w] = low[w] = clock[0]
                    clock[0] += 1
                    stack.append((w, v, iter(nb(w))))
                    pushed = True
                    break
            if pushed:
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[v])
                if low[v] > idx[u]:
                    out.append((min(u, v), max(u, v)))
    return out


def seams(g):
    """接缝：两端没有共同邻居的边。桥必然是接缝，接缝不必然是桥。"""
    return [(a, b) for a, b in g.edges() if not (g.adj[a] & g.adj[b])]


def triangles(g):
    """三角面：三个两两相连的节点，规范为 a < b < c 的元组。"""
    out = set()
    for a in range(g.n):
        for b in g.adj[a]:
            if b <= a:
                continue
            for c in (g.adj[a] & g.adj[b]):
                if c > b:
                    out.add((a, b, c))
    return sorted(out)


def face_clusters(g):
    """面簇：共享一条边即相邻，并查集合并。返回 frozenset(面) 的列表。"""
    faces = triangles(g)
    if not faces:
        return []
    parent = {f: f for f in faces}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    owner = {}
    for f in faces:
        a, b, c = f
        for e in ((a, b), (a, c), (b, c)):
            if e in owner:
                union(f, owner[e])
            else:
                owner[e] = f

    groups = {}
    for f in faces:
        groups.setdefault(find(f), set()).add(f)
    return [frozenset(v) for v in groups.values()]


def sizes(clusters):
    return sorted((len(c) for c in clusters), reverse=True)


def jaccard(a, b):
    a, b = set(a), set(b)
    u = a | b
    return len(a & b) / len(u) if u else 1.0


def match_jaccard(prev, cur):
    """跨时刻簇匹配：贪心最大重叠配对后，各配对 Jaccard 的中位数。"""
    prev = list(prev)
    used = set()
    vals = []
    for c in cur:
        best, bo = None, 0.0
        for i, p in enumerate(prev):
            if i in used:
                continue
            ov = len(set(c) & set(p))
            if ov > bo:
                best, bo = i, ov
        if best is not None and bo > 0:
            used.add(best)
            vals.append(jaccard(c, prev[best]))
    if not vals:
        return 0.0
    vals.sort()
    return vals[len(vals) // 2]


def cut_vertices(g):
    """割点：删除后分量数增加的节点（Tarjan）。全图一次，O(V+E)。"""
    import sys
    sys.setrecursionlimit(max(10000, g.n * 4))
    disc, low, out, t = {}, {}, set(), [0]

    def dfs(v, par):
        disc[v] = low[v] = t[0]
        t[0] += 1
        child = 0
        for w in g.adj[v]:
            if w == par:
                continue
            if w in disc:
                low[v] = min(low[v], disc[w])
            else:
                child += 1
                dfs(w, v)
                low[v] = min(low[v], low[w])
                if par != -1 and low[w] >= disc[v]:
                    out.add(v)
        if par == -1 and child > 1:
            out.add(v)

    for s in range(g.n):
        if s not in disc and g.adj[s]:
            dfs(s, -1)
    return out


def _side_at_least(g, s, blocked, need):
    seen = {s}
    stack = [s]
    cnt = 1
    while stack and cnt < need:
        v = stack.pop()
        for w in g.adj[v]:
            if (v, w) == blocked or (w, v) == blocked:
                continue
            if w not in seen:
                seen.add(w)
                stack.append(w)
                cnt += 1
                if cnt >= need:
                    break
    return cnt >= need


def skeleton_bridges(g, nodes=None):
    """骨架桥：删除后两侧都至少 2 个节点。

    只有骨架桥删了会裂出新的非平凡块；叶子桥删了只吐一个孤立点（deg 0），
    而 blocks() 不把孤立点算作块——这正是 fuse 大量误判失败的真因。
    """
    out = []
    for x, y in bridges(g, nodes):
        if _side_at_least(g, x, (x, y), 2) and _side_at_least(g, y, (x, y), 2):
            out.append((x, y))
    return out
