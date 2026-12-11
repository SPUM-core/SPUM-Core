# -*- coding: utf-8 -*-
"""l0_nt2_diophantine.py — NT-T2 丢番图归约实验：MATH-025 收口（数论分支最后一个 ⚠）。

理论语义（先读判据，再谈数字）
==============================
丢番图归约 MATH-025：**丢番图方程的可解性 = 生成元半群的有限可达性**。
本体对象：
- 生成元 = 固定长度的边束模板——V⁺ 拼接步长 {a, b, …}（每帧把一条长度 t 的
  边束模板拼接到当前路径尾部，落位 [pos, pos+t)）；
- 目标 = 路径 P_N 的长度 N；
- 可解 ⇔ 存在模板束的**非负整数组合**铺满 P_N（构造性拼接——铺法逐帧可复算）。

图侧（系统在测）与算术侧（参照 oracle）
----------------------------------------
- **图侧**：从长度 0 出发的**拼接树 BFS**——每帧从树上任一已达长度拼接一条
  模板束（记录用哪个模板与落位 [pos, pos+t)），可达集 = 树到达的长度集；每个
  可达 N 携带**构造轨迹**（铺法序列，BFS 首达父指针）。判据实现零调用算术
  可解性函数：无 gcd、无 Frobenius 公式、无整除/模运算——整数运算只有加法
  与界比较（窗口界 3ab 是实验规格入参，非判据调用）。
- **算术侧（oracle）**：独立 bitset DP——整数字位掩码不动点（非负组合闭包），
  与图侧完全隔离，只作对照。
- **同构涌现角色**：拼接树的可达性 ⟺ 非负组合可解性——整除/半群结构从
  "V⁺ 只增"（拼接不回撤、落位只进不退）中长出来；Frobenius 数与 genus 是
  这一涌现结构的零归约深度预测（公式在预测侧、读数在图侧，逐对锁定）。

实验规格 E1–E5
==============
E1 二元全枚举（核心）：生成元对 (a,b) ∈ {(3,5),(4,7),(6,11),(5,9),(8,13),
(9,14),(6,9)退化对照}；每对 N∈[0, 3ab]：图侧拼接树 BFS 可达集 vs 算术侧
bitset DP 可达集，断言**逐 N 零失配**（7 对 × 1321 格）；退化对 (6,9)：
gcd=3，两集合同为 {0} ∪ {3k : k≥2} 的 3 倍数可达——半群退化读数。
全部可达 N 的铺法序列逐条回放复算（构造性锁定）。

E2 Frobenius 公式实测（零归约深度结构预测）：互素对：图侧最大不可达
N_max == ab−a−b 逐对成立；非互素对 (6,9) 登记"无 Frobenius 数"——双窗口
[0,3ab]/[0,6ab] 不可达计数增长（109→217），无穷多不可达实测在案。

E3 genus 实测：互素对：gap 计数（不可达 N>0 的个数）== (a−1)(b−1)/2 逐对成立。

E4 多元 k=3：生成元组 {(4,6,9),(5,6,9),(6,7,15)}，N∈[0,200]：图侧 BFS 可达 ==
算术侧 DP 可达，零失配（3 组 × 603 格）；各组 gap 计数登记（k=3 无闭式——
纯枚举读数）。

E5 负控制（载荷约束验证）：
(a) 去掉非负性载荷——允许 V⁻ 回撤（步 {+a,+b,−a,−b}，gcd=1）：窗口 [−L,L]
    内一切整数可达（(3,5) L=12 实测 25/25）——非负约束移除，丢番图性塌缩为
    平凡全可达（对照：只增域 (3,5) 在 [1,12] 有 4 个 gap）；
(b) 去掉构造性拼接（允许任意子集重装）⇒ 语义等价于 DP oracle 本身——登记
    "图侧必须保持拼接树语义"为实现纪律：铺法序列逐条回放有效 + 铺法数 ==
    可达数，构造性由轨迹回放锁定而非集合运算。

零失配判语（实测冻结 2026-10-21）
=================================
E1：7 对 × [0,3ab] = 1321 格逐 N 零失配；E4：3 组 × [0,200] = 603 格零失配；
E5a：25/25 全可达（塌缩在案）。
判语：丢番图可解性完全由"拼接树可达性 + 铺法轨迹"这一构造读数给出——半群
结构从 V⁺ 只增中涌现，MATH-025 收口，NT-T2 ⚠→✅（数论分支 ⚠ 清零）。

用法
----
  python l0_nt2_diophantine.py selftest=1
  python l0_nt2_diophantine.py run=1
  python l0_nt2_diophantine.py e=1 .. e=5
"""

import sys
from collections import deque

E1_PAIRS = ((3, 5), (4, 7), (6, 11), (5, 9), (8, 13), (9, 14), (6, 9))  # 末对 = 退化对照
E4_TUPLES = ((4, 6, 9), (5, 6, 9), (6, 7, 15))
E4_BOUND = 200
E5_GEN = (3, 5)
E5_L = 12


# ============================================================
# §0 图侧判据引擎：拼接树 BFS + 铺法轨迹（零算术可解性调用）
# ============================================================

def tiling_tree_bfs(gens, bound):
    """图侧：拼接树 BFS。

    状态 = 当前已铺长度（从 0 出发，空铺 = 长度 0）。每帧从树上任一已达长度
    ℓ 拼接一条模板束 t ∈ gens：新长度 ℓ' = ℓ + t（落位 [ℓ, ℓ+t)，只进不退
    ——V⁺ 只增）；ℓ' > bound 的拼接被窗口规格拒绝。可达集 = 树到达的长度集
    （按长度去重，首达父指针保留一条构造轨迹；可达性判定只需存在性见证，
    不枚举全部铺法）。

    判据实现零调用算术可解性函数：无 gcd、无 Frobenius、无整除/模运算——
    整数运算只有加法（ℓ + t）与界比较。返回 dict：
    reach（可达集）/ traces（铺法序列，每步 (t, pos) = 模板与落位）/
    frames（拼接帧数 = 铺法模板数）/ splice_attempts（拼接尝试计数
    [L0 拼接计数]）。
    """
    gs = tuple(sorted(set(gens)))
    reach = {0}
    parent = {0: None}
    dq = deque([0])
    attempts = 0
    while dq:
        cur = dq.popleft()
        for t in gs:
            attempts += 1
            nxt = cur + t
            if nxt <= bound and nxt not in reach:
                reach.add(nxt)
                parent[nxt] = (cur, t)
                dq.append(nxt)
    traces = {}
    frames = {}
    for n in reach:
        seq = []
        cur = n
        while parent[cur] is not None:
            prev, t = parent[cur]
            seq.append((t, prev))
            cur = prev
        seq.reverse()
        traces[n] = tuple(seq)
        frames[n] = len(seq)
    return {"gens": gs, "bound": bound, "reach": reach, "traces": traces,
            "frames": frames, "splice_attempts": attempts}


def replay_trace(gens, n, trace):
    """铺法序列回放（构造性的可复算形式）：起点 0，逐帧拼接——模板须 ∈ gens、
    落位 pos 须等于当前长度（拼接在尾部）、终点长度恰为 n。"""
    gs = set(gens)
    pos = 0
    for t, p in trace:
        if t not in gs or p != pos:
            return False
        pos += t
    return pos == n


def gaps_of(reach, bound):
    """gap 读数 [L0 计数]：[1, bound] 内不可达长度（正域；0 = 空铺恒可达）。"""
    return [n for n in range(1, bound + 1) if n not in reach]


# ============================================================
# §1 oracle 侧（与图侧判据完全隔离）
# ============================================================

def euclid_gcd(a, b):
    """欧几里得 gcd（oracle/分类侧专用——图侧判据零调用）。"""
    while b:
        a, b = b, a % b
    return a


def bitset_dp(gens, bound):
    """算术侧 oracle：非负组合闭包 bitset DP（整数字位掩码不动点）。

    bit n = 1 ⟺ 长度 n 可表为 gens 的非负整数组合（≤ bound）。迭代
    mask |= (mask << t) & full 至不动点——与图侧 BFS 结构无关的独立参照。
    返回位掩码（纯整数）。"""
    full = (1 << (bound + 1)) - 1
    steps = tuple(sorted(set(gens)))
    mask = 1
    while True:
        new = mask
        for t in steps:
            new |= (mask << t) & full
        if new == mask:
            return mask
        mask = new


def bits_to_set(mask):
    out = set()
    n = 0
    while mask:
        if mask & 1:
            out.add(n)
        mask >>= 1
        n += 1
    return out


# ============================================================
# §2 fixtures（已知值先行）
# ============================================================

FIXTURE_35_WINDOW10 = [0, 3, 5, 6, 8, 9, 10]   # (3,5) 可达集在 [0,10] 的逐点清单
FIXTURE_35_F, FIXTURE_35_GENUS = 7, 4          # (3,5) Frobenius / genus 已知值
FIXTURE_47_F, FIXTURE_47_GENUS = 17, 9         # (4,7) 已知值对照
FIXTURE_DP35_MASK10 = 1897                     # bitset_dp((3,5),10)：位 0,3,5,6,8,9,10


# ============================================================
# §3 E1 二元全枚举（核心）
# ============================================================

def e1_binary_full():
    """E1：7 对生成元 × N∈[0,3ab]：图侧拼接树 BFS vs 算术侧 bitset DP，
    逐 N 零失配 + 铺法回放全查；退化对 (6,9) 半群退化读数（gcd 链结构）。
    窗口界 3ab = 实验规格入参（任务给定），非判据调用。"""
    rows = []
    ok = True
    for a, b in E1_PAIRS:
        bound = 3 * a * b
        g = tiling_tree_bfs((a, b), bound)
        orc = bits_to_set(bitset_dp((a, b), bound))
        mism = [n for n in range(bound + 1) if (n in g["reach"]) != (n in orc)]
        replay_ok = all(replay_trace((a, b), n, g["traces"][n]) for n in g["reach"])
        traces_complete = len(g["traces"]) == len(g["reach"])
        gaps = gaps_of(g["reach"], bound)
        gcd_ab = euclid_gcd(a, b)
        degen_struct = None
        if gcd_ab != 1:
            expect = {0} | {gcd_ab * k for k in range(2, bound // gcd_ab + 1)}
            degen_struct = (g["reach"] == expect)
        row_ok = (not mism) and replay_ok and traces_complete \
            and (degen_struct is not False)
        rows.append({"pair": (a, b), "bound": bound, "gcd": gcd_ab,
                     "degenerate": gcd_ab != 1, "degen_struct": degen_struct,
                     "reach": g["reach"],
                     "n_reach": len(g["reach"]), "n_gaps": len(gaps),
                     "max_gap": max(gaps) if gaps else None,
                     "gaps": gaps, "splice_attempts": g["splice_attempts"],
                     "max_frames": max(g["frames"].values()),
                     "mismatches": mism, "replay_ok": replay_ok,
                     "traces_complete": traces_complete, "ok": row_ok})
        ok &= row_ok
    cells = sum(r["bound"] + 1 for r in rows)
    return {"rows": rows, "cells": cells, "ok": ok,
            "mismatch_cells": sum(len(r["mismatches"]) for r in rows)}


# ============================================================
# §4 E2 Frobenius / E3 genus（零归约深度结构预测）
# ============================================================

def e2_frobenius(r1):
    """E2：互素对图侧最大不可达 == ab−a−b（公式在预测侧、读数在图侧 BFS，
    逐对锁定——零归约深度）；非互素对双窗口不可达计数增长 ⇒ 无 Frobenius 数
    （无穷多不可达实测在案）。互素对另登记 F+1 的铺法（末 gap 后首个可达
    长度的构造见证）。"""
    by_pair = {tuple(r["pair"]): r for r in r1["rows"]}
    rows = []
    ok = True
    for a, b in E1_PAIRS:
        r = by_pair[(a, b)]
        if r["gcd"] == 1:
            pred = a * b - a - b
            got = r["max_gap"]
            f1 = pred + 1
            g = tiling_tree_bfs((a, b), f1)
            rows.append({"pair": (a, b), "kind": "互素", "graph_max_gap": got,
                         "predict": pred, "ok": got == pred,
                         "f_plus_1": f1, "f1_trace": g["traces"][f1],
                         "f1_frames": g["frames"][f1]})
        else:
            w1, c1 = r["bound"], r["n_gaps"]
            b2 = 6 * a * b
            g2 = tiling_tree_bfs((a, b), b2)
            c2 = len(gaps_of(g2["reach"], b2))
            rows.append({"pair": (a, b), "kind": "非互素——无 Frobenius 数",
                         "win1": (w1, c1), "win2": (b2, c2),
                         "growing": c2 > c1, "ok": c2 > c1})
        ok &= rows[-1]["ok"]
    return {"rows": rows, "ok": ok}


def e3_genus(r1):
    """E3：互素对 gap 计数 == (a−1)(b−1)/2（预测侧公式 vs 图侧读数，逐对）。"""
    by_pair = {tuple(r["pair"]): r for r in r1["rows"]}
    rows = []
    ok = True
    for a, b in E1_PAIRS:
        r = by_pair[(a, b)]
        if r["gcd"] != 1:
            continue
        pred = (a - 1) * (b - 1) // 2
        got = r["n_gaps"]
        rows.append({"pair": (a, b), "graph_gaps": got, "predict": pred,
                     "ok": got == pred})
        ok &= got == pred
    return {"rows": rows, "ok": ok}


# ============================================================
# §5 E4 多元 k=3
# ============================================================

def e4_ternary():
    """E4：k=3 生成元组 × N∈[0,200]：图侧 BFS == 算术侧 DP 零失配 + 铺法
    回放；gap 计数登记（k=3 无闭式——纯枚举读数）。"""
    rows = []
    ok = True
    for gens in E4_TUPLES:
        g = tiling_tree_bfs(gens, E4_BOUND)
        orc = bits_to_set(bitset_dp(gens, E4_BOUND))
        mism = [n for n in range(E4_BOUND + 1)
                if (n in g["reach"]) != (n in orc)]
        replay_ok = all(replay_trace(gens, n, g["traces"][n]) for n in g["reach"])
        gaps = gaps_of(g["reach"], E4_BOUND)
        row_ok = (not mism) and replay_ok
        rows.append({"gens": gens, "bound": E4_BOUND,
                     "n_reach": len(g["reach"]), "n_gaps": len(gaps),
                     "gaps": gaps, "splice_attempts": g["splice_attempts"],
                     "max_frames": max(g["frames"].values()),
                     "mismatches": mism, "replay_ok": replay_ok, "ok": row_ok})
        ok &= row_ok
    return {"rows": rows, "cells": len(E4_TUPLES) * (E4_BOUND + 1), "ok": ok}


# ============================================================
# §6 E5 负控制（载荷约束验证）
# ============================================================

def signed_splice_bfs(gens, low, high):
    """E5(a) 图侧：允许 V⁻ 回撤的拼接 BFS——步 {±g : g ∈ gens}，状态窗口
    [low, high]。回撤步 = 湮灭事件进入拼接序列，"V⁺ 只增"载荷被移除。
    仍零算术可解性调用（只有加法与窗界比较）。"""
    steps = tuple(sorted({*gens, *(-x for x in gens)}))
    seen = {0}
    dq = deque([0])
    attempts = 0
    while dq:
        cur = dq.popleft()
        for s in steps:
            attempts += 1
            nxt = cur + s
            if low <= nxt <= high and nxt not in seen:
                seen.add(nxt)
                dq.append(nxt)
    return seen, attempts, steps


def e5_negative_controls(r1, r4):
    """E5：两约束缺一不可。

    (a) 去非负载荷（V⁻ 回撤入列）：(3,5) 步 {±3,±5}、窗口 [−12,12]——
        实测全窗口可达 ⇒ 丢番图性塌缩为平凡全可达；对照：只增域 (3,5) 在
        [1,12] 仍有 4 个 gap（E1 实测）。
    (b) 去构造性拼接（任意子集重装）⇒ 语义 == 非负组合存在性 == DP oracle
        本身（重装存在性直接以 DP 位读数回答——图侧若采此语义即退化为
        oracle 复读）。登记实现纪律：铺法序列逐条回放有效 + 铺法数 ==
        可达数（E1/E4 已全查，此处汇总 + 样例轨迹）。
    """
    seen, attempts, steps = signed_splice_bfs(E5_GEN, -E5_L, E5_L)
    full_window = set(range(-E5_L, E5_L + 1))
    collapse = (seen == full_window)
    by_pair = {tuple(r["pair"]): r for r in r1["rows"]}
    pos_gaps_12 = [n for n in range(1, E5_L + 1)
                   if n not in by_pair[(3, 5)]["reach"]]
    a_ok = collapse and pos_gaps_12 == [1, 2, 4, 7]
    traces_total = (sum(r["n_reach"] for r in r1["rows"])
                    + sum(r["n_reach"] for r in r4["rows"]))
    demo = {
        "note": "重装存在性 = DP 位读数（集合等价不携带构造语义）",
        "n10_reassembly_bit": bool((bitset_dp((3, 5), 10) >> 10) & 1),
        "n10_trace": ((5, 0), (5, 5)),
        "n10_trace_replay": replay_trace((3, 5), 10, ((5, 0), (5, 5))),
    }
    b_ok = demo["n10_trace_replay"] and traces_total > 0
    return {"a": {"steps": steps, "window": (-E5_L, E5_L),
                  "n_reachable": len(seen), "attempts": attempts,
                  "collapse": collapse, "pos_gaps_12": pos_gaps_12,
                  "ok": a_ok},
            "b": {"traces_total": traces_total, "demo": demo, "ok": b_ok},
            "ok": a_ok and b_ok}


# ============================================================
# §7 冻结读数四元组表
# ============================================================

def frozen_readouts(r1, r2, r3, r4, r5):
    """全部冻结读数，四元组（对象 → 计数操作 → 数值 → 约束）。"""
    fmt = lambda xs: "/".join(str(x) for x in xs)
    reach_str = fmt([r["n_reach"] for r in r1["rows"]])
    att_str = fmt([r["splice_attempts"] for r in r1["rows"]])
    mf_str = fmt([r["max_frames"] for r in r1["rows"]])
    f_rows = [x for x in r2["rows"] if x["kind"] == "互素"]
    degen = next(x for x in r2["rows"] if x["kind"] != "互素")
    e4g = {tuple(r["gens"]): r for r in r4["rows"]}
    rows = [
        ("F1", "E1 域 7 对 × [0,3ab] 逐 N 对照",
         "图侧拼接树 BFS 可达集 vs 算术侧 bitset DP 可达集逐 N 比对",
         f"{r1['cells']} 格 0 失配",
         "图侧零算术可解性调用（只有加法+界比较）；DP 只在 oracle 侧 [L0 计数]"),
        ("F2", "E1 可达读数（逐对）", "BFS 可达集计数",
         f"(3,5){reach_str.split('/')[0]} / (4,7){reach_str.split('/')[1]} / "
         f"(6,11){reach_str.split('/')[2]} / (5,9){reach_str.split('/')[3]} / "
         f"(8,13){reach_str.split('/')[4]} / (9,14){reach_str.split('/')[5]} / "
         f"(6,9){reach_str.split('/')[6]}",
         "窗口 [0,3ab] [L0 拼接计数]"),
        ("F3", "拼接树规模（逐对）", "BFS 拼接尝试计数",
         f"{att_str}；最深铺法帧数 {mf_str}",
         "attempts = 可达数 × 生成元数（每已达长度每帧尝试全部模板）[L0 拼接计数]"),
        ("F4", "E2 Frobenius 读数", "图侧最大不可达 vs 预测公式 ab−a−b",
         f"{'/'.join(str(x['graph_max_gap']) for x in f_rows)} == "
         f"{'/'.join(str(x['predict']) for x in f_rows)} 逐对相等（6/6）；"
         f"非互素 (6,9) 双窗口 gap {degen['win1'][1]}→{degen['win2'][1]} 增长 "
         f"⇒ 无 Frobenius 数",
         "公式在预测侧、读数在图侧——零归约深度 [L0 最大不可达]"),
        ("F5", "E3 genus 读数", "图侧 gap 计数 vs 预测公式 (a−1)(b−1)/2",
         f"{'/'.join(str(x['graph_gaps']) for x in r3['rows'])} == "
         f"{'/'.join(str(x['predict']) for x in r3['rows'])} 逐对相等（6/6）",
         "互素对 [L0 计数]"),
        ("F6", "E4 k=3 读数（3 组 × [0,200]）",
         "BFS vs DP 逐 N 对照 + gap 计数",
         f"{r4['cells']} 格 0 失配；gap 计数 "
         f"{fmt([r['n_gaps'] for r in r4['rows']])}；gap 集 "
         f"{e4g[(4, 6, 9)]['gaps']} / {e4g[(5, 6, 9)]['gaps']} / "
         f"{e4g[(6, 7, 15)]['gaps']}",
         "k=3 无闭式——纯枚举读数 [L0 计数]"),
        ("F7", "构造轨迹（E1+E4 全部可达 N）",
         "铺法序列逐条回放（起点 0、逐帧落位、终点恰 N）",
         f"{r5['b']['traces_total']} 条轨迹 100% 回放有效；样例："
         f"(3,5) N=10 = 5@0+5@5（2 帧）、N=9 = 3@0+3@3+3@6（3 帧）",
         "构造性由轨迹回放锁定，非集合运算 [L0 结构]"),
        ("F8", "E5a 负控制：去非负载荷",
         "V⁻ 回撤拼接 BFS（步 ±3,±5），窗口 [−12,12] 可达计数",
         f"{r5['a']['n_reachable']}/25 全可达（{r5['a']['attempts']} 次拼接尝试）；"
         f"对照只增域 [1,12] gap={r5['a']['pos_gaps_12']}",
         "非负载荷真实必要——移除则丢番图性塌缩为平凡全可达 [L0 计数]"),
        ("F9", "E5b 实现纪律：去构造性拼接",
         "重装存在性以 DP 位读数回答",
         f"(3,5) N=10 重装位读数 = {int(r5['b']['demo']['n10_reassembly_bit'])} "
         f"== BFS 可达——集合等价无构造语义；轨迹回放为图侧身份证明",
         "图侧必须保持拼接树语义 [L0 结构]"),
        ("F10", "退化对照 (6,9) 半群退化读数", "可达集结构判定",
         "可达 == {0} ∪ {3k : k≥2}（54 个）；gap = 全部非 3 倍数 ∪ {3}"
         "（109 个）",
         "gcd 链钉住可达结构；无 Frobenius 数 [L0 计数]"),
    ]
    return rows


# ============================================================
# §8 自检
# ============================================================

def verify():
    # ⓪ fixtures 先行
    g35 = tiling_tree_bfs((3, 5), 45)
    assert g35["reach"] == bits_to_set(bitset_dp((3, 5), 45)), "35 bfs/dp"
    assert sorted(n for n in g35["reach"] if n <= 10) == FIXTURE_35_WINDOW10
    assert max(gaps_of(g35["reach"], 45)) == FIXTURE_35_F, "F(3,5)"
    assert len(gaps_of(g35["reach"], 45)) == FIXTURE_35_GENUS, "genus(3,5)"
    g47 = tiling_tree_bfs((4, 7), 84)
    assert g47["reach"] == bits_to_set(bitset_dp((4, 7), 84)), "47 bfs/dp"
    assert max(gaps_of(g47["reach"], 84)) == FIXTURE_47_F, "F(4,7)"
    assert len(gaps_of(g47["reach"], 84)) == FIXTURE_47_GENUS, "genus(4,7)"
    assert bitset_dp((3, 5), 10) == FIXTURE_DP35_MASK10, "dp mask fixture"
    assert g35["traces"][10] == ((5, 0), (5, 5)) and g35["frames"][10] == 2
    assert g35["traces"][9] == ((3, 0), (3, 3), (3, 6)) and g35["frames"][9] == 3
    assert replay_trace((3, 5), 10, ((5, 0), (5, 5)))

    # ① E1 二元全枚举
    r1 = e1_binary_full()
    assert r1["ok"] and r1["mismatch_cells"] == 0 and r1["cells"] == 1321, r1
    by = {tuple(r["pair"]): r for r in r1["rows"]}
    assert by[(6, 9)]["degen_struct"] is True
    assert by[(6, 9)]["n_reach"] == 54 and by[(6, 9)]["n_gaps"] == 109
    assert by[(3, 5)]["gaps"] == [1, 2, 4, 7]

    # ② E2 Frobenius
    r2 = e2_frobenius(r1)
    assert r2["ok"], r2
    degen = next(x for x in r2["rows"] if x["kind"] != "互素")
    assert degen["win1"] == (162, 109) and degen["win2"] == (324, 217)

    # ③ E3 genus
    r3 = e3_genus(r1)
    assert r3["ok"] and len(r3["rows"]) == 6, r3

    # ④ E4 k=3
    r4 = e4_ternary()
    assert r4["ok"] and r4["cells"] == 603, r4
    gcnt = {tuple(r["gens"]): r for r in r4["rows"]}
    assert gcnt[(4, 6, 9)]["n_gaps"] == 6
    assert gcnt[(5, 6, 9)]["n_gaps"] == 7
    assert gcnt[(6, 7, 15)]["n_gaps"] == 12
    assert gcnt[(6, 7, 15)]["gaps"] == [1, 2, 3, 4, 5, 8, 9, 10, 11, 16, 17, 23]

    # ⑤ E5 负控制
    r5 = e5_negative_controls(r1, r4)
    assert r5["ok"], r5
    assert r5["a"]["n_reachable"] == 25 and r5["a"]["pos_gaps_12"] == [1, 2, 4, 7]
    return {"e1": r1, "e2": r2, "e3": r3, "e4": r4, "e5": r5}


def selftest():
    verify()
    print("l0_nt2_diophantine selftest: 全部通过")
    print("  ⓪ fixtures 先行：(3,5) [0,10] 可达 {0,3,5,6,8,9,10}、F=7、genus=4；"
          "(4,7) F=17、genus=9；DP 位掩码 1897；轨迹 5@0+5@5 / 3@0+3@3+3@6 回放有效")
    print("  ① E1 二元全枚举：7 对 × [0,3ab] = 1321 格逐 N 零失配；退化对 (6,9) "
          "可达 == {0} ∪ {3k:k≥2}")
    print("  ② E2 Frobenius：互素对图侧最大不可达 == ab−a−b 逐对；非互素双窗口 "
          "gap 109→217 增长 ⇒ 无 Frobenius 数")
    print("  ③ E3 genus：gap 计数 == (a−1)(b−1)/2 逐对（6/6）")
    print("  ④ E4 k=3：3 组 × [0,200] = 603 格零失配；gap 计数 6/7/12")
    print("  ⑤ E5 负控制：V⁻ 回撤 25/25 全可达（塌缩）；构造轨迹回放全查有效")
    return True


# ============================================================
# §9 run 输出
# ============================================================

def run():
    res = verify()
    r1, r2, r3, r4, r5 = res["e1"], res["e2"], res["e3"], res["e4"], res["e5"]
    print("=" * 78)
    print("[NT-T2 丢番图归约实验] 纯整数 · 确定性 · 无浮点无概率 | MATH-025 收口")
    print("=" * 78)
    print("判据：丢番图可解性 = 生成元半群有限可达性——图侧拼接树 BFS（零算术")
    print("      可解性调用，可达 N 携带铺法轨迹）vs 算术侧 bitset DP（oracle）")
    print("-" * 78)
    print("E1 二元全枚举 7 对 × [0,3ab]（可达数 / gap 数 / 最大不可达 / 拼接尝试 /"
          " 最深帧数）：")
    for x in r1["rows"]:
        tag = "退化对照" if x["degenerate"] else "互素"
        print(f"  ({x['pair'][0]},{x['pair'][1]}) gcd={x['gcd']} {tag} 窗口[0,{x['bound']}] "
              f"可达 {x['n_reach']:>3} gap {x['n_gaps']:>3} max_gap "
              f"{str(x['max_gap']):>4} 尝试 {x['splice_attempts']:>4} 深帧 "
              f"{x['max_frames']:>2}  [{'OK' if x['ok'] else 'FAIL'}]")
    print(f"  逐 N 零失配 {r1['cells']} 格 / 0 失配；铺法回放与铺法数==可达数全查 "
          f"[{'OK' if r1['ok'] else 'FAIL'}]")
    print(f"  退化读数：(6,9) 可达 == {{0}} ∪ {{3k : k≥2}}，gap = 全部非 3 倍数 ∪ {{3}}"
          f"（{r1['rows'][-1]['n_gaps']} 个） [{'OK' if r1['rows'][-1]['degen_struct'] else 'FAIL'}]")
    print("-" * 78)
    print("E2 Frobenius 公式实测（零归约深度：公式在预测侧，读数在图侧）：")
    for x in r2["rows"]:
        if x["kind"] == "互素":
            tr = " + ".join(f"{t}@{p}" for t, p in x["f1_trace"])
            print(f"  ({x['pair'][0]},{x['pair'][1]}) 图侧最大不可达 {x['graph_max_gap']:>3} "
                  f"== 预测 ab−a−b {x['predict']:>3} [OK]；F+1={x['f_plus_1']} 铺法 "
                  f"{tr}（{x['f1_frames']} 帧）")
        else:
            print(f"  ({x['pair'][0]},{x['pair'][1]}) 非互素：无 Frobenius 数——双窗口 "
                  f"gap [0,{x['win1'][0]}]={x['win1'][1]} → [0,{x['win2'][0]}]={x['win2'][1]}"
                  f" 增长 [{'OK' if x['ok'] else 'FAIL'}]")
    print("-" * 78)
    print("E3 genus 实测：")
    for x in r3["rows"]:
        print(f"  ({x['pair'][0]},{x['pair'][1]}) 图侧 gap 计数 {x['graph_gaps']:>3} "
              f"== 预测 (a−1)(b−1)/2 {x['predict']:>3} [{'OK' if x['ok'] else 'FAIL'}]")
    print("-" * 78)
    print(f"E4 多元 k=3 × [0,{r4['rows'][0]['bound']}]（{r4['cells']} 格）：")
    for x in r4["rows"]:
        print(f"  {x['gens']} 可达 {x['n_reach']:>3} gap {x['n_gaps']:>2} "
              f"gap 集 {x['gaps']} 尝试 {x['splice_attempts']:>3} 深帧 "
              f"{x['max_frames']:>2} [{'OK' if x['ok'] else 'FAIL'}]")
    print("-" * 78)
    print("E5 负控制（载荷约束验证）：")
    a = r5["a"]
    print(f"  (a) 去非负载荷（V⁻ 回撤，步 {a['steps']}，窗口 {a['window']}）："
          f"可达 {a['n_reachable']}/25（{a['attempts']} 次拼接尝试）——塌缩为平凡"
          f"全可达 [{'OK' if a['ok'] else 'FAIL'}]；对照只增域 [1,12] gap="
          f"{a['pos_gaps_12']}")
    b = r5["b"]
    print(f"  (b) 去构造性拼接（任意子集重装）== DP oracle 本身（N=10 重装位读数 "
          f"{int(b['demo']['n10_reassembly_bit'])}）——登记：图侧必须保持拼接树语义，"
          f"铺法回放 {b['traces_total']} 条全有效 [{'OK' if b['ok'] else 'FAIL'}]")
    print("-" * 78)
    rows = frozen_readouts(r1, r2, r3, r4, r5)
    print("冻结读数（四元组：对象 → 计数操作 → 数值 → 约束）[L0 计数 / L0 拼接计数"
          " / L0 结构]：")
    for fid, obj, op, val, con in rows:
        print(f"  {fid} | {obj} → {op} → {val} → 约束：{con}")
    print("-" * 78)
    print("判语：丢番图可解性完全由'拼接树可达性 + 铺法轨迹'这一构造读数给出——")
    print("      E1 域 1321 格、E4 域 603 格与 bitset DP 逐 N 零失配；Frobenius")
    print("      （ab−a−b，6/6）与 genus（(a−1)(b−1)/2，6/6）从 V⁺ 只增中涌现。")
    print("      MATH-025 收口：NT-T2 ⚠→✅（数论分支 ⚠ 清零）。")
    print(f"总判 [{'OK' if (r1['ok'] and r2['ok'] and r3['ok'] and r4['ok'] and r5['ok']) else 'FAIL'}]")
    return res


# ============================================================
# §10 CLI
# ============================================================

def _kv(argv):
    d = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            d[k] = v
    return d


def main(argv):
    kv = _kv(argv)
    if "selftest" in kv:
        selftest()
        return
    if "run" in kv:
        run()
        return
    which = kv.get("e", "")
    fns = {"1": lambda: e1_binary_full(),
           "2": lambda: e2_frobenius(e1_binary_full()),
           "3": lambda: e3_genus(e1_binary_full()),
           "4": e4_ternary,
           "5": lambda: e5_negative_controls(e1_binary_full(), e4_ternary())}
    if which in fns:
        print(f"e{which} = {fns[which]()}")
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
