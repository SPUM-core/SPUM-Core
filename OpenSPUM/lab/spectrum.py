# -*- coding: utf-8 -*-
"""纯标准库的谱工具（无 numpy）—— 本仓装置的独立可跑性保障

## 为什么要有这个

`lab/` 的主线实验（e25 / e29 系列）本来就是纯标准库。但 E26 / E28 用了
numpy 的 `np.linalg.eigh` 取 Perron 向量，导致：

    python lab/run.py e26   → ModuleNotFoundError: No module named 'numpy'
    python lab/run.py e28   → ModuleNotFoundError: No module named 'numpy'

沙箱解释器可能每次会话重建，装了 numpy 不保证留存。
⇒ 本仓装置**不该依赖** numpy 才能跑自己的实验。

## 替换方案：加单位阵不改特征向量

    A+I 的特征向量 = A 的特征向量（只把谱平移 λ → λ+1）

所以用 A+I 做幂迭代即可：

  · **正主特征值问题**：A+I 的谱全为正 ⇒ 幂迭代收敛到 Perron 向量，
    不会像裸 A 迭代那样在有负主特征值的图上振荡。
    （实证：P3（3 节点路径，谱 {√2,0,−√2}）裸迭代给 (1,1,1)（错），
     A+I 给 (0.5,0.707,0.5)（对）。）

  · **绝对值**：本模块对 Perron 向量取 |·| 并归一，
    以对齐"主特征值 = 谱半径"的读法（连通图上二者一致）。

## 精度与速度

  · 幂迭代 1e-13 收敛判据，与 e25_gauge.py 同一口径。
  · 对"次特征根"（E26/T1 需要），纯迭代做不到 —— 次根需要特征分解。
    本模块用 **带位移的幂迭代**取次根：对 A - (λ₁ - δ)I 做迭代，
    δ 取一个略小于 λ₁ 的位移，使 λ₁-δ 成为新的谱半径。
    ⚠ 该路径精度低于 numpy eigh，**读数只用于定性对比**，
      且 E26/T1 的结论已按 E27/E28 两次订正（见清册 §5.1）。

  · 复杂度 O(n² · rounds)，对装置里的分量（≤ 30 点）完全够用。
"""

from collections import deque


def adjacency_lists(n, edges):
    """边表 → 邻接表（list of set）。"""
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def components(adj, n):
    """连通分量（不含孤立点）。"""
    seen, out = set(), []
    for s in range(n):
        if s in seen or not adj[s]:
            continue
        stack, group = [s], []
        seen.add(s)
        while stack:
            v = stack.pop()
            group.append(v)
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(sorted(group))
    return out


def perron_vector(adj, idx, rounds=60000, tol=1e-13):
    """主特征向量（A+I 幂迭代），返回按 idx 顺序的 |·| 归一向量。

    加单位阵不改变特征向量，只把谱平移到正区间 ⇒ 收敛稳定。
    """
    k = len(idx)
    if k == 0:
        return []
    x = [1.0] * k
    for _ in range(rounds):
        y = [0.0] * k
        for i in range(k):
            acc = x[i]                      # A+I 的对角项
            for j, w in enumerate(idx):
                if w in adj[idx[i]]:
                    acc += x[j]
            y[i] = acc
        mx = max(y) if y else 0.0
        if mx == 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            x = y
            break
        x = y
    # 取绝对值并归一（连通图上主特征向量本就为正，|·| 兼容退化情形）
    s = [abs(v) for v in x]
    mx = max(s) if s else 0.0
    return [v / mx for v in s] if mx > 0 else s


def perron_ratio(adj, idx):
    """分量内极比 max/min（纯标准库路线）。"""
    s = perron_vector(adj, idx)
    lo = min(s)
    if lo <= 0:
        return None
    return max(s) / lo


def eigen_signatures(adj, idx, which="main", rounds=60000, tol=1e-13):
    """取主根或次根的 |·| 向量（纯标准库）。

    主根：A+I 幂迭代（精确）。

    次根：**正交投影掉主方向后再迭代**。
      ⚠ 实现坑（自查留痕，勿删）：单纯的"带位移幂迭代"
        （对 A - (λ₁-δ)I 迭代）**分不开主次** —— 因为当次根的 |λ|
        ≥ 主根的 |λ| 时（如二部图的 ±λ₁，P4 的谱 {1.618, 0.618, −0.618, −1.618}），
        迭代仍会收敛回主根方向 ⇒ 读数看起来"主次完全相同"。
        正交投影（把主特征向量方向减掉）才能真正分离。
      ⚠ 精度低于特征分解，仅用于定性对比；E26/T1 的结论已按 E27/E28 两次订正。
    """
    if which == "main":
        return perron_vector(adj, idx, rounds, tol)

    k = len(idx)
    if k == 0:
        return []
    main = perron_vector(adj, idx, rounds, tol)

    def dot(a, b):
        return sum(a[i] * b[i] for i in range(k))

    def project_out(v, u):
        """把 v 中沿 u 的分量去掉（u 视为单位向量）。"""
        nu = dot(u, u)
        if nu <= 0:
            return v
        c = dot(v, u) / nu
        return [v[i] - c * u[i] for i in range(k)]

    # 随机初始向量，投影掉主方向，再迭代
    seed = 12345 + k
    x = [((seed * (i + 1)) % 97) / 97.0 - 0.5 for i in range(k)]
    x = project_out(x, main)
    if max(abs(v) for v in x) < 1e-12:
        x = [1.0] * k
        x = project_out(x, main)
    for _ in range(rounds):
        y = [0.0] * k
        for i in range(k):
            acc = x[i]                      # A+I
            for j, w in enumerate(idx):
                if w in adj[idx[i]]:
                    acc += x[j]
            y[i] = acc
        y = project_out(y, main)
        mx = max(abs(v) for v in y)
        if mx == 0:
            return [0.0] * k
        y = [v / mx for v in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            x = y
            break
        x = y
    s = [abs(v) for v in x]
    mx = max(s) if s else 0.0
    return [v / mx for v in s] if mx > 0 else s


def wl_1_colors(adj, n):
    """标准 1-WL 颜色（教科书版，判稳定用划分而非标签）。"""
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


def clusters_exact(values):
    """离散量必须【精确】分组（整数标签绝不能用相对容差）。"""
    from collections import Counter
    return tuple(sorted(Counter(values).values(), reverse=True))


def perron_clusters(s, tol):
    """连续量按相对容差分簇（Perron 专用）。

    ⚠ 连续量的"相等"没有阈值就没有定义 —— 该口径分辨率相关，
      不能承载结构结论。
    """
    vals = sorted(s)
    groups, cur = [], [vals[0]]
    for v in vals[1:]:
        if abs(v - cur[-1]) > tol * max(abs(v), abs(cur[-1]), 1e-300):
            groups.append(cur)
            cur = [v]
        else:
            cur.append(v)
    groups.append(cur)
    return tuple(sorted((len(g) for g in groups), reverse=True))


if __name__ == "__main__":
    # 自检 1：P3 的主特征向量应是 (0.5, 0.707, 0.5)（裸迭代会给错的 (1,1,1)）
    # ⚠ 归一口径：我的 perron_vector 按 max 归一，故期望值是
    #   (0.5, 0.707, 0.5) / 0.707 = (0.7071, 1.0, 0.7071)
    p3 = adjacency_lists(3, [(0, 1), (1, 2)])
    s = perron_vector(p3, [0, 1, 2])
    print("P3 主特征向量（归一后应为 0.7071 / 1.0 / 0.7071）:",
          [round(v, 6) for v in s])
    ok = (abs(s[0] - s[2]) < 1e-9 and abs(s[0] - 0.70710678) < 1e-5
          and s[1] == max(s))
    print("  自检:", "通过 ✓" if ok else "失败 ✗")

    # 自检 2：K4 主特征向量全平
    k4 = adjacency_lists(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    s4 = perron_vector(k4, [0, 1, 2, 3])
    flat4 = (max(s4) - min(s4)) < 1e-9
    print("K4 主特征向量全平:", flat4, "✓" if flat4 else "✗")

    # 自检 3：C6 是 2-正则，常向量恰是主特征向量 ⇒ Perron **本来就全平**
    # （谱 = {2,1,1,−1,−1,−2}，λ₁=2 简单重根，特征空间 = 常向量）
    # ⇒ 这里不是实现错，是"正则 ⇒ Perron 全平"这个定理的体现。
    c6 = adjacency_lists(6, [(i, (i + 1) % 6) for i in range(6)])
    s6 = perron_vector(c6, list(range(6)))
    flat6 = (max(s6) - min(s6)) < 1e-9
    print("C6 主特征向量全平:", flat6,
          "✓（2-正则 ⇒ 全平，符合 E26 定理）" if flat6 else "✗")

    # 自检 4：非正则图上 Perron 应不平（否则实现退化成常数向量）
    path5 = adjacency_lists(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    s5 = perron_vector(path5, list(range(5)))
    notflat5 = (max(s5) - min(s5)) > 1e-3
    print("P5 主特征向量:", [round(v, 6) for v in s5])
    print("P5 非全平:", notflat5, "✓" if notflat5 else "✗")
