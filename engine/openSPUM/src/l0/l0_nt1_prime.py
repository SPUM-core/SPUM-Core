# -*- coding: utf-8 -*-
"""l0_nt1_prime.py — NT-T1 素数同构判据实验：MATH-022 / MATH-023 收口。

理论语义（先读判据，再谈数字）
==============================
素数归约 MATH-023：**长度 p 的边束不可等分为 b≥2 份同构子束**。本体对象 = P_n
路径图——n 条边的边束，即 n 次 V⁺ 累积的标准形态（`数学/spum-数论.md` §五归约
表第一行：自然数 n = 长度 n 的路径 P_n 的边数）。

NT-T1 收口判据（图论化 C2）
--------------------------
    n 素  ⟺  不存在把 P_n 边集剖分为 ≥2 份、每份 ≥2 条边、且各份**互相同构**的方案。

- 子束图 = (份的端点集, 份的边集)——子束自身形态，不混入其他份的边（P_6 的
  {1,3,5}/{2,4,6} 在此读法下是两份 3×P_1 匹配，同构成立）。
- **子束形态不变性假设**：子束不要求是路径（匹配也行），只要互相同构——素性
  只取决于**等大同构剖分的存在性**。
- 规范化同构比较：度序列 + 连通分量路径长度多重集。P_n 的子束最大度 ≤ 2 且
  无环，分量全为路径，长度多重集是完全同构不变量；另实现"全顶点置换最小排序
  边表"的暴力规范化形式，只在 fixtures 侧做两两谓词交叉验证（本文件未调用
  networkx，全部自实现）。

同构性的涌现角色（判据的算术禁忌）
----------------------------------
互相同构的图必有相等的边数 → **"等大"从"同构"自动涌现** → 整除结构从图同构
中长出来。因此判据实现（canon_of / anchored_search / tile / iter_set_partitions /
c1_consecutive / validate_partition）**零调用算术素性/整除函数**：全程无 %、无
整除剪枝、无筛法调用；整数运算只有加、减与基数比较。埃氏筛 `sieve_oracle` 只
存在于 oracle 侧（对照组），与判据实现完全隔离。

实验规格 E1–E4
==============
E1 全枚举域 n∈[2,12]：递归生成 P_n 边集的**全部集合剖分**（块数 ≥2、每块 ≥2
条边，载荷可行性剪枝），判据 C2 = 存在各份互相同构的剖分；对照埃氏筛 oracle，
断言**零失配**；每合数 n 登记一个见证剖分。完备性双锁：全枚举候选数 = 容斥
DP（无单块剖分数 g(n)）− 1 逐格相等；锚定完备搜索（首块枚举 + 等大精确覆盖）
与全枚举判读零分歧。

E2 构造域 n∈[2,200]：判据 C1 = 等分取连续段剖分（每段为路径形态）——首段
长度 k∈[2,n−2] 枚举，行走落点完成纯结构切分，段间规范化同构复核；断言与
oracle **零失配**。C1 的连续性限制由 E1 域佐证：C1↔C2 在 [2,12] 判读一致。

E3 判别结构登记：P_6 非连续匹配见证 {1,3,5}/{2,4,6}（等分不要求连续的关键
反直觉案例；与连续见证 {1,2,3}/{4,5,6} 互不同构——同一 P_6 的两种等大实现）；
素数 p∈{11,13} 块数≥2 域穷尽搜索：登记首块候选数与回溯节点数，见证 0。

E4 负控制（载荷约束验证）：(a) 去掉"每份 ≥2 条边"→ 单边份恒互构 → n∈[2,12]
全部判"合"，判据塌缩；(b) 去掉"互相同构"→ n∈[4,12] 恒有合法剖分 → 全判"合"
（{2,3} 无合法剖分仍判"素"），判据塌缩。两约束缺一不可——载荷约束真实必要。

零失配判语（实测冻结 2026-10-20）
=================================
E1：11/11 零失配（C2 判读 == 筛 oracle；候选数 == DP oracle；锚定 == 全枚举）。
E2：199/199 零失配（C1 == 筛 oracle，n∈[2,200]）。
判语：素性判定完全由"等大同构剖分存在性"这一图结构读数给出——算术整除结构
从图同构中涌现，MATH-022/023 收口，NT-T1 ⚠→✅。

性能注记（E1 全枚举域为何止于 12）[L0 计数]
============================================
全枚举候选数实测：n=11 → 98,252；n=12 → 580,316（×5.91）。无单块剖分数的容斥
DP oracle 给出 g(13)−1 = 3,633,279（×6.26）、g(14)−1 = 24,011,156——Bell 数爆
炸边界，全枚举在纯 Python 下止于 12（实测全套 run = 6.2 s）。n≥13 由锚定完备
搜索承接（完备性见 `anchored_search`；与全枚举在 [2,12] 零分歧，E1 实测锁定）。

用法
----
  python l0_nt1_prime.py selftest=1
  python l0_nt1_prime.py run=1
  python l0_nt1_prime.py e=1 .. e=4
"""

import sys
from itertools import combinations, permutations
from math import comb

N_E1_MIN, N_E1_MAX = 2, 12
N_E2_MAX = 200
E3_PRIMES = (11, 13)
E4A_NAIVE_MAX = 10  # min_block=1 的全枚举交叉验证上界（Bell(11) 起爆炸）

# ============================================================
# §0 本体对象：P_n 边束与子束规范化形式
# ============================================================

def p_edges(n):
    """P_n 的边集：边 i ∈ [1..n] 连接顶点 (i−1, i)。n 次 V⁺ 累积的标准形态。"""
    return frozenset(range(1, n + 1))


def endpoints(edge_set):
    """子束端点集（子束图的顶点集）。"""
    vs = set()
    for i in edge_set:
        vs.add(i - 1)
        vs.add(i)
    return vs


_CANON_MEMO = {}


def canon_of(edge_set):
    """子束规范化形式（判据主路径）：(升序度序列, 升序分量边数多重集)。

    子束图 = (endpoints(edge_set), edge_set)。P_n 的子束最大度 ≤ 2 且无环 ⇒
    连通分量全为路径 ⇒ 分量边数多重集是完全同构不变量（路径并图同构 ⟺ 长度
    多重集相同）。度序列由分量多重集决定（L 边路径 ⟺ 两个 1 度 + L−1 个 2 度），
    按判据规格一并计入。纯集合/整数操作，带 memo。
    """
    key = frozenset(edge_set)
    hit = _CANON_MEMO.get(key)
    if hit is not None:
        return hit
    adj = {}
    for i in key:
        a, b = i - 1, i
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    deg = tuple(sorted(len(nb) for nb in adj.values()))
    comps = []
    seen = set()
    for v in sorted(adj):
        if v in seen:
            continue
        comp = {v}
        stack = [v]
        while stack:
            u = stack.pop()
            for w in sorted(adj[u]):
                if w not in comp:
                    comp.add(w)
                    stack.append(w)
        seen |= comp
        ce = 0
        for i in key:
            if (i - 1) in comp and i in comp:
                ce += 1
        comps.append(ce)
    res = (deg, tuple(sorted(comps)))
    _CANON_MEMO[key] = res
    return res


_BF_MEMO = {}


def canon_bf(edge_set):
    """暴力规范化形式（仅 fixtures 交叉验证用，不进判据主路径）：
    全顶点置换下最小的排序边表——对任意图都完全的同构不变量。"""
    key = frozenset(edge_set)
    hit = _BF_MEMO.get(key)
    if hit is not None:
        return hit
    vs = sorted(endpoints(key))
    idx = {v: j for j, v in enumerate(vs)}
    es = [(idx[i - 1], idx[i]) for i in key]
    m = len(vs)
    best = None
    for perm in permutations(range(m)):
        rel = tuple(sorted(tuple(sorted((perm[a], perm[b]))) for a, b in es))
        if best is None or rel < best:
            best = rel
    res = (m, best)
    _BF_MEMO[key] = res
    return res


# ============================================================
# §1 oracle 侧（与判据实现完全隔离）
# ============================================================

def sieve_oracle(n_max):
    """埃氏筛（oracle 侧专用——判据实现零调用）。乘法标记，无 %、无浮点。
    返回 is_p[0..n_max]。"""
    is_p = [True] * (n_max + 1)
    is_p[0] = False
    if n_max >= 1:
        is_p[1] = False
    i = 2
    while i * i <= n_max:
        if is_p[i]:
            for j in range(i * i, n_max + 1, i):
                is_p[j] = False
        i += 1
    return is_p


def bell_numbers(n_max):
    """Bell 三角（纯整数，oracle/计数工具侧）：返回 B(0..n_max)。"""
    row = [1]
    out = [1]
    for _ in range(n_max):
        nxt = [row[-1]]
        for x in row:
            nxt.append(nxt[-1] + x)
        row = nxt
        out.append(row[0])
    return out


def associated_bell(n):
    """无单块剖分数 g(n) = Σ_j (−1)^j·C(n,j)·B(n−j)（容斥，纯整数，计数工具侧）。
    全枚举候选数（块数≥2、每块≥2）= g(n) − 1（扣掉唯一的全单块剖分）。"""
    B = bell_numbers(n)
    total = 0
    for j in range(n + 1):
        term = comb(n, j) * B[n - j]
        total += term if (-1) ** j == 1 else -term
    return total


# ============================================================
# §2 全枚举器（载荷约束：块数 ≥2、每块 ≥ min_block）
# ============================================================

def iter_set_partitions(n, min_block=2):
    """全枚举 {1..n}（边索引）的集合剖分：块数 ≥2、每块 ≥ min_block 条边。

    递归生成（RGS 确定性顺序）+ 载荷可行性剪枝：剩余边数 ≥ 全部未满块的缺口
    之和——这是"每份 ≥ min_block"载荷约束本身的逻辑推论，非算术剪枝。
    产出：块的元组（每块为升序边索引元组）。
    """
    blocks = []

    def deficit():
        d = 0
        for b in blocks:
            if len(b) < min_block:
                d += min_block - len(b)
        return d

    def rec(i):
        if i > n:
            if len(blocks) >= 2 and deficit() == 0:
                yield tuple(tuple(b) for b in blocks)
            return
        remaining = n - i + 1
        if deficit() > remaining:
            return
        for j in range(len(blocks)):
            blocks[j].append(i)
            yield from rec(i + 1)
            blocks[j].pop()
        if (min_block - 1) + deficit() <= remaining - 1:
            blocks.append([i])
            yield from rec(i + 1)
            blocks.pop()

    yield from rec(1)


def validate_partition(n, parts, min_block=2, require_iso=True):
    """剖分结构有效性四查：块数 ≥2、每块 ≥ min_block、块两两不交、并集 =
    P_n 全边集；（require_iso 时）各块规范化形式全相等。返回 (ok, 标签)。"""
    parts = tuple(tuple(sorted(set(p))) for p in parts)
    if len(parts) < 2:
        return False, "block_count"
    for p in parts:
        if len(p) < min_block:
            return False, "load"
    seen = set()
    for p in parts:
        for e in p:
            if e in seen:
                return False, "overlap"
            seen.add(e)
    if seen != p_edges(n):
        return False, "cover"
    if require_iso:
        if len({canon_of(frozenset(p)) for p in parts}) != 1:
            return False, "iso"
    return True, "ok"


# ============================================================
# §3 判据 C2 引擎一：全枚举逐剖分判读
# ============================================================

def naive_c2(n, min_block=2, require_iso=True, count_all=True):
    """全枚举判据 C2：生成全部合法剖分（块数≥2、每块≥min_block），逐剖分做
    规范化同构判读。count_all=False 时见首个见证即停（verdict 模式）。"""
    cand = 0
    wit = 0
    witness = None
    for parts in iter_set_partitions(n, min_block):
        cand += 1
        ok = True
        if require_iso:
            ok = len({canon_of(frozenset(p)) for p in parts}) == 1
        if ok:
            wit += 1
            if witness is None:
                witness = parts
                if not count_all:
                    break
    return {"n": n, "candidates": cand, "witnesses": wit,
            "witness": witness, "composite": wit > 0}


# ============================================================
# §4 判据 C2 引擎二：锚定完备搜索（等大剪枝 = 同构的涌现）
# ============================================================

def anchored_search(n, min_block=2, exhaustive=False):
    """锚定完备搜索（C2 判据引擎，n≥13 域的承接者）。

    完备性（纯结构论证，无算术）：任何等大同构剖分中，含边 1 的首块 S 与其余
    各块互相同构 ⇒ 其余各块与 S 边数相等（**等大从同构涌现**）⇒ 全剖分 ⟺
    首块 S + 其余边集被"恰好 |S| 条边、规范化形式与 S 相同"的块精确覆盖。
    首块枚举覆盖一切含边 1 且 |S| ≤ n−|S| 的子集（|S| ≤ n−|S| 是"块数 ≥2"的
    载荷表述：基数比较，非整除运算）；精确覆盖回溯完备（每步取最小剩余边，
    枚举含它的全部等大候选块）。

    返回 (found, witness_or_None, stats)；stats = {first_blocks, tile_nodes}。
    exhaustive=True 时不提前退出（供素数穷尽计数）。
    """
    all_edges = p_edges(n)
    stats = {"first_blocks": 0, "tile_nodes": 0}

    def tile(remaining, k, target):
        if not remaining:
            return []
        if len(remaining) < k:
            return None
        m = min(remaining)
        rest = sorted(remaining - {m})
        for cand in combinations(rest, k - 1):
            stats["tile_nodes"] += 1
            block = frozenset((m,) + cand)
            if canon_of(block) != target:
                continue
            sub = tile(remaining - block, k, target)
            if sub is not None:
                return [block] + sub
        return None

    found = None
    base = sorted(all_edges - {1})
    for r in range(min_block - 1, n - min_block):
        for cand in combinations(base, r):
            S = frozenset((1,) + cand)
            k = len(S)
            if k > n - k:
                continue
            stats["first_blocks"] += 1
            target = canon_of(S)
            parts = tile(all_edges - S, k, target)
            if parts is not None:
                if found is None:
                    found = [S] + parts
                if not exhaustive:
                    return True, found, stats
    return (found is not None), found, stats


# ============================================================
# §5 判据 C1（构造域：连续段等分）
# ============================================================

def c1_consecutive(n):
    """判据 C1（构造域）：等分 = 连续段剖分——存在 b≥2 使 P_n 边集可切为 b 段
    等长连续段（每段为路径形态）。首段长度 k ∈ [2, n−2] 枚举；后续各段被同构
    约束钉死为等长（连续段互相同构 ⟺ 等长），以行走落点完成纯结构切分；
    成剖分仍做规范化同构复核（同构比较留在判据回路内）。返回见证或 None。"""
    for k in range(2, n - 1):
        segs = []
        pos = 1
        while pos + k - 1 <= n:
            segs.append(frozenset(range(pos, pos + k)))
            pos += k
        if pos == n + 1 and len(segs) >= 2:
            if len({canon_of(s) for s in segs}) == 1:
                return {"k": k, "b": len(segs),
                        "segments": [sorted(s) for s in segs]}
    return None


# ============================================================
# §6 E1 全枚举域（n∈[2,12]）
# ============================================================

def e1_full_enumeration():
    """E1：n∈[2,12] 全枚举 + 同构判据 C2，对照筛 oracle。

    三重零失配断言：(i) C2 判读 == oracle（11/11）；(ii) 全枚举候选数 ==
    容斥 DP g(n)−1（枚举完备性逐格锁定）；(iii) 锚定完备搜索判读 == 全枚举
    判读（引擎交叉锁定）。每合数登记一个见证（结构有效性四查复验）。
    """
    oracle = sieve_oracle(N_E1_MAX)
    rows = []
    ok = True
    for n in range(N_E1_MIN, N_E1_MAX + 1):
        nv = naive_c2(n)
        a_found, a_wit, a_stats = anchored_search(n)
        dp = associated_bell(n) - 1
        if nv["witness"] is None:
            valid, vtag = True, "no_witness"
        else:
            valid, vtag = validate_partition(n, nv["witness"])
        row_ok = (nv["composite"] == (not oracle[n])
                  and nv["composite"] == a_found
                  and nv["candidates"] == dp
                  and valid)
        ok &= row_ok
        rows.append({"n": n, "oracle_prime": bool(oracle[n]),
                     "c2_composite": nv["composite"], "anchored": a_found,
                     "candidates": nv["candidates"], "dp_candidates": dp,
                     "witnesses": nv["witnesses"], "witness": nv["witness"],
                     "anchored_stats": a_stats, "witness_valid": valid,
                     "witness_tag": vtag, "ok": row_ok})
    return {"rows": rows, "ok": ok,
            "mismatches": [r["n"] for r in rows if not r["ok"]]}


# ============================================================
# §7 E2 构造域（n∈[2,200]，判据 C1）
# ============================================================

def e2_construction_domain():
    """E2：n∈[2,200] 判据 C1（连续段等分）对照筛 oracle，断言零失配；
    C1↔C2（锚定互构剖分搜索）在 [2,12] 判读一致——连续性限制的小域佐证：
    路径形态约束不改变素性判定。"""
    oracle = sieve_oracle(N_E2_MAX)
    bad = []
    agree = []
    for n in range(2, N_E2_MAX + 1):
        c1 = c1_consecutive(n)
        comp = c1 is not None
        if comp != (not oracle[n]):
            bad.append(n)
        if n <= N_E1_MAX:
            a_found, _, _ = anchored_search(n)
            agree.append({"n": n, "c1": comp, "c2": a_found,
                          "agree": comp == a_found})
    return {"n_max": N_E2_MAX, "checked": N_E2_MAX - 1, "mismatches": bad,
            "ok": not bad, "c1_c2_agree": agree,
            "agree_ok": all(a["agree"] for a in agree)}


# ============================================================
# §8 E3 判别结构登记
# ============================================================

def e3_discriminator():
    """E3：(a) P_6 非连续匹配见证 + 双实现登记 [L0 结构]；(b) 素数 11/13
    块数≥2 域穷尽搜索计数 [L0 计数]，p=11 另以全枚举交叉锁定。"""
    s1, s2 = frozenset((1, 3, 5)), frozenset((2, 4, 6))
    match_witness = {
        "n": 6, "parts": [sorted(s1), sorted(s2)],
        "canon": [canon_of(s1), canon_of(s2)],
        "iso": canon_of(s1) == canon_of(s2),
        "partition_valid": validate_partition(6, (s1, s2))[0],
    }
    c1a, c1b = frozenset((1, 2, 3)), frozenset((4, 5, 6))
    dual = {
        "continuous_parts": [sorted(c1a), sorted(c1b)],
        "continuous_canon": [canon_of(c1a), canon_of(c1b)],
        "two_realizations_mutually_nonisomorphic":
            canon_of(s1) != canon_of(c1a),
    }
    p4a, p4b = frozenset((1, 3)), frozenset((2, 4))
    p4_witness = {"n": 4, "parts": [sorted(p4a), sorted(p4b)],
                  "iso": canon_of(p4a) == canon_of(p4b),
                  "partition_valid": validate_partition(4, (p4a, p4b))[0]}
    primes = {}
    for p in E3_PRIMES:
        found, wit, stats = anchored_search(p, exhaustive=True)
        entry = {"p": p, "found": found, "witnesses": 1 if found else 0,
                 "first_blocks": stats["first_blocks"],
                 "tile_nodes": stats["tile_nodes"]}
        if p == 11:
            nv = naive_c2(p)
            entry["naive_candidates"] = nv["candidates"]
            entry["naive_witnesses"] = nv["witnesses"]
            entry["dp_candidates"] = associated_bell(p) - 1
        primes[p] = entry
    ok = (match_witness["iso"] and match_witness["partition_valid"]
          and dual["two_realizations_mutually_nonisomorphic"]
          and p4_witness["iso"] and p4_witness["partition_valid"]
          and all(not e["found"] for e in primes.values())
          and primes[11]["naive_witnesses"] == 0
          and primes[11]["naive_candidates"] == primes[11]["dp_candidates"])
    return {"match_witness": match_witness, "dual": dual, "p4": p4_witness,
            "primes": primes, "ok": ok}


# ============================================================
# §9 E4 负控制（载荷约束验证）
# ============================================================

def e4_negative_controls():
    """E4：两约束缺一不可。

    (a) 去掉"每份 ≥2 条边"（min_block=1，保留同构）：单边份恒互构 ⇒ 一切
        n∈[2,12] 判"合"——判据塌缩为恒合。n≤10 另以全枚举（min_block=1）
        交叉锁定（Bell(11) 起爆炸，全枚举止于 10）。
    (b) 去掉"互相同构"（保留每份 ≥2）：n∈[4,12] 恒有合法剖分（{1,2}/{3..n}）
        ⇒ 全判"合"；{2,3} 无合法剖分仍判"素"——判据塌缩为 n≥4。
    结论：仅当两约束同时在位，判据读数才与筛 oracle 零失配（E1 实测）。
    """
    rows_a = []
    for n in range(2, 13):
        found, wit, stats = anchored_search(n, min_block=1)
        rows_a.append({"n": n, "composite": found})
    cross_a = []
    for n in range(2, E4A_NAIVE_MAX + 1):
        nv = naive_c2(n, min_block=1, count_all=False)
        cross_a.append({"n": n, "naive": nv["composite"],
                        "agree": nv["composite"] == rows_a[n - 2]["composite"]})
    rows_b = []
    for n in range(2, 13):
        nv = naive_c2(n, require_iso=False, count_all=False)
        rows_b.append({"n": n, "composite": nv["composite"]})
    ok = (all(r["composite"] for r in rows_a)
          and all(c["agree"] for c in cross_a)
          and [r["composite"] for r in rows_b] == [False, False] + [True] * 9)
    return {"rows_a": rows_a, "cross_a": cross_a, "rows_b": rows_b, "ok": ok}


# ============================================================
# §10 fixtures 与规范化形式交叉验证
# ============================================================

FIXTURE_SIEVE = {2: True, 3: True, 5: True, 7: True, 11: True, 13: True,
                 4: False, 6: False, 8: False, 9: False, 10: False, 12: False}

CANON_FIXTURES = [
    ("P_2 连续段 vs 连续段（P_4 见证 {1,2}/{3,4}）", (1, 2), (3, 4), True),
    ("P_2 路径 vs 匹配对（{1,2} vs {1,3}）", (1, 2), (1, 3), False),
    ("P_6 匹配见证两份 {1,3,5}/{2,4,6}", (1, 3, 5), (2, 4, 6), True),
    ("路径段 vs 匹配（{1,2,3} vs {2,4,6}）", (1, 2, 3), (2, 4, 6), False),
    ("等长路径段 {2,3,4} vs {4,5,6}", (2, 3, 4), (4, 5, 6), True),
    ("双散边 vs 单路径（{1,4} vs {2,3}）", (1, 4), (2, 3), False),
]


def canon_fixtures_check():
    """规范化形式 fixtures：分量式判读与暴力式判读均须命中期望，且二者一致。"""
    ok = True
    for name, a, b, want in CANON_FIXTURES:
        fa, fb = frozenset(a), frozenset(b)
        got = canon_of(fa) == canon_of(fb)
        gb = canon_bf(fa) == canon_bf(fb)
        ok &= (got == want) and (gb == want) and (got == gb)
    return ok


def bf_consistency(n):
    """P_n 全部非空子束两两做「分量式相等 ⟺ 暴力式相等」谓词一致性检验。
    返回 (ok, 子束数)。"""
    subs = [frozenset(c) for r in range(1, n + 1)
            for c in combinations(range(1, n + 1), r)]
    cs = [canon_of(s) for s in subs]
    bs = [canon_bf(s) for s in subs]
    m = len(subs)
    for i in range(m):
        for j in range(i + 1, m):
            if (cs[i] == cs[j]) != (bs[i] == bs[j]):
                return False, m
    return True, m


# ============================================================
# §11 冻结读数四元组表
# ============================================================

def frozen_readouts(r1, r2, r3, r4):
    """全部冻结读数，四元组（对象 → 计数操作 → 数值 → 约束）。"""
    e1rows = r1["rows"]
    cand_str = ", ".join(f"n={x['n']}:{x['candidates']}/{x['dp_candidates']}"
                         for x in e1rows)
    wit_str = ", ".join(f"n={x['n']}:{x['witnesses']}" for x in e1rows)
    w4 = next(x for x in e1rows if x["n"] == 4)
    w6 = next(x for x in e1rows if x["n"] == 6)
    w12 = next(x for x in e1rows if x["n"] == 12)
    p11, p13 = r3["primes"][11], r3["primes"][13]
    fmt_w = lambda w: "/".join("+".join(map(str, part))
                               for part in w["witness"])
    rows = [
        ("F1", "E1 域 n∈[2,12] 全枚举候选数",
         "递归生成全部剖分（块数≥2、每块≥2）并计数",
         f"{cand_str}（全部 == 容斥 DP g(n)−1）",
         "载荷约束（块数≥2、每块≥2）+ 枚举完备性"),
        ("F2", "E1 判据读数 vs 筛 oracle",
         "C2 同构剖分存在性判定，逐 n 对照埃氏筛",
         "11/11 零失配（合/素两分完全一致）",
         "判据实现零算术素性（筛只在 oracle 侧）"),
        ("F3", "E1 见证数（全部等大同构剖分）",
         "逐剖分规范化同构判读并计数",
         f"{wit_str}",
         "同构 ⟺ 规范化形式相等（度序列+分量多重集）"),
        ("F4", "E1 见证剖分登记（每合数一个，锚定/全枚举首见证）",
         "剖分结构有效性四查（不交/全覆盖/载荷/同构）",
         f"n=4: {fmt_w(w4)}；n=6: {fmt_w(w6)}；n=12: {fmt_w(w12)}（其余见 run）",
         "见证 = 等大同构剖分的显式构造 [L0 结构]"),
        ("F5", "E2 构造域 C1 判据读数（n∈[2,200]）",
         "连续段等分存在性判定，逐 n 对照埃氏筛",
         f"{r2['checked']}/{r2['checked']} 零失配",
         "C1↔C2 在 [2,12] 11/11 一致（连续性小域佐证）"),
        ("F6", "P_6 非连续匹配见证 {1,3,5}/{2,4,6}",
         "两份规范化形式比较 + 剖分四查",
         f"canon {r3['match_witness']['canon'][0]} 相等，剖分有效",
         "等分不要求连续；与连续见证 {1,2,3}/{4,5,6} "
         f"互不同构（{r3['dual']['continuous_canon'][0]}）——同一 P_6 的两种等大实现 [L0 结构]"),
        ("F7", "素数穷尽搜索（块数≥2 域）",
         "锚定完备搜索 exhaustive 计数",
         f"p=11：首块 {p11['first_blocks']}、回溯节点 {p11['tile_nodes']}、见证 0"
         f"（全枚举交叉 {p11['naive_candidates']} 候选 == DP、见证 0）；"
         f"p=13：首块 {p13['first_blocks']}、回溯节点 {p13['tile_nodes']}、见证 0",
         "|S| ≤ n−|S| 基数比较（非整除运算）"),
        ("F8", "E4a 负控制：去载荷（每份≥1，保留同构）",
         "锚定搜索 min_block=1，n∈[2,12] 判读",
         "全部判'合'（单边份恒互构）——判据塌缩为恒合",
         "载荷约束真实必要，非摆设"),
        ("F9", "E4b 负控制：去同构（保留每份≥2）",
         "全枚举判读（require_iso=False），n∈[2,12]",
         "n∈{2,3} 判'素'，n∈[4,12] 全判'合'——判据塌缩为 n≥4",
         "同构约束真实必要，非摆设"),
        ("F10", "规范化形式正确性",
         "P_4/P_5/P_6 全部非空子束两两谓词一致性（分量式 vs 暴力置换式）",
         "三域全部一致（15/31/63 子束）",
         "同构判据的实现根基 [L0 结构]"),
    ]
    return rows


# ============================================================
# §12 自检
# ============================================================

def verify():
    # ⓪ fixtures 先行
    orc = sieve_oracle(13)
    for n, want in FIXTURE_SIEVE.items():
        assert bool(orc[n]) == want, ("sieve fixture", n, orc[n])
    assert canon_fixtures_check(), "canon fixtures"
    for nn, want_cnt in ((4, 15), (5, 31), (6, 63)):
        okc, cnt = bf_consistency(nn)
        assert okc and cnt == want_cnt, ("bf consistency", nn, okc, cnt)
    assert associated_bell(4) - 1 == 3 and associated_bell(5) - 1 == 10, "dp fixtures"
    assert bell_numbers(12)[12] == 4213597, "Bell(12) fixture"

    # ① E1 全枚举域
    r1 = e1_full_enumeration()
    assert r1["ok"], r1["mismatches"]
    rows = {x["n"]: x for x in r1["rows"]}
    assert rows[4]["witnesses"] == 2, rows[4]["witnesses"]  # {12}/{34} 与 {13}/{24}
    assert rows[4]["witness"] == ((1, 2), (3, 4)), rows[4]["witness"]
    for n in range(2, 13):
        if rows[n]["c2_composite"]:
            assert rows[n]["witness"] is not None and rows[n]["witnesses"] > 0
        else:
            assert rows[n]["witnesses"] == 0 and rows[n]["candidates"] == rows[n]["dp_candidates"]

    # ② E2 构造域
    r2 = e2_construction_domain()
    assert r2["ok"] and r2["agree_ok"], (r2["mismatches"], r2["c1_c2_agree"])

    # ③ E3 判别结构
    r3 = e3_discriminator()
    assert r3["ok"], r3
    assert r3["primes"][11]["first_blocks"] == 385, r3["primes"][11]
    assert r3["primes"][13]["first_blocks"] == 1585, r3["primes"][13]

    # ④ E4 负控制
    r4 = e4_negative_controls()
    assert r4["ok"], r4
    return {"e1": r1, "e2": r2, "e3": r3, "e4": r4}


def selftest():
    verify()
    print("l0_nt1_prime selftest: 全部通过")
    print("  ⓪ fixtures 先行：筛 2..13 已知小值对照；规范化形式 fixtures 6 组；"
          "P_4/P_5/P_6 全子束（15/31/63）暴力置换式两两谓词一致；DP 锚 g(4)−1=3、g(5)−1=10、Bell(12)=4213597")
    print("  ① E1 全枚举域 n∈[2,12]：三重零失配（判读==oracle、候选==DP、锚定==全枚举）；n=4 见证数 2")
    print("  ② E2 构造域 n∈[2,200]：C1 vs oracle 零失配；C1↔C2 在 [2,12] 一致")
    print("  ③ E3：P_6 匹配见证 {1,3,5}/{2,4,6} 同构成立；p=11/13 穷尽搜索见证 0（首块 385/1585）")
    print("  ④ E4 负控制：去载荷→全判合；去同构→塌缩为 n≥4——两约束缺一不可")
    return True


# ============================================================
# §13 run 输出
# ============================================================

def run():
    res = verify()
    r1, r2, r3, r4 = res["e1"], res["e2"], res["e3"], res["e4"]
    print("=" * 78)
    print("[NT-T1 素数同构判据实验] 纯整数+集合/同构操作 · 确定性 · 无浮点无概率"
          " | MATH-022/023 收口")
    print("=" * 78)
    print("判据 C2：n 素 ⟺ 不存在 P_n 边集的 ≥2 份、每份 ≥2 边、各份互相同构的剖分")
    print("        （等大从同构涌现；判据实现零算术素性，埃氏筛只在 oracle 侧）")
    print("-" * 78)
    print("E1 全枚举域 n∈[2,12]（候选数/DP oracle、见证数、C2 vs 筛 vs 锚定）：")
    for x in r1["rows"]:
        print(f"  n={x['n']:<3} 候选 {x['candidates']:>7} (DP {x['dp_candidates']:>7}) "
              f"见证 {x['witnesses']:>7}  C2={'合' if x['c2_composite'] else '素'} "
              f"筛={'素' if x['oracle_prime'] else '合'} "
              f"锚定={'合' if x['anchored'] else '素'}  "
              f"[{'OK' if x['ok'] else 'FAIL'}]")
    print(f"  零失配 {sum(1 for x in r1['rows'] if x['ok'])}/11，"
          f"见证剖分四查全部有效 [OK]")
    print("-" * 78)
    print(f"E2 构造域 n∈[2,{r2['n_max']}]：C1 连续段等分 vs 筛 "
          f"{r2['checked']}/{r2['checked']} 零失配；C1↔C2 在 [2,12] "
          f"{sum(1 for a in r2['c1_c2_agree'] if a['agree'])}/11 一致 [OK]")
    print("-" * 78)
    mw = r3["match_witness"]
    print(f"E3 判别结构 [L0 结构]：")
    print(f"  P_6 非连续匹配见证 {mw['parts'][0]}/{mw['parts'][1]}："
          f"canon {mw['canon'][0]} == {mw['canon'][1]}，剖分有效 "
          f"[{'OK' if mw['iso'] and mw['partition_valid'] else 'FAIL'}]")
    print(f"  同一 P_6 连续见证 {r3['dual']['continuous_parts'][0]}/{r3['dual']['continuous_parts'][1]}"
          f"（canon {r3['dual']['continuous_canon'][0]}）——两种等大实现互不同构 "
          f"[{'OK' if r3['dual']['two_realizations_mutually_nonisomorphic'] else 'FAIL'}]")
    print(f"  P_4 匹配见证 {r3['p4']['parts'][0]}/{r3['p4']['parts'][1]} 同构成立 "
          f"[{'OK' if r3['p4']['iso'] else 'FAIL'}]")
    for p in (11, 13):
        e = r3["primes"][p]
        extra = (f"；全枚举交叉 {e['naive_candidates']} 候选==DP、见证 {e['naive_witnesses']}"
                 if "naive_candidates" in e else "")
        print(f"  素数 p={p} 穷尽搜索：首块候选 {e['first_blocks']}、"
              f"回溯节点 {e['tile_nodes']}、见证 {e['witnesses']}{extra} [OK]")
    print("-" * 78)
    print("E4 负控制（载荷约束验证）：")
    a_all = all(x["composite"] for x in r4["rows_a"])
    b_pat = [x["composite"] for x in r4["rows_b"]]
    print(f"  (a) 去载荷（每份≥1，保留同构）：n∈[2,12] 判读 "
          f"{'全合' if a_all else '非全合'} → 判据塌缩为恒合 "
          f"[{'OK' if a_all else 'FAIL'}]")
    print(f"  (b) 去同构（保留每份≥2）：n∈{{2,3}} 素 / n∈[4,12] 合 "
          f"（实测 {''.join('合' if x else '素' for x in b_pat)}）→ 塌缩为 n≥4 "
          f"[{'OK' if b_pat == [False, False] + [True] * 9 else 'FAIL'}]")
    print("-" * 78)
    rows = frozen_readouts(r1, r2, r3, r4)
    print("冻结读数（四元组：对象 → 计数操作 → 数值 → 约束）[L0 计数 / L0 结构]：")
    for fid, obj, op, val, con in rows:
        print(f"  {fid} | {obj} → {op} → {val} → 约束：{con}")
    print("-" * 78)
    print("判语：素性判定完全由'等大同构剖分存在性'这一图结构读数给出——")
    print("      E1 域 11/11、E2 域 199/199 与筛 oracle 零失配；算术整除结构")
    print("      从图同构中涌现（同构 ⟹ 等大 ⟹ b·k=n 的分解结构）。")
    print("      MATH-022/023 收口：NT-T1 ⚠→✅。")
    print(f"总判 [{'OK' if (r1['ok'] and r2['ok'] and r3['ok'] and r4['ok']) else 'FAIL'}]")
    return res


# ============================================================
# §14 CLI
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
    fns = {"1": e1_full_enumeration, "2": e2_construction_domain,
           "3": e3_discriminator, "4": e4_negative_controls}
    if which in fns:
        print(f"e{which} = {fns[which]()}")
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
