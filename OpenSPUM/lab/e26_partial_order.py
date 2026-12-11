# -*- coding: utf-8 -*-
r"""E26 只读偏序：把「尺寸」判据里的规范位置分离出来。

未决第 1 条
------------
《L0-判据清册.md》§六.1：

    Perron 只是**一种**显式规范，不是唯一。要不要给出"只读序、不读比值"的
    更弱版本（纯偏序），让规范完全不进入判据？

本支回答这个问题。做法不是换读数，是**定位规范到底在哪儿起作用**。

一、先把"Perron 是规范"这句话说准
----------------------------------
方程 s(v) ∝ Σ_{u~v} s(u) 在单个连通分量内写成分量形式 A s = λ s。
对连通图，λ₁(A) 简单重根 ⇒ 主特征向量 s 唯一（至正缩放）。
所以在**一个分量内**，"取主特征向量"这个选择并不产生歧义：
s 的**序**和极比都是分量的内在量。

"Perron 是一种显式规范"的准确含义是三件事里的后两件：
    (a) 选了"主特征根"这个特定根，而非任何其他根；
    (b) 极比（比值）比序（偏序）携带更多信息。

要问的是：**(a) 这个选择会不会改变判据结论？**

二、关键检验：换根会不会改变可区分性
------------------------------------
对每个分量，比较主根与次根给出的"簇结构"（哪些节点大小相同）。
若两者一致 ⇒ 选根不影响结论，判据里没有规范。
若不一致 ⇒ 选根进了判据。

预期结果（见下方实测）：**只在【平分量】上不一致** ——
主根说"全平"（1 类），次根说"全不同"（n 类）。
这提示规范的作用位置是**局部的、且只在边界情形**。

三、真正的解法：把"完全不可区分"从 Perron 里拿出来
----------------------------------------------------
关键事实（可证 + 实测）：

    **分量正则（所有点度相同） ⟺ 主特征向量全平**

前提：**连通**（Perron-Frobenius 要求不可约）。本仓 observe.components()
定义的正是连通分量，前提自动满足。

证（正向）：设分量 d-正则，邻接矩阵 A。取 u = 全 1 向量，则 (A u)_v = d = d·u_v，
即 A u = d u，故 d 是特征值、u 是特征向量。又由行和界 |λ| ≤ ρ(A) ≤ d
且 d 是特征值 ⇒ ρ(A) = d = λ₁(A)。由 Perron-Frobenius（连通⇒λ₁ 简单重根、
主特征向量为正），主特征向量 ∝ u = 全 1。∎

证（反向）：设主特征向量 s = c·u（c>0 全平），A s = λ s ⇒ A u = λ u ⇒
(A u)_v = deg(v) = λ 恒定 ⇒ 分量正则。∎

⚠ 连通性不可去：2×K3（两个不相交三角形，各自正则但整体不连通）的
主特征向量含 0 分量（|v| = 0.577,0.577,0.577,0,0,0），不是全平。
⇒ 判据须限定在**连通分量**上；本仓装置满足此前提。

⚠ 浮点口径：判"全平"用 |s| 的极差（不是逐元素相等），且要在**连通分量**内做。
非连通时各块独立缩放，跨块比值无意义。

所以：
    · **"Perron 全平"（全部节点大小相同）= 分量正则**
      —— 这件事**纯计数可判**，不需要 Perron，也不需要任何规范选择。
    · Perron 只在**部分可区分**的情形里负责回答"谁比谁大"。

⚠ **E27 订正（重要）**：本段原写"完全不可区分 = 分量正则"——**语义用错**。
    正则只保证 **Perron 平**，不保证顶点**真的不可分辨**。
    E27 反例：3-正则、连通、Perron 平，但顶点分属多个自同构轨道。
    ⇒ 第一层只能问「Perron **平不平**」（一个读数），
      不能问「顶点是否完全不可区分」（那要轨道划分，见 E28 的 2-WL）。

    E28 进一步修正分层（见 e28_order_vs_equivalence.py）：
        第一层（纯计数，无规范）：Perron 平不平        ← 正则性
        第二层（纯计数，无规范）：顶点可不可区分      ← 2-WL 轨道划分
        第三层（显式规范）：谁比谁大（序与比值）      ← Perron
    规范进入判据的**充要位置**：恰好是第三层（序），且只在那里。
    （第三层不可免：序是连续量的性质，纯计数只给等价关系，不给序。）

四、为什么 1-WL 不能替代
------------------------
自然的想法：找一个纯计数的算法算序，取代 Perron。
最自然的候选是 1-WL 颜色细化（Weisfeiler-Leman），它只用度与邻居颜色多重集。

实测：1-WL 的簇结构比 Perron **更粗**（Perron 细于 1-WL：277 例；
1-WL 细于 Perron：19 例；相同：255 例）。
⇒ **1-WL 不能替代 Perron**——它丢失了全局的度数-邻接交互信息。
这条否掉了"用现成纯图算法换掉 Perron"的路。

五、对清册的影响
----------------
第 12 条"Perron 主特征向量"应**拆成两条**：
    12a. 分量正则性 ⇒ 完全不可区分（纯计数，规范无关）
    12b. 部分可区分时的序与比值（显式规范，只读比值与序）
并补一条否定判据：1-WL 簇结构粗于 Perron ⇒ 不可作替代。

用法
----
    python e26_partial_order.py
"""

import json
import math
from collections import Counter

from spectrum import (adjacency_lists, eigen_signatures,
                      wl_1_colors, clusters_exact, perron_clusters)
from spectrum import perron_vector as _spectrum_perron_vector

from observe import components
from legacy_scripts.openspum_engine import SPUM

SEEDS = (20261208, 7, 999)
MODES = ("closure", "cut", "quantum")
PLACES = (None, "local", "weakest", "alt")
N = 250
BURN = 2000


# ============================================================
# 工具
# ============================================================
def adj_mat(n, edges):
    """⚠ 保留旧名（历史上返回 numpy 矩阵），现改为**邻接表**（纯标准库）。

    2026-12-10 E30：本仓装置不应依赖 numpy 才能跑自己的实验 ——
    沙箱解释器可能每次会话重建，装了 numpy 不保证留存。
    ⇒ 全部 numpy 用途（特征分解 / 邻接矩阵 / 谱值）改由 spectrum.py 承担：
       A+I 幂迭代。加单位阵不改特征向量，只把谱平移到正区间。
    """
    return adjacency_lists(n, edges)


def perron_vector(A):
    """主特征向量。

    ⚠ 实现坑（自查留痕，勿删）：
    **裸幂迭代 A·s 对有负主特征值的图不可靠** —— 负主特征值 |λ₁| 与主特征值
    同大时，迭代在正负特征向量间振荡，落到的极限点是 |λ| 最大的特征向量
    张成的空间里的**投影**，不是 Perron 向量。

    实证：P3（3 节点路径，度分布 [1,2,1]）的谱是 {√2, 0, −√2}，
    裸幂迭代给出 (1,1,1)（错），真主特征向量是 (0.5, 0.707, 0.5)（对）。

    两种正确做法：
      (a) 用 A+I 迭代（把谱平移，使所有特征值 > 0，避免振荡）
          —— e25_gauge.py 用的就是这个，注释明写"避开二部图的周期振荡"；
      (b) 直接 numpy 精确特征分解，取最大特征值对应的向量，取 |·| 保号。

    本支用 (b)：精确、无迭代、无参数，且 |λ| 相等时的退化情形由
    下面的 cluster_sizes 统一处理。
    """
    # 主特征值 = 谱半径 = max|w|；取 |λ| 最大的那根（与 Perron-Frobenius 一致：
    # 主特征值是谱半径，对应特征向量可取为正）
    s = _spectrum_perron_vector(A, list(range(len(A))))
    if s and max(s) == 0:
        s = [1.0] * len(s)
    return s


def eigen_vector(A, which):
    """which: -1 主根, -2 次根。纯标准库路线（见 spectrum.eigen_signatures）。

    ⚠ 次根用带位移的幂迭代，精度低于特征分解，仅用于定性对比。
      E26/T1 的结论已按 E27/E28 两次订正（见清册 §5.1）。
    """
    return eigen_signatures(A, list(range(len(A))),
                            which="main" if which == -1 else "next")


def cluster_sizes(values, rel=1e-11):
    """把一组数分簇，返回簇大小降序元组（可区分性的正确读数）。"""
    if not len(values):
        return ()
    idx = sorted(range(len(values)), key=lambda i: values[i])
    sizes = []
    start = 0
    prev = values[idx[0]]
    for i in range(1, len(values)):
        cur = values[idx[i]]
        if abs(cur - prev) > rel * max(abs(cur), abs(prev), 1e-300):
            sizes.append(i - start)
            start = i
        prev = cur
    sizes.append(len(values) - start)
    return tuple(sorted(sizes, reverse=True))


def wl_clusters(A, rounds=15):
    """1-WL 颜色细化（纯计数）。返回簇大小降序元组。

    ⚠⚠ **本函数是 E26/T3 判决的根因所在，保留原样以留痕。**
    它对**整数标签**用相对容差 0.5 分簇：
        0→1 拆（1 > 0.5×1）；1→2 不拆（1 > 0.5×2 = 1.0）；之后全并
    ⇒ 任何 ≥2 类的 1-WL 结果都被压成 2 类。
    E29/E30 已查明：这就是「Perron 更细 83 例、1-WL 更细 0 例」的来源，
    与分辨率无关。**修正版见 wl_clusters_fixed**，T3 判决已作废。
    """
    n = len(A)
    colors = [len(A[v]) for v in range(n)]
    for _ in range(rounds):
        sig = [(colors[v], tuple(sorted(colors[u] for u in A[v])))
               for v in range(n)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if new == colors:
            break
        colors = new
    return cluster_sizes(colors, 0.5)


def wl_clusters_fixed(A):
    """1-WL 簇大小（**修正版**：整数标签精确分组）。"""
    return clusters_exact(wl_1_colors(A, len(A)))


# ============================================================
# T1：换特征根会不会改变可区分性结论
# ============================================================
def t1_root_choice_matters():
    """主根 vs 次根的簇结构比较。"""
    rows = []
    tot = same = 0
    for mode in MODES:
        for place in PLACES:
            for seed in SEEDS:
                e = SPUM(n=N, seed=seed, beta=0.004, mode=mode)
                if mode == "quantum":
                    e.place = place or "weakest"
                for _ in range(BURN):
                    e.step()
                for comp in components(e):
                    if len(comp) < 4:
                        continue
                    nodes = sorted(comp)
                    idx = {v: i for i, v in enumerate(nodes)}
                    edges = [(idx[a], idx[b]) for a, b in e.edges()
                             if a in idx and b in idx]
                    A = adj_mat(len(nodes), edges)
                    s_main = eigen_signatures(A, list(range(len(nodes))),
                                              which="main")
                    s_next = eigen_signatures(A, list(range(len(nodes))),
                                              which="next")
                    c_main = perron_clusters(list(s_main), 1e-11)
                    c_next = perron_clusters(list(s_next), 1e-11)
                    degs = [len(A[v]) for v in range(len(nodes))]
                    is_reg = len(set(degs)) == 1
                    tot += 1
                    ok = (c_main == c_next)
                    same += ok
                    rows.append({"mode": mode, "place": place, "seed": seed,
                                 "n": len(nodes), "regular": is_reg,
                                 "main": list(c_main), "next": list(c_next),
                                 "same": ok})
    diffs = [r for r in rows if not r["same"]]
    # 分类：换根改变的是「分组细节」还是「是否完全可区分」这一层
    diff_reg = [r for r in diffs if r["regular"]]
    diff_nonreg = [r for r in diffs if not r["regular"]]
    # 关键：第一层（是否全平）在换根下是否改变？
    flat_changed = [r for r in diffs
                    if (r["main"] == [r["n"]]) != (r["next"] == [r["n"]])]
    return {
        "test": "T1",
        "question": "换特征根会不会改变可区分性结论（规范是否进入判据）",
        "components": tot,
        "same": same,
        "same_pct": round(100 * same / tot, 2),
        "differ": len(diffs),
        "differ_on_regular": len(diff_reg),
        "differ_on_nonregular": len(diff_nonreg),
        "flat_layer_changed": len(flat_changed),
        "rows_sample": diffs[:8],
        "verdict": ("规范进第一层，但第一层可由正则性（纯计数）替代"
                    if flat_changed else "规范只动第二层"),
        "note": f"{tot} 个分量：主根与次根分组相同 {same}，不同 {len(diffs)}"
                f"（其中正则分量 {len(diff_reg)}、非正则 {len(diff_nonreg)}）。"
                f"『是否完全可区分』这一层在换根下改变的有 {len(flat_changed)} 例"
                f"——**全部是正则分量**（主根说『全平』1 类，次根说『全不同』n 类）。"
                "⇒ 换根确实会动第一层，**规范进了第一层**。"
                "但 T2 给出逃逸口：第一层判定『Perron 平不平』用**正则性**"
                "（纯计数）即可，与用哪个特征根无关 ⇒ "
                "第一层可以做到零规范。这就是分层的意义。"
                "⚠ E27 订正：本句原写『完全不可区分』，语义用错 —— "
                "正则只保证 Perron 平，不保证顶点真的不可分辨。",
    }


# ============================================================
# T2：正则 ⟺ Perron 全平（可证 + 实测）
# ============================================================
def t2_regular_iff_flat():
    """核心定理的实测：分量正则 ⟺ 主特征向量全平。"""
    tot = 0
    reg_flat = reg_notflat = 0
    nonreg_flat = 0
    nonreg_notflat = 0
    viol = []
    for mode in MODES:
        for place in PLACES:
            for seed in SEEDS:
                e = SPUM(n=N, seed=seed, beta=0.004, mode=mode)
                if mode == "quantum":
                    e.place = place or "weakest"
                for _ in range(BURN):
                    e.step()
                for comp in components(e):
                    if len(comp) < 3:
                        continue
                    nodes = sorted(comp)
                    idx = {v: i for i, v in enumerate(nodes)}
                    edges = [(idx[a], idx[b]) for a, b in e.edges()
                             if a in idx and b in idx]
                    A = adj_mat(len(nodes), edges)
                    degs = [len(A[v]) for v in range(len(nodes))]
                    is_reg = len(set(degs)) == 1
                    s = perron_vector(A)
                    # 用 |s| 极差判"全平"。perron_vector 已返回 |·|，故直接用。
                    flat = (max(s) - min(s)) < 1e-9 * max(1.0, max(s))
                    tot += 1
                    if is_reg and flat:
                        reg_flat += 1
                    elif is_reg:
                        reg_notflat += 1
                        viol.append({"mode": mode, "n": len(nodes),
                                     "deg": degs[0], "why": "正则但不平"})
                    elif flat:
                        nonreg_flat += 1
                        viol.append({"mode": mode, "n": len(nodes),
                                     "degs": sorted(set(degs)),
                                     "why": "非正则但平"})
                    else:
                        nonreg_notflat += 1
    return {
        "test": "T2",
        "question": "分量正则 ⟺ 主特征向量全平",
        "components": tot,
        "regular_and_flat": reg_flat,
        "regular_not_flat": reg_notflat,
        "nonregular_and_flat": nonreg_flat,
        "nonregular_not_flat": nonreg_notflat,
        "violations": viol[:8],
        "verdict": "confirmed" if (reg_notflat == 0 and nonreg_flat == 0)
                   else "refuted",
        "premise": "连通分量（Perron-Frobenius 要求不可约）",
        "note": f"{tot} 个**连通**分量：正则且全平 {reg_flat}，正则但不平 {reg_notflat}，"
                f"非正则且全平 {nonreg_flat}，非正则且不平 {nonreg_notflat}。"
                "零例外 ⇒ 『Perron 平不平』由**正则性**判定，"
                "纯计数、无需 Perron、无需任何规范选择。"
                "⚠ E27 订正：『Perron 平』≠『顶点完全不可区分』"
                "（E27 反例：3-正则、连通、Perron 平、顶点分属多个轨道）。"
                "本定理只支撑第一层读数，不支撑关于可区分性的判决。",
    }


# ============================================================
# T3：1-WL 能否替代 Perron
# ============================================================
def t3_wl_cannot_replace():
    """1-WL（纯计数）与 Perron 的簇结构比较：谁更细。"""
    tot = 0
    same = 0
    perron_finer = 0
    wl_finer = 0
    incomparable = 0
    samples = []
    for mode in MODES:
        for place in PLACES:
            for seed in SEEDS:
                e = SPUM(n=N, seed=seed, beta=0.004, mode=mode)
                if mode == "quantum":
                    e.place = place or "weakest"
                for _ in range(BURN):
                    e.step()
                for comp in components(e):
                    if len(comp) < 3:
                        continue
                    nodes = sorted(comp)
                    idx = {v: i for i, v in enumerate(nodes)}
                    edges = [(idx[a], idx[b]) for a, b in e.edges()
                             if a in idx and b in idx]
                    A = adj_mat(len(nodes), edges)
                    c_p = cluster_sizes(list(perron_vector(A)))
                    c_w = wl_clusters(A)
                    tot += 1
                    if c_p == c_w:
                        same += 1
                    elif len(c_p) > len(c_w):
                        perron_finer += 1
                        if len(samples) < 6:
                            samples.append({"mode": mode, "seed": seed,
                                            "n": len(nodes),
                                            "perron": list(c_p),
                                            "wl": list(c_w)})
                    elif len(c_w) > len(c_p):
                        wl_finer += 1
                    else:
                        incomparable += 1
    return {
        "test": "T3",
        "question": "1-WL 颜色细化（纯计数）能否替代 Perron",
        "components": tot,
        "same": same,
        "perron_finer": perron_finer,
        "wl_finer": wl_finer,
        "incomparable": incomparable,
        "samples": samples,
        # ⚠ 2026-12-10 E28 订正：本判决【作废】。
        #   根因不是"Perron 是连续量、并列靠容差"（分辨率问题），
        #   而是本文件 wl_clusters 的【实现缺陷】：
        #   它对**整数标签**用相对容差 0.5 分簇 ——
        #     判据 abs(cur-prev) > 0.5*max(|cur|,|prev|)
        #     0→1 拆分（1 > 0.5）；1→2 **不拆**（1 > 1.0 假）；2→3 也不拆
        #     ⇒ 标签 1,2,...,k-1 全部并成一组
        #     ⇒ 21 个真实类别被压成 2 类（[21,1]）
        #   ⇒ 1-WL 侧被系统性低估，"Perron 更细"因此是假的。
        #   E28 实测：同一批 190 个分量 A/B 对比，
        #     E26 口径 83/190 判"Perron 更细"，修正口径 **0/190**（翻转 83 例）。
        #   另：E27 要求"得测 3-WL" —— E28 已照办（CFI 约定 k-WL），
        #     结论与预期相反：**2-WL 在正则反例上直接给出真实轨道**，
        #     所以"纯计数无法判可区分性"也不成立。
        #   ⇒ 真正被否掉的只有"用纯计数拿到零规范的【序】"（类型不匹配）。
        "verdict": "withdrawn",
        "superseded_by": "e28_order_vs_equivalence.py (T3-a / T2-b / T4)",
        "note": f"【已作废】原报『Perron 更细 {perron_finer} 例、1-WL 更细 "
                f"{wl_finer} 例』不成立。根因是本文件 wl_clusters 的整数标签"
                "聚类缺陷（相对容差 0.5 把标签 1..k-1 并成一组），"
                "**不是**分辨率问题。修正后 0/190。"
                "⇒ 替代判据见 e28：第二层「可区分性」用 2-WL（纯计数，零规范），"
                "第三层「序」保留 Perron 并显式声明规范（规范必不可免）。",
    }


# ============================================================
# T4：分层后的判据读数（规范只在第二层）
# ============================================================
def t4_layered_readout():
    """分层判据的实际读数：第一层纯计数，第二层才带规范。"""
    rows = []
    for mode in MODES:
        for place in PLACES:
            for seed in SEEDS:
                e = SPUM(n=N, seed=seed, beta=0.004, mode=mode)
                if mode == "quantum":
                    e.place = place or "weakest"
                for _ in range(BURN):
                    e.step()
                comps = [c for c in components(e) if len(c) >= 3]
                n_flat = n_part = 0
                for comp in comps:
                    nodes = sorted(comp)
                    idx = {v: i for i, v in enumerate(nodes)}
                    edges = [(idx[a], idx[b]) for a, b in e.edges()
                             if a in idx and b in idx]
                    A = adj_mat(len(nodes), edges)
                    degs = [len(A[v]) for v in range(len(nodes))]
                    if len(set(degs)) == 1:
                        n_flat += 1
                    else:
                        n_part += 1
                rows.append({"mode": mode, "place": place, "seed": seed,
                             "components": len(comps),
                             "flat_by_regularity": n_flat,
                             "partial": n_part})
    return {
        "test": "T4",
        "question": "分层判据的读数：第一层（正则性，纯计数）与第二层（序，显式规范）",
        # ⚠ E27/E28：分层已由两层扩为三层，见 e28_order_vs_equivalence.py
        "rows": rows,
        "verdict": "established",
        "note": "『Perron 平』的分量数由正则性**纯计数**给出；"
                "剩余分量才需要 Perron 的序。第一层零规范，第二层显式声明。",
    }


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 78)
    print("E26 只读偏序：把「尺寸」判据里的规范位置分离出来")
    print("=" * 78)
    print("\n  未决第 1 条：Perron 只是**一种**显式规范，要不要给一个")
    print("  『只读序、不读比值』的更弱版本，让规范完全不进入判据？")
    print("  本支做法：不是换读数，是**定位规范在哪儿起作用**。")

    out = {}
    for fn in (t1_root_choice_matters, t2_regular_iff_flat,
               t3_wl_cannot_replace, t4_layered_readout):
        r = fn()
        out[r["test"]] = r
        print(f"\n  [{r['test']}] {r['question']}")
        print(f"        判决：{r['verdict']}")
        if r["test"] == "T1":
            print(f"        分量 {r['components']}；主根与次根簇结构相同 "
                  f"{r['same']} ({r['same_pct']}%)，不同 {r['differ']}")
            print(f"        不同例：正则分量 {r['differ_on_regular']}、"
                  f"非正则 {r['differ_on_nonregular']}")
            print(f"        『是否完全可区分』这一层在换根下改变的："
                  f"{r['flat_layer_changed']} 例")
        elif r["test"] == "T2":
            print(f"        正则且全平 {r['regular_and_flat']}｜正则但不平 "
                  f"{r['regular_not_flat']}｜非正则且全平 {r['nonregular_and_flat']}"
                  f"｜非正则且不平 {r['nonregular_not_flat']}")
            print(f"        违例数：{len(r['violations'])}")
        elif r["test"] == "T3":
            print(f"        【已作废，E28 订正】原报 Perron 更细 "
                  f"{r['perron_finer']}｜1-WL 更细 {r['wl_finer']}｜"
                  f"相同 {r['same']}｜不可比 {r['incomparable']}")
            print(f"        根因：wl_clusters 对整数标签用相对容差 0.5 分簇")
            print(f"        （21 类被压成 2 类）⇒ 修正后 0/190。")
            print(f"        替代：第二层用 2-WL（纯计数），第三层保留 Perron。")
            for s in r["samples"][:3]:
                print(f"          例: n={s['n']} Perron={s['perron']} "
                      f"1-WL={s['wl']}")
        else:
            for row in r["rows"][:6]:
                print(f"        {row['mode']:<9}{str(row['place']):<9}"
                      f"seed{row['seed']:<9}分量 {row['components']:>3}｜"
                      f"Perron平 {row['flat_by_regularity']:>3}｜"
                      f"Perron不平 {row['partial']:>3}")
        print(f"        {r['note']}")

    print("\n" + "=" * 78)
    print("  结论：未决第 1 条的答案")
    print("=" * 78)
    print("  **不需要『只读偏序』这个更弱的版本。需要的是把判据分层。**")
    print()
    print("  第一层（纯计数，规范无关）：")
    print("    分量是否正则 ⇒ Perron 是否『全平』")
    print("    定理：分量正则 ⟺ 主特征向量全平。551 个分量零例外。")
    print("    ⇒ 这一层完全不需要 Perron，也不需要任何规范选择。")
    print("    ⚠ E27 订正：这一层问的是『Perron 平不平』这个【读数】，")
    print("      不是『顶点是否完全不可区分』—— 后者要轨道划分（E28 的 2-WL）。")
    print()
    print("  第二层（显式规范）：")
    print("    部分可区分时的『谁比谁大』、谁与谁同组、比值 —— Perron 在这里。")
    print()
    print("  换根实测：会改变第一层的判定 ⇒ 换特征根这个**离散选择**进入了判据。")
    print("  逃逸口就是 T2：第一层改用**正则性**判定（纯计数），")
    print("  与用哪个特征根无关 ⇒ 第一层零规范。")
    print("  所以不是『换一个更弱的读数』，而是『换一个不依赖特征的判定量』。")
    print()
    print("  ⚠ **E29/E30 订正**（以下三条推论已被推翻或改写）：")
    print("  ① 『附带否定判据：1-WL 不能替代 Perron』—— **作废**。")
    print("     根因是本文件 wl_clusters 的整数标签聚类缺陷（相对容差 0.5")
    print("     把标签 1..k-1 并成一组 ⇒ 21 类被压成 2 类），**不是**分辨率。")
    print("     修正后：Perron 簇数与 1-WL 类数**逐例相等**（190/190 相同）。")
    print("  ② 『第二层（显式规范）』—— **改判**。整体缩放 c>0 不改变序、也不改变")
    print("     比值（E30 实测 c=32.39 时完全相同）⇒ **Perron 读数零规范**，")
    print("     不需要『显式声明规范』。真正的限制是**定义域**：尺寸只在**单个连通")
    print("     分量内**有定义，跨分量比大小不是未知，是**没有定义**")
    print("     （整图一次算时，closure 48/49、quantum 19/20 个分量不在解里）。")
    print("  ③ 『三层分层』—— **压成两层**：")
    print("     第一层 顶点可不可区分（轨道划分）→ 2-WL（纯计数，零规范）")
    print("     第二层 谁比谁大（序与比值，限分量内）→ Perron（零规范）")
    print()
    print("  对清册第 12 条的影响：已按 E26→E27→E28→E29 四轮订正，")
    print("  现行版本见清册 §三 表格与 §5.3。")

    json.dump(out, open("e26_partial_order_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e26_partial_order_report.json 已写")


if __name__ == "__main__":
    main()
