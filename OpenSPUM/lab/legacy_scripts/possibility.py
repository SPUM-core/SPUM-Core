# -*- coding: utf-8 -*-
"""possibility.py — SPUM「可能性 → 阻断 → 快照」原型 v0

核心约定
--------
可能性图 P：谁「可能」与谁相连。这是帧的初始条件，也是唯一的外生输入。
现实化集 R ⊆ P：本帧已经确定的关系。帧内只加不减（单调）。
容量 κ：每个节点最多现实化多少条关系。
        —— 注意：κ 是这份原型要**审**的对象，不是公理。

读法（来自 MATH-026）
--------------------
一条边 A–B 记的不是「A 能到 B」，而是「B 从 A 那里拿走了一份可能」。
所以 R 不需要边权、不需要方向、不需要标签：
被阻断的东西就是 A 在同一张图上的其余可能性，语义已经分散在拓扑里。

本文件想回答的唯一问题
--------------------
「谁连着谁的快照就是全部」能不能成立？等价于：
不同调度顺序跑同一张 P，最终快照是否逐字节相同？
相同 ⇒ 快照是规范形式（normal form），这句话成立。
不同 ⇒ 快照只是某次运行的产物，这句话不成立。

读数
----
  |R|            本帧现实化了多少条关系
  Σ(κ − deg)     剩余可能性总量（空位）
  dead           有剩余可能性、但邻居全闭合而无处可连的节点数
  快照哈希         R 的规范形式，用于跨调度对拍
"""

from __future__ import annotations

import hashlib
import json


# ---------------------------------------------------------------- 基础

def hkey(*parts) -> int:
    """跨进程稳定的整数键（不用内置 hash，它按进程加盐）。"""
    s = "|".join(str(p) for p in parts)
    return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:12], 16)


class PossibilityNetwork:
    """可能性图 P。不可变；帧只往它上面加关系，不改它。"""

    def __init__(self, n: int, potential_edges, kappa: int):
        self.n = n
        self.kappa = kappa
        self.P = [set() for _ in range(n)]
        for u, v in potential_edges:
            if u == v:
                continue
            self.P[u].add(v)
            self.P[v].add(u)
        self._edges = tuple(
            sorted((u, v) for u in range(n) for v in self.P[u] if u < v)
        )

    def edges_all(self):
        return self._edges

    def neighbors(self, v):
        return self.P[v]


def degrees(n, edges):
    d = [0] * n
    for u, v in edges:
        d[u] += 1
        d[v] += 1
    return d


def snapshot(edges) -> str:
    """R 的规范形式：排序后取哈希。对拍就比这个。"""
    return hashlib.sha256(
        json.dumps(sorted(tuple(sorted(e)) for e in edges)).encode()
    ).hexdigest()[:16]


def readout(net, R) -> dict:
    d = degrees(net.n, R)
    closed = lambda v: d[v] >= net.kappa
    dead = 0
    for v in range(net.n):
        if closed(v):
            continue
        # 还有空位，但没有任何「双方都有空位」的尚未现实化的潜在邻居
        hope = False
        for u in net.P[v]:
            if not closed(u) and (min(v, u), max(v, u)) not in R:
                hope = True
                break
        if not hope:
            dead += 1
    hist = {}
    for x in d:
        hist[x] = hist.get(x, 0) + 1
    return {
        "edges": len(R),
        "residual": sum(net.kappa - x for x in d),
        "dead": dead,
        "deg_max": max(d) if d else 0,
        "deg_hist": dict(sorted(hist.items())),
        "snapshot": snapshot(R),
    }


# ---------------------------------------------------------------- 三条规则

def run_greedy(net: PossibilityNetwork, edges_in_order) -> set:
    """规则 A：双边容量 + 任意顺序。

    把潜在边按给定顺序过一遍，双方都还有空位就连上。
    等价于「反复任取一条双方都有空位的边接上，直到没有」——
    因为度数只增不减，一旦某条边因为端点满而被跳过，它就永远轮不到了。
    """
    R = set()
    d = [0] * net.n
    for u, v in edges_in_order:
        if d[u] < net.kappa and d[v] < net.kappa:
            R.add((u, v))
            d[u] += 1
            d[v] += 1
    return R


def run_onesided(net: PossibilityNetwork) -> set:
    """规则 B：单边选择（每个节点自顾自挑 top-κ）。

    对照 LLM 的注意力：query 单方面挑 key，key 不需要同意。
    完全局部、完全避开调度顺序，但也就没有「协商」，一轮定死。
    """
    R = set()
    for v in range(net.n):
        cand = sorted(net.P[v], key=lambda u: (hkey(v, u), u))[: net.kappa]
        for u in cand:
            R.add((min(v, u), max(v, u)))
    return R


def priorities_by(net: PossibilityNetwork, keyfn):
    """通用版：由 keyfn 决定边的高低优先，升序即高优先。

    关键认识：**唯一性不依赖这里选哪个判据**，只依赖"它是全序、良基"。
    判据决定的不是快照是否唯一，而是唯一的那张快照长什么样。
    所以机制负责唯一，判据负责形态 —— 这两件事可以分开审。
    """
    edges = net.edges_all()
    key = {e: (keyfn(e[0], e[1], net), hkey(e[0], e[1])) for e in edges}
    order = sorted(edges, key=lambda e: key[e])
    rank = {e: i for i, e in enumerate(order)}
    return order, rank


def run_priority_key(net: PossibilityNetwork, keyfn, rng=None):
    """规则 D 的通用形式：换判据，机制不动。"""
    order, rank = priorities_by(net, keyfn)

    def incident(u):
        return [(min(u, x), max(u, x)) for x in net.P[u]]

    inc_u, inc_v = {}, {}
    for e in order:
        u, v = e
        inc_u[e] = [f for f in incident(u) if f != e and rank[f] < rank[e]]
        inc_v[e] = [f for f in incident(v) if f != e and rank[f] < rank[e]]

    A = {e: 0 for e in order}

    def decide(e):
        u, v = e
        su = sum(A[f] for f in inc_u[e])
        sv = sum(A[f] for f in inc_v[e])
        return 1 if (su < net.kappa and sv < net.kappa) else 0

    if rng is None:
        for e in order:
            A[e] = decide(e)
        return {e for e in order if A[e]}

    undecided = set(order)
    decided = set()
    while undecided:
        ready = [e for e in undecided if all(f in decided for f in inc_u[e] + inc_v[e])]
        if not ready:
            break
        e = rng.choice(ready)
        A[e] = decide(e)
        decided.add(e)
        undecided.discard(e)
    return {e for e in order if A[e]}


def priorities(net: PossibilityNetwork):
    """规则 D 的边序：共同可能邻居越多越优先，同分用哈希定序。

    这个序完全由拓扑算出来，不需要外部注入权重——
    「已经通过同一个节点彼此相邻的，先接」本身就是一条关系判据。
    """
    edges = net.edges_all()
    prio = {}
    for u, v in edges:
        cn = len(net.P[u] & net.P[v])
        prio[(u, v)] = (cn, hkey(u, v))
    order = sorted(edges, key=lambda e: (-prio[e][0], prio[e][1]))
    rank = {e: i for i, e in enumerate(order)}
    return order, rank


def run_priority(net: PossibilityNetwork, rng=None):
    """规则 D：阻断沿优先级传导。

    一条边能不能成立，只看一件事：
    在它之前（更高优先），它的两个端点各自已经被占掉了几次。
    两端都还没满 κ，这条边才成立——这正是「A 连着 B，一部分可能被阻断」，
    只不过把「谁先阻断谁」交给了拓扑自己排出的次序。

    关键性质：这个定义是**良基递推**（优先级是有限全序），
    所以解唯一，而且每个解只依赖自己 1-环内更高优先的边。
    唯一性来自良基性，不需要任何全局调度。

    rng=None 时按优先级降序一遍扫完（标准顺序）；
    传入 rng 时改走事件驱动：每步在所有「依赖已决」的边里随机挑一条，
    用来验证「不同合法调度是否给出同一快照」。
    """
    order, rank = priorities(net)

    def incident(u):
        return [(min(u, x), max(u, x)) for x in net.P[u]]

    inc_u, inc_v = {}, {}
    for e in order:
        u, v = e
        inc_u[e] = [f for f in incident(u) if f != e and rank[f] < rank[e]]
        inc_v[e] = [f for f in incident(v) if f != e and rank[f] < rank[e]]

    A = {e: 0 for e in order}

    def decide(e):
        u, v = e
        su = sum(A[f] for f in inc_u[e])
        sv = sum(A[f] for f in inc_v[e])
        return 1 if (su < net.kappa and sv < net.kappa) else 0

    if rng is None:
        for e in order:
            A[e] = decide(e)
        return {e for e in order if A[e]}

    undecided = set(order)
    decided = set()
    guard = 0
    while undecided:
        ready = [e for e in undecided if all(f in decided for f in inc_u[e] + inc_v[e])]
        if not ready:  # 理论上不会发生；优先级是全序
            break
        e = rng.choice(ready)
        A[e] = decide(e)
        decided.add(e)
        undecided.discard(e)
        guard += 1
        if guard > 10 * len(order):
            break
    return {e for e in order if A[e]}


def run_closure(net: PossibilityNetwork, max_iter: int = 60):
    """规则 C：把容量从「约束」改成「可迭代的单调算子」，看能不能有唯一不动点。

    F(E) = E ∪ { (u,v) ∈ P : deg_E(u) < κ 且 deg_E(v) < κ }

    F 对 E 是**反单调**的（E 越大，空位越少，能加的越少），
    所以它不是格上的单调算子，未必有不含容量的不动点。
    这里实测：迭代到底收敛成什么、是否违反容量。
    """
    E = frozenset()
    seen = {E: 0}
    for it in range(1, max_iter + 1):
        d = degrees(net.n, E)
        nxt = set(E)
        for u, v in net.edges_all():
            if d[u] < net.kappa and d[v] < net.kappa:
                nxt.add((u, v))
        nxt = frozenset(nxt)
        if nxt == E:
            return E, it, "fixed"
        if nxt in seen:
            return E, it, f"cycle(len={it - seen[nxt]})"
        seen[nxt] = it
        E = nxt
    return E, max_iter, "not-fixed"