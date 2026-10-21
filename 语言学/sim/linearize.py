# -*- coding: utf-8 -*-
"""linearize.py —— 图→序列编码（LING-004/011）。

[L0] 机制：句法线性化=给概念节点排一个全序（一维时间序列），词序是边方向的投影
（spum-句法与结构.md §1.1）。环 A→B→C→A 的闭合性必须被起点打断。
"""
from __future__ import annotations
from itertools import combinations


def greedy_order(V, E, start=None):
    """贪心线性化：从 start 出发，每帧选"与已排集合有边"的节点（优先度数高者）。
    返回节点全序。纯确定性（同 (V,E,start) → 同序列）。"""
    V = sorted(V)
    if not V:
        return []
    adj = {v: set() for v in V}
    for e in E:
        x, y = tuple(e)
        if x in adj and y in adj:
            adj[x].add(y)
            adj[y].add(x)
    if start is None:
        start = max(V, key=lambda v: (len(adj[v]), v))
    placed = [start]
    remaining = [v for v in V if v != start]
    frontier = set(placed)
    while remaining:
        cand = [v for v in remaining if adj[v] & frontier]
        if not cand:
            cand = [min(remaining, key=lambda v: (len(adj[v]), v))]  # 断连分支兜底
        nxt = max(cand, key=lambda v: (len(adj[v] & frontier), len(adj[v]), v))
        placed.append(nxt)
        frontier.add(nxt)
        remaining.remove(nxt)
    return placed


def crossing_edges(order, E):
    """编码损失读数=线性化后"跨越"的边数。

    一条边 (a,b) 若在序列中不相邻，则接收者必须靠多跳推理重建它 → 记 1 次损失。
    返回跨越边集合。
    """
    pos = {v: i for i, v in enumerate(order)}
    out = set()
    for e in E:
        x, y = tuple(e)
        if abs(pos[x] - pos[y]) != 1:
            out.add(e)
    return out


def hop_distance(order, E, a, b):
    """重建一条跨越边所需的解码跳数（沿"序列相邻+原图边"能走的最短路径）。
    找不到路径返回 None。"""
    pos = {v: i for i, v in enumerate(order)}
    if a not in pos or b not in pos:
        return None
    # 邻接=原图边；跳数=原图最短路径
    adj = {v: set() for v in order}
    for e in E:
        x, y = tuple(e)
        if x in adj and y in adj:
            adj[x].add(y)
            adj[y].add(x)
    import collections
    dq = collections.deque([a])
    dist = {a: 0}
    while dq:
        v = dq.popleft()
        if v == b:
            return dist[v]
        for u in adj[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                dq.append(u)
    return None


def linearize_info_loss(graph, order=None, start=None):
    """一次线性化的拓扑信息损失读数。

    返回 dict：
      n_edges, n_crossing（跨越边数）, loss_ratio = n_crossing/n_edges,
      hop_sum（跨越边跳数代价和，缺失=+inf 由调用方判定）
    约束：跨越边数下界 = max(0, |E| - (|V|-1))——序列相邻位只有 |V|-1 个。
    """
    V, E = graph.V, graph.E
    if order is None:
        order = greedy_order(V, E, start=start)
    cross = crossing_edges(order, E)
    rec = reconstruct_edges(order)  # 解码侧只有重建边——推理跳数沿 rec 走
    hops, inf_cnt = 0, 0
    for e in cross:
        x, y = tuple(e)
        h = hop_distance(order, rec, x, y)
        if h is None:
            inf_cnt += 1
            h = len(V)
        hops += max(h - 1, 0)  # 已排相邻(h=1)不计；h 跳的额外代价=h-1
    return {
        "order": order,
        "n_edges": len(E),
        "n_crossing": len(cross),
        "loss_ratio": len(cross) / len(E) if E else 0.0,
        "hop_cost": hops,
        "unreachable": inf_cnt,
        "lower_bound": max(0, len(E) - (len(V) - 1)),
    }


def reconstruct_edges(order):
    """序列→图 重建（解码侧 LING-002）：解码器只能从序列直接得到相邻边。"""
    return {frozenset(order[i:i + 2]) for i in range(len(order) - 1)}


def dfs_order(V, E, start=None):
    """DFS 访问序——spanning-tree 遍历的线性化策略（LING-011 的一种编码）。
    性质：树边（DFS 生成树）全部相邻保真，跨越边=非树边=环基数 μ。
    路径图从端点起 → 零跨越（无损存在的确定性见证）。"""
    V = sorted(V)
    if not V:
        return []
    adj = {v: set() for v in V}
    for e in E:
        x, y = tuple(e)
        if x in adj and y in adj:
            adj[x].add(y)
            adj[y].add(x)
    if start is None:
        endp = [v for v in V if len(adj[v]) == 1]
        start = endp[0] if endp else max(V, key=lambda v: (len(adj[v]), v))
    order, seen = [start], {start}

    def walk(v):
        for u in sorted(adj[v], key=lambda u: (-len(adj[u]), u)):
            if u not in seen:
                seen.add(u)
                order.append(u)
                walk(u)

    walk(start)
    for v in V:  # 孤点/断连分量兜底
        if v not in seen:
            order.append(v)
    return order


def iso_score(E_src, E_rec):
    """重建同构度读数 |E_src ∩ E_rec| / |E_src|。源图空→1.0（无信息可丢）。"""
    if not E_src:
        return 1.0
    return len(E_src & E_rec) / len(E_src)


def multiset_of_orders(V, E, sample_cap=4096):
    """穷举全序（|V|! 上限内）→ 覆盖边多重集；超出采样上限返回 None。"""
    import itertools
    if len(V) > 8:
        return None
    cnt = {}
    for perm in itertools.permutations(sorted(V)):
        edges = sorted(tuple(sorted(e)) for e in reconstruct_edges(perm))
        key = tuple(edges)
        cnt[key] = cnt.get(key, 0) + 1
    return cnt
