# -*- coding: utf-8 -*-
"""writing.py —— 文字与书写子域的可复算基元（LING-026/027/028）。

[L0] 定义（非比喻，以下对象就是文档里的读数量）：
  渲染 render = 载体上的一个可识别视觉模式（用可哈希字符串表示即可，只要求可区分）
  字位 graph  = 一组渲染 + 该组在符号图里占到的证据位置集合 context
  σ_write     = |字位| / |渲染|        —— 正字法密度：趋 1 = 一形一位；趋低 = 异体密集
  ρ_iso       = #{g : |context(g)| ≤ 1} / |字位|  —— 孤立字位率（传递链断口密度）
  I           = 可用接口数（横向对照 / 纵向后代 / 自系字链）

纯标准库；无随机；同一输入恒同一输出。诚实边界：本模块只做计数与集合运算，
不模拟考释过程——它证的是"记账单位"与"接口必要性"，不是历史事实。
"""
from __future__ import annotations


INTERFACES = ("bilingual", "descendant", "self_chain")


class GlyphSystem:
    """书写系统实例：字位 → 渲染集 + 证据位置集。

    graphs:   {字位名: {渲染, ...}}
    contexts: {字位名: {证据位置, ...}}   位置=辞例槽/共现邻居/历时接点，任意可哈希标签
    """

    def __init__(self):
        self.graphs = {}
        self.contexts = {}
        self.bridge = {}   # {未知渲染: 已知字位} —— 接口给出的对应表；空 = 无接口

    def add(self, graph, renders, contexts=()):
        self.graphs[graph] = set(renders)
        self.contexts[graph] = set(contexts)
        return graph

    # ---- 渲染层 / 位置层的两个投影 -------------------------------------
    def renders(self):
        out = set()
        for rs in self.graphs.values():
            out |= rs
        return out

    def graphs_of(self, render):
        """给一个渲染，返回形状层允许的全部候选字位（异体/形近都走这里）。"""
        return {g for g, rs in self.graphs.items() if render in rs}

    def graphs_at(self, context):
        """给一个证据位置，返回位置层允许的候选字位。"""
        return {g for g, cs in self.contexts.items() if context in cs}

    def ambiguous_renders(self):
        """被 ≥2 个字位共用的渲染 —— 形近（形状不足以区分）。"""
        return {r for r in self.renders() if len(self.graphs_of(r)) >= 2}

    def polygraph_renders(self):
        """一个字位拥有 ≥2 个渲染 —— 异体（形状不唯一）。"""
        return {g for g, rs in self.graphs.items() if len(rs) >= 2}


def sigma_write(gs):
    """σ_write = |字位| / |渲染|。异体越多，分母越大，读数越低。"""
    n_r = len(gs.renders())
    if n_r == 0:
        return 0.0
    return len(gs.graphs) / n_r


def rho_iso(gs):
    """ρ_iso = 孤立字位率（|context| ≤ 1 的字位占比）。

    口径说明：deg 与 |context| 同向——没有辞例/共现/历时接点的字位，在建图时度为 0 或 1。
    这里直接用 |context| 数，是为了让"孤字"在没有完整建图时也可算。
    """
    if not gs.graphs:
        return 0.0
    iso = sum(1 for g in gs.graphs if len(gs.contexts.get(g, set())) <= 1)
    return iso / len(gs.graphs)


def candidates(gs, render, interface=None):
    """给定一个渲染，返回**尚不能排除**的候选字位集。

    形状层先行：候选 = graphs_of(render)（异体/形近都在这一层处理）；
    接口层收窄：若该渲染在接口对应表 bridge 中有对应，候选收敛为那一个字位；
    无接口时，形状给出的候选一个也排除不掉——候选就是形状候选本身。
    """
    shaped = gs.graphs_of(render)
    if not shaped:
        shaped = set(gs.graphs)  # 无法归组的纹理：候选=全集
    if interface in INTERFACES and render in gs.bridge:
        return {gs.bridge[render]}
    return shaped


def information_gain(gs, render, interface=None):
    """接口带来的收窄量（bit）：log2(|形状候选|) − log2(|收窄后候选|)。"""
    import math
    before = len(candidates(gs, render, None))
    after = len(candidates(gs, render, interface))
    if before <= 0 or after <= 0:
        return 0.0
    return math.log2(before) - math.log2(after)


def verdict(available):
    """I = 可用接口数。I = 0 → 不可解（不是难解，是无接口）。"""
    got = [i for i in available if i in INTERFACES]
    return {
        "I": len(got),
        "interfaces": tuple(got),
        "decipherable": len(got) > 0,
        "reason": "有活接口，可重建跨链σ同构" if got else "无任何接口——材料再多也不收敛",
    }