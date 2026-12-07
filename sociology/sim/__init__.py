# -*- coding: utf-8 -*-
"""SPUM 社会学社会模拟引擎（Phase 1）。

G_social 状态机 + 图论指标 + 外生冲击。
纯 numpy 实现（遵守 AGENT.md 反模式库禁令：不依赖 networkx/igraph/powerlaw）。

模块
----
- metrics       : 图论可计算指标（对应 C1~C8 中标记 [可复算] 的公式）
- society_core  : G_social 帧状态机（V⁺/V⁻、容量约束、悬挂边修剪）
- shocks        : 外生冲击（枢纽移除、技术冲击、δ 抬升）

公理对齐
--------
- R1 ⟨P, ε⟩：A 为加权邻接矩阵，节点=人，边=互动关系
- R2 V⁺/V⁻：建边 / 边权衰减断边
- R3 离散帧：step() 一次=一帧
- R4 dv/dt≤const：d_max 容量上限，超限修剪最弱边
- R5 不完美：δ=悬挂端率，任何帧必有残留
"""
