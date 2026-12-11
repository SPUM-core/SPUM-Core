# -*- coding: utf-8 -*-
"""E35 归一化族：整个族只产出"度的幂"

一、待验的一件事
E34 用闭式 s = √d · x_A 表示对称归一化解。这代数上不对（相似变换方向反了）。
真正的闭式可能根本不需要 x_A —— 验证 M√d = √d 是否恒成立：

  (M√d)_i = Σ_j A_ij √d_j /(√d_i √d_j) = (1/√d_i) Σ_j A_ij = d_i/√d_i = √d_i

每一项 d_j 都恰好约掉 ⇒ √d 是 M 的精确特征向量，特征值 1。
M 与行随机矩阵 D^{-1}A 相似 ⇒ ρ(M)=1 ⇒ √d 就是主向量。
所以 s_D ≡ √d，无条件，与图无关，序就是度序。

二、推广到整族
算子 D^{-α} A D^{-(1-α)}（α∈[0,1]：α=0 纯右归一，α=1/2 对称，α=1 纯左归一）
代入 s ∝ d^{1-α}，指数也恰好约掉，特征值同为 1。于是整族解为：

  s_α ∝ d^{1-α}

α=1 → 常向量（B）；α=1/2 → √d（D）；α=0 → d（C）。全族都只是"度的幂"，
序都是同一个度序；只有完全**不**归一（α 不存在）才跳出这个族，给 Perron。

三、这决定了什么
"归一化位置"不是自由度 —— 整族同序。真正的二值是"归不归一"。
而度序与 N010 用度定义节点体积重复 ⇒ 出局。剩下 A。
"""

import math

from legacy_scripts.openspum_engine import SPUM

N, SEED, BETA = 500, 20261208, 0.004
ALPHAS = (0.0, 0.25, 0.5, 0.75, 1.0)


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


def iterate(fn, k, rounds=100000, tol=1e-15):
    """+I 位移的幂迭代（M+I 与 M 同特征向量，且避开二分图 ±ρ 振荡）。"""
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        f = fn(x)
        y = [x[i] + f[i] for i in range(k)]
        mx = max(y)
        if mx <= 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            return y
        x = y
    return x


def same_order(u, v, tol=1e-9):
    n = len(u)
    for i in range(n):
        for j in range(i + 1, n):
            d1, d2 = u[i] - u[j], v[i] - v[j]
            t1, t2 = abs(d1) <= tol, abs(d2) <= tol
            if t1 and t2:
                continue
            if t1 != t2:
                return False
            if (d1 > 0) != (d2 > 0):
                return False
    return True


def main():
    print("=" * 78)
    print("E35 归一化族：整族只产出度的幂")
    print("=" * 78)

    res = {"M": 0.0, "B": 0.0, "C": 0.0}      # 三条精确恒等式的残差
    order_deg = dict.fromkeys(ALPHAS, 0)      # s_α 是否与度序同序
    power_err = dict.fromkeys(ALPHAS, 0.0)    # 迭代解与 d^{1-α} 的偏差
    pair = {"AB": 0, "AC": 0, "AD": 0, "CD": 0, "Dnew": 0, "flat": 0}
    n = 0

    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(7000):
            g.step()
        for grp in comps(g.adj, N):
            if len(grp) < 3:
                continue
            pos = {v: i for i, v in enumerate(grp)}
            k = len(grp)
            nb = [[pos[w] for w in g.adj[v] if w in pos] for v in grp]
            d = [len(x) for x in nb]
            if len(set(d)) == 1:
                continue
            n += 1

            # —— 精确恒等式残差（不用迭代）——
            # M√d = √d
            for i in range(k):
                lhs = sum(math.sqrt(d[j]) / (math.sqrt(d[i]) * math.sqrt(d[j]))
                          for j in nb[i])
                res["M"] = max(res["M"], abs(lhs - math.sqrt(d[i])) / math.sqrt(d[i]))
            # D^{-1}A·1 = 1
            for i in range(k):
                res["B"] = max(res["B"], abs(sum(1.0 for _ in nb[i]) / d[i] - 1.0))
            # A D^{-1}·d = d
            for i in range(k):
                lhs = sum(d[j] / d[j] for j in nb[i])
                res["C"] = max(res["C"], abs(lhs - d[i]) / d[i])

            xA = iterate(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)
            xM = iterate(lambda x: [sum(x[j] / (math.sqrt(d[i]) * math.sqrt(d[j]))
                                    for j in nb[i]) for i in range(k)], k)
            sC = [float(t) for t in d]
            sB = [1.0] * k

            pair["AB"] += same_order(xA, sB)
            pair["AC"] += same_order(xA, sC)
            pair["AD"] += same_order(xA, xM)
            pair["CD"] += same_order(sC, xM)
            if not same_order(xA, xM) and not same_order(sC, xM):
                pair["Dnew"] += 1

            for a in ALPHAS:
                target = [d[i] ** (1.0 - a) for i in range(k)]
                mx = max(target)
                target = [t / mx for t in target]
                xa = iterate(lambda x, a=a: [
                    sum(x[j] / (d[i] ** a * d[j] ** (1 - a)) for j in nb[i])
                    for i in range(k)], k)
                beta_ = 1 - a
                expct = [d[i] ** beta_ for i in range(k)]
                mx = max(expct)
                expct = [t / mx for t in expct]
                power_err[a] = max(power_err[a], max(abs(xa[i] - expct[i]) for i in range(k)))
                order_deg[a] += same_order(xa, target)

    print(f"\n  非正则分量 {n} 个（同 E32 口径：三模式各 7000 步，分量 ≥3 点）")

    print("\n  一、三条精确恒等式的残差（相对，直接验算，不经迭代）")
    print(f"     M√d = √d                : {res['M']:.2e}")
    print(f"     D^-1 A · 1 = 1          : {res['B']:.2e}")
    print(f"     A D^-1 · d = d          : {res['C']:.2e}")
    ok = max(res.values()) < 1e-12
    print(f"     {'✓ 三者均为恒等式，归一化族的解不需要 x_A，也不需要迭代' if ok else '✗ 有残差'}")

    print("\n  二、整族 s_α ∝ d^(1-α) 的检验")
    print(f"     {'α':>5} {'算子':>26} {'解':>8} {'序=度序':>9} {'与 d^(1-α) 偏差':>16}")
    names = {0.0: "A D^-1       右归一", 0.25: "D^-0.25 A D^-0.75",
             0.5: "D^-0.5 A D^-0.5  对称", 0.75: "D^-0.75 A D^-0.25",
             1.0: "D^-1 A       左归一"}
    for a in ALPHAS:
        sol = "d" if a == 0 else ("√d" if a == 0.5 else ("常向量" if a == 1 else f"d^{1-a:g}"))
        print(f"     {a:>5.2f} {names[a]:>26} {sol:>8} {order_deg[a]:>6}/{n} {power_err[a]:>16.2e}")

    print("\n  三、四种排布（D 用真主向量）的两两同序")
    print(f"     A ≡ B : {pair['AB']:2d} / {n}")
    print(f"     A ≡ C : {pair['AC']:2d} / {n}")
    print(f"     A ≡ D : {pair['AD']:2d} / {n}")
    print(f"     C ≡ D : {pair['CD']:2d} / {n}")
    print(f"     D 独立于 A 与 C : {pair['Dnew']} / {n}")

    # 自检：C 与 D 都是 d 的严格单调函数 ⇒ 并列结构完全一致
    #       ⇒ same_order(A,C) 必须恒等于 same_order(A,D)
    print("\n  四、自检与容差扫描")
    if pair["AC"] == pair["AD"]:
        print(f"     A≡C = A≡D = {pair['AC']} ：✓ 相容（C、D 并列结构相同，计数必须相等）")
    else:
        print(f"     A≡C={pair['AC']} 而 A≡D={pair['AD']} ：✗ 不相容 —— D 算错了")

    print(f"\n     容差对 A≡C（=A≡D）的影响：")
    for tol in (1e-6, 1e-9, 1e-12):
        cnt, flat = 0, 0
        for mode in ("closure", "cut", "quantum"):
            g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
            for _ in range(7000):
                g.step()
            for grp in comps(g.adj, N):
                if len(grp) < 3:
                    continue
                pos = {v: i for i, v in enumerate(grp)}
                k = len(grp)
                nb = [[pos[w] for w in g.adj[v] if w in pos] for v in grp]
                d = [len(x) for x in nb]
                if len(set(d)) == 1:
                    continue
                xA = iterate(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)
                cnt += same_order(xA, [float(t) for t in d], tol)
                flat += same_order(xA, [1.0] * k, tol)
        print(f"       tol={tol:.0e} : A≡C {cnt:2d}/{n}   A≡B {flat:2d}/{n}")

    print("\n" + "-" * 78)
    print("  结论：归一化（放哪侧、放多少）不是自由度 —— 整族同序，全是度序。")
    print("        唯一跳出这一族的是完全不归一，它给 Perron 序。")
    print("        度序与 N010 用度定义体积重复 ⇒ 剩 A，且理由不是奥卡姆，是恒等式。")


if __name__ == "__main__":
    main()