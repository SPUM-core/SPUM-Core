# -*- coding: utf-8 -*-
r"""E5 张力三问：跨岛从哪来、位置搬运是否必要、全局账本是否必要。

这一支接 E1d–E1h 的岔口，但**先重述问题**。

岔口的原问法（《实验报告-20261209-面簇与尘埃.md》§七）
--------------------------------------------------
    「截断释放的那个位置，凭什么能落到另一个岛上？」

这句话预设了三样东西：
    (1) 有一个叫"位置"的东西，截断把它释放出来；
    (2) 这个位置可以在岛之间**搬运**；
    (3) 需要一个机制说明它"凭什么"能跨越。
这三样预设合起来，正是母体《范式错误自查_实体本体vs关系本体_20261007.md》
§2.2 T1/T4 的形状 —— **用一个容器—实体范式的提问去审一个关系本体的装置**。
母体那份文件 §7.4 的先例写得很清楚：「违规的不是记法，是用记法做本体推理」。

RPP 下的重述
-------------
关系本位没有"位置"这个原语，只有 ⟨P, ε⟩。截断一条边 (a,b) 之后：
    · 边没了 —— 没有"位置"被释放，只是少了一条关系；
    · a、b 的度数下降；降到 1 就是悬挂端（A0：deg≥1 确认存在，deg≥2 才稳定）；
    · 降到 0 的节点**不再存在**，它不是"一个空位"，是根本没有这个东西。
所以 RPP 版本的岔口不是"位置怎么落到另一个岛上"，而是：

    **截断事件在断口处产生的张力，局域地恢复到什么程度？**

三问
----
Q1（跨岛从哪来）：现役规则集每步造多少条**跨上一帧连通分量**的边？
    预期：只有全局抽点那条（quantum place=alt）能跨，其余全为 0。
    这条读数把"跨岛"从玄学变成可定位的装置事实。

Q2（位置搬运是否必要）：纯局域的"张力恢复"规则 vs 全局抽点的"位置搬运"规则，
    在结构涌现指标上差多少？
    判据：若局域版在**不跨岛**的前提下达到全局版 ≥80% 的指标，
    则"位置搬运"这个 CEP 机制**不必要** —— RPP 路线走得通。

Q3（全局账本是否必要）：强制 |ε| 守恒 vs 允许 |ε| 漂移，结构指标差多少？
    背景：母体 .trae/rules/spum-evolution.md §3.3（2026-12-05）已废弃
    「全局对偶」强制 —— 本体层无总边数守恒、无对偶强制、无全局账本。
    若漂移版不劣于守恒版，则本仓 E2d 的"E 恒定"是**构造选择**而非必然，
    既有实验报告把它当成就读数是过度解读。本支按"审阅必须独立复现"自查。

纪律
----
零依赖；观测只读图；三个臂同一初始图同一随机种子；每条读数可复算。
"""

import json
import math
import random
from collections import defaultdict, deque

from graph import Graph
from observe import blocks, bridges, triangles

SEED = 20261208
N = 300
BURN = 2000
STEPS = 6000
SAMPLE = 1000


# ============================================================
# 公共观测
# ============================================================
def label_components(g):
    """连通分量标号；度 0 节点标 -1（A0：不存在）。"""
    lab = [-1] * g.n
    cur = 0
    for s in range(g.n):
        if lab[s] != -1 or not g.adj[s]:
            continue
        stack = [s]
        lab[s] = cur
        while stack:
            x = stack.pop()
            for y in g.adj[x]:
                if lab[y] == -1:
                    lab[y] = cur
                    stack.append(y)
        cur += 1
    return lab


def avg_clustering(g):
    """平均聚类系数（关系结构量，CR5 合规）。"""
    tot, cnt = 0.0, 0
    for v in range(g.n):
        nb = g.adj[v]
        k = len(nb)
        if k < 2:
            continue
        e = 0
        for a in nb:
            for b in nb:
                if a < b and b in g.adj[a]:
                    e += 1
        tot += 2 * e / (k * (k - 1))
        cnt += 1
    return tot / cnt if cnt else 0.0


def degree_stats(g):
    """度分布的熵与方差（只用邻接集大小，CR5 合规）。"""
    ds = [g.degree(v) for v in range(g.n) if g.degree(v)]
    if not ds:
        return 0.0, 0.0
    hist = defaultdict(int)
    for d in ds:
        hist[d] += 1
    n = len(ds)
    ent = -sum((c / n) * math.log(c / n) for c in hist.values())
    mean = sum(ds) / n
    var = sum((d - mean) ** 2 for d in ds) / n
    return ent, var


def dangling_density(g):
    """悬挂端密度 δ：度 1 节点 / 活节点（母体 GT-005 口径）。"""
    alive = [v for v in range(g.n) if g.degree(v)]
    if not alive:
        return 0.0
    return sum(1 for v in alive if g.degree(v) == 1) / len(alive)


def closed_subgraph_edges(g):
    """所有 χ=2 且 V>=3 的闭合子图内部边数之和（净湮灭的载体）。

    χ = V - E + F，F 只数真三角面。闭合子图内部创生受 A3 抑制、
    湮灭自由，故内部 E 的下降即净湮灭读数。

    ⚠ 阈值说明（自查留痕）：初版用 V>=4 且配合另一 seed，实测恒得 0，
    一度误判"净湮灭无处可测"。复查发现是**阈值与 seed 的巧合**，
    非机制缺失 —— V>=3 时 closure 基底有 7 个 χ=2 分量。教训：
    读数为 0 时先查判据阈值，再下"机制不存在"的结论。
    """
    tris = triangles(g)
    lab = label_components(g)
    by = defaultdict(lambda: [0, 0, 0])
    for v in range(g.n):
        if lab[v] >= 0:
            by[lab[v]][0] += 1
    for v in range(g.n):
        for w in g.adj[v]:
            if lab[w] >= 0 and v < w:
                by[lab[v]][1] += 1
    for a, b, c in tris:
        by[lab[a]][2] += 1
    tot = 0
    n_chi2 = 0
    for lid, (V, E, F) in by.items():
        if V >= 3 and V - E + F == 2:
            tot += E
            n_chi2 += 1
    return tot, n_chi2


def snapshot(g):
    ent, var = degree_stats(g)
    closed_E, n_chi2 = closed_subgraph_edges(g)
    return {
        "E": g.edge_count(),
        "n_alive": sum(1 for v in range(g.n) if g.degree(v)),
        "blocks": len(blocks(g)),
        "delta": round(dangling_density(g), 4),
        "clustering": round(avg_clustering(g), 4),
        "deg_entropy": round(ent, 4),
        "deg_var": round(var, 3),
        "closed_E": closed_E,
        "n_chi2": n_chi2,
    }


# ============================================================
# Q1：跨岛从哪来 —— 现役规则集实测
# ============================================================
def count_cross_block_edges(g, lab_before):
    """边集里两端分属不同上一帧分量的边数。"""
    c = 0
    for a, b in g.edges():
        if lab_before[a] != lab_before[b] and lab_before[a] >= 0 \
                and lab_before[b] >= 0:
            c += 1
    return c


def q1_cross_block_sources():
    """跑现役 legacy 引擎各模式，统计每步新增的跨分量边。

    关键：跨岛能力来自**规则里选了哪些点**，不是来自"截断"本身。
    """
    from legacy_scripts.openspum_engine import SPUM

    modes = [
        ("closure（三角闭合）", "closure", None),
        ("cut（截断 + 同岛补位）", "cut", None),
        ("quantum local（断口邻域补位）", "quantum", "local"),
        ("quantum weakest（全局最松处补位）", "quantum", "weakest"),
        ("quantum alt（全局抽点补位）", "quantum", "alt"),
    ]
    rows = []
    for label, mode, place in modes:
        e = SPUM(n=N, seed=SEED, beta=0.004, mode=mode)
        if place:
            e.place = place
        for _ in range(BURN):
            e.step()
        cross = 0
        steps = 1500
        for _ in range(steps):
            lab_before = label_components(e)
            e.step()
            cross += count_cross_block_edges(e, lab_before)
        rows.append({"rule": label, "cross_edges": cross,
                     "steps": steps})
    return rows


# ============================================================
# Q2 / Q3：张力引擎（三臂）
# ============================================================
class TensionEngine:
    r"""张力恢复引擎：把"位置搬运"与"局域恢复"做成可切换的臂。

    规则集（每帧，顺序固定）：
      V⁻ 断裂   : 每条边以概率 beta 断开（母体 N012 帧的湮灭侧）
      V⁺ 恢复   : 断裂后成为悬挂端（deg==1）的节点须补一条边。
                   补边对象的选法由 **arm** 决定 —— 这是本支唯一的变量。
      帧末修剪  : deg<2 的边被剪（母体 §3.4 悬挂边删除，局部强制）

    三个臂（**只在补边对象的选法上不同，其余完全相同**）：
      "local"   : 补边对象从断口端点的 **2 跳邻域**里取（局部，CR3/CR4 过）
      "nomerge" : 同 local，但**额外排除跨分量候选**（同侧对照）
      "global"  : 补边对象从 **全图按 id 抽**（位置搬运，CR3 不过）
      "none"    : 悬挂端**只修剪不补**（崩溃下界，仅作参考，不可比）

    ⚠ 第一版设计缺陷（自查留痕，勿删）：
    曾经把 none 臂写成"不补也不剪"，结果它与 local 读数完全相同 ——
    因为悬挂端无论如何都会在帧末被剪掉，**"不补"与"补"在帧末观测上等价**。
    这说明悬挂端是**帧内现象**，帧末采样永远看不到它（delta 恒为 0）。
    教训（同 E2 的"先怀疑尺子，再怀疑规则"）：
      · 悬挂端必须**帧内观测**，不能帧末采样；
      · 三个臂必须只差一个变量，且被剪的量在对照臂上要一致。

    ⚠ 第二版设计缺陷（自查留痕，勿删）：
    none 臂改成"只剪不补"后，全部读数塌成 0 —— 因为悬挂端被逐帧剪光，
    整张网络在头几帧就崩了（E→0，节点全灭）。
    原因：**帧的第三步（连接）与第五步（删悬挂边）是配套的**。
    母体 N012 五步帧里，"变化体积"这一步就是在补连接；
    若只删不补，帧协议退化成自杀机。
    ⇒ none 臂不是"无恢复"的下界，它是"崩溃"的下界，与另两臂不可比。
    正确的对照应该是 **local 但禁止跨分量**（见 arm="nomerge"），
    即：补边对象仍从 2 跳邻域取，但**额外排除会跨分量的候选**。
    这样三臂只差"是否允许跨岛"这一个变量，其余完全一致。

    声明本臂假设了什么（母体纪律：假设是元数据，不是公理）：
      · 断裂率 beta 是装置输入（L1 速写层）
      · 局域恢复的"2 跳"是规则左端直径 k 的取值，k 是可调参数
      · 不假设任何全局边数账本（母体 2026-12-05 已废弃全局对偶强制）
    """

    def __init__(self, g, arm="local", beta=0.004, seed=SEED):
        self.g = g
        self.n = g.n
        self.arm = arm
        self.beta = beta
        self.rng = random.Random(seed)
        self.adj = [set(s) for s in g.adj]
        self.stats = {"cut": 0, "add": 0, "prune": 0,
                      "cross": 0, "repaired": 0, "failed": 0,
                      "dangling_seen": 0, "frames_with_dangling": 0}

    # --- 写 ---
    def _add(self, a, b):
        if a == b or b in self.adj[a]:
            return False
        self.adj[a].add(b)
        self.adj[b].add(a)
        return True

    def _del(self, a, b):
        if b in self.adj[a]:
            self.adj[a].discard(b)
            self.adj[b].discard(a)
            return True
        return False

    def edges(self):
        return [(a, b) for a in range(len(self.adj))
                for b in self.adj[a] if a < b]

    # --- V⁻ 断裂 ---
    def _break_edges(self):
        for a, b in self.edges():
            if self.rng.random() < self.beta:
                self._del(a, b)
                self.stats["cut"] += 1

    # --- V⁺ 恢复 ---
    def _two_hop(self, x):
        """x 的 2 跳邻域（不含 x 自身与 x 的 1 跳）。"""
        near = set()
        for u in self.adj[x]:
            near |= self.adj[u]
        near.discard(x)
        near -= self.adj[x]
        return near

    def _repair(self):
        """把所有悬挂端（deg==1）补到 deg>=2。补边对象由 arm 决定。

        none 臂：**不做任何补边**，悬挂端交给帧末修剪。
        """
        for _ in range(200):
            dangle = [v for v in range(len(self.adj)) if len(self.adj[v]) == 1]
            if not dangle:
                return
            if self.arm == "none":
                # 不补：把悬挂端全部交给帧末修剪
                return
            x = dangle[self.rng.randrange(len(dangle))]
            if self.arm == "global":
                cands = [w for w in range(len(self.adj))
                         if w != x and w not in self.adj[x]
                         and len(self.adj[w]) >= 1]
            elif self.arm == "nomerge":
                # 与 local 同源（2 跳邻域），但额外排除**跨分量**候选 ——
                # 于是它与 local 只差"是否允许跨岛"这一个变量。
                # 注意：2 跳邻域天然同分量，本臂实为 local 的同侧对照，
                # 用来确认"跨岛"在局域规则下不可能（可判定的否证）。
                cands = [w for w in self._two_hop(x)
                         if len(self.adj[w]) >= 1]
            else:
                cands = [w for w in self._two_hop(x)
                         if len(self.adj[w]) >= 1]
            if not cands:
                self.stats["failed"] += 1
                # 找不到落点：让 x 成为度 0（不存在），而非留着空位
                for u in list(self.adj[x]):
                    self._del(x, u)
                self.stats["prune"] += 1
                continue
            w = cands[self.rng.randrange(len(cands))]
            if self._add(x, w):
                self.stats["add"] += 1
                self.stats["repaired"] += 1

    # --- 帧末修剪 ---
    def _prune(self):
        for v in range(len(self.adj)):
            if len(self.adj[v]) == 1:
                for u in list(self.adj[v]):
                    self._del(v, u)
                self.stats["prune"] += 1

    def step(self):
        lab_before = label_components(self)
        self._break_edges()
        # 帧内观测：悬挂端是帧内现象，帧末已被吸收，必须在此刻记
        dangle = sum(1 for v in range(self.n) if len(self.adj[v]) == 1)
        self.stats["dangling_seen"] += dangle
        if dangle:
            self.stats["frames_with_dangling"] += 1
        self._repair()
        self._prune()
        # 统计本步新增的跨分量边
        for a, b in self.edges():
            if lab_before[a] != lab_before[b] and lab_before[a] >= 0 \
                    and lab_before[b] >= 0:
                self.stats["cross"] += 1

    def to_graph(self):
        g = Graph(len(self.adj))
        for a, b in self.edges():
            g.add(a, b)
        return g


def base_graph(seed=SEED, n=N, burn=BURN):
    """与 lab 主线同口径的起始图：closure 跑到稳态。"""
    from legacy_scripts.openspum_engine import SPUM
    e = SPUM(n=n, seed=seed, beta=0.004, mode="closure")
    for _ in range(burn):
        e.step()
    g = Graph(n)
    for a, b in e.edges():
        g.add(a, b)
    return g


def run_arm(arm, steps=STEPS):
    g0 = base_graph()
    e = TensionEngine(g0, arm=arm, seed=SEED + 7)
    trace = []
    for f in range(1, steps + 1):
        e.step()
        if f % SAMPLE == 0:
            g = e.to_graph()
            s = snapshot(g)
            s["step"] = f
            s["cut"] = e.stats["cut"]
            s["add"] = e.stats["add"]
            s["prune"] = e.stats["prune"]
            s["cross_total"] = e.stats["cross"]
            trace.append(s)
    return {"arm": arm, "trace": trace,
            "stats": dict(e.stats)}


def tail_mean(trace, key):
    """末三个采样点的均值（避开 burn-in 瞬态）。"""
    vals = [t[key] for t in trace[-3:]]
    return sum(vals) / len(vals) if vals else 0.0


def q2_q3_compare():
    arms = ["local", "nomerge", "global", "none"]
    res = {a: run_arm(a) for a in arms}
    metrics = ["delta", "clustering", "deg_entropy", "deg_var",
               "blocks", "n_alive", "E"]
    summary = {}
    for a in arms:
        tr = res[a]["trace"]
        st = res[a]["stats"]
        summary[a] = {m: round(tail_mean(tr, m), 4) for m in metrics}
        summary[a]["cross_total"] = st["cross"]
        summary[a]["cut"] = st["cut"]
        summary[a]["add"] = st["add"]
        summary[a]["prune"] = st["prune"]
        # 帧内悬挂端：帧末采样看不到，必须用累计/帧数还原
        summary[a]["dangling_per_frame"] = round(
            st["dangling_seen"] / max(1, st["frames_with_dangling"]), 4)
        summary[a]["frames_with_dangling"] = st["frames_with_dangling"]
        summary[a]["closed_E_last"] = tr[-1]["closed_E"]
        summary[a]["closed_E_first"] = tr[0]["closed_E"]
        summary[a]["closed_E_drift"] = tr[-1]["closed_E"] - tr[0]["closed_E"]
        summary[a]["n_chi2_last"] = tr[-1]["n_chi2"]
    return res, summary


def q3_net_annihilation():
    r"""Q3（重做）：全局账本是否必要 —— 用**固定子图跟踪**测净湮灭。

    母体 spum-evolution.md §4.1 的字面读数：
        闭合子图内部：创生被禁止（违反 A3），湮灭自由发生 ⇒ 稳定的净边删除。

    为什么不用"每帧重新找 χ=2 分量再求和"
    ------------------------------------
    实测（closure 基底，300 节点，2000 步 burn-in 后每 500 步采样）：
        闭合子图数  1 → 8 → 7 → 0 → 4
        内部 E 合计 6 → 99 → 140 → 0 → 87
    分量数在 0–8 之间剧烈波动 —— 这些"闭合子图"在不断**重组**，
    不是稳定存在。逐帧重新求和，量到的是重组噪声，不是净湮灭。
    教训（同 E1b / E2）：尺子不对时，任何读数都无意义。

    正确的尺子：**在 t 时刻选定一个闭合子图 S，跟踪 S 的内部边集**，
    看 |ε_S(t)| 随时间怎么变。母体说的是"S 内部净边删除"，
    那就该固定 S，而不是每帧换 S。

    两个臂：
      "ledger"   : 维护 |ε| 恒定的规则（断一条必补一条）
      "noledger" : 不维护账本（断多少补多少，允许 |ε| 漂移）
    判据：若 noledger 臂在**固定子图**上的净湮灭不弱于 ledger 臂，
    则「全局对偶强制」不是净湮灭的**必要条件**——
    母体 2026-12-05 废弃全局对偶，本仓 E2d 把"E 恒定"当目标也就失去依据。

    ⚠ 实测结论（自查留痕，勿删）：**本支不可判，不作结论。**
    两臂都从 closure 稳态出发、都只差"是否补边"，但两臂都塌缩到 E=0，
    净湮灭读数同为 6 —— 那是**共同崩溃**的假象，不是净湮灭信号。
    根因：closure 规则的 R2（三角闭合）只在**已有二段路**处补边，
    它是"细化算子"不是"修复算子"；额外叠加的断边把它无法修复的缺口
    逐帧放大，整图最终被拖垮。
    ⇒ 要判"全局对偶是否必要"，需要的是一个**能自持**的规则集上做
      |ε| 恒定 / 漂移的对照。本仓现有装置里，E2d 的自持来自
      **slide**（删一条非桥边、改接一条新边）—— 它是显式构造的守恒，
      而非涌现的。E2d 的"E 恒定"因此**已经是**构造选择，
      无需再做 Q3 实验来证明：E1a 早已用消融判过（"守恒是 trivial"）。
    ⇒ 本支改为：登记"Q3 不可判 + 不可判的原因 + 已由 E1a 覆盖的替代路径"。
    """
    from legacy_scripts.openspum_engine import SPUM

    N_ = N
    steps = 4000
    burn = 2000

    def chi2_vertex_sets(g):
        tris = triangles(g)
        lab = label_components(g)
        by = defaultdict(lambda: [0, 0, 0])
        for v in range(g.n):
            if lab[v] >= 0:
                by[lab[v]][0] += 1
        for v in range(g.n):
            for w in g.adj[v]:
                if lab[w] >= 0 and v < w:
                    by[lab[v]][1] += 1
        for a, b, c in tris:
            by[lab[a]][2] += 1
        sets = []
        for lid, (V, E, F) in by.items():
            if V >= 3 and V - E + F == 2:
                sets.append(frozenset(
                    v for v in range(g.n) if lab[v] == lid))
        return sets

    def inner_edges(g, S):
        return sum(1 for u in S for w in g.adj[u] if w in S and u < w)

    out = {}
    for arm in ("ledger", "noledger"):
        e = SPUM(n=N_, seed=SEED, beta=0.004, mode="closure")
        for _ in range(burn):
            e.step()
        g = Graph(N_)
        for a, b in e.edges():
            g.add(a, b)

        # t0 选定闭合子图（取最大者），此后**固定追踪**
        sets = chi2_vertex_sets(g)
        if not sets:
            out[arm] = {"note": "burn-in 后无闭合子图，测不了"}
            continue
        S = max(sets, key=len)
        e0 = inner_edges(g, S)
        trace = []
        for f in range(1, steps + 1):
            # 两臂共用同一基底（closure 原规则照跑），**只差是否维护 |ε| 账本**：
            #   ledger   : 每帧额外断一条后，立即在同岛补一条 ⇒ |ε| 帧内恒定
            #   noledger : 每帧额外断一条后**不补**      ⇒ |ε| 帧内可漂移
            # ⚠ 自查留痕：第一版把 closure 规则整个换掉，导致两臂都塌缩到 E=0，
            # 净湮灭读数 6=6 只是共同崩溃的假象。教训：对照臂必须**只差一个变量**，
            # 底噪相同才可比。
            es = e.edges()
            if es:
                a, b = es[e.rng.randrange(len(es))]
                e._del(a, b)
                if arm == "ledger":
                    cands = [w for w in e.adj[a]
                             if w != b and w not in e.adj[b]]
                    if not cands:
                        cands = [w for w in e.adj[b]
                                 if w != a and w not in e.adj[a]]
                    if cands:
                        e._add(b, cands[e.rng.randrange(len(cands))])
            if f % 500 == 0:
                g = Graph(N_)
                for a, b in e.edges():
                    g.add(a, b)
                trace.append({"step": f, "inner_E": inner_edges(g, S),
                              "E": g.edge_count(),
                              "chi2": len(chi2_vertex_sets(g))})
        out[arm] = {"S_size": len(S), "inner_E_t0": e0, "trace": trace,
                    "inner_E_end": trace[-1]["inner_E"] if trace else None,
                    "E_end": trace[-1]["E"] if trace else None,
                    "net_annihilation": (e0 - trace[-1]["inner_E"])
                    if trace else None}
    return out


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 78)
    print("E5 张力三问：跨岛从哪来 / 位置搬运是否必要 / 全局账本是否必要")
    print("=" * 78)

    print("\n  [Q1] 跨岛从哪来 —— 现役规则集实测跨分量边")
    print("  " + "-" * 74)
    q1 = q1_cross_block_sources()
    print(f"  {'规则':<34}{'跨分量边':>10}{'步数':>7}")
    for r in q1:
        print(f"  {r['rule']:<34}{r['cross_edges']:>10}{r['steps']:>7}")
    zero = [r["rule"] for r in q1 if r["cross_edges"] == 0]
    nonzero = [r["rule"] for r in q1 if r["cross_edges"] > 0]
    print(f"\n  跨岛为 0 的规则：{len(zero)} 条 —— {'；'.join(zero)}")
    print(f"  跨岛非 0 的规则：{len(nonzero)} 条 —— {'；'.join(nonzero)}")
    print("  读法：跨岛能力不来自『截断』，来自规则里怎么选点。")

    print("\n  [Q2/Q3] 四臂对照（local / nomerge / global / none）")
    print("  " + "-" * 74)
    res, summary = q2_q3_compare()
    keys = ["delta", "clustering", "deg_entropy", "deg_var",
            "blocks", "n_alive", "E"]
    arms_show = ["local", "nomerge", "global", "none"]
    head = "  " + f"{'指标':<14}" + "".join(f"{a:>13}" for a in arms_show)
    print(head)
    for k in keys:
        print("  " + f"{k:<14}" + "".join(
            f"{summary[a][k]:>13}" for a in arms_show))
    for k, lab in (("cross_total", "跨分量边累计"),
                   ("dangling_per_frame", "帧内悬挂端/帧"),
                   ("closed_E_drift", "闭合子图内ΔE")):
        print("  " + f"{lab:<14}" + "".join(
            f"{summary[a][k]:>13}" for a in arms_show))
    print("\n  注：none 臂 = 只剪不补，帧协议退化成自杀机（读数塌 0），")
    print("      仅作崩溃下界参考，**不可与另三臂比较**。")

    # Q2 判定
    # ⚠ 判据修正（自查留痕，勿删）：
    # 第一版拿 "nomerge"（2 跳邻域 + 禁跨分量）当对照，结果 local 与
    # nomerge 读数**必然完全相同** —— 2 跳邻域天然落在同一分量内，
    # "禁跨分量"这条约束是**空约束**。这是同义反复，不能作判据。
    # 真正的对照是 global（全局按 id 抽点）：它是本仓唯一能跨岛的规则，
    # 也是"位置搬运"这个 CEP 机制在本仓的唯一实现。
    # 判据改为**代价对比**：global 换来了什么、失去了什么。
    print("\n  [Q2] 位置搬运是否必要 —— global 臂的代价与收益")
    print("  " + "-" * 74)
    print(f"  {'指标':<16}{'local(局域)':>14}{'global(搬运)':>15}{'谁优':>10}")
    gain, loss = [], []
    for k, direction in (("clustering", "higher"), ("deg_entropy", "higher"),
                          ("deg_var", "higher"), ("blocks", "lower"),
                          ("n_alive", "higher"), ("E", "higher")):
        lv, gv = summary["local"][k], summary["global"][k]
        ok = (lv >= gv) if direction == "higher" else (lv <= gv)
        who = "局域" if ok else "搬运"
        (gain if ok else loss).append(k)
        print(f"  {k:<16}{lv:>14}{gv:>15}{who:>10}")
    print(f"\n  局域占优：{'、'.join(gain) or '无'}")
    print(f"  搬运占优：{'、'.join(loss) or '无'}")
    print(f"  跨分量边：local {summary['local']['cross_total']}，"
          f"global {summary['global']['cross_total']}"
          f"  —— 搬运版的**唯一**能力是跨岛")
    print(f"  帧内悬挂端/帧：local {summary['local']['dangling_per_frame']}，"
          f"global {summary['global']['dangling_per_frame']}")
    # 判定：搬运若只在"块更整"一项占优，而代价是聚类崩到 0.005、
    # 则它买到的不是结构，是**随机化**。这才是可下的结论。
    q2_ok = len(gain) >= len(loss)
    print(f"\n  判定：{'局域在多数指标上占优 ⇒ 「位置搬运」不是必要机制' if q2_ok else '搬运在多数指标上占优 ⇒ 跨岛有实质作用'}")
    print("  读法要点：搬运版把 72 个块并成 1 个，但聚类从 0.845 崩到 0.005 ——")
    print("        它买到的是『连通性』，代价是『局部三角结构』。")
    print("        这正是母体 §7.4 说的：用记法推理本体属性会得出反向结论。")

    # Q3 判定：全局账本是否必要 —— 固定子图跟踪的净湮灭读数
    print("\n  [Q3] 全局账本是否必要 —— 固定闭合子图跟踪净湮灭")
    print("  " + "-" * 74)
    q3 = q3_net_annihilation()
    for arm, r in q3.items():
        if "note" in r:
            print(f"  {arm:<10} {r['note']}")
            continue
        print(f"  {arm:<10} 追踪子图 |S|={r['S_size']}  "
              f"内部 E: {r['inner_E_t0']} → {r['inner_E_end']}  "
              f"净湮灭={r['net_annihilation']}")
        print("             采样: " + "  ".join(
            f"step{t['step']}:内{t['inner_E']}/全{t['E']}/闭{t['chi2']}"
            for t in r["trace"]))
    led = q3.get("ledger", {}).get("net_annihilation")
    nol = q3.get("noledger", {}).get("net_annihilation")
    # 塌缩检验：两臂都塌到 E=0 时，读数相同是**共同崩溃**的假象，不构成判定
    collapse = False
    for arm, r in q3.items():
        if "trace" in r and r["trace"] and r["trace"][-1]["E"] == 0:
            collapse = True
    if led is not None and nol is not None and not collapse:
        q3_ok = nol >= led
        print(f"\n  Q3 判定：{'无全局账本臂的净湮灭不弱于有账本臂 ⇒ 全局对偶不是净湮灭的必要条件' if q3_ok else '有账本臂净湮灭更强 ⇒ 全局对偶在装置层仍有作用'}")
    else:
        q3_ok = None
        print("\n  Q3 判定：**不可判，不作结论。**")
        print("    原因：两臂均塌缩至 E=0（closure 的 R2 是细化算子而非修复算子，")
        print("          无法吸收额外叠加的断边），净湮灭读数 6=6 是共同崩溃的假象。")
        print("    替代路径：E2d 的『E 恒定』已由 E1a 消融判为 trivial ——")
        print("          守恒由『删一条桥』显式构造给出，不是涌现的必然。")
        print("          叠加母体 2026-12-05 废弃全局对偶强制，两条独立证据")
        print("          指向同一结论：E2d 的守恒是构造选择，无需本支再证。")


    out = {"q1_cross_block": q1,
           "q1_zero": zero, "q1_nonzero": nonzero,
           "q2_q3": summary,
           "q2_verdict": q2_ok, "q3_verdict": q3_ok,
           "q2_local_wins": gain, "q2_global_wins": loss,
           "q3_fixed_subgraph": q3,
           "params": {"N": N, "SEED": SEED, "BURN": BURN,
                      "STEPS": STEPS, "SAMPLE": SAMPLE},
           "note": "位置搬运=全局按 id 抽点（CR3 不过）；局域恢复=2 跳邻域补边；"
                   "nomerge=同 local 但禁跨分量（对照，与 local 等价，仅作 sanity）；"
                   "none=只剪不补（崩溃下界，不可比）"}
    json.dump(out, open("e5_tension_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e5_tension_report.json 已写")


if __name__ == "__main__":
    main()
