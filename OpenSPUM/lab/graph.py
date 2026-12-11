# -*- coding: utf-8 -*-
"""E0 图原语：规则的唯一读写入口。

只保留四个原子操作。所有全局量（块、桥、面、接缝）一律由 observe.py
提供，禁止规则自己再算一遍——这是 E0 的全部目的：观测只有一处实现。

契约：
    n      节点总数
    adj[v] 邻居集合
    读数一律通过 adj / n 推导，不缓存、不预计算。
"""


class Graph:
    def __init__(self, n):
        self.n = n
        self.adj = [set() for _ in range(n)]

    # ---------------- 写 ----------------
    def add(self, a, b):
        """加边。已存在、自环一律拒绝，返回是否真的加上。"""
        if a == b or b in self.adj[a]:
            return False
        self.adj[a].add(b)
        self.adj[b].add(a)
        return True

    def delete(self, a, b):
        """删边。不存在返回 False。"""
        if b not in self.adj[a]:
            return False
        self.adj[a].discard(b)
        self.adj[b].discard(a)
        return True

    # ---------------- 读 ----------------
    def degree(self, v):
        return len(self.adj[v])

    def neighbors(self, v):
        return self.adj[v]

    def edges(self):
        return [(a, b) for a in range(self.n) for b in self.adj[a] if a < b]

    def edge_count(self):
        return sum(len(s) for s in self.adj) // 2

    def alive(self):
        """deg >= 1 的节点。deg 0 即不存在（A0），不进入任何观测。"""
        return [v for v in range(self.n) if self.adj[v]]

    def copy_into(self, other):
        for a, b in self.edges():
            other.add(a, b)
