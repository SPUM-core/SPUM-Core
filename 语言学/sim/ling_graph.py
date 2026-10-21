# -*- coding: utf-8 -*-
"""ling_graph.py —— G_ling 状态基元（LING-001/002/008/018）。

[L0] 定义：概念子图=节点+无向二值边（A1 ε∈{0,1}）；词=信号→概念锚点集的映射边；
语法化状态=SymbolEdge.concept_freq 与 grammaticalized 位（E5）。
纯标准库，确定性=调用方传入 seed。非比喻：这些结构就是文档定义的读数量。
"""
from __future__ import annotations
from itertools import combinations


class ConceptGraph:
    """概念子图 G=(V,E)。E 中元素为 frozenset({a,b})（无向边）。"""

    def __init__(self):
        self.V = set()
        self.E = set()

    def add_edge(self, a, b):
        if a == b:
            return
        self.V.add(a)
        self.V.add(b)
        self.E.add(frozenset((a, b)))

    def remove_edge(self, a, b):
        self.E.discard(frozenset((a, b)))

    def adjacency(self):
        adj = {v: set() for v in self.V}
        for e in self.E:
            x, y = tuple(e)
            adj[x].add(y)
            adj[y].add(x)
        return adj

    def degree(self, v):
        return sum(1 for e in self.E if v in e)

    def cycle(self, mu, prefix="c"):
        """μ-环闭合骨架（μ≥3，A3 三角剖分的最小环=木形单元）。返回节点名表。"""
        assert mu >= 3
        ns = [f"{prefix}{i}" for i in range(mu)]
        for i in range(mu):
            self.add_edge(ns[i], ns[(i + 1) % mu])
        return ns

    def tree(self, n, seed=0, prefix="t"):
        """无环树：n 节点 n-1 边。E1 对照类（链式预算内可无损线性化）。"""
        import random
        rng = random.Random(seed)
        ns = [f"{prefix}{i}" for i in range(n)]
        for i in range(1, n):
            self.add_edge(ns[i], ns[rng.randrange(i)])
        return ns

    def core2_edge_count(self):
        """环参与边数=反复剥去度数≤1节点后的 2-core 边数。纯环→μ；树→0。"""
        adj = self.adjacency()
        deg = {v: len(a) for v, a in adj.items()}
        removed = set()
        stack = [v for v, d in deg.items() if d <= 1]
        while stack:
            v = stack.pop()
            if v in removed:
                continue
            removed.add(v)
            for u in adj[v]:
                if u not in removed:
                    deg[u] -= 1
                    if deg[u] <= 1:
                        stack.append(u)
        return sum(1 for e in self.E if not (set(e) & removed))


class SymbolEdge:
    """词 = (signal, anchors) 稳定符号映射边（LING-008）。
    concept_freq：概念侧激活频率——语法化状态变量（LING-018）。"""

    def __init__(self, signal, anchors):
        self.signal = signal
        self.anchors = set(anchors)
        self.concept_freq = 1.0
        self.grammaticalized = False


class GLing:
    """词表侧 G_ling 实例（LING-001）：lexicon（符号边集）+ semantic（概念语义边图）。"""

    def __init__(self):
        self.lexicon = []
        self.semantic = ConceptGraph()

    def add_word(self, signal, anchors):
        w = SymbolEdge(signal, anchors)
        self.lexicon.append(w)
        for a, b in combinations(sorted(w.anchors), 2):
            self.semantic.add_edge(a, b)
        return w
