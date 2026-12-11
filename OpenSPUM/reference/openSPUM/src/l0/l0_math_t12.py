# -*- coding: utf-8 -*-
"""l0_math_t12.py — MATH-T1/T2 形式化验证件：组合推导链 A1–A5（v1.1 · 2026-10-21）。

理论语义（先读条件域，再谈数字）
==============================
MATH-T1 形式化（`数学/spum-数学定理.md` §P1）：
    c(V⁺) = 1（局域：两端度数更新，一步）。
    c(V⁻)(e) = 1 + k(e)。k(e) = 删 e 后按悬挂边规则的**因果级联长度**：
    节点度数降至 1 ⟹ 其剩余边续删（该节点随之降至 0，按零度公理消失）；
    "降至"取因果读法——只有被本级联内的删除从 2 打到 1 的节点才入场，
    预存 deg=1 的边缘残留属下一帧处理起点，不入场。
    引理 1：k(e) ≥ 0 ⟹ c(V⁻) ≥ 1 = c(V⁺)（无条件）。
    引理 2：k(e) > 0 ⟺ e 至少一端原 deg = 2（无条件，因果读法）。
    定理：π₂>0 图族 ⟨c(V⁻)⟩ = 1+⟨k⟩ > 1；π₂=0 域 ⟨c(V⁻)⟩ = 1（T1 沉默域）。
    T1 = π₂>0 域上的趋势律，非无条件恒等式。

MATH-T2 形式化（同文件 §P2）：
    S = E_c/E（E_c = 非桥边数 = 参与至少一个闭合环的边数）。
    V⁺ 增长步（一帧新增 n 条边）：x ≡ E_c′ − E_c = x_new + x_old
    （x_new = 新边闭环数；x_old = 旧桥升环数——新边连 u,v 时 u–v 间旧桥边
    全部升环；加边不毁环 ⟹ E_c 单调不减 ⟹ x ≥ 0）。
    恒等式：S′ = (E_c+x)/(E+n)；S′ < S ⟺ x/n < S（整数交叉：E·x < E_c·n）。
    树扩展（叶挂 x=0）⟹ S 严格降——T2 成立域 = 桥主导增长；
    纯环闭合（x=n）⟹ S 升——反控制，方向律由增长混合决定，非无条件；
    环核 E_c⁰ + ≤m 条桥式延伸 ⟹ S_j = E_c⁰/(E_c⁰+j) ≥ E_c⁰/(E_c⁰+m) > 0。

实验规格 A1–A5
==============
A1 图族逐边全枚举（P_2/P_3/P_4、C_3/C_4、环+链、二叉树、双环桥接、K_4、
   三棱柱、星 K₁,₃；n≤8）：k(e) ≥ 0 恒成立；k(e)>0 ⟺ 端点 deg=2（引理 2
   逐例双向）；级联确定性双读（栈式/队式两种处理序零分歧）；k 值
   fixtures 先行冻结。
A2 条件域边界实测：π₂>0 图族 ⟨c(V⁻)⟩>1 逐图成立；π₂=0 图（K_4/三棱柱/
   星 K₁,₃/P_2）⟨c(V⁻)⟩=1 精确；路径选择条件
   |E_link|·1 < |E_remove|·(1+⟨k⟩) 逐图登记（K_4 域 T1 沉默）。
A3 S 更新恒等式：增长序列逐步验证 S′<S ⟺ x/n<S（分数比较与整数交叉
   双验；含 x=0、x=n 两极端、x_old>0 混合步、x/n=S 等式步）；x_old>0 步
   实测 x_new 版读数失准——形式化增量登记（正文"新增 x 条闭新环"对应
   x_old=0 特例）。
A4 环核+桥式延伸序列：S 逐步严格降、E_c 恒定、S_j = E_c⁰/(E_c⁰+j) 逐步
   精确、S ≥ E_c⁰/(E_c⁰+m) 下界成立（终步取等）。
A5 反控制：纯环闭合序列（x/n=1>S）S 单调升——T2 方向律由增长混合决定。

全部数值 = 精确分数/整数（Fraction + 交叉相乘），无浮点比较、无随机源、
无概率本体化——级联与闭环判定全部是确定性枚举。

用法
----
  python l0_math_t12.py selftest=1
  python l0_math_t12.py run=1
  python l0_math_t12.py a=1 .. a=5
"""

import sys
from fractions import Fraction

# ============================================================
# §0 图基元（简单图：边 = 规范化二元组 (u,v)，u < v）
# ============================================================

def norm_edge(a, b):
    return (a, b) if a < b else (b, a)


def deg(E, v):
    """节点度数：关联边计数。"""
    return sum(1 for e in E if v in e)


def nodes_of(E):
    vs = set()
    for a, b in E:
        vs.add(a)
        vs.add(b)
    return vs


def cascade_length(E, e, order="stack"):
    """k(e)：删 e 后按悬挂边规则的因果级联长度（被续删的边数）。

    规则（帧语言）：节点度数降至 1 ⟹ 其剩余边为悬挂边，续删（该节点降至
    0，按零度公理消失）；降至 0 不入场。"降至"取因果读法——只有被本级联内
    的删除从 2 打到 1 的节点才入场；预存 deg=1 的边缘残留不是 e 的级联
    触发者，属下一帧处理起点。
    确定性：级联闭包由规则唯一强制（每步删哪条边被"哪个节点处于度 1"唯一
    确定），与处理顺序无关——A1 以栈式/队式双读零分歧锁定。
    """
    u, v = e
    E = set(E)
    if e not in E:
        raise ValueError("edge not in graph: %r" % (e,))
    E.discard(e)
    k = 0
    # 入场条件：删除后度数恰为 1（即原度数 2——引理 2 的触发条件）
    queue = [w for w in (u, v) if deg(E, w) == 1]
    while queue:
        w = queue.pop() if order == "stack" else queue.pop(0)
        if deg(E, w) != 1:
            continue  # 重复入队 / 已被其他支路波及——防护
        f = next(f for f in E if w in f)  # 度 1 ⟹ 恰一条关联边
        E.discard(f)
        k += 1
        x = f[0] if f[1] == w else f[1]
        d = deg(E, x)
        if d == 1:
            queue.append(x)
        # d == 0：节点消失（零度公理），该支路级联终止
    return k


def is_bridge(E, e):
    """e 是桥 ⟺ 删 e 后两端不连通（暴力 DFS，小图枚举域）。"""
    u, v = e
    E2 = E - {e}
    seen = {u}
    stack = [u]
    while stack:
        w = stack.pop()
        for f in E2:
            if w in f:
                x = f[0] if f[1] == w else f[1]
                if x not in seen:
                    seen.add(x)
                    stack.append(x)
    return v not in seen


def cyclic_edges(E):
    """闭环边集 = 非桥边集（参与至少一个闭合环的边）。"""
    return frozenset(e for e in E if not is_bridge(E, e))


def ec_count(E):
    return len(cyclic_edges(E))


def growth_step(E, new_edges):
    """V⁺ 增长步精确读数（x 按闭环边计数增量定义）。

    x = E_c′ − E_c = x_new + x_old：
      x_new = 新边中在 G′ 参与闭环的条数；
      x_old = 因新边闭环而被带上环的旧桥边条数。
    加边不毁环 ⟹ E_c′ ≥ E_c ⟹ x ≥ 0。
    """
    E = frozenset(E)
    new_edges = frozenset(norm_edge(*e) for e in new_edges)
    if new_edges & E:
        raise ValueError("new edges overlap existing graph")
    Ec0 = ec_count(E)
    Ep = E | new_edges
    cyc_p = cyclic_edges(Ep)
    Ec1 = len(cyc_p)
    x = Ec1 - Ec0
    x_new = sum(1 for e in new_edges if e in cyc_p)
    return {"E": len(E), "E_c": Ec0, "S": Fraction(Ec0, len(E)),
            "n": len(new_edges), "x": x, "x_new": x_new, "x_old": x - x_new,
            "E_p": len(Ep), "E_c_p": Ec1, "S_p": Fraction(Ec1, len(Ep))}


# ============================================================
# §1 图族（n ≤ 8）
# ============================================================

def path_graph(n):
    return frozenset(norm_edge(i, i + 1) for i in range(1, n))


def cycle_graph(n):
    return frozenset([norm_edge(i, i + 1) for i in range(1, n)]
                     + [norm_edge(n, 1)])


def lollipop():
    """环+链：三角形 {1,2,3} + 链 3-4-5。"""
    return frozenset([(1, 2), (1, 3), (2, 3), (3, 4), (4, 5)])


def binary_tree():
    """完全二叉树 7 节点：1 根；2,3 为子；4,5 挂 2；6,7 挂 3。"""
    return frozenset([(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7)])


def double_bridge():
    """双环桥接：三角形 {1,2,3}、{4,5,6} + 桥 (3,4)。"""
    return frozenset([(1, 2), (1, 3), (2, 3), (3, 4),
                      (4, 5), (4, 6), (5, 6)])


def k4():
    return frozenset(norm_edge(a, b) for a in range(1, 5)
                     for b in range(a + 1, 5))


def prism():
    """三棱柱：三角形 {1,2,3}、{4,5,6} + 匹配 (1,4),(2,5),(3,6)——3 度正则。"""
    return frozenset([(1, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 6),
                      (1, 4), (2, 5), (3, 6)])


def star13():
    """星 K_{1,3}：中心 1，叶 2,3,4——π₂=0 且含预存 deg=1 的边界图。"""
    return frozenset([(1, 2), (1, 3), (1, 4)])


GRAPH_FAMILY = [
    ("P_2", path_graph(2)), ("P_3", path_graph(3)), ("P_4", path_graph(4)),
    ("C_3", cycle_graph(3)), ("C_4", cycle_graph(4)),
    ("环+链", lollipop()), ("二叉树", binary_tree()),
    ("双环桥接", double_bridge()),
    ("K_4", k4()), ("三棱柱", prism()), ("星K1-3", star13()),
]


def pi2(E):
    """deg-2 节点占比 π₂ = |{v : deg(v)=2}| / |V|（精确分数）。"""
    V = nodes_of(E)
    return Fraction(sum(1 for v in V if deg(E, v) == 2), len(V))


# ============================================================
# §2 fixtures 先行（k 值 / ⟨c(V⁻)⟩ / π₂ 逐图冻结）
# ============================================================

K_FIXTURES = {
    "P_2": {(1, 2): 0},
    "P_3": {(1, 2): 1, (2, 3): 1},
    "P_4": {(1, 2): 2, (2, 3): 2, (3, 4): 2},
    "C_3": {(1, 2): 2, (1, 3): 2, (2, 3): 2},
    "C_4": {(1, 2): 3, (2, 3): 3, (3, 4): 3, (1, 4): 3},
    "环+链": {(1, 2): 4, (1, 3): 4, (2, 3): 4, (3, 4): 1, (4, 5): 1},
    "二叉树": {(1, 2): 1, (1, 3): 1, (2, 4): 0, (2, 5): 0,
              (3, 6): 0, (3, 7): 0},
    "双环桥接": {(1, 2): 3, (1, 3): 3, (2, 3): 3, (3, 4): 0,
               (4, 5): 3, (4, 6): 3, (5, 6): 3},
    "K_4": {e: 0 for e in k4()},
    "三棱柱": {e: 0 for e in prism()},
    "星K1-3": {e: 0 for e in star13()},
}

CMEAN_FIXTURES = {
    "P_2": Fraction(1), "P_3": Fraction(2), "P_4": Fraction(3),
    "C_3": Fraction(3), "C_4": Fraction(4),
    "环+链": Fraction(19, 5), "二叉树": Fraction(4, 3),
    "双环桥接": Fraction(25, 7),
    "K_4": Fraction(1), "三棱柱": Fraction(1), "星K1-3": Fraction(1),
}

PI2_FIXTURES = {
    "P_2": Fraction(0), "P_3": Fraction(1, 3), "P_4": Fraction(1, 2),
    "C_3": Fraction(1), "C_4": Fraction(1),
    "环+链": Fraction(3, 5), "二叉树": Fraction(1, 7),
    "双环桥接": Fraction(2, 3),
    "K_4": Fraction(0), "三棱柱": Fraction(0), "星K1-3": Fraction(0),
}


def fixtures_check():
    """fixtures 自身一致性：边集键与图族边集逐一对应。"""
    for name, E in GRAPH_FAMILY:
        if name not in K_FIXTURES:
            return False
        if set(K_FIXTURES[name]) != set(E):
            return False
        if name not in CMEAN_FIXTURES or name not in PI2_FIXTURES:
            return False
    return True


# ============================================================
# §3 A1：引理 1/2 逐边全枚举 + 级联确定性双读
# ============================================================

def a1_lemma_enumeration():
    rows = []
    ok = True
    for name, E in GRAPH_FAMILY:
        ks = {}
        nonneg_ok = True
        lemma2_ok = True
        det_ok = True
        for e in sorted(E):
            k = cascade_length(E, e, order="stack")
            kq = cascade_length(E, e, order="queue")
            det_ok &= (k == kq)
            nonneg_ok &= (k >= 0)
            trig = any(deg(E, w) == 2 for w in e)
            lemma2_ok &= ((k > 0) == trig)
            ks[e] = k
        fx = K_FIXTURES[name]
        fixture_ok = all(fx[e] == ks[e] for e in E)
        row_ok = nonneg_ok and lemma2_ok and det_ok and fixture_ok
        ok &= row_ok
        rows.append({"name": name, "n_edges": len(E), "ks": ks,
                     "k_pos": sum(1 for k in ks.values() if k > 0),
                     "nonneg": nonneg_ok, "lemma2": lemma2_ok,
                     "determinism": det_ok, "fixture": fixture_ok,
                     "ok": row_ok})
    return {"rows": rows, "ok": ok}


# ============================================================
# §4 A2：条件域边界（π₂>0 ⟺ ⟨c(V⁻)⟩>1）+ 路径选择登记
# ============================================================

def a2_conditional_domain():
    rows = []
    ok = True
    for name, E in GRAPH_FAMILY:
        p2 = pi2(E)
        ks = [cascade_length(E, e) for e in sorted(E)]
        cmean = 1 + Fraction(sum(ks), len(E))  # ⟨c(V⁻)⟩ = 1 + ⟨k⟩
        # 路径选择登记：等计数比较（|E_link| = |E_remove| = 3）
        # A 优 ⟺ 3·1 < 3·(1+⟨k⟩) ⟺ ⟨c(V⁻)⟩ > 1 ⟺ π₂ > 0
        link_eq = 3
        path_a = link_eq * 1 < link_eq * cmean
        fixture_ok = (cmean == CMEAN_FIXTURES[name]) and (p2 == PI2_FIXTURES[name])
        bicond = ((p2 > 0) == (cmean > 1))
        row_ok = fixture_ok and bicond
        ok &= row_ok
        rows.append({"name": name, "pi2": p2, "cmean": cmean,
                     "k_sum": sum(ks), "path_a": path_a,
                     "t1_silent": not path_a,  # T1 沉默域（等计数下 A 不被保证）
                     "fixture": fixture_ok, "bicond": bicond, "ok": row_ok})
    return {"rows": rows, "ok": ok}


# ============================================================
# §5 A3：S 更新恒等式（含 x=0 / x=n / x_old>0 / 等式步）
# ============================================================

def a3_s_identity():
    # —— 序列 1：C_4+叶基座（S=4/5）→ 叶挂（降）→ 环域弦（升，x=n）→ 混合步（x_old>0）
    base = frozenset([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)])
    assert ec_count(base) == 4 and len(base) == 5, "base S=4/5"
    cur = set(base)
    plan1 = [([(5, 6)], "叶挂x=0"), ([(2, 4)], "环域弦x=n"),
             ([(3, 6)], "混合步x_old>0")]
    seq1 = []
    for new_edges, tag in plan1:
        st = growth_step(cur, new_edges)
        lhs = st["S_p"] < st["S"]                                  # 分数比较
        rhs = Fraction(st["x"], st["n"]) < st["S"]
        cross = st["E"] * st["x"] < st["E_c"] * st["n"]            # 整数交叉
        bicond = (lhs == rhs) and (lhs == cross)
        naive = Fraction(st["E_c"] + st["x_new"], st["E"] + st["n"])  # x_new 版对照
        st["tag"] = tag
        st["bicond"] = bicond
        st["naive_Sp"] = naive
        st["naive_mismatch"] = naive != st["S_p"]
        seq1.append(st)
        cur |= {norm_edge(*e) for e in new_edges}
    a_ok = (seq1[0]["x"] == 0 and seq1[0]["S_p"] < seq1[0]["S"]
            and seq1[1]["x"] == seq1[1]["n"] and seq1[1]["S_p"] > seq1[1]["S"]
            and seq1[2]["x_old"] > 0 and seq1[2]["naive_mismatch"]
            and all(s["bicond"] for s in seq1))
    # —— 序列 2：等式步（x/n = S ⟹ S′ = S）
    # 基座 C_4 + 叶(1,5) + 叶(2,6)：E=6, E_c=4, S=2/3
    base2 = frozenset([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5), (2, 6)])
    assert ec_count(base2) == 4 and len(base2) == 6, "base2 S=2/3"
    st2 = growth_step(base2, [(2, 4), (1, 3), (6, 7)])
    eq_ok = (st2["x"] == 2 and st2["n"] == 3
             and Fraction(st2["x"], st2["n"]) == st2["S"]
             and st2["S_p"] == st2["S"])
    return {"seq1": seq1, "seq2": st2, "ok": a_ok and eq_ok}


# ============================================================
# §6 A4：环核 + 桥式延伸（S 严格降 / E_c 恒定 / S_min 下界）
# ============================================================

def a4_core_bridge_bound():
    out = []
    ok = True
    for core_name, core, m in (("C_3核", cycle_graph(3), 6),
                               ("C_4核", cycle_graph(4), 4)):
        Ec0 = ec_count(core)
        assert Ec0 == len(core), "纯环核：全部边闭环"
        E = set(core)
        next_node = max(nodes_of(core)) + 1
        steps = []
        for j in range(1, m + 1):
            w = next_node
            next_node += 1
            st = growth_step(E, [(1, w)])  # 叶挂：新节点挂定节点 1
            S_exp = Fraction(Ec0, Ec0 + j)          # 闭式读数
            bound = Fraction(Ec0, Ec0 + m)          # S_min 下界
            checks = {
                "x0": st["x"] == 0 and st["x_new"] == 0 and st["x_old"] == 0,
                "strict_drop": st["S_p"] < st["S"],
                "exact": st["S_p"] == S_exp,
                "Ec_const": st["E_c_p"] == Ec0,
                "bound": st["S_p"] >= bound,
            }
            step_ok = all(checks.values())
            ok &= step_ok
            steps.append({"j": j, "S": st["S_p"], "S_exp": S_exp,
                          "bound": bound, "checks": checks, "ok": step_ok})
            E |= {norm_edge(1, w)}
        out.append({"core": core_name, "Ec0": Ec0, "m": m,
                    "S_min": Fraction(Ec0, Ec0 + m), "steps": steps,
                    "ok": all(s["ok"] for s in steps)})
    return {"cores": out, "ok": all(c["ok"] for c in out)}


# ============================================================
# §7 A5：反控制——纯环闭合（x/n=1>S）S 单调升
# ============================================================

def a5_anti_control():
    # 基座 C_4 + 叶：S = 4/5 < 1；弦加在环域内（x_old=0，x=n）
    E = frozenset([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)])
    assert ec_count(E) == 4 and len(E) == 5, "base S=4/5"
    cur = set(E)
    chords = [(2, 4), (1, 3)]
    steps = []
    ok = True
    for ce in chords:
        st = growth_step(cur, [ce])
        pure = (st["x"] == st["n"]) and (st["x_old"] == 0)      # 纯环闭合前提
        up = st["S_p"] > st["S"]
        bicond = up == (Fraction(st["x"], st["n"]) > st["S"])
        cross = st["E"] * st["x"] > st["E_c"] * st["n"]          # 整数交叉
        step_ok = pure and up and bicond and cross
        ok &= step_ok
        steps.append({"edge": norm_edge(*ce), "S": st["S"], "S_p": st["S_p"],
                      "x": st["x"], "n": st["n"], "ok": step_ok})
        cur |= {norm_edge(*ce)}
    rising = all(steps[i]["S_p"] < steps[i + 1]["S_p"]
                 for i in range(len(steps) - 1))
    return {"steps": steps, "rising": rising,
            "ok": ok and rising and len(steps) >= 2}


# ============================================================
# §8 冻结读数四元组表
# ============================================================

def frozen_readouts(r1, r2, r3, r4, r5):
    tot_edges = sum(r["n_edges"] for r in r1["rows"])
    kpos = ", ".join(f"{r['name']}:{r['k_pos']}/{r['n_edges']}"
                     for r in r1["rows"])
    s1 = r3["seq1"]
    s2 = r3["seq2"]
    c3core = r4["cores"][0]
    c4core = r4["cores"][1]
    fmt_seq = lambda st: f"{st['S']}→{st['S_p']}"
    rows = [
        ("F1", "引理 P1.2：k(e) ≥ 0（c(V⁻) ≥ c(V⁺) 无条件）",
         "图族 11 张图全边逐条级联计数并查非负",
         f"{tot_edges}/{tot_edges} 边零违例",
         "计数非负——级联长度是续删边数 [L0 计数]"),
        ("F2", "引理 P1.3：k(e)>0 ⟺ 端点 deg=2（双向逐例）",
         "逐边 (k>0) 与 (端点 deg=2) 谓词比对",
         f"全图族零失配（k>0 边数 {kpos}）",
         "因果读法：预存 deg=1 边缘残留不入场（二叉树叶挂边 k=0 逐例锁定）[L0 结构]"),
        ("F3", "级联确定性",
         "栈式/队式两种处理序独立计数比对",
         "全边零分歧",
         "级联闭包由规则唯一强制，与处理顺序无关 [L0 计数]"),
        ("F4", "定理 P1.4：π₂>0 域 ⟨c(V⁻)⟩ = 1+⟨k⟩ > 1",
         "逐图枚举平均 + fixtures 冻结值比对",
         "; ".join(f"{r['name']} π₂={r['pi2']} ⟨c⟩={r['cmean']}"
                   for r in r2["rows"] if r["pi2"] > 0),
         "⟨c(V⁻)⟩>1 ⟺ π₂>0 双向逐图成立 [L0 计数]"),
        ("F5", "π₂=0 边界（T1 沉默域）",
         "四边界图 ⟨c(V⁻)⟩ 精确读数",
         "; ".join(f"{r['name']} ⟨c⟩={r['cmean']}"
                   for r in r2["rows"] if r["pi2"] == 0)
         + "——全部精确 = 1",
         "等计数下 T1 不保证路径 A 优——趋势律非无条件恒等式 [L0 计数]"),
        ("F6", "恒等式 P2.2：S′<S ⟺ x/n<S",
         "增长序列逐步分数比较 + 整数交叉（E·x vs E_c·n）双验",
         "序列1三步 + 序列2等式步全部同判"
         f"（叶挂 {fmt_seq(s1[0])}；环域弦 {fmt_seq(s1[1])}；"
         f"混合步 {fmt_seq(s1[2])}；等式步 {s2['S']}→{s2['S_p']}）",
         "含 x=0、x=n 两极端与 x/n=S 等式步 [L0 计数]"),
        ("F7", "形式化增量：x_old 项显式化",
         "混合步 (3,6)：x_new 版对照读数 vs 增量版精确读数",
         f"x_new={s1[2]['x_new']}、x_old={s1[2]['x_old']}；"
         f"x_new 版 {s1[2]['naive_Sp']} ≠ 实际 {s1[2]['S_p']}",
         "正文'新增 x 条闭新环'对应 x_old=0 特例——旧桥升环项不可省 [L0 结构]"),
        ("F8", "命题 P2.4：环核+桥式延伸 S_min 下界",
         "叶挂序列逐步闭式读数 + 下界比对",
         f"C_3核 m=6：S_min={c3core['S_min']}（终步取等）；"
         f"C_4核 m=4：S_min={c4core['S_min']}（终步取等）",
         "S_j = E_c⁰/(E_c⁰+j) 逐步精确；E_c 恒定（核不被稀释）[L0 计数]"),
        ("F9", "反控制：纯环闭合 S 单调升",
         "环域内弦加序列（x/n=1）逐步方向判读",
         "S: " + " → ".join(str(st["S_p"]) for st in r5["steps"])
         + f"（基座 {r5['steps'][0]['S']}）——单调升",
         "T2 方向律由增长混合决定，非 C 的无条件函数 [L0 计数]"),
    ]
    return rows


# ============================================================
# §9 汇总验证
# ============================================================

def verify():
    assert fixtures_check(), "fixtures 边集对应"
    r1 = a1_lemma_enumeration()
    assert r1["ok"], [r["name"] for r in r1["rows"] if not r["ok"]]
    r2 = a2_conditional_domain()
    assert r2["ok"], [r["name"] for r in r2["rows"] if not r["ok"]]
    r3 = a3_s_identity()
    assert r3["ok"], r3
    r4 = a4_core_bridge_bound()
    assert r4["ok"], r4
    r5 = a5_anti_control()
    assert r5["ok"], r5
    return {"a1": r1, "a2": r2, "a3": r3, "a4": r4, "a5": r5}


def selftest():
    res = verify()
    r1, r2, r3, r4, r5 = res["a1"], res["a2"], res["a3"], res["a4"], res["a5"]
    tot = sum(r["n_edges"] for r in r1["rows"])
    print("l0_math_t12 selftest: 全部通过")
    print("  ⓪ fixtures 先行：11 图 k 值/⟨c(V⁻)⟩/π₂ 冻结表与图族边集逐一对应")
    print(f"  ① A1 引理枚举：{tot} 边 k≥0 零违例；k>0 ⟺ 端点 deg=2 逐例零失配；"
          "栈式/队式级联双读零分歧")
    print("  ② A2 条件域：π₂>0 图族 ⟨c(V⁻)⟩>1 逐图成立；π₂=0 四边界图"
          "（K_4/三棱柱/星/P_2）⟨c(V⁻)⟩=1 精确；路径选择登记在场")
    print("  ③ A3 恒等式：S′<S ⟺ x/n<S 分数+整数交叉双验（x=0、x=n、"
          f"x_old>0 混合步、等式步 x/n={r3['seq2']['x']}/{r3['seq2']['n']}）")
    print("  ④ A4 桥式延伸：S 严格降 + 闭式精确 + 下界终步取等（C_3核 m=6、C_4核 m=4）")
    print("  ⑤ A5 反控制：纯环闭合 x/n=1 时 S 单调升——方向律由增长混合决定")
    return True


# ============================================================
# §10 run 输出
# ============================================================

def run():
    res = verify()
    r1, r2, r3, r4, r5 = res["a1"], res["a2"], res["a3"], res["a4"], res["a5"]
    print("=" * 78)
    print("[MATH-T1/T2 形式化验证] 纯整数+枚举 · 确定性 · 无浮点无概率"
          " | v1.1 组合推导链")
    print("=" * 78)
    print("T1：c(V⁺)=1；c(V⁻)(e)=1+k(e)——k(e) 为因果级联长度（度降至 1 则续删）")
    print("    引理 1：k≥0 无条件；引理 2：k>0 ⟺ 端点 deg=2；定理：π₂>0 域"
          " ⟨c(V⁻)⟩>1（趋势律，非无条件恒等式）")
    print("T2：S=E_c/E；S′=(E_c+x)/(E+n)；S′<S ⟺ x/n<S——方向律由增长混合决定")
    print("-" * 78)
    print("A1 图族逐边全枚举（k 值 / k>0 边数 / 引理 2 / 确定性 / fixtures）：")
    for x in r1["rows"]:
        ks_str = ",".join(f"{e}:{x['ks'][e]}" for e in sorted(x["ks"]))
        print(f"  {x['name']:<6} 边数 {x['n_edges']}  k>0 {x['k_pos']:>2}  "
              f"[{'OK' if x['ok'] else 'FAIL'}]  k(e)：{ks_str}")
    tot = sum(x["n_edges"] for x in r1["rows"])
    print(f"  合计 {tot} 边：k≥0 零违例 / 引理 2 零失配 / 双序零分歧 [OK]")
    print("-" * 78)
    print("A2 条件域边界（π₂ / ⟨c(V⁻)⟩ / 路径选择登记 |E_link|=|E_remove|=3）：")
    for x in r2["rows"]:
        tag = ("π₂>0 域：A 优" if x["path_a"]
               else "π₂=0 域：T1 沉默（A 不被保证）")
        print(f"  {x['name']:<6} π₂={str(x['pi2']):<6} ⟨c(V⁻)⟩={str(x['cmean']):<8} "
              f"{tag}  [{'OK' if x['ok'] else 'FAIL'}]")
    print("-" * 78)
    print("A3 S 更新恒等式（S′<S ⟺ x/n<S，分数 + 整数交叉双验）：")
    print(f"  基座 C_4+叶：S={r3['seq1'][0]['S']}")
    for st in r3["seq1"]:
        print(f"  [{st['tag']}] n={st['n']} x={st['x']}（x_new={st['x_new']}, "
              f"x_old={st['x_old']}） S: {st['S']}→{st['S_p']}  "
              f"恒等式 {'OK' if st['bicond'] else 'FAIL'}"
              + (f"（x_new 版对照 {st['naive_Sp']} ≠ 实际——旧桥升环项不可省）"
                 if st["naive_mismatch"] else ""))
    st2 = r3["seq2"]
    print(f"  [等式步] n={st2['n']} x={st2['x']}  x/n={Fraction(st2['x'], st2['n'])}"
          f" = S={st2['S']} ⟹ S′={st2['S_p']} = S  OK")
    print("-" * 78)
    print("A4 环核+桥式延伸（S_j = E_c⁰/(E_c⁰+j)，下界终步取等）：")
    for c in r4["cores"]:
        svals = [Fraction(c["Ec0"], c["Ec0"])] + [s["S"] for s in c["steps"]]
        print(f"  {c['core']} E_c⁰={c['Ec0']} m={c['m']}：S: "
              + " → ".join(str(s) for s in svals)
              + f"  下界 S_min={c['S_min']}  [{'OK' if c['ok'] else 'FAIL'}]")
    print("-" * 78)
    print("A5 反控制（纯环闭合 x/n=1 > S）：")
    base_s = r5["steps"][0]["S"]
    print("  S: " + " → ".join([str(base_s)] + [str(st["S_p"]) for st in r5["steps"]])
          + "——单调升；每步 x=n、x_old=0  ["
          + ("OK" if r5["ok"] else "FAIL") + "]")
    print("-" * 78)
    rows = frozen_readouts(r1, r2, r3, r4, r5)
    print("冻结读数（四元组：对象 → 计数操作 → 数值 → 约束）[L0 计数 / L0 结构]：")
    for fid, obj, op, val, con in rows:
        print(f"  {fid} | {obj} → {op} → {val} → 约束：{con}")
    print("-" * 78)
    print("判语：T1 = 成本不等式 c(V⁻)=1+k(e) ≥ c(V⁺)=1 无条件成立；其严格形式")
    print("      在级联风险域（π₂>0）成立，π₂=0 域退化为等式（T1 沉默域实测在场）")
    print("      ——T1 是趋势律，非无条件恒等式。T2 = 增量恒等式 S′<S ⟺ x/n<S")
    print("      无条件成立；方向律由增长混合决定（桥主导 ⟹ 降，纯环闭合 ⟹ 升——")
    print("      反控制在场），S_min = E_c⁰/(E_c⁰+m) 下界闭式显式。")
    print("      MATH-T1/T2 形式化收口：组合推导链 + A1–A5 全通过。")
    print(f"总判 [{'OK' if all(r['ok'] for r in (r1, r2, r3, r4, r5)) else 'FAIL'}]")
    return res


# ============================================================
# §11 CLI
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
    which = kv.get("a", "")
    fns = {"1": a1_lemma_enumeration, "2": a2_conditional_domain,
           "3": a3_s_identity, "4": a4_core_bridge_bound,
           "5": a5_anti_control}
    if which in fns:
        print(f"a{which} = {fns[which]()}")
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
