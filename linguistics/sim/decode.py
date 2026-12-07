# -*- coding: utf-8 -*-
"""decode.py —— 序列→图重建与跨语言对齐（LING-002/022，E1/E6）。"""
from __future__ import annotations
from .linearize import greedy_order, reconstruct_edges, iso_score, multiset_of_orders, crossing_edges


def decode_roundtrip(graph, seed_signal=None):
    """一次完整 图→序列→图 通信的读数。
    发射=贪心线性化全序；重建=接收者只取相邻位。返回读数 dict。"""
    order = greedy_order(graph.V, graph.E)
    rec = reconstruct_edges(order)
    cross = crossing_edges(order, graph.E)
    return {
        "order": order,
        "reconstructed": rec,
        "iso": iso_score(graph.E, rec),
        "n_edges": len(graph.E),
        "n_crossing": len(cross),
        "lost_edges": cross,
    }


def canonical(E, V):
    """图的规范键（多重同构检测的廉价代理：度序列+边数+2-core边数）。
    非完全同构判定——对环/树样本足够。"""
    from .ling_graph import ConceptGraph
    g = ConceptGraph()
    g.V, g.E = set(V), set(E)
    degs = tuple(sorted(g.degree(v) for v in g.V))
    return (len(g.E), degs, g.core2_edge_count())


def align_score(gA, gB):
    """跨语言概念子图对齐读数（LING-022）：
    两语言各自持有"同一源概念子图"的节点重命名版。
    可译性=存在序列对使重建图规范键一致；穷举双方所有线性化序列。"""
    VA, VB = gA.V, gB.V
    if len(VA) != len(VB) or not gA.E or not gB.E:
        return {"aligned": len(VA) == len(VB) and not gA.E and not gB.E,
                "pairs_tried": 0}
    import itertools
    keysA = {}
    for permA in itertools.permutations(sorted(VA)):
        keysA.setdefault(canonical(reconstruct_edges(permA), VA), 0)
        keysA[canonical(reconstruct_edges(permA), VA)] += 1
    hits, tried = 0, 0
    for permB in itertools.permutations(sorted(VB)):
        tried += 1
        k = canonical(reconstruct_edges(permB), VB)
        if k in keysA:
            hits += keysA[k]
    return {"aligned": hits > 0, "pairs_tried": tried, "hit_pairs": hits}
