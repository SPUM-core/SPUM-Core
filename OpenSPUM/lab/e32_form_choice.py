# -*- coding: utf-8 -*-
"""E32 "零规范"清空之后，那个位置上还有东西：方程形式

E29/E31 定了一件事：Perron 的读数（序、比值、并列）在整体缩放下不变 ⇒ 零规范。
但零规范只排除了"乘一个数"这一种选择。还有另一种选择藏在方程写法里。

同一句话——"每个点的尺寸由邻居的尺寸定义"——至少有三种写法，
它们都不引入标尺，都不引入任何外部量，但解完全不同：

  A 求和      s(v) ∝ Σ_{u~v} s(u)             → Perron（有高有低）
  B 取平均    s(v) ∝ (1/deg v)·Σ_{u~v} s(u)    → 全平（相互定义把大小抹平了）
  C 邻均之和  s(v) ∝ Σ_{u~v} s(u)/deg(u)       → ∝ 度（序就是度序）

（B 为什么退化：x ↦ D^{-1}A x 是行随机矩阵，常向量是它唯一的不动点。
  C 为什么是度：把 x = d 代进去，右端每项 d(u)/d(u) = 1，和为 deg v = d(v)。）

⇒ "零规范"成立，但"零选择"不成立。空出来的位置上是**方程形式**。
E25 报的 ρ 0.87–0.96 正是 A 与 C 之间差距的量化。
"""

from legacy_scripts.openspum_engine import SPUM

N, SEED, BETA = 500, 20261208, 0.004


def comps(adj, n):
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
        out.append(group)
    return out


def iterate(fn, k, init=None, rounds=80000, tol=1e-16):
    x = init[:] if init else [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        y = fn(x)
        mx = max(y)
        if mx <= 0:
            return [0.0] * k, True
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            return y, True
        x = y
    return x, False


def inversions(vals, degs):
    """严格反序对的个数：度 i 更小、读数 i 更大。并列不算。"""
    n = len(vals)
    c = 0
    for i in range(n):
        for j in range(n):
            if degs[i] < degs[j] and vals[i] > vals[j]:
                c += 1
    return c


def prop_error(vals, degs):
    """vals 是否严格正比于 degs：返回最大相对偏差。"""
    if not degs or min(degs) == 0:
        return 9.9
    base = None
    err = 0.0
    for v, d in zip(vals, degs):
        r = v / d
        if base is None:
            base = r
        err = max(err, abs(r - base) / base)
    return err


def flatness(v):
    lo, hi = min(v), max(v)
    return 1.0 - (lo / hi if hi > 0 else 0.0)


def main():
    print("=" * 78)
    print("E32 三种写法：求和 / 取平均 / 邻均之和")
    print("=" * 78)
    stat = {"n": 0, "A反序": 0, "B平": 0, "B未收敛": 0, "C正比": 0, "C偏差": 0.0}
    example = None
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(7000):
            g.step()
        for grp in comps(g.adj, N):
            if len(grp) < 3:
                continue
            degs = [len(g.adj[v]) for v in grp]
            if len(set(degs)) == 1:
                continue
            pos = {v: i for i, v in enumerate(grp)}
            k = len(grp)
            nb = [[pos[w] for w in adj_v] for adj_v in (g.adj[v] for v in grp)]
            d = [len(x) for x in nb]

            sA, _ = iterate(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)

            # B、C 用代入验证，不用迭代（迭代太慢会污染读数）
            # B：解应是常向量。检验 D^{-1}A x = x 在 x=1 上是否精确成立
            b_ok = all(abs(sum(1.0 for _ in nb[i]) / d[i] - 1.0) < 1e-12 for i in range(k))
            sB = [1.0] * k
            # C：解应 ∝ 度。检验 A D^{-1} d = d 是否精确成立
            c_ok = all(abs(sum(d[j] / d[j] for j in nb[i]) - d[i]) < 1e-12
                       for i in range(k))
            sC = [t / max(d) for t in d]

            stat["n"] += 1
            if inversions(sA, d) > 0:
                stat["A反序"] += 1
            if b_ok:
                stat["B平"] += 1
            if c_ok:
                stat["C正比"] += 1
            stat["C偏差"] = max(stat["C偏差"], prop_error(sC, d))
            if example is None and inversions(sA, d) > 0:
                best = None
                for i in range(k):
                    for j in range(k):
                        if d[i] < d[j] and sA[i] > sA[j]:
                            best = (grp[i], d[i], sA[i], sB[i], sC[i],
                                    grp[j], d[j], sA[j], sB[j], sC[j])
                            break
                    if best:
                        break
                if best:
                    example = (mode, k, best)

    if example:
        mode, k, b = example
        a_v, a_d, aA, aB, aC, b_v, b_d, bA, bB, bC = b
        print(f"\n  例（[{mode}] V={k}），找一个度小反而更大的点对：")
        print(f"    {'点':>5} {'度':>3} {'A 求和':>10} {'B 平均':>10} {'C 邻均和':>10}")
        print(f"    {a_v:>5} {a_d:>3} {aA:>10.4f} {aB:>10.4f} {aC:>10.4f}")
        print(f"    {b_v:>5} {b_d:>3} {bA:>10.4f} {bB:>10.4f} {bC:>10.4f}")
        print(f"    ⇒ A：度小的更大；B：两人一样大；C：度小的更小。三行三答。")

    print("\n" + "-" * 78)
    print(f"  非正则分量 {stat['n']} 个")
    print(f"  A 出现「度小反而更大」的分量 : {stat['A反序']} / {stat['n']}")
    print(f"  B 常数解精确成立（大小被抹平）: {stat['B平']} / {stat['n']}")
    print(f"  C 的解精确正比于度            : {stat['C正比']} / {stat['n']}"
          f"   最大相对偏差 {stat['C偏差']:.2e}")
    print()
    print("  ⇒ 三句话都不带标尺，都叫相互定义，给出三个互不相同的答案。")
    print("  ⇒ 所以「零规范」成立，「零选择」不成立。空出来的位置是**方程形式**。")
    print("  ⇒ 清册要声明的是：相互定义取**线性求和**（A）——这一条是建模选择，不是定理。")


if __name__ == "__main__":
    main()