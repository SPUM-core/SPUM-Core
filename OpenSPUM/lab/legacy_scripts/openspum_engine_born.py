# -*- coding: utf-8 -*-
"""openspum_engine_born.py —— 没有 n 的引擎：节点因关系而生

原引擎七处依赖预分配的 n：
  1 self.adj = [set()]*n       节点池
  2 free_nodes()               靠"空位"决定能不能长
  3 attach()                   从空位里挑一个新节点
  4 close_triangles()          randrange(self.n) 抽样
  5 repair_after_cut()         10*self.n 循环上界
  6 quantum_step() 的 alt 支路  randrange(self.n) 找空位
  7 step()                     rate*self.n 出生速率
  8 components()               range(self.n) 遍历

本文件把 n 全部拆掉：
  · 节点存在 ⇔ 它有至少一条关系。无关系的节点不是节点，只是已用过的号。
  · 出生 = 在一次出生事件里现场造一个号并接上，不预分配、不找空位。
  · 死亡 = 它的关系全没了。不需要删除动作，它自己就不存在了。

问题就变成：**没有 n 压着，尺寸会怎样？**
  anchor   原 attach 规则：从已有关系上挂一个新节点（接 2 个）
  open_edge 只在"开口边"（恰 1 个共邻 = 只有 1 个面）上生，接两个端点
  face      只在"开口面"上生，新节点接这个三角的三个角（E21 的盖面）

三条都跑，看尺寸是爆、是塌、还是自己稳住。
"""

import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from observe import triangles as tri_of


class BornSPUM:
    def __init__(self, seed=20261208, beta=0.004, rate=0.002,
                 birth="anchor", share=0.5, init_nodes=8, init_edges=12,
                 witness=False, cap_faces=0, init="edges"):
        self.rng = random.Random(seed)
        self.adj = {}
        self._next = 0
        self.beta = beta
        self.rate = rate
        self.birth = birth
        self.share = share
        self.witness = witness        # 没有共同邻居的关系必须剪（硬约束，不是参数）
        self.cap_faces = cap_faces    # 一条关系最多几个面（几何上限 5）
        self._acc = 0.0
        self._acc_t = 0
        self._alive_n = 0
        for _ in range(init_nodes):
            self._born()
        pool = list(self.adj)
        if init == "triangles":
            # 见证约束下必须从"已被见证"的初始态起步。
            # 随机散边第一步就被剪光，那是初始化 artifact，不是物理。
            for _ in range(max(1, init_nodes // 3)):
                a, b, c = self.rng.sample(pool, 3)
                self._add(a, b)
                self._add(b, c)
                self._add(a, c)
        else:
            for _ in range(init_edges):
                a, b = self.rng.sample(pool, 2)
                self._add(a, b)

    # ---------- 基本操作 ----------
    @property
    def n(self):
        """号空间的大小。注意：号 ≠ 节点。号用掉了但没关系的，不是节点。"""
        return self._next

    def _born(self):
        v = self._next
        self._next += 1
        self.adj[v] = set()
        return v

    def _add(self, a, b):
        if a == b or b in self.adj[a]:
            return False
        if self.cap_faces:
            # 加 (a,b) 会给所有以 (a,b) 为边的三角各加一个面。
            # 硬约束：任何一条关系的面数不许超过几何上限。
            for c in (self.adj[a] & self.adj[b]):
                if len(self.adj[a] & self.adj[c]) >= self.cap_faces:
                    return False
                if len(self.adj[b] & self.adj[c]) >= self.cap_faces:
                    return False
        if not self.adj[a]:
            self._alive_n += 1
        if not self.adj[b]:
            self._alive_n += 1
        self.adj[a].add(b)
        self.adj[b].add(a)
        return True

    def _del(self, a, b):
        if b in self.adj[a]:
            self.adj[a].discard(b)
            self.adj[b].discard(a)
            if not self.adj[a]:
                self._alive_n -= 1
            if not self.adj[b]:
                self._alive_n -= 1
            return True
        return False

    def alive_count(self):
        return self._alive_n

    def _sample_alive(self):
        """O(1) 抽一个活节点：随机取号，空号就再抽。"""
        if self._alive_n <= 0:
            return None
        for _ in range(30):
            v = self.rng.randrange(self._next)
            if self.adj[v]:
                return v
        AL = self.alive()
        return AL[self.rng.randrange(len(AL))] if AL else None

    def alive(self):
        return [v for v, s in self.adj.items() if s]

    def edges(self):
        return [(a, b) for a, s in self.adj.items() for b in s if a < b]

    def nfaces(self, a, b):
        """关系 (a,b) 上有几个面 = 有几个共同邻居。"""
        return len(self.adj[a] & self.adj[b])

    # ---------- 出生 ----------
    def birth_once(self):
        if self._alive_n <= 0:
            return 0
        if self.birth == "anchor":
            v = self._sample_alive()
            if v is None or not self.adj[v]:
                return 0
            u = list(self.adj[v])[self.rng.randrange(len(self.adj[v]))]
            w = self._born()
            made = 0
            if self._add(v, w):
                made += 1
            if self._add(u, w):
                made += 1
            for x in list(self.adj[v]):
                if x != u and self.rng.random() < self.share and self._add(x, w):
                    made += 1
            return made

        # 后两条都要求"开口边"：恰 1 个共邻 = 只有 1 个面
        # 抽样方式：随机挑一个活节点，再挑它的一个邻居 —— O(1)，不去重建整张边表
        for _ in range(40):
            a = self._sample_alive()
            if a is None or not self.adj[a]:
                continue
            nb = list(self.adj[a])
            b = nb[self.rng.randrange(len(nb))]
            cn = self.adj[a] & self.adj[b]
            if len(cn) != 1:
                continue
            c = next(iter(cn))
            w = self._born()
            made = 0
            if self._add(a, w):
                made += 1
            if self._add(b, w):
                made += 1
            if self.birth == "face":
                if self._add(c, w):
                    made += 1
            return made
        return 0

    def break_edges(self):
        for a, b in self.edges():
            if self.rng.random() < self.beta:
                self._del(a, b)

    def prune_unwitnessed(self):
        """见证约束：两端没有共同邻居的关系，等于不在任何面上，必须剪。
        这是约束不是参数 —— 它剪掉的是"画不出位置的关系"。"""
        removed = 0
        for _ in range(20):
            bad = [(a, b) for a, b in self.edges()
                   if not (self.adj[a] & self.adj[b])]
            if not bad:
                break
            for a, b in bad:
                if not (self.adj[a] & self.adj[b]):
                    if self._del(a, b):
                        removed += 1
        return removed

    # ---------- 一步 ----------
    def step(self):
        self._acc_t += 1
        # 出生速率按现有人口定，不按 n
        self._acc += self.rate * max(1, self._alive_n)
        while self._acc >= 1.0:
            self.birth_once()
            self._acc -= 1.0
        self.break_edges()
        if self.witness:
            self.prune_unwitnessed()

    # ---------- 观测 ----------
    def stats(self):
        AL = self.alive()
        es = self.edges()
        V, E = len(AL), len(es)
        return {"V": V, "E": E, "edges": E,
                "avg_deg": (2 * E / V) if V else 0,
                "max_deg": max((len(self.adj[v]) for v in AL), default=0),
                "graveyard": self._next - V,
                "alive_n": self._alive_n}


def run(birth, steps=12000, beta=0.004, rate=0.002, seed=20261208, watch=3000):
    g = BornSPUM(seed=seed, beta=beta, rate=rate, birth=birth)
    traj = []
    for t in range(steps):
        g.step()
        if (t + 1) % watch == 0:
            s = g.stats()
            s["t"] = t + 1
            traj.append(s)
    return g, traj


def main():
    print("=" * 78)
    print("E23 拆掉 n：节点因关系而生，看尺寸会不会自己稳住")
    print("=" * 78)
    print(f"  beta=0.004（每秒断的比例）　rate=0.002（每人每秒出生概率）")
    for birth in ("anchor", "open_edge", "face"):
        g, traj = run(birth)
        print(f"\n  [{birth}]")
        print(f"    {'t':>7}{'V':>8}{'E':>8}{'平均度':>8}{'最大度':>7}{'坟场':>8}")
        for s in traj:
            print(f"    {s['t']:>7}{s['V']:>8}{s['E']:>8}"
                  f"{s['avg_deg']:>8.2f}{s['max_deg']:>7}{s['graveyard']:>8}")
        # 末态结构
        AL = g.alive()
        if 0 < len(AL) < 4000:
            tris = tri_of(g)
            print(f"    末态：V={len(AL)} E={len(g.edges())} 三角={len(tris)}")


if __name__ == "__main__":
    main()