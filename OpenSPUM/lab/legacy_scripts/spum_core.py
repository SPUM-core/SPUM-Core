# -*- coding: utf-8 -*-
"""
spum_core.py —— 判据与引擎的唯一来源

engine.py（单次跑）和 verify_engine.py（稳定性复核）都从这里取，
不再各带一份。import 时不做任何事，不打印。

对外：
    build(n, edges)              邻接表
    faces_of(n, edges)           从表导出面；返回 (面集合, 过载边)
    judge(n, edges)              只吃表 → None 或 {V,E,F,chi}
    is_crystal(n, edges)         面体 且 χ=2
    link_is_cycle(adj, v)        一个 id 的邻居是否构成闭环
    enumerate_crystals(n)        穷举 n 个 id 上所有晶子（带缓存）
    icosahedron()                十二元那个体
    Universe(...)                动力学
"""

import itertools

# ============================================================ 判据


def build(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def faces_of(n, edges):
    """
    面从表里导出，不是输入。
    一条关系 (a,b) 的公共邻居恰好两个 —— 那两个各撑一张面。
    共邻不是两个，这条关系就说不清自己挂着几张面，整张表不是面体。
    """
    adj = build(n, edges)
    faces = set()
    over = []
    for a, b in edges:
        s = adj[a] & adj[b]
        if len(s) != 2:
            over.append(((a, b), len(s)))
            continue
        for c in s:
            faces.add(tuple(sorted((a, b, c))))
    return faces, over


def judge(n, edges):
    adj = build(n, edges)
    faces, over = faces_of(n, edges)
    if over:
        return None
    if (2 * len(edges)) % 3:
        return None
    F = 2 * len(edges) // 3
    if len(faces) != F:
        return None
    seen = {0}
    st = [0]
    while st:
        v = st.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                st.append(w)
    if len(seen) != n:
        return None
    return {"V": n, "E": len(edges), "F": F, "chi": n - len(edges) + F}


def is_crystal(n, edges):
    r = judge(n, edges)
    return r is not None and r["chi"] == 2


def link_is_cycle(adj, v):
    nb = sorted(adj[v])
    if not nb:
        return False
    for x in nb:
        if sum(1 for y in nb if y in adj[x]) != 2:
            return False
    seen = {nb[0]}
    st = [nb[0]]
    while st:
        u = st.pop()
        for w in nb:
            if w in adj[u] and w not in seen:
                seen.add(w)
                st.append(w)
    return len(seen) == len(nb)


# ============================================================ 穷举

_ENUM_CACHE = {}


def enumerate_crystals(n):
    """n 个 id 上所有满足判据的关系表。n ≤ 7 可暴力。"""
    if n in _ENUM_CACHE:
        return _ENUM_CACHE[n]
    E = 3 * n - 6
    all_e = list(itertools.combinations(range(n), 2))
    hits = []
    for comb in itertools.combinations(all_e, E):
        if is_crystal(n, comb):
            hits.append(comb)
    _ENUM_CACHE[n] = hits
    return hits


def icosahedron():
    e = []
    for i in range(1, 6):
        e.append((i, i % 5 + 1))
        e.append((i + 5, (i % 5 + 1) + 5))
        e.append((0, i))
        e.append((11, i + 5))
        e.append((i, i + 5))
        e.append((i, (i % 5 + 1) + 5))
    return 12, sorted(set(tuple(sorted(x)) for x in e))


def templates(sizes):
    """尺寸 → 边表。4/6/7 来自穷举，12 用手搭的那个。"""
    out = {}
    for k in sizes:
        if k == 12:
            out[k] = tuple(icosahedron()[1])
        else:
            hits = enumerate_crystals(k)
            if not hits:
                raise ValueError(f"{k} 元没有晶子")
            out[k] = tuple(hits[0])
    return out


# ============================================================ 动力学


class Universe:
    """
    晶子自己认领 id（一段连续块，块之间几乎不会撞号）。
    相遇 = 一个游离 id 同时连上两份闭合 —— 一旦连上，两边就在同一张表里。
    表说了算：复合体不是面体，两份都不存在。
    """

    def __init__(self, sizes, p_nuc, a_bridge, seed=0, template_map=None):
        import random as _r
        self.rng = _r.Random(seed)
        self.sizes = list(sizes)
        self.p_nuc = p_nuc
        self.a_bridge = a_bridge
        self.tpl = template_map or templates(set(sizes))
        self.alive = []
        self.born = 0
        self.ann = 0
        self.pairs = {}
        self.lives = {}
        self.bridge_tried = 0
        self.extinct_at = None

    def nucleate(self, t):
        k = self.rng.choice(self.sizes)
        lo = self.rng.randrange(0, 10 ** 9 - 20)
        self.alive.append({"ids": list(range(lo, lo + k)), "k": k, "born": t})
        self.born += 1

    def _composite(self, a, b):
        relabel = {}
        nxt = 0
        for party in (a, b):
            for x in party["ids"]:
                relabel[x] = nxt
                nxt += 1
        bridge_id = nxt
        edges = set()
        for party in (a, b):
            ids = party["ids"]
            for u, v in self.tpl[party["k"]]:
                edges.add(tuple(sorted((relabel[ids[u]], relabel[ids[v]]))))
        edges.add(tuple(sorted((relabel[a["ids"][0]], bridge_id))))
        edges.add(tuple(sorted((relabel[b["ids"][0]], bridge_id))))
        return nxt + 1, sorted(edges)

    def bridge(self, t):
        if len(self.alive) < 2:
            return False
        i, j = self.rng.sample(range(len(self.alive)), 2)
        self.bridge_tried += 1
        a, b = self.alive[i], self.alive[j]
        n, edges = self._composite(a, b)
        res = judge(n, edges)
        if res is not None and res["chi"] == 2:
            return False                      # 复合体成立 → 不算湮灭（实测从不发生）
        self.ann += 1
        key = a["k"] + b["k"]
        self.pairs[key] = self.pairs.get(key, 0) + 1
        for party in (a, b):
            self.lives.setdefault(party["k"], []).append(t - party["born"])
        for idx in sorted((i, j), reverse=True):
            self.alive.pop(idx)
        return True

    def step(self, t):
        if self.rng.random() < self.p_nuc:
            self.nucleate(t)
        if len(self.alive) > 1:
            if self.rng.random() < min(1.0, self.a_bridge * len(self.alive)):
                self.bridge(t)
        if self.extinct_at is None and self.born > 0 and not self.alive:
            self.extinct_at = t

    def run(self, steps, keep_trace=False):
        trace = []
        for t in range(steps):
            self.step(t)
            if keep_trace and t % max(1, steps // 40) == 0:
                trace.append((t, len(self.alive)))
        self.trace = trace
        return self

    # ---------------- 读数

    def spectrum(self):
        spec = {}
        for c in self.alive:
            spec[c["k"]] = spec.get(c["k"], 0) + 1
        return dict(sorted(spec.items()))

    def balance(self):
        return self.born - 2 * self.ann

    def life_stats(self):
        out = {}
        for k, L in sorted(self.lives.items()):
            m = sum(L) / len(L)
            var = sum((x - m) ** 2 for x in L) / len(L)
            out[k] = {"n": len(L), "mean": m, "std": var ** 0.5, "max": max(L)}
        return out