# -*- coding: utf-8 -*-
"""外生冲击（SOC-010 权力颠覆 / SOC-020~022 变迁）。

节点退出不删除索引（保持节点编号与分组对齐），而是清空其全部边——
图论上等价于该节点退出社会子图（成为孤立点，计入 δ）。
"""
from __future__ import annotations

import random

from . import metrics as M


def evict(society, v: int) -> int:
    """删除节点 v 的全部边（节点退出社会子图）。返回被移除边数。"""
    nbr = list(society.adj[v].keys())
    for u in nbr:
        society.remove_edge(v, u)
    return len(nbr)


def evict_hub(society):
    """SOC-010 路径一：移除最大介数节点。返回 (节点, 该节点原介数, 移除边数)。"""
    bc = M.betweenness(society)
    hub = max(range(society.n), key=lambda v: bc[v])
    removed = evict(society, hub)
    return hub, bc[hub], removed


def evict_random(society, rng: random.Random):
    """对照：随机移除一个非孤立节点。返回 (节点, 移除边数)。"""
    active = [v for v in range(society.n) if society.degree(v) > 0]
    if not active:
        return None, 0
    v = rng.choice(active)
    return v, evict(society, v)


def random_edge_failure(society, frac: float, rng: random.Random) -> int:
    """按比例随机删边（级联 V⁻ 压力测试，用于寻找 δ_critical）。返回删除边数。"""
    edges = society.edges()
    k = int(round(len(edges) * frac))
    if k <= 0:
        return 0
    victims = rng.sample(edges, min(k, len(edges)))
    for u, v, _ in victims:
        society.remove_edge(u, v)
    return len(victims)


def tech_shock(society, birth_mult: float, d_max_new: int | None = None):
    """SOC-022 技术变迁：V⁺ 成本阶跃（出生率倍增，容量可选扩大）。

    技术 = 新 V⁺ 操作符：单位帧内可建立的关系边数上限提高。
    """
    society.birth_rate = min(1.0, society.birth_rate * birth_mult)
    if d_max_new is not None:
        society.d_max = d_max_new


def fragility(society) -> dict:
    """碎裂状态：最大分量占比、分量数、δ、平均路径。"""
    sizes = M.component_sizes(society)
    return {
        "largest_frac": sizes[0] / society.n if sizes else 0.0,
        "n_components": len(sizes),
        "delta": M.dangling_rate(society),
        "L": M.mean_path_length(society),
    }


def targeted_removal_scan(society, order: list, steps: int = 10):
    """按给定顺序（如 BC 降序）逐个移除节点，返回 (累计移除数, 最大分量占比) 曲线。"""
    import copy
    trial = copy.deepcopy(society)
    n = trial.n
    curve = [(0, M.component_sizes(trial)[0] / n)]
    for i in range(min(steps, len(order))):
        evict(trial, int(order[i]))
        curve.append((i + 1, M.component_sizes(trial)[0] / n))
    return curve


def find_critical_failure(society, rng: random.Random, steps: int = 20) -> dict:
    """逐步提高随机删边比例，扫描碎裂拐点（δ_critical 的工程代理）。

    返回 {删边比例: 最大分量占比} 扫描曲线，以及最大分量骤降最陡的位置。
    """
    import copy
    curve = []
    prev_frac = None
    steepest = (None, 0.0)
    for i in range(steps + 1):
        frac = i / steps
        trial = copy.deepcopy(society)
        random_edge_failure(trial, frac, rng)
        lf = M.component_sizes(trial)[0] / trial.n
        curve.append((frac, lf))
        if prev_frac is not None:
            drop = prev_frac - lf
            if drop > steepest[1]:
                steepest = (frac, drop)
        prev_frac = lf
    return {"curve": curve, "critical_frac": steepest[0], "steepest_drop": steepest[1]}
