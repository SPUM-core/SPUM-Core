# -*- coding: utf-8 -*-
"""metrics.py —— 语言学可计算指标（LING-003/009/014/016）。

全部为纯图论量（对象→计数操作→数值→约束四元组在报告侧输出）。
"""
from __future__ import annotations
import collections


def sigma_ling(gling):
    """σ_ling = |V_lexicon| / |E_semantic|（LING-003，spum-语言网络.md §四）。

    精确口径：词=信号边多重集（len(lexicon)，含重复义项信号）；
    E_semantic=语义图无向边集基数。计数操作=直接数集。
    """
    n_lex = len(gling.lexicon)
    n_sem = len(gling.semantic.E)
    if n_sem == 0:
        return float("inf") if n_lex else 0.0
    return n_lex / n_sem


def ambiguity_profile(gling):
    """多义分布：anchors 数 ≥2 的信号占比（低 σ_ling→多义密集 的复算读数）。"""
    if not gling.lexicon:
        return 0.0
    multi = sum(1 for w in gling.lexicon if len(w.anchors) >= 2)
    return multi / len(gling.lexicon)


def decode_path(order, E, a, b):
    """G_shared 启发式解码路径长度（LING-014）：
    解码器优先沿序列相邻位走（0 跳代价），否则沿语义图边跳。返回 (跳数, 是否需推理)。"""
    from .linearize import hop_distance
    return hop_distance(order, E, a, b)


def grice_cost(V, E, shared, target_edge):
    """合作原则经济性（LING-016，spum-语用与交际.md §四）：
    发射"信号边数"达成把 target_edge 重建进 G_shared 的目标。
    量准则=信号边数恰等于需传新边数；违反=多发冗余边或多跳追问。
    返回 (显式V⁺数, 额外deg消耗) 对最少者=最优编码。"""
    x, y = target_edge
    if frozenset(target_edge) in shared:
        return (0, 0)  # 已在 G_shared——发 0 信号即达成
    a, b = target_edge
    order = None
    # 策略1：直发该边（2 个词信号相邻出现）→ 显式信号=2，追问=0
    direct = (2, 0)
    # 策略2：发一条共享桥接词，让接收方沿图边推 1 跳
    bridges = {v for v in V if v != a and v != b
               and E and (frozenset((a, v)) in E and frozenset((v, b)) in E)}
    via = (1, 1) if bridges else None
    if via is None:
        return direct
    return min(direct, via, key=lambda t: (t[0] + t[1], t[0]))


def shared_growth(G0, transmitted):
    """G_shared(t+1)=G_shared(t) ∪ 本轮成功传递子图（spum-语用 §1.1 的复算）。"""
    return set(G0) | set(transmitted)
