# -*- coding: utf-8 -*-
"""图论可计算指标（对应社会学模块 C1~C8 中 [可复算] 部分）。

统一图表示：Graph（邻接表 + 边权），纯 Python 标准库，确定性。
对应 C1~C8 标记 [可复算] 的公式；阈值/权重若为 [经验候选] 则在调用方文档标注。
"""
from __future__ import annotations

import math
from collections import deque


class Graph:
    """加权无向简单图。

    adj[u] = {v: 权重}；对称维护。权重 0 表示无边（add_edge 不建，step 中修剪）。
    """

    __slots__ = ("n", "adj")

    def __init__(self, n: int):
        self.n = n
        self.adj = [dict() for _ in range(n)]

    def add_edge(self, u: int, v: int, w: float = 1.0):
        if u == v or w <= 0:
            return
        self.adj[u][v] = w
        self.adj[v][u] = w

    def remove_edge(self, u: int, v: int):
        self.adj[u].pop(v, None)
        self.adj[v].pop(u, None)

    def has_edge(self, u: int, v: int) -> bool:
        return v in self.adj[u]

    def degree(self, v: int) -> int:
        return len(self.adj[v])

    def degrees(self) -> list[int]:
        return [len(self.adj[v]) for v in range(self.n)]

    def edges(self):
        """无向边列表 (u, v, w)，u<v。"""
        out = []
        for u in range(self.n):
            for v, w in self.adj[u].items():
                if u < v:
                    out.append((u, v, w))
        return out

    def edge_count(self) -> int:
        return sum(len(d) for d in self.adj) // 2


# ------------------------------------------------------------
# 基础图量（C1 组）
# ------------------------------------------------------------

def sigma_social(G: Graph) -> float:
    """C1.1 σ_social = |V|/|E|——社会密度。高 σ=人多关系稀。"""
    e = G.edge_count()
    return G.n / e if e > 0 else float("inf")


def mean_degree(G: Graph) -> float:
    """C1.2 平均社会度数 ⟨deg⟩。"""
    deg = G.degrees()
    return sum(deg) / len(deg) if deg else 0.0


def _components(G: Graph):
    """返回 (分量标签列表, 分量大小列表)。"""
    n = G.n
    comp = [-1] * n
    sizes = []
    cid = 0
    for start in range(n):
        if comp[start] != -1:
            continue
        comp[start] = cid
        q = deque([start])
        size = 0
        while q:
            v = q.popleft()
            size += 1
            for u in G.adj[v]:
                if comp[u] == -1:
                    comp[u] = cid
                    q.append(u)
        sizes.append(size)
        cid += 1
    return comp, sizes


def component_sizes(G: Graph):
    """连通分量大小降序（含孤立节点的 1）。"""
    _, sizes = _components(G)
    return sorted(sizes, reverse=True)


def largest_component(G: Graph):
    """最大连通分量节点列表。"""
    comp, sizes = _components(G)
    if not sizes:
        return list(range(G.n))
    big = sizes.index(max(sizes))
    return [v for v in range(G.n) if comp[v] == big]


def _bfs(G: Graph, src: int):
    """BFS 距离（不可达 -1）。"""
    dist = [-1] * G.n
    dist[src] = 0
    q = deque([src])
    while q:
        v = q.popleft()
        for u in G.adj[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def mean_path_length(G: Graph, only_largest=True) -> float:
    """C1.3 平均路径长度 L（默认最大连通分量）。"""
    nodes = largest_component(G) if only_largest else list(range(G.n))
    nodeset = set(nodes)
    if len(nodes) < 2:
        return float("inf")
    total = cnt = 0
    for s in nodes:
        d = _bfs(G, s)
        for t in nodes:
            if t != s and t in nodeset and d[t] > 0:
                total += d[t]
                cnt += 1
    return total / cnt if cnt else float("inf")


def clustering_coefficient(G: Graph) -> float:
    """C1.4 全局聚类系数 C = 3×三角形数 / 连通三元组数。"""
    triangles = 0
    triples = 0
    for v in range(G.n):
        nbr = list(G.adj[v])
        k = len(nbr)
        triples += k * (k - 1) // 2
        # 三角形：邻居对之间有边；每个三角形在 v 处计 1 次，最后 /3
        for i in range(k):
            ns = G.adj[nbr[i]]
            for j in range(i + 1, k):
                if nbr[j] in ns:
                    triangles += 1
    triangles //= 3
    return 3.0 * triangles / triples if triples > 0 else 0.0


def dangling_rate(G: Graph) -> float:
    """C1.5 δ_social = deg<2 的节点占比（悬挂端率）。"""
    return sum(1 for d in G.degrees() if d < 2) / G.n


# ------------------------------------------------------------
# 度分布与幂律（C1.2 / E2）
# ------------------------------------------------------------

def fit_powerlaw_gamma(G: Graph, k_min: int = 2, bins: int = 10) -> float:
    """对 deg>=k_min 的尾部分度做对数等宽分箱线性回归，返回幂指数 γ。

    p(k) ∝ k^{-γ}，log p = -γ log k + b。纯标准库最小二乘。
    """
    tail = [d for d in G.degrees() if d >= k_min]
    if len(tail) < 20:
        return float("nan")
    lo = math.log10(min(tail))
    hi = math.log10(max(tail))
    if hi - lo < 1e-9:
        return float("nan")
    edges = [lo + (hi - lo) * i / bins for i in range(bins + 1)]
    xs, ys = [], []
    n_total = len(tail)
    for i in range(bins):
        lo_k, hi_k = 10 ** edges[i], 10 ** edges[i + 1]
        c = sum(1 for d in tail if lo_k <= d < hi_k)
        if c == 0:
            continue
        width = hi_k - lo_k
        density = c / n_total / width
        k_mid = 10 ** ((edges[i] + edges[i + 1]) / 2)
        xs.append(math.log(k_mid))
        ys.append(math.log(density))
    if len(xs) < 2:
        return float("nan")
    m = len(xs)
    sx = sum(xs)
    sy = sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    denom = m * sxx - sx * sx
    if denom == 0:
        return float("nan")
    slope = (m * sxy - sx * sy) / denom
    return -slope


# ------------------------------------------------------------
# 介数中心性（C3.2，Brandes 无向无权）
# ------------------------------------------------------------

def betweenness(G: Graph, normalized=True) -> list[float]:
    """Brandes 介数中心性（无向无权）。"""
    n = G.n
    bc = [0.0] * n
    for s in range(n):
        S = []
        P = [[] for _ in range(n)]
        sigma = [0.0] * n
        sigma[s] = 1.0
        dist = [-1] * n
        dist[s] = 0
        q = deque([s])
        while q:
            v = q.popleft()
            S.append(v)
            for w in G.adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    P[w].append(v)
        delta = [0.0] * n
        while S:
            w = S.pop()
            for v in P[w]:
                delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                bc[w] += delta[w]
    if normalized and n > 2:
        # 无向图每个无序对在遍历全部源 s 时被计两次，等价于 networkx
        # 无向图末尾整体 /2；故归一化系数为 1/((n-1)(n-2))，星形中心=1。
        norm = 1.0 / ((n - 1) * (n - 2))
        bc = [x * norm for x in bc]
    return bc


# ------------------------------------------------------------
# 模块度（C2.1）——加权标签传播 + Newman Q
# ------------------------------------------------------------

def label_propagation(G: Graph, max_iter: int = 100, seed: int = 0):
    """加权标签传播，返回社区标签列表。"""
    import random
    rng = random.Random(seed)
    labels = list(range(G.n))
    for _ in range(max_iter):
        order = list(range(G.n))
        rng.shuffle(order)
        changed = False
        for v in order:
            if not G.adj[v]:
                continue
            lab_weight = {}
            for u, w in G.adj[v].items():
                lab = labels[u]
                lab_weight[lab] = lab_weight.get(lab, 0.0) + w
            best = max(lab_weight.values())
            candidates = [l for l, wgt in lab_weight.items() if wgt == best]
            new_lab = candidates[0] if len(candidates) == 1 else rng.choice(candidates)
            if new_lab != labels[v]:
                labels[v] = new_lab
                changed = True
        if not changed:
            break
    # 重映射连续 id
    uniq, out = {}, [0] * G.n
    for v in range(G.n):
        l = labels[v]
        if l not in uniq:
            uniq[l] = len(uniq)
        out[v] = uniq[l]
    return out


def modularity(G: Graph, labels: list[int]) -> float:
    """C2.1 Newman 模块度 Q。"""
    m = sum(w for _, _, w in G.edges())
    if m <= 0:
        return 0.0
    k = {v: sum(G.adj[v].values()) for v in range(G.n)}
    total = 0.0
    for u, v, w in G.edges():
        # 每条无向边贡献 (w - k_u k_v/2m)，且模块度只统计同社区
        if labels[u] == labels[v]:
            total += w - k[u] * k[v] / (2.0 * m)
    return total / m


def community_density_ratio(G: Graph, labels: list[int], group: int) -> float:
    """C2.2 某社区的内密度/外密度比。"""
    members = [v for v in range(G.n) if labels[v] == group]
    n_in = len(members)
    n_out = G.n - n_in
    if n_in < 2 or n_out < 1:
        return float("inf")
    e_in = sum(1 for u in members for v in G.adj[u] if v in members and u < v)
    e_cross = sum(1 for u in members for v in G.adj[u] if v not in members)
    rho_in = 2.0 * e_in / (n_in * (n_in - 1))
    rho_out = e_cross / (n_in * n_out)
    return rho_in / rho_out if rho_out > 1e-12 else float("inf")


# ------------------------------------------------------------
# 不平等（C4 组）
# ------------------------------------------------------------

def gini(values) -> float:
    """基尼系数（非负资源向量）。"""
    x = sorted(max(float(v), 0.0) for v in values)
    n = len(x)
    if n == 0:
        return 0.0
    total = sum(x)
    if total == 0:
        return 0.0
    cum = 0.0
    for i, v in enumerate(x, start=1):
        cum += i * v
    return (2.0 * cum) / (n * total) - (n + 1.0) / n


def degree_gini(G: Graph) -> float:
    """C4.2 度数基尼系数。"""
    return gini(G.degrees())


# ------------------------------------------------------------
# 层级（C3.3）
# ------------------------------------------------------------

def hierarchy_depth(G: Graph) -> int:
    """C3.3 层级深度：以最大介数节点为中心，到最大连通分量最外围节点的跳数。"""
    nodes = largest_component(G)
    if len(nodes) < 2:
        return 0
    bc = betweenness(G)
    center = max(range(G.n), key=lambda v: bc[v])
    d = _bfs(G, center)
    reachable = [d[v] for v in nodes if d[v] >= 0]
    return max(reachable) if reachable else 0


def concentration_centrality(G: Graph) -> float:
    """C3.3 介数集中度 κ = max BC / ΣBC。"""
    bc = betweenness(G)
    s = sum(bc)
    return max(bc) / s if s > 0 else 0.0


# ------------------------------------------------------------
# 健康向量（C1.6 原料）
# ------------------------------------------------------------

def social_health_vector(G: Graph) -> dict:
    """C1.6 S_social 五维读数（各维∈[0,1]，越大越健康；阈值仍为经验候选）。"""
    n = G.n
    deg = G.degrees()
    sizes = component_sizes(G)
    delta = dangling_rate(G)
    iso = sum(1 for d in deg if d == 0) / n
    L = mean_path_length(G)
    return {
        "connectivity": sizes[0] / n if sizes else 0.0,
        "low_isolation": 1.0 - iso,
        "low_inequality": 1.0 - degree_gini(G),
        "low_dangling": 1.0 - delta,
        "reachability": 1.0 / (1.0 + L) if L != float("inf") else 0.0,
    }


if __name__ == "__main__":
    G = Graph(4)
    for u, v in [(0, 1), (0, 2), (1, 2)]:
        G.add_edge(u, v, 1.0)
    print("sigma:", round(sigma_social(G), 4))
    print("mean_deg:", mean_degree(G))
    print("L:", mean_path_length(G))
    print("C:", clustering_coefficient(G))
    print("delta:", dangling_rate(G))
    print("gini:", round(degree_gini(G), 4))
    print("BC:", [round(x, 3) for x in betweenness(G)])
    print("Q:", round(modularity(G, label_propagation(G)), 4))
