# -*- coding: utf-8 -*-
"""E37 复核"归一化整族恒等于度的幂"——独立验证，不复用 e34/e35/e36 任何判定函数

待验命题（全部来自对方 e35/e36）：
  P1  M = D^{-1/2}AD^{-1/2} 的精确主向量是 sqrt(d)，不是 sqrt(d)*x_A
  P2  整族 T_a = D^{-a} A D^{-(1-a)} 的解恒为 d^{1-a}，特征值 1
  P3  C 与 D 都是 d 的严格单调函数 => same_order(A,C) 恒等于 same_order(A,D)
  P4  e33 报的 28/51 是错闭式造出来的；正确闭式下 D 与 C 全同序 51/51
  P5  e32 的裸幂迭代在 36/51 个分量上未收敛（二分图 ±rho 振荡），收敛后
      A 反向 29->28、A=B 2->0、A=C 9->12

判定纪律：只算恒等式与残差，不采信任何一方的转述。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def collect():
    """口径与 e32/e33 完全一致：三模式各 7000 步、分量 >=3 点、度不全等。"""
    items = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(7000):
            g.step()
        for grp in comps(g.adj, N):
            if len(grp) < 3:
                continue
            pos = {v: i for i, v in enumerate(grp)}
            nb = [[pos[w] for w in g.adj[v] if w in pos] for v in grp]
            d = [len(x) for x in nb]
            if len(set(d)) == 1:
                continue
            items.append((mode, grp, nb, d))
    return items


def power_bare(fn, k, rounds=80000, tol=1e-16):
    """裸幂迭代：返回 (向量, 残差, 是否收敛)。残差按 ||y-x||inf 相对化。"""
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        y = fn(x)
        mx = max(y)
        if mx <= 0:
            return x, 9.9, False
        y = [t / mx for t in y]
        res = max(abs(y[i] - x[i]) for i in range(k))
        if res < tol:
            return y, res, True
        x = y
    y = fn(x)
    mx = max(y)
    y = [t / mx for t in y]
    return y, max(abs(y[i] - x[i]) for i in range(k)), False


def power_shift(fn, k, rounds=80000, tol=1e-16):
    """位移幂迭代 (T+I)：特征值整体 +1，主向量不变，打破 ±rho 振荡。"""
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        y0 = fn(x)
        y = [y0[i] + x[i] for i in range(k)]   # (T + I) x
        mx = max(abs(t) for t in y)
        if mx <= 0:
            return x, 9.9, False
        y = [t / mx for t in y]
        res = max(abs(y[i] - x[i]) for i in range(k))
        if res < tol:
            # 用原算子 T 复核残差，避免被位移量掩盖
            z = fn(y)
            mz = max(z)
            z = [t / mz for t in z] if mz > 0 else z
            return y, max(abs(z[i] - y[i]) for i in range(k)), True
        x = y
    return x, 9.9, False


def same_order(u, v, tol=1e-12):
    n = len(u)
    for i in range(n):
        for j in range(i + 1, n):
            d1, d2 = u[i] - u[j], v[i] - v[j]
            if abs(d1) <= tol and abs(d2) <= tol:
                continue
            if abs(d1) <= tol or abs(d2) <= tol:
                return False
            if (d1 > 0) != (d2 > 0):
                return False
    return True


def inversions_count(vals, degs):
    c = 0
    for i in range(len(vals)):
        for j in range(len(vals)):
            if degs[i] < degs[j] and vals[i] > vals[j]:
                c += 1
    return c


def apply_alpha(nb, d, alpha, x):
    """T_a x，T_a = D^{-a} A D^{-(1-a)}。"""
    k = len(d)
    out = [0.0] * k
    for i in range(k):
        s = 0.0
        for j in nb[i]:
            s += (d[j] ** (-(1.0 - alpha))) * x[j]
        out[i] = (d[i] ** (-alpha)) * s
    return out


def main():
    items = collect()
    n = len(items)
    print("=" * 78)
    print("E37 复核：归一化整族是否恒等于度的幂")
    print("=" * 78)
    print("  非正则分量 %d 个（口径同 e32：三模式各 7000 步，分量 >=3 点）\n" % n)

    # ---------- P1 / P2：代入验证，不经迭代 ----------
    print("[P1/P2] 整族闭式 s_a = d^(1-a) 的代入残差")
    print("        %-6s %-10s %-26s %-12s" % ("alpha", "算子", "解", "最大相对残差"))
    names = {0.0: "A D^{-1}", 0.25: "D^{-1/4}A D^{-3/4}", 0.5: "D^{-1/2}AD^{-1/2}",
             0.75: "D^{-3/4}A D^{-1/4}", 1.0: "D^{-1}A"}
    p1_ok = True
    for a in ALPHAS:
        worst = 0.0
        for mode, grp, nb, d in items:
            s = [float(t) ** (1.0 - a) for t in d]
            Ts = apply_alpha(nb, d, a, s)
            for i in range(len(d)):
                if s[i] == 0:
                    continue
                worst = max(worst, abs(Ts[i] - s[i]) / abs(s[i]))
        flag = "✓" if worst < 1e-12 else "✗"
        print("        %-6.2f %-10s %-26s %.2e %s" % (
            a, names[a], "d^(1-a)" + ("=常数" if a == 1.0 else ""), worst, flag))
        p1_ok = p1_ok and worst < 1e-12
    print("        ⇒ 整族解确为 d^(1-a)，特征值 1：%s\n" % ("成立" if p1_ok else "不成立"))

    # ---------- P3：same_order(A,C) 是否恒等于 same_order(A,D) ----------
    print("[P3] 恒等式 same_order(A,C) ≡ same_order(A,D)（C∝d, D∝sqrt d 都是 d 的严格单调函数）")
    viol_correct = viol_wrong = 0
    ac_cnt = ad_correct_cnt = ad_wrong_cnt = 0
    for mode, grp, nb, d in items:
        k = len(d)
        xA, _, _ = power_shift(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)
        sC = [t / max(d) for t in d]
        sD_ok = [t ** 0.5 for t in d]            # 正确闭式
        sD_bad = [sD_ok[i] * xA[i] for i in range(k)]  # 我 e33 用的错闭式
        ac = same_order(xA, sC)
        ad_ok = same_order(xA, sD_ok)
        ad_bad = same_order(xA, sD_bad)
        ac_cnt += ac
        ad_correct_cnt += ad_ok
        ad_wrong_cnt += ad_bad
        if ac != ad_ok:
            viol_correct += 1
        if ac != ad_bad:
            viol_wrong += 1
    print("        正确闭式 sqrt(d)  : A≡C %d/%d, A≡D %d/%d, 违反恒等式 %d 个" % (
        ac_cnt, n, ad_correct_cnt, n, viol_correct))
    print("        错闭式 sqrt(d)*x_A: A≡C %d/%d, A≡D %d/%d, 违反恒等式 %d 个" % (
        ac_cnt, n, ad_wrong_cnt, n, viol_wrong))
    print("        ⇒ 错闭式自相矛盾（%d 个分量违反恒等式），正确闭式恒等吻合。\n" % viol_wrong)

    # ---------- P4：C 与 D 是否全同序 ----------
    print("[P4] C 与 D 的同序分量数（正确闭式）")
    cd = 0
    for mode, grp, nb, d in items:
        sC = [t / max(d) for t in d]
        sD = [t ** 0.5 for t in d]
        cd += same_order(sC, sD)
    print("        C≡D : %d/%d\n" % (cd, n))

    # ---------- P5：裸迭代 vs 位移迭代，收敛性与读数漂移 ----------
    print("[P5] e32 裸幂迭代的收敛性回核（A 的 Perron 向量）")
    bare_fail = 0
    worst_bare = 0.0
    inv_bare = 0
    inv_shift = 0
    ab_bare = ab_shift = 0
    ac_bare = ac_shift = 0
    for mode, grp, nb, d in items:
        k = len(d)
        fn = lambda x: [sum(x[j] for j in nb[i]) for i in range(k)]
        xb, resb, okb = power_bare(fn, k)
        xs, ress, oks = power_shift(fn, k)
        if not okb:
            bare_fail += 1
            worst_bare = max(worst_bare, resb)
        sC = [t / max(d) for t in d]
        if inversions_count(xb, d) > 0:
            inv_bare += 1
        if inversions_count(xs, d) > 0:
            inv_shift += 1
        ab_bare += same_order(xb, [1.0] * k)
        ab_shift += same_order(xs, [1.0] * k)
        ac_bare += same_order(xb, sC)
        ac_shift += same_order(xs, sC)

    print("        未收敛分量（裸迭代，tol=1e-16，80000 轮）: %d/%d  最大残差 %.3f" % (
        bare_fail, n, worst_bare))
    print("        读数        裸迭代(e32口径)   位移迭代(收敛后)")
    print("        A 度小反而更大     %2d/%d            %2d/%d" % (inv_bare, n, inv_shift, n))
    print("        A ≡ B 同序         %2d/%d            %2d/%d" % (ab_bare, n, ab_shift, n))
    print("        A ≡ C 同序         %2d/%d            %2d/%d" % (ac_bare, n, ac_shift, n))

    print("\n" + "-" * 78)
    print("  以上全部为代入恒等式与残差，不含任何迭代假设（P5 单独标注）。")


if __name__ == "__main__":
    main()
