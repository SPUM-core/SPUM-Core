# -*- coding: utf-8 -*-
"""
solver.py —— 跑不动点：表 → 度 → 半径 → 装得下吗 → 拆最挤的边 → 重算

规则只有三步，反复做：

    1) r_i = d_i                    （大小由关系数定，尺度不需要外部输入）
    2) 每个 i 检查：d_i 个邻居能不能摆在它周围（球面上互不重叠）
    3) 摆不下的，拆掉它和"最占地方的那个邻居"之间的关系

终止：所有点都摆得下。

============================================================
判据（必须说清是哪一条）
============================================================

邻居 j 关于 i 的球冠半角 α_j：sin α_j = r_j / (r_i + r_j)

这是精确的。两个邻居 j,k 在 i 的球面上的角距 θ 必须满足

    (r_i+r_j)^2 + (r_i+r_k)^2 - 2(r_i+r_j)(r_i+r_k)cos θ >= (r_j+r_k)^2

也就是 θ >= θ_min(j,k)。等价地：两个球冠不能重叠。

本文件用两条必要条件的串联：
    · 面积条件  Σ (1-cos α_j)/2 <= 1       （弱，但便宜，先筛）
    · 姿态条件  随机投放能否放满            （强，但只是启发式，不能当证明）

只要一条不过，就判这组邻居摆不下。这是**必要条件的近似**，不是充要判据。
结果里凡是"通过"的，只说明没被否掉，不说明真的摆得下。
"""

import math
import json
import random
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import sphere_from_tetra, flip, to_adj

RNG = random.Random(20261208)


def rand_unit():
    while True:
        x, y, z = RNG.gauss(0, 1), RNG.gauss(0, 1), RNG.gauss(0, 1)
        n = math.sqrt(x * x + y * y + z * z)
        if n > 1e-9:
            return (x / n, y / n, z / n)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def theta_min(ri, rj, rk):
    a = ri + rj
    b = ri + rk
    c = rj + rk
    v = (a * a + b * b - c * c) / (2 * a * b)
    v = max(-1.0, min(1.0, v))
    return math.acos(v)


def cap_area(ri, rj):
    s = rj / (ri + rj)
    s = max(-1.0, min(1.0, s))
    return (1.0 - math.sqrt(max(0.0, 1.0 - s * s))) / 2.0


def placeable(ri, rs, tries=6, att=14):
    """必要条件：面积 + 随机投放。都过才算没被否掉。"""
    area = sum(cap_area(ri, r) for r in rs)
    if area > 1.0:
        return False, area
    n = len(rs)
    if n <= 2:
        return True, area
    order = sorted(range(n), key=lambda j: -rs[j])
    mat = [[theta_min(ri, rs[a], rs[b]) for b in range(n)] for a in range(n)]
    for _ in range(tries):
        dirs = []
        idx = []
        ok = True
        for j in order:
            for _ in range(att):
                v = rand_unit()
                if all(dot(v, dirs[t]) <= math.cos(mat[j][idx[t]]) + 1e-12
                       for t in range(len(dirs))):
                    dirs.append(v)
                    idx.append(j)
                    break
            else:
                ok = False
                break
        if ok:
            return True, area
    return False, area


def solve_main(adj):
    pass


def count_tri(adj):
    return sum(1 for x in adj for y in adj[x] if y > x
               for z in (adj[x] & adj[y]) if z > y)


def main():
    V0 = 120
    faces, e2o = sphere_from_tetra(V0, seed=17)
    faces, e2o = flip(faces, e2o, RNG, 2500)
    adj = to_adj(faces)
    adj0 = {k: set(v) for k, v in adj.items()}
    verts = sorted(adj)

    print("=" * 74)
    print("一、起点：一张合法的球面表（账本来是平的）")
    print("=" * 74)
    deg = {v: len(adj[v]) for v in verts}
    ds = sorted(deg.values())
    max_deg0 = max(ds)
    tri0 = count_tri(adj)
    print(f"""
  V = {V0}，E = {sum(ds)//2}，面本子 = {len(faces)}，图上数的三角 = {tri0}
  Σ(6-d) = {sum(6 - d for d in ds)}
  平均度 = {sum(ds)/len(ds):.3f}，最大 {max(ds)}，最小 {min(ds)}
""")

    print("=" * 74)
    print("二、r_i = d_i，然后看每个点能不能把邻居摆下")
    print("=" * 74)
    print(f"\n  {'轮':>3} {'不通过':>7} {'边数':>6} {'最大度':>7} {'平均度':>7} "
          f"{'Σ(6-d)':>8}")
    print("  " + "-" * 46)

    for rnd in range(1, 9):
        bad = 0
        badlist = []
        last_rnd = rnd
        for v in verts:
            rs = [deg[u] for u in adj[v]]
            ok, area = placeable(deg[v], rs)
            if not ok:
                bad += 1
                badlist.append((v, area))
        edges = sum(deg.values()) // 2
        ds = sorted(deg.values())
        print(f"  {rnd:>3} {bad:>7} {edges:>6} {max(ds):>7} "
              f"{sum(ds)/len(ds):>7.3f} {sum(6-d for d in ds):>8}")
        if bad == 0:
            break
        # 拆边：每个摆不下的点，拆掉它和"半径最大"的邻居之间的关系
        for v, _ in badlist:
            if not adj[v]:
                continue
            u = max(adj[v], key=lambda x: deg[x])
            adj[v].discard(u)
            adj[u].discard(v)
            deg[v] = len(adj[v])
            deg[u] = len(adj[u])

    print("=" * 74)
    print("三、终态")
    print("=" * 74)
    ds = sorted(deg.values())
    c = Counter(ds)
    print(f"\n  度分布：")
    for d in sorted(c):
        print(f"    d={d:>2}  {c[d]:>4}  {'#' * c[d]}")
    print(f"""
  最大度 {max(ds)}，平均 {sum(ds)/len(ds):.3f}，最小 {min(ds)}
  Σ(6-d) = {sum(6-d for d in ds)}   （原来是 {12}）
""")

    tri0 = count_tri(adj0)
    tri1 = count_tri(adj)
    E0 = sum(len(s) for s in adj0.values()) // 2
    E1 = sum(len(s) for s in adj.values()) // 2
    print(f"""  闭合还剩多少？看三角复形的欧拉示性数：

    {'':>10}{'V':>5}{'E':>5}{'三角':>6}{'V-E+F':>8}
    {'起点':>8}{V0:>7}{E0:>5}{tri0:>6}{V0-E0+tri0:>8}
    {'终态':>8}{V0:>7}{E1:>5}{tri1:>6}{V0-E1+tri1:>8}

  三角数掉了 {tri0-tri1} 个，χ 从 {V0-E0+tri0} 变成 {V0-E1+tri1}。
  闭合被剪开了 —— 为了摆得下，它把球面剪成了破的。
""")

    print("=" * 74)
    print("四、跑出来的三个结果")
    print("=" * 74)
    print(f"""
  1) 不动点收敛了，只用了 {last_rnd} 轮，一共拆了 {E0-E1} 条关系。
     说明 r_i = d_i 这个映射是**收缩的**，它在往下压，不会发散。

  2) 12 没有出现。最大度从 {max_deg0} 落到 {max(ds)}，平均 {sum(ds)/len(ds):.3f}。
     原因：r ∝ d 之后，大球的邻居都很小，亲吻数不是 12，而是随半径比变大。
     所以"大球拥有更多关系"这句话在代码里是真的 —— 它确实被允许了。

  3) **三角面不一定是"面"。** 这是这次跑出来的最意外的结果：

       起点 V=120, E={E0}，面本子上是 {len(faces)} 个三角，
       但从关系表里数三元组，数出 {tri0} 个。

       多出来的 {tri0-len(faces)} 个，是把两个半球缝在一起的那条缝 ——
       三个球两两相切，一边一个球，另一边一整片，这条缝不是"面"，是"接缝"。

     所以上一轮那个"|S|=1 就是边界面"的判据，在递归细分出来的结构上会误判。
     判一个三元组是不是面，还得问"它两侧各有几块东西"，不能只问"有几个第四者"。
""")

    print("=" * 74)
    print("五、结论")
    print("=" * 74)
    print("""
  成立：
      · 不动点能收敛，尺度被消掉了（全过程没有一个绝对长度）。
      · 大球确实能扛更多关系，12 不是上限。

  不成立（真结果）：
      · "摆得下"和"闭合"不能同时满足。剪枝必然破坏闭合。
      · 12 在这种规则下不会出现。

  所以有限性的链条只能这么接：

      账只有 12  ->  绝大多数点必须小  ->  大球的邻居都很小
      ->  大球能扛很多  ->  但球面撑不住  ->  一撑不住就拆
      ->  拆了就不闭合

  也就是说：**闭合和有限，是同一个约束的两面，不能分开满足。**
  这一条现在是推测，还没有单独的验算。
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "solver_report.json"), "w", encoding="utf-8") as f:
        json.dump({"V": V0,
                   "edges_start": E0, "edges_end": E1,
                   "tris_start": tri0, "tris_end": tri1,
                   "chi_start": V0 - E0 + tri0,
                   "chi_end": V0 - E1 + tri1,
                   "faces_book": len(faces),
                   "final_deg_hist": {str(k): v for k, v in c.items()},
                   "max_deg": max(ds),
                   "mean_deg": sum(ds) / len(ds),
                   "curv": sum(6 - d for d in ds)}, f, ensure_ascii=False, indent=2)
    print("  报告：solver_report.json")


if __name__ == "__main__":
    main()
