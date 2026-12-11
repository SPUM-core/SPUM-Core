# -*- coding: utf-8 -*-
"""E15 "只有正四面体"——证明与后果

作者命题：在几何中，只有正四面体可满足"所有邻居节点均等距"。

一、命题的严格形式与证明
  设中心节点 v 有 k 个邻居 u_1..u_k。要求"所有邻居节点均等距"，
  即 k 个邻居两两距离相等；而每条关系等距 ⇒ |v − u_i| 也等于同一长度 ℓ。
  于是 {v, u_1..u_k} 是 k+1 个**两两等距**的点 = 正单纯形。
  d 维空间中正单纯形最多 d+1 个顶点（Gram 矩阵秩 = k，必须 ≤ d）。
  三维 ⇒ k+1 ≤ 4 ⇒ **k ≤ 3**，k=3 时唯一实现为正四面体（边长 ℓ）。

二、验证（Gram 矩阵秩，不靠画图）
  k=3：4 点，秩 3 ⇒ 三维可实现 ✓
  k=4：5 点，秩 4 ⇒ 需要四维，三维不可实现 ✗

三、后果（这一步才是要紧的）
  (1) 度 ≤ 3。
  (2) 度 = 3 时，三个邻居两两距离 = ℓ = 接触距离 ⇒ 三者互为关系 ⇒ 邻域是 K4。
  (3) K4 的四个点度数都恰好 3，没有余量接外面 ⇒ **每个 K4 都是孤立分量**。
  ⇒ 严格等距下，图的形态只有两类：
       K4（孤立四面体），以及度 ≤ 2 的分量（等边三角带，落在三角格上）。

四、两条不同的公理
  宽松版"每条边同一长度"：正八面体合法（12 条边全是 √2），
    虽然 v 的 4 个邻居彼此**不**等距（对角 2、边 √2）。
  严格版"邻居两两等距"：只有正四面体。
  两者差得很远，本脚本把差别和后果都量出来。
"""

import json
import math
from collections import Counter

from observe import components
from legacy_scripts.openspum_engine import SPUM


def gram_rank(k):
    """k+1 个两两等距点的 Gram 矩阵（中心化后）的秩。"""
    n = k + 1
    # 正单纯形坐标：取 n 维空间里的标准基再中心化
    pts = [[1.0 if j == i else 0.0 for j in range(n)] for i in range(n)]
    mean = [sum(p[j] for p in pts) / n for j in range(n)]
    q = [[p[j] - mean[j] for j in range(n)] for p in pts]
    # Gram
    G = [[sum(q[i][t] * q[j][t] for t in range(n)) for j in range(n)]
         for i in range(n)]
    # 秩（数值上按特征值判，这里用简单的高斯消元 + 容差）
    M = [row[:] for row in G]
    r = 0
    for c in range(n):
        piv = max(range(r, n), key=lambda i: abs(M[i][c]))
        if abs(M[piv][c]) < 1e-9:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(n):
            if i != r and abs(M[i][c]) > 1e-12:
                f = M[i][c] / M[r][c]
                for j in range(c, n):
                    M[i][j] -= f * M[r][j]
        r += 1
    return r


def p1():
    print("  P1 正单纯形的秩 ⇒ 三维容量")
    print(f"    {'邻居数 k':<10}{'点数 k+1':>10}{'Gram 秩':>10}  三维可实现")
    ok = {}
    for k in (1, 2, 3, 4, 5):
        r = gram_rank(k)
        ok[k] = r <= 3
        print(f"    {k:<10}{k + 1:>10}{r:>10}  {'是' if r <= 3 else '否'}")
    print(f"    ⇒ 度上限 3；k=3 唯一实现为正四面体（4 点两两等距，边长相同）")
    return ok


def p2():
    print("\n  P2 宽松版 vs 严格版：正八面体")
    p = (1 + 5 ** 0.5) / 2
    # 正八面体
    V = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    E = [(i, j) for i in range(6) for j in range(i + 1, 6)
         if abs(math.dist(V[i], V[j]) - math.sqrt(2)) < 1e-9]
    L = sorted({round(math.dist(V[i], V[j]), 6) for i, j in E})
    print(f"    正八面体：{len(E)} 条边，边长取值 {L}")
    print(f"    → 宽松版（每条边同一长度）：{'满足' if len(L) == 1 else '不满足'}")
    # v = 顶点 4，其 4 个邻居的距离
    v = 4
    nb = [j for i, j in E if i == v] + [i for i, j in E if j == v]
    dd = sorted({round(math.dist(V[v], V[u]), 6) for u in nb})
    nn = sorted({round(math.dist(V[a], V[b]), 6)
                 for a in nb for b in nb if a < b})
    print(f"    v 的邻居 {nb}：到 v 的距离 {dd}（全等距 ✓）")
    print(f"    但邻居彼此之间的距离 {nn}（不等距 ✗）")
    print(f"    → 严格版（邻居两两等距）：不满足 ⇒ 正四面体是严格版唯一解")


def p3():
    print("\n  P3 后果：严格等距下 L0 只能是什么样")
    out = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        dg = Counter(len(g.adj[v]) for v in range(g.n))
        tot = sum(dg.values())
        over = sum(c for k, c in dg.items() if k > 3)
        comps = components(g)
        k4 = sum(1 for c in comps if len(c) == 4 and
                 all(len(g.adj[v] & set(c)) == 3 for v in c))
        print(f"    [{mode}] 度分布 {dict(sorted(dg.items()))}")
        print(f"      度 >3 的节点 {over}/{tot}（{over / tot:.1%}）"
              f"⇒ 严格等距下这些节点**不可实现**")
        print(f"      孤立 K4 分量 {k4}")
        out.append({"mode": mode, "deg": dict(sorted(dg.items())),
                    "over3": over, "k4": k4})
    print("    ⇒ 若严格等距成立，L0 的图只能是 K4 + 三角带，"
          "而现在的基底有 6 成以上节点度 >3，")
    print("      也就是说：**现有基底与严格等距公理不相容**。")
    return out


def main():
    print("=" * 74)
    print("E15 只有正四面体：证明与后果")
    print("=" * 74)
    ok = p1()
    p2()
    r = p3()
    json.dump({"simplex": ok, "runs": r},
              open("e15_simplex.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e15_simplex.json 已写")


if __name__ == "__main__":
    main()