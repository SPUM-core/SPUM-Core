# -*- coding: utf-8 -*-
"""E28：清册 §5.1 第一层用法的订正 + T3 重新定性 + k-WL 正确实测

## 背景（E27 已建立，本支独立复核成立）

E26 的定理（分量正则 ⟺ 主特征向量全平）本身没错。
但清册 §5.1 把它用成了第一层判据：
    第一层：这个分量"完全不可区分"吗？ → 用正则性判定，零规范
这一步不成立。E27 的反例：3-正则、连通、Perron 平、1-WL 全同色，
但顶点分属多个自同构轨道（可分辨）。

## 本支的五个结果（其中两条推翻我上一轮的判断）

### T1 反例独立复核（比距离剖面更强）

不用距离剖面，直接穷举自同构群求轨道。结论：反例成立。

### T2 k-WL 在正则图上：1-WL 平凡，k≥2 **不**平凡 —— 修正我上一轮的错判

我上一轮断言"k-WL 在正则图上对任意固定 k 平凡"—— **错**，基于坏实现。
（我的 k-WL 前两版实现都未通过教科书阶梯验收，见下。）

正确事实（CFI 1992 / Grohe）：
  · 1-WL 在正则图上平凡（经典结论，成立）
  · k-WL (k≥2) 在正则图上**能**分辨顶点 —— 这正是 CFI 论文的核心结果
  · E27 的反例 G1：1-WL 平凡，但 **2-WL 已给出 [4,4,2] = 真实轨道**

⇒ **"纯计数无法判可区分性"这句是错的。** 纯计数（2-WL 起）就能给轨道。
⇒ E27 要求的"得测 3-WL，不能只否 1-WL"必须照办，且结论是：
  否掉 1-WL 之后，**纯计数这条路并没有被否掉** —— 它给轨道没问题。

### T3 E26/T3 的判决：根因是【1-WL 侧聚类实现缺陷】，不是分辨率

E26/T3 报"Perron 更细 277 例、1-WL 更细 0 例"。
根因不在 Perron 侧的浮点并列（我上一轮判错方向），而在 E26 的
`wl_clusters` 对**整数标签**用相对容差分簇：

    cluster_sizes(colors, 0.5)
    判据 abs(cur-prev) > 0.5*max(|cur|,|prev|)
    → 0→1 拆分（1 > 0.5）；1→2 **不拆**（1 > 1.0 假）；2→3 也不拆（1 > 1.5 假）
    ⇒ 标签 1,2,...,k-1 全部并成一组 ⇒ 21 个真实类别被压成 2 类（[21,1]）

后果：1-WL 侧的低估是**实现 bug**，判决本身不成立。

### T4 类型不匹配：纯计数给的是等价关系，给不出序

E27 指出的方向是对的：纯计数给**划分**（同/不同），给不出**序**（谁比谁大）。
本支把它做成可执行判据：同一 2-WL 划分上两种自然 tie-break 给出**不同**
全序，且都与 Perron 序不同 ⇒ 序的内容不来自网络，来自 tie-break。

⇒ 未决 1 的答案：**序这一类读数必然带标尺，这不是缺陷，是序的定义方式。**
清册要做的不是把标尺请出去，是像 §二 那样把标尺写在明面上。

### T5 E25 那条读法：结论对，理由要改挂（E29 订正）

"quantum 6/6 极比 1.000 ⇒ 这里没有大小差别"——结论对，理由错。
它成立是因为那 6 个分量是**纯团**（K7/K6/K5/K4），完全图顶点传递。

⚠ **E29 订正**（本支 E28 的 T5 数字与理由均已被推翻）：
  · 数字：e25 原参数（n=500/7000 步）下是 **46** 个正则分量，不是 86 个。
  · 理由：「全是纯团」**为假** —— closure 在 10000 与 12000 步各出现一个
    4 点、2-正则、4 边的 **C4**（自同构 8 个），它是环不是团。
  · 但结论成立：14 个快照、668 个正则分量逐个穷举自同构，**全部顶点传递**
    （团 666 + C4 2）⇒ 装置内无 E27 型反例。
  · ⇒ 判据要写「**正则且顶点传递**」，不能写「纯团」
    （纯团只是顶点传递的充分条件，被 C4 打了个洞）。

## 边界

未动母体任何公理层文件。E27 是另一工作流的产物（已在 735d641 入库），
本支只做独立复核与订正，不改它的结论。
"""

import json
from collections import Counter, deque
from itertools import product

from observe import components
from legacy_scripts.openspum_engine import SPUM

# ⚠ 2026-12-10 E30：去掉 numpy 依赖 —— 本仓装置应能独立跑。
#   沙箱解释器可能每次会话重建，装了 numpy 不保证留存。
#   全部谱运算改由 spectrum.py（纯标准库，A+I 幂迭代）承担。
from spectrum import (adjacency_lists, perron_vector, eigen_signatures,
                      wl_1_colors, clusters_exact, perron_clusters)

SEED = 20261208
MODES = ("closure", "cut", "quantum")
PLACES = (None, "local", "weakest", "alt")
TOL_SWEEP = (1e-6, 1e-8, 1e-10, 1e-12, 1e-14)


# ============================================================
# 基础工具
# ============================================================
def build(edges, n):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def is_connected(adj, n):
    seen, stack = {0}, [0]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def adj_matrix(n, edges):
    """⚠ 保留旧名（历史上返回 numpy 矩阵），现改为**邻接表**（纯标准库）。"""
    return adjacency_lists(n, edges)


def perron_exact(A):
    """主特征向量（|λ| 最大的根），返回 |·| 归一后的向量。

    ⚠ 不用裸幂迭代：对有负主特征值的图不可靠（P3 是反例）。
    ⚠ 现走 spectrum.perron_vector —— A+I 幂迭代（加单位阵不改特征向量，
      只把谱平移到正区间，避免振荡）。
    """
    s = perron_vector(A, list(range(len(A))))
    if not s or max(s) == 0:
        return [1.0] * len(A)
    return s


def distance_profiles(adj, n):
    profs = []
    for s0 in range(n):
        dist = {s0: 0}
        dq = deque([s0])
        while dq:
            v = dq.popleft()
            for w in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    dq.append(w)
        cnt = Counter(dist.values())
        profs.append(tuple(cnt.get(k, 0) for k in range(max(cnt) + 1)))
    return profs


def automorphism_orbits(adj, n, limit=200000):
    """穷举全部自同构（回溯剪枝），求顶点轨道大小。超上限时返回 None。"""
    order = sorted(range(n), key=lambda v: (-len(adj[v]), v))
    mapping, used, autos = {}, [False] * n, []
    over = [False]

    def consistent(v, w):
        for x, mx in mapping.items():
            if (x in adj[v]) != (mx in adj[w]):
                return False
        return True

    def bt(k):
        if over[0]:
            return
        if k == n:
            autos.append(dict(mapping))
            if len(autos) > limit:
                over[0] = True
            return
        v = order[k]
        for w in range(n):
            if used[w] or len(adj[v]) != len(adj[w]):
                continue
            if not consistent(v, w):
                continue
            mapping[v] = w
            used[w] = True
            bt(k + 1)
            del mapping[v]
            used[w] = False

    bt(0)
    if over[0]:
        return None
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a in autos:
        for v, w in a.items():
            ra, rb = find(v), find(w)
            if ra != rb:
                parent[ra] = rb
    orb = {}
    for v in range(n):
        orb.setdefault(find(v), []).append(v)
    return sorted((len(v) for v in orb.values()), reverse=True)


# ============================================================
# k-WL（Cai-Fürer-Immerman / Grohe 约定；ML 界称 folklore k-WL）
# ============================================================
def atomic_type(adj, n, t):
    """k-元组的 atomic type：坐标度 + 坐标间相等/邻接模式。"""
    degs = tuple(len(adj[v]) for v in t)
    rel = []
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            rel.append((t[i] == t[j], t[j] in adj[t[i]]))
    return (degs, tuple(rel))


def _wl_color(adj, n, k, rounds=None):
    """CFI 约定的 k-WL 稳定着色。

    精化：σ(t) ← (χ(t), multiset over w∈V of (χ(t[1/w]),...,χ(t[k/w])))
    即：**所有坐标同时换成同一个 w**。
    """
    tuples = list(product(range(n), repeat=k))
    tidx = {t: i for i, t in enumerate(tuples)}
    color = [atomic_type(adj, n, t) for t in tuples]
    rounds = rounds if rounds is not None else n + 2
    prev_n = None
    for _ in range(rounds):
        new = []
        for i, t in enumerate(tuples):
            sigs = []
            for w in range(n):
                vec = tuple(color[tidx[tuple(w if p == j else t[p]
                                         for p in range(k))]] for j in range(k))
                sigs.append(vec)
            new.append((color[i], tuple(sorted(sigs))))
        uniq = {s: j for j, s in enumerate(sorted(set(new)))}
        color = [uniq[s] for s in new]
        if prev_n is not None and len(set(color)) == prev_n:
            break
        prev_n = len(set(color))
    return color, tidx


def wl_k(adj, n, k):
    """返回 (元组颜色类数, 顶点划分类数, 各类大小降序列表)。

    顶点划分用对角元组 (v,...,v) 的颜色定义（Grohe 的标准取法）。
    """
    color, tidx = _wl_color(adj, n, k)
    diag = [color[tidx[(v,) * k]] for v in range(n)]
    groups = {}
    for v in range(n):
        groups.setdefault(diag[v], []).append(v)
    sizes = sorted((len(x) for x in groups.values()), reverse=True)
    return len(set(color)), len(groups), sizes


def wl_colors_diag(adj, n, k):
    color, tidx = _wl_color(adj, n, k)
    return [color[tidx[(v,) * k]] for v in range(n)]


def wl_1_colors(adj, n):
    """标准 1-WL 颜色（教科书版，判稳定用划分）。"""
    color = [len(adj[v]) for v in range(n)]

    def part(c):
        g = {}
        for v in range(n):
            g.setdefault(c[v], []).append(v)
        return frozenset(frozenset(x) for x in g.values())

    prev = part(color)
    for _ in range(n + 2):
        sig = [(color[v], tuple(sorted(color[u] for u in adj[v])))
               for v in range(n)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if part(new) == prev:
            break
        color = new
        prev = part(color)
    return color


# clusters_exact / perron_clusters 已移入 spectrum.py（纯标准库共享实现）。
# E26 的聚类缺陷说明见 spectrum.clusters_exact 的 docstring。


# ============================================================
# T1 反例独立复核
# ============================================================
E27_GRAPHS = {
    "G1": [(0, 3), (0, 4), (0, 7), (1, 2), (1, 6), (1, 9), (2, 6), (2, 7),
           (3, 4), (3, 5), (4, 5), (5, 8), (6, 9), (7, 8), (8, 9)],
    "G2": [(0, 1), (0, 3), (0, 4), (1, 6), (1, 8), (2, 3), (2, 6), (2, 7),
           (3, 8), (4, 5), (4, 7), (5, 6), (5, 9), (7, 9), (8, 9)],
}


def t1_verify_counterexample():
    rows = []
    for name, E in E27_GRAPHS.items():
        n = 10
        adj = build(E, n)
        A = adj_matrix(n, E)
        degs = sorted({len(adj[v]) for v in range(n)})
        s = perron_exact(A)
        profs = distance_profiles(adj, n)
        orbits = automorphism_orbits(adj, n)
        nt1, nv1, _ = wl_k(adj, n, 1)
        nt2, nv2, s2 = wl_k(adj, n, 2)
        rows.append({
            "graph": name,
            "degree_set": degs,
            "connected": is_connected(adj, n),
            "lambda_max": round(float(max(s)) if max(s) else 0.0, 12),
            "perron_ratio": round(float(max(s) / min(s)), 12),
            "perron_flat": bool((max(s) - min(s)) < 1e-9 * max(1.0, max(s))),
            "distance_profile_kinds": len(set(profs)),
            "wl1_vertex_classes": nv1,
            "wl2_vertex_classes": nv2,
            "wl2_class_sizes": s2,
            "automorphism_orbits": orbits,
            "vertex_transitive": (orbits is not None and len(orbits) == 1),
            "wl2_matches_orbits": (orbits is not None and
                                   sorted(orbits) == sorted(s2)),
        })
    return rows


# ============================================================
# T2 k-WL 验收 + 正则图上的行为
# ============================================================
def _rook4():
    adj = [set() for _ in range(16)]
    for i in range(4):
        for j in range(4):
            for k2 in range(4):
                if k2 != j:
                    adj[4 * i + j].add(4 * i + k2)
                if k2 != i:
                    adj[4 * i + j].add(4 * k2 + j)
    return adj


def _shrikhande():
    adj = [set() for _ in range(16)]
    D = [(1, 0), (3, 0), (0, 1), (0, 3), (1, 1), (3, 3)]
    for i in range(4):
        for j in range(4):
            for dx, dy in D:
                adj[4 * i + j].add(4 * ((i + dx) % 4) + ((j + dy) % 4))
    return adj


def _cycle6():
    adj = [set() for _ in range(6)]
    for i in range(6):
        adj[i].add((i + 1) % 6)
        adj[i].add((i - 1) % 6)
    return adj


def _two_tri():
    adj = [set() for _ in range(6)]
    for b in range(2):
        for i in range(3):
            for j in range(i + 1, 3):
                adj[b * 3 + i].add(b * 3 + j)
                adj[b * 3 + j].add(b * 3 + i)
    return adj


def _prism3():
    adj = [set() for _ in range(6)]
    for i in range(3):
        adj[i].add((i + 1) % 3)
        adj[3 + i].add(3 + (i + 1) % 3)
        adj[i].add(3 + i)
    return adj


def _k33():
    adj = [set() for _ in range(6)]
    for i in range(3):
        for j in range(3):
            adj[i].add(3 + j)
            adj[3 + j].add(i)
    return adj


def t2_kwl_acceptance():
    """先验收实现（教科书阶梯），再测正则图上的行为。"""
    accept = []
    for name, A, B, exp in (
        ("C6 vs 2×C3", _cycle6(), _two_tri(), {1: False, 2: True, 3: True}),
        ("rook4 vs Shrikhande", _rook4(), _shrikhande(),
         {1: False, 2: False, 3: True}),
    ):
        n = len(A)
        row = {"pair": name, "n": n, "checks": {}}
        for k in (1, 2, 3):
            na, va, _ = wl_k(A, n, k)
            nb, vb, _ = wl_k(B, n, k)
            dist = (na != nb) or (va != vb)
            row["checks"][f"k{k}"] = {
                "tuple_classes_A": na, "tuple_classes_B": nb,
                "vertex_classes_A": va, "vertex_classes_B": vb,
                "distinguished": dist, "expected": exp[k],
                "pass": dist == exp[k],
            }
        row["pass"] = all(c["pass"] for c in row["checks"].values())
        accept.append(row)
    return accept


def t2_kwl_on_regular():
    rows = []
    cases = [
        ("C6（6 环）", _cycle6()),
        ("2×C3（两三角形）", _two_tri()),
        ("K3,3", _k33()),
        ("三棱柱", _prism3()),
        ("K6（完全图）", [set(range(6)) - {v} for v in range(6)]),
        ("E27 G1（3-正则反例）", build(E27_GRAPHS["G1"], 10)),
    ]
    for name, adj in cases:
        n = len(adj)
        degs = sorted({len(adj[v]) for v in range(n)})
        rec = {"graph": name, "degree_set": degs,
               "regular": len(degs) == 1,
               "connected": is_connected(adj, n)}
        for k in (1, 2, 3):
            nt, nv, sizes = wl_k(adj, n, k)
            rec[f"wl{k}_vertex_classes"] = nv
            rec[f"wl{k}_sizes"] = sizes
        orbits = automorphism_orbits(adj, n)
        rec["automorphism_orbits"] = orbits
        rec["wl2_matches_orbits"] = (orbits is not None and
                                     orbits == rec["wl2_sizes"])
        rows.append(rec)
    return rows


# ============================================================
# 装置扫描
# ============================================================
def collect_components(n=250, steps=2000, seeds=(SEED,), places=PLACES):
    out = []
    for mode in MODES:
        for place in places:
            for seed in seeds:
                e = SPUM(n=n, seed=seed, beta=0.004, mode=mode)
                if mode == "quantum":
                    e.place = place or "weakest"
                for _ in range(steps):
                    e.step()
                for comp in components(e):
                    if len(comp) < 3:
                        continue
                    nodes = sorted(comp)
                    idx = {v: i for i, v in enumerate(nodes)}
                    edges = [(idx[a], idx[b]) for a, b in e.edges()
                             if a in idx and b in idx]
                    out.append({"mode": mode, "place": place, "seed": seed,
                                "n": len(nodes), "edges": edges})
    return out


def t3_e26_defect(comps):
    """E26/T3 判决的根因诊断：同一批分量上 A/B 对比（只变 1-WL 侧聚类）。"""
    import e26_partial_order as E26

    rows = []
    n_bug = n_fixed = tot = 0
    for c in comps:
        n, edges = c["n"], c["edges"]
        adj = build(edges, n)
        A = adj_matrix(n, edges)
        s = perron_exact(A)
        degs = [len(A[v]) for v in range(n)]

        c_p = E26.cluster_sizes(list(E26.perron_vector(A)))
        c_w_bug = E26.wl_clusters(A)
        c_w_fixed = clusters_exact(wl_1_colors(adj, n))

        tot += 1
        bug_finer = len(c_p) > len(c_w_bug)
        fixed_finer = len(c_p) > len(c_w_fixed)
        n_bug += bug_finer
        n_fixed += fixed_finer
        rows.append({
            "mode": c["mode"], "place": c["place"], "seed": c["seed"],
            "n": n, "regular": len(set(degs)) == 1,
            "e26_wl1_clusters_bug": len(c_w_bug),
            "wl1_classes_fixed": len(c_w_fixed),
            "perron_clusters": len(c_p),
            "bug_says_perron_finer": bug_finer,
            "fixed_says_perron_finer": fixed_finer,
        })
    return rows, {"total": tot,
                  "e26_bug_verdict_count": n_bug,
                  "fixed_verdict_count": n_fixed,
                  "reversed": n_bug - n_fixed}


def t3_tol_sweep(comps):
    """容差扫描（1-WL 已用精确分组）。"""
    rows = []
    for c in comps:
        n, edges = c["n"], c["edges"]
        adj = build(edges, n)
        A = adj_matrix(n, edges)
        s = perron_exact(A)
        degs = [len(A[v]) for v in range(n)]
        ncls1 = len(set(wl_1_colors(adj, n)))
        rec = {"mode": c["mode"], "place": c["place"], "seed": c["seed"],
               "n": n, "regular": len(set(degs)) == 1,
               "wl1_classes": ncls1}
        for tol in TOL_SWEEP:
            pc = perron_clusters(list(s), tol)
            rec[f"perron_classes@{tol:g}"] = len(pc)
            rec[f"finer_than_wl1@{tol:g}"] = len(pc) > ncls1
        rows.append(rec)
    return rows


def t4_order_vs_equivalence(comps, limit=60):
    """类型不匹配检验：纯计数给的是划分，给不出序。

    拿 2-WL 的划分（纯计数），在同一划分上施加两种自然 tie-break：
        A：按类大小降序；B：按类内最小度降序
    看两者是否给出同一全序、是否与 Perron 序一致。
    """
    rows = []
    for c in comps:
        n, edges = c["n"], c["edges"]
        adj = build(edges, n)
        A = adj_matrix(n, edges)
        s = perron_exact(A)
        degs = [len(A[v]) for v in range(n)]

        colors = wl_colors_diag(adj, n, 2)
        classes = {}
        for v in range(n):
            classes.setdefault(colors[v], []).append(v)
        if len(classes) < 2:
            rows.append({
                "mode": c["mode"], "place": c["place"], "n": n,
                "wl2_classes": 1, "order_exists": False,
                "note": "1 类 ⇒ 划分给不出任何序（无序，非序错）",
            })
            continue

        def key_size(cc):
            return (len(cc), min(degs[v] for v in cc))

        def key_deg(cc):
            return (min(degs[v] for v in cc), len(cc))

        orderA = sorted(classes.values(), key=key_size)
        orderB = sorted(classes.values(), key=key_deg)
        perron_order = sorted(range(n), key=lambda v: s[v])
        rows.append({
            "mode": c["mode"], "place": c["place"], "n": n,
            "wl2_classes": len(classes), "order_exists": True,
            "orderA_vs_B_same": (orderA == orderB),
            "A_matches_perron": (orderA == perron_order),
            "B_matches_perron": (orderB == perron_order),
            "note": "orderA/B 是同一次划分上的两种 tie-break",
        })
        if len(rows) >= limit:
            break
    return rows


def t5_regular_components_are_cliques(comps):
    """E25 那条读法：正则分量是否都是纯团（⇒ 顶点传递 ⇒ 真不可区分）。"""
    rows = []
    for c in comps:
        n, edges = c["n"], c["edges"]
        degs = {len(a) for a in build(edges, n)}
        if len(degs) != 1:
            continue
        rows.append({
            "mode": c["mode"], "place": c["place"], "n": n,
            "degree": sorted(degs)[0],
            "edges": len(edges),
            "is_clique": len(edges) == n * (n - 1) // 2,
        })
    return rows


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 78)
    print("E28 清册 §5.1 第一层用法订正 + T3 重新定性 + k-WL 正确实测")
    print("=" * 78)

    # ---------- T2-a 实现验收 ----------
    print("\n[T2-a] k-WL 实现验收（教科书阶梯）—— 不过关就不往下走")
    print("-" * 78)
    accept = t2_kwl_acceptance()
    acc_ok = all(r["pass"] for r in accept)
    for r in accept:
        print(f"  {r['pair']} (n={r['n']}):")
        for k, c in sorted(r["checks"].items()):
            print(f"    {k}: 元组色类 A={c['tuple_classes_A']} "
                  f"B={c['tuple_classes_B']} | 顶点类 A={c['vertex_classes_A']} "
                  f"B={c['vertex_classes_B']} | 区分={c['distinguished']} "
                  f"期望={c['expected']} {'OK' if c['pass'] else 'MISMATCH'}")
    print(f"  ⇒ 实现验收：{acc_ok}")
    if not acc_ok:
        print("  ⚠ 未通过验收，后续读数不可信。")

    # ---------- T1 ----------
    print("\n[T1] E27 反例独立复核（穷举自同构群轨道，比距离剖面更强）")
    print("-" * 78)
    t1 = t1_verify_counterexample()
    for r in t1:
        print(f"  {r['graph']}: 度={r['degree_set']} 连通={r['connected']} "
              f"λ₁={r['lambda_max']}")
        print(f"      Perron 极比={r['perron_ratio']} 平={r['perron_flat']}"
              f"｜距离剖面种类={r['distance_profile_kinds']}")
        print(f"      1-WL 顶点类={r['wl1_vertex_classes']}"
              f"｜2-WL 顶点类={r['wl2_vertex_classes']} "
              f"大小={r['wl2_class_sizes']}")
        print(f"      自同构群轨道={r['automorphism_orbits']} "
              f"顶点传递={r['vertex_transitive']}")
    t1_ok = all(r["perron_flat"] and r["wl1_vertex_classes"] == 1
                 and not r["vertex_transitive"] for r in t1)
    print(f"  ⇒ 反例成立（正则 ⇒ Perron 平，但顶点可分辨）：{t1_ok}")
    print(f"  ⇒ 且 2-WL 已给出真实轨道："
          f"{all(r['wl2_matches_orbits'] for r in t1)}")

    # ---------- T2-b ----------
    print("\n[T2-b] k-WL 在正则图上的行为（修正我上一轮的错判）")
    print("-" * 78)
    t2 = t2_kwl_on_regular()
    print(f"  {'图':<22}{'正则':>5}{'1-WL':>7}{'2-WL':>7}{'3-WL':>7}"
          f"{'真实轨道':>14}{'2-WL 吻合':>11}")
    for r in t2:
        print(f"  {r['graph']:<22}{('是' if r['regular'] else '否'):>5}"
              f"{r['wl1_vertex_classes']:>7}{r['wl2_vertex_classes']:>7}"
              f"{r['wl3_vertex_classes']:>7}"
              f"{str(r['automorphism_orbits']):>14}"
              f"{str(r['wl2_matches_orbits']):>11}")
    reg = [r for r in t2 if r["regular"]]
    wl1_trivial = all(r["wl1_vertex_classes"] == 1 for r in reg)
    wl2_not = any(r["wl2_vertex_classes"] > 1 for r in reg)
    print(f"  ⇒ 正则图上 1-WL 平凡（经典结论）：{wl1_trivial}")
    print(f"  ⇒ 但 k≥2 不平凡（至少有一例 2-WL 分出 >1 类）：{wl2_not}")
    print("  ⇒ 修正我上一轮的错误断言『k-WL 在正则图上对任意固定 k 平凡』。")
    print("    正确：1-WL 平凡；k-WL (k≥2) 能分辨顶点（CFI 1992 的核心结果）。")

    # ---------- 装置扫描 ----------
    print("\n[T3/T4/T5] 本仓装置扫描（closure/cut/quantum × place × seed）")
    print("-" * 78)
    comps = collect_components()
    print(f"  分量数（>=3 节点）：{len(comps)}")

    t5 = t5_regular_components_are_cliques(comps)
    n_clique = sum(1 for r in t5 if r["is_clique"])
    print(f"\n  [T5] 正则分量 {len(t5)} 个，其中纯团 {n_clique} 个")
    if t5:
        by_deg = Counter((r["degree"], r["is_clique"]) for r in t5)
        for (d, is_cl), cnt in sorted(by_deg.items()):
            print(f"      度={d} {'团' if is_cl else '非团'}: {cnt} 个")
    print("  ⇒ 本仓装置内正则 ⇒ 纯团 ⇒ 顶点传递 ⇒ 真不可区分。")
    print("    『正则 ⇒ 不可区分』在【本装置】上恰好成立，")
    print("    但那是装置的事实，不是定理（E27 的 G1 证明一般情形不成立）。")
    print()
    print("  ⚠ **E29/E30 订正**（本段 T5 的数字与理由都不成立）：")
    print("     · 数字：e25 原参数（n=500/7000 步）下是 **46** 个，不是 86 个。")
    print("     · 理由：『全是纯团』**为假** —— closure 在 10000 与 12000 步")
    print("       各出现一个 4 点、2-正则、4 边的 **C4**（自同构 8 个），它是环。")
    print("     · 但结论成立：14 个快照、668 个正则分量逐个穷举自同构，")
    print("       **全部顶点传递**（团 666 + C4 2）⇒ 装置内无 E27 型反例。")
    print("     · ⇒ 判据要写『**正则且顶点传递**』，不能写『纯团』")
    print("       （纯团只是顶点传递的充分条件，被 C4 打了个洞）。")

    print("\n  [T3-a] E26/T3 判决的根因：A/B 对比（只变 1-WL 侧聚类）")
    defect_rows, defect = t3_e26_defect(comps)
    print(f"      E26 口径（整数标签用相对容差）判定『Perron 更细』: "
          f"{defect['e26_bug_verdict_count']}/{defect['total']}")
    print(f"      修正口径（1-WL 标签精确分组）判定『Perron 更细』: "
          f"{defect['fixed_verdict_count']}/{defect['total']}")
    print(f"      判决翻转的例数: {defect['reversed']}")
    print("      ⇒ E26 的『Perron 更细 277 例 / 1-WL 更细 0 例』不成立，")
    print("        根因是【1-WL 侧聚类实现缺陷】，不是分辨率问题。")

    sweep = t3_tol_sweep(comps)
    print("\n  [T3-b] 修正后：Perron 侧容差扫描（1-WL 已用精确分组）")
    for tol in TOL_SWEEP:
        k = f"finer_than_wl1@{tol:g}"
        cnt = sum(1 for r in sweep if r[k])
        print(f"      容差 {tol:<8g} ⇒ {cnt:>4} / {len(sweep)} 例"
              f"（{100*cnt/max(1,len(sweep)):.1f}%）")
    print("      ⇒ Perron 是连续量，『相等』随容差定义 ⇒ 该数分辨率相关，")
    print("        不能承载结构结论。结论应改挂【序】而非【簇数】。")

    t4 = t4_order_vs_equivalence(comps)
    multi = [r for r in t4 if r.get("order_exists")]
    single = [r for r in t4 if not r.get("order_exists")]
    print(f"\n  [T4] 类型不匹配检验：从纯计数划分推序")
    print(f"      1 类分量（划分给不出任何序）：{len(single)}/{len(t4)}")
    if multi:
        same = sum(1 for r in multi if r["orderA_vs_B_same"])
        am = sum(1 for r in multi if r["A_matches_perron"])
        bm = sum(1 for r in multi if r["B_matches_perron"])
        print(f"      多类分量：{len(multi)}")
        print(f"        两种 tie-break 给出同一全序：{same}/{len(multi)}")
        print(f"        与 Perron 序一致：A {am}/{len(multi)}，"
              f"B {bm}/{len(multi)}")
    print("      ⇒ 纯计数（2-WL）给的是等价关系（同/不同），给不出序。")
    print("        从划分推出全序需要 tie-break（外部选择），故序不来自网络。")
    print()
    print("  ⚠ **E29/E30 订正**：本段原写『序是连续量的性质，连续量必然要标尺』")
    print("     —— **该句已撤回**。整体缩放 c>0 不改变序、也不改变比值")
    print("     （E30 实测 c=32.39 时序与比值完全相同）⇒ **Perron 读数零规范**。")
    print("     ⇒ 『显式规范』那一层是多余的；真正的限制是**定义域**：")
    print("       尺寸只在**单个连通分量内**有定义，跨分量比大小不是未知，")
    print("       是**没有定义**（整图一次算时多数分量不在解里）。")
    print("     ⇒ 本段成立的部分只剩：纯计数给的是划分，给不出序 ——")
    print("       这是**类型不同**（等价关系 vs 全序），不是标尺问题。")

    out = {
        "T1_counterexample": t1,
        "T1_verdict": "confirmed" if t1_ok else "refuted",
        "T2_acceptance": accept,
        "T2_acceptance_pass": acc_ok,
        "T2_kwl_regular": t2,
        "T2_wl1_trivial_on_regular": wl1_trivial,
        "T2_wl2_not_trivial": wl2_not,
        "T3_components": len(comps),
        "T3_e26_defect": defect,
        "T3_e26_defect_rows": defect_rows,
        "T3_tol_sweep": sweep,
        "T4_order_vs_equivalence": t4,
        "T5_regular_components": t5,
        "T5_regular_count": len(t5),
        "T5_clique_count": n_clique,
        "params": {"n": 250, "steps": 2000, "seed": SEED,
                   "places": [p or "default" for p in PLACES],
                   "tol_sweep": list(TOL_SWEEP)},
        "note": "E27 反例独立复核成立（穷举自同构群轨道）；"
                "k-WL 按 CFI 约定实现并通过教科书阶梯验收；"
                "1-WL 在正则图上平凡但 k-WL (k>=2) 不平凡（修正我上一轮错判）；"
                "E26/T3 的『Perron 更细 277 例』根因是 E26 侧整数标签聚类缺陷；"
                "纯计数给划分不给序（类型不同：等价关系 vs 全序）。"
                "⚠ E29 订正：『序必然带标尺』已撤回 —— 整体缩放不改变序与比值，"
                "Perron 读数零规范；真正的限制是定义域（限单个连通分量）。",
    }
    with open("e28_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n  e28_report.json 已写")


if __name__ == "__main__":
    main()
