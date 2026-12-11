# -*- coding: utf-8 -*-
"""E36 回核 E32：xA 到底收敛了没有

E32 的 iterate() 返回 (向量, 是否收敛)，但调用处写的是 `sA, _ = iterate(...)` ——
收敛标志被直接丢掉。若某些分量没收敛，E32 报的 "29/51 出现度小反而更大"
与 296/385 的数值就不可信。

本脚本对同一批 51 个非正则分量分别用两种迭代：
  旧：裸幂迭代（无位移），80000 轮，tol 1e-16   —— E32 的口径
  新：+I 位移幂迭代（避开二分图 ±ρ 振荡），tol 1e-15
并统计各自未收敛数、反序数、收敛残差。
"""

import math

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


def iterate_plain(fn, k, rounds=80000, tol=1e-16):
    x = [1.0 + 0.1 * i for i in range(k)]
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


def iterate_shift(fn, k, rounds=100000, tol=1e-15):
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        f = fn(x)
        y = [x[i] + f[i] for i in range(k)]
        mx = max(y)
        if mx <= 0:
            return [0.0] * k, True
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            return y, True
        x = y
    return x, False


def residual(vals, nb, k):
    """幂迭代解是否真是特征向量：对 A x 做缩放后与 x 比。"""
    ax = [sum(vals[j] for j in nb[i]) for i in range(k)]
    mx = max(ax)
    if mx <= 0:
        return 9.9
    ax = [t / mx for t in ax]
    rest = max(vals)
    v = [t / rest for t in vals]
    return max(abs(ax[i] - v[i]) for i in range(k))


def inversions(vals, degs):
    c = 0
    for i in range(len(vals)):
        for j in range(len(vals)):
            if degs[i] < degs[j] and vals[i] > vals[j]:
                c += 1
    return c


def main():
    print("=" * 78)
    print("E36 回核 E32：xA 的收敛性与读数")
    print("=" * 78)
    st = {"n": 0, "old_ok": 0, "new_ok": 0, "old_inv": 0, "new_inv": 0,
          "old_bad": 0, "new_bad": 0}
    worst_old = 0.0
    worst_new = 0.0
    ex_old = ex_new = None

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
            nb = [[pos[w] for w in g.adj[v] if w in pos] for v in grp]
            d = [len(x) for x in nb]
            st["n"] += 1

            fn = lambda x: [sum(x[j] for j in nb[i]) for i in range(k)]
            a_old, ok_old = iterate_plain(fn, k)
            a_new, ok_new = iterate_shift(fn, k)
            st["old_ok"] += ok_old
            st["new_ok"] += ok_new
            worst_old = max(worst_old, residual(a_old, nb, k))
            worst_new = max(worst_new, residual(a_new, nb, k))
            io, inw = inversions(a_old, d), inversions(a_new, d)
            st["old_inv"] += io > 0
            st["new_inv"] += inw > 0
            st["old_bad"] += (not ok_old)
            st["new_bad"] += (not ok_new)
            if mode == "closure" and k == 12:
                ex_old = (grp, d, a_old, io)
                ex_new = (grp, d, a_new, inw)

    n = st["n"]
    print(f"\n  非正则分量 {n} 个")
    print(f"\n  {'':<18}{'未收敛':>8}{'反序分量':>10}{'最大残差':>12}")
    print(f"  {'旧（裸幂迭代）':<16}{st['old_bad']:>8}{st['old_inv']:>10}{worst_old:>12.2e}")
    print(f"  {'新（+I 位移）':<16}{st['new_bad']:>8}{st['new_inv']:>10}{worst_new:>12.2e}")

    was = "是" if st["old_inv"] == 29 else f"否，得 {st['old_inv']}"
    print(f"\n  旧口径复现 E32 的 29/51 了吗：{was}")
    print(f"  收敛后的反序分量数：{st['new_inv']} / {n}")

    # 296 / 385 这个点对
    g = SPUM(n=N, seed=SEED, beta=BETA, mode="closure")
    for _ in range(7000):
        g.step()
    for grp in comps(g.adj, N):
        if len(grp) == 12 and 296 in grp and 385 in grp:
            pos = {v: i for i, v in enumerate(grp)}
            k = 12
            nb = [[pos[w] for w in g.adj[v] if w in pos] for v in grp]
            d = [len(x) for x in nb]
            fn = lambda x: [sum(x[j] for j in nb[i]) for i in range(k)]
            a_old, _ = iterate_plain(fn, k)
            a_new, _ = iterate_shift(fn, k)
            i, j = pos[296], pos[385]
            print(f"\n  closure V=12 分量，点 296(度 {d[i]}) vs 点 385(度 {d[j]})：")
            print(f"    旧迭代  A(296)={a_old[i]:.4f}  A(385)={a_old[j]:.4f}  "
                  f"残差 {residual(a_old, nb, k):.2e}  296 {'更大' if a_old[i] > a_old[j] else '更小'}")
            print(f"    新迭代  A(296)={a_new[i]:.4f}  A(385)={a_new[j]:.4f}  "
                  f"残差 {residual(a_new, nb, k):.2e}  296 {'更大' if a_new[i] > a_new[j] else '更小'}")
            break

    print("\n" + "-" * 78)
    print("  E32 的 B/C 两条不受影响：它们是用代入验证的恒等式，不经过迭代。")
    print("  受影响的是 A 的序 —— 即 29/51 这个数和例子里的小数。")


if __name__ == "__main__":
    main()