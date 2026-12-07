# -*- coding: utf-8 -*-
"""G_social 帧状态机（社会模拟引擎核心）。

公理对齐
--------
- R1 ⟨P, ε⟩：节点=人，邻接表=关系边（带互动频率权重）
- R2 V⁺/V⁻：建边事件 / 边权衰减与断边事件
- R3 离散帧 τ：step() 推进一帧
- R4 dv/dt≤const：d_max 容量（邓巴），超限修剪最弱边
- R5 不完美：衰减+容量必然产生悬挂端（δ>0 待实验验证）

动力学
------
- SOC-012 马太效应：V⁺ 目标按 (deg+1)^matthew 偏好采样
- SOC-006 内群体偏好：同组建边权重 × in_group_bias
- SOC-002 关系衰减：边权每帧乘性衰减，低于阈值修剪
- SOC-022 技术变迁：V⁺ 成本阶跃（shocks.py 调 birth_rate/d_max）
"""
from __future__ import annotations

import random

from . import metrics as M


class Society(M.Graph):
    def __init__(
        self,
        n: int,
        birth_rate: float = 0.15,
        decay: float = 0.06,
        matthew: float = 1.0,
        d_max: int = 150,
        w0: float = 1.0,
        prune_w: float = 0.25,
        in_group_bias: float = 1.0,
        groups=None,
        grow_per_frame: int = 0,
        grow_m: int = 2,
        n_max: int | None = None,
        seed: int = 0,
    ):
        """
        birth_rate   : 每帧每个节点发起 V⁺ 尝试的期望次数
        decay        : 每帧边权乘性衰减系数（V⁻）
        matthew      : 度数偏好指数（0=均匀，1=线性偏好，>1=强马太）
        d_max        : 单节点度数容量上限（R4 邓巴）
        w0           : 新边初始权重
        prune_w      : 边权低于此值则修剪
        in_group_bias: 同组建边权重倍数（SOC-006）
        groups       : 初始分组标签 list（长度 n）；None 表示无分组
        grow_per_frame: 每帧新增节点数（BA 式增长模式；0=固定人口）
        grow_m       : 新节点初始连边数（偏好高度数）
        n_max        : 增长人口上限
        """
        super().__init__(n)
        self.n_cap = n_max if n_max is not None else n
        self.birth_rate = birth_rate
        self.decay = decay
        self.matthew = matthew
        self.d_max = d_max
        self.w0 = w0
        self.prune_w = prune_w
        self.in_group_bias = in_group_bias
        self.groups = list(groups) if groups is not None else [0] * n
        self.grow_per_frame = grow_per_frame
        self.grow_m = grow_m
        self.rng = random.Random(seed)
        self.frame = 0

    # ----------------------------------------------------------
    def _add_node(self, group: int = 0):
        self.adj.append(dict())
        self.groups.append(group)
        self.n += 1

    def _pick_target(self, u: int):
        """按马太偏好 + 内群体偏好选择 V⁺ 目标（未连、非自身）。"""
        cands = [v for v in range(self.n) if v != u and not self.has_edge(u, v)]
        if not cands:
            return None
        weights = []
        for v in cands:
            wgt = (len(self.adj[v]) + 1) ** self.matthew
            if self.groups[u] == self.groups[v]:
                wgt *= self.in_group_bias
            weights.append(wgt)
        return self.rng.choices(cands, weights=weights, k=1)[0]

    def v_plus(self):
        """创生事件：按 birth_rate 发起建边尝试。"""
        for u in range(self.n):
            tries = 1 if self.rng.random() < self.birth_rate else 0
            for _ in range(tries):
                v = self._pick_target(u)
                if v is None:
                    continue
                if self.has_edge(u, v):
                    # 已存在边：互动刷新权重（关系被激活，权重向 w0 回升）
                    self.adj[u][v] = min(self.adj[u][v] + 0.5 * self.w0, 1.0)
                    self.adj[v][u] = self.adj[u][v]
                else:
                    self.add_edge(u, v, self.w0)

    def _enforce_capacity(self):
        """R4 容量约束：度数超过 d_max 时修剪最弱边。"""
        for u in range(self.n):
            nbr = self.adj[u]
            if len(nbr) <= self.d_max:
                continue
            # 按权重升序删除最弱边，直到 d_max
            weakest = sorted(nbr.items(), key=lambda kv: kv[1])
            excess = len(nbr) - self.d_max
            for v, _ in weakest[:excess]:
                self.remove_edge(u, v)

    def v_minus(self):
        """湮灭事件：边权衰减 + 低于阈值修剪（SOC-002 关系衰减）。"""
        for u, v, w in list(self.edges()):
            w *= (1.0 - self.decay)
            if w < self.prune_w:
                self.remove_edge(u, v)
            else:
                self.adj[u][v] = w
                self.adj[v][u] = w

    def _grow(self):
        """BA 式增长：新节点按度数偏好连 grow_m 条边。"""
        for _ in range(self.grow_per_frame):
            if self.n >= self.n_cap:
                return
            new = self.n
            self._add_node(group=0)
            # 偏好采样（线性偏好，复现重尾）
            cands = list(range(new))
            if not cands:
                continue
            # 偏好采样 ∝ (deg+1)^matthew（matthew=1 为经典 BA，>1 更重尾）
            k = min(self.grow_m, len(cands))
            weights = [(len(self.adj[v]) + 1) ** self.matthew for v in cands]
            chosen = set()
            while len(chosen) < k:
                pick = self.rng.choices(cands, weights=weights, k=1)[0]
                chosen.add(pick)
            for v in chosen:
                self.add_edge(new, v, self.w0)

    # ----------------------------------------------------------
    def step(self):
        """推进一帧：V⁺ → 容量约束 → V⁻ 衰减修剪。"""
        self._grow()
        self.v_plus()
        self._enforce_capacity()
        self.v_minus()
        self.frame += 1

    def run(self, frames: int):
        for _ in range(frames):
            self.step()
        return self

    # ----------------------------------------------------------
    def largest_component_size(self) -> int:
        """最大连通分量的节点数。"""
        return len(M.largest_component(self))

    def snapshot(self, with_bc=False, with_gamma=False, with_modularity=False):
        """返回一帧的关键指标快照（重指标按需开，避免无谓开销）。"""
        snap = {
            "frame": self.frame,
            "n": self.n,
            "E": self.edge_count(),
            "sigma": M.sigma_social(self),
            "mean_deg": M.mean_degree(self),
            "delta": M.dangling_rate(self),
            "C": M.clustering_coefficient(self),
            "L": M.mean_path_length(self),
            "gini": M.degree_gini(self),
            "components": M.component_sizes(self),
            "largest_frac": M.component_sizes(self)[0] / self.n,
            "H_depth": M.hierarchy_depth(self) if with_bc else None,
        }
        if with_bc:
            snap["kappa"] = M.concentration_centrality(self)
        if with_gamma:
            snap["gamma"] = M.fit_powerlaw_gamma(self)
        if with_modularity:
            labels = M.label_propagation(self, seed=self.frame)
            snap["Q"] = M.modularity(self, labels)
            snap["labels"] = labels
        return snap


def seed_initial_edges(S: Society, density: float):
    """在固定人口上铺设初始随机边（指定密度）。"""
    for u in range(S.n):
        for v in range(u + 1, S.n):
            if S.rng.random() < density and len(S.adj[u]) < S.d_max and len(S.adj[v]) < S.d_max:
                S.add_edge(u, v, S.w0)
    return S
