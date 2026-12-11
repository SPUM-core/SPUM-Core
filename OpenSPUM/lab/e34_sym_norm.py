# -*- coding: utf-8 -*-
"""E33 第四种写法：对称归一化 D^{-1/2} A D^{-1/2}
E32 列了 A 求和 / B 取平均 / C 邻均之和 三条路。
但归一化不是只能放一侧，也可以两边各放一个 D^{-1/2}：

  D 对称归一化  s(v) ∝ sum_{u~v} s(u)/sqrt(deg v * deg u)

解为 s = sqrt(d) * x_A（x_A 为 A 的 Perron 向量），与 A 差一个逐点因子 sqrt(d)，
序因此可能改变。本脚本口径与 E32 完全一致（closure/cut/quantum 各 7000 步、分量 >=3 点、
度不全等），判定 D 是否被 A/C 覆盖；若不被覆盖，则 E32 的三选一不完整。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def iterate(fn, k, rounds=80000, tol=1e-16):
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        y = fn(x)
        mx = max(y)
        if mx <= 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < tol:
            return y
        x = y
    return x


def same_order(u, v, tol=1e-12):
    """两向量是否给出同一序（并列结构也要一致）。"""
    n = len(u)
    for i in range(n):
        for j in range(i + 1, n):
            d1 = u[i] - u[j]
            d2 = v[i] - v[j]
            if abs(d1) <= tol and abs(d2) <= tol:
                continue
            if abs(d1) <= tol or abs(d2) <= tol:
                return False
            if (d1 > 0) != (d2 > 0):
                return False
    return True


def main():
    print("=" * 78)
    print("E33 第四种写法：对称归一化（归一化放两侧）")
    print("=" * 78)
    stat = {"n": 0, "AB": 0, "AC": 0, "AD": 0, "CD": 0, "BD": 0, "Dnew": 0}
    example = None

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
                continue  # 正则分量
            stat["n"] += 1

            xA = iterate(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)
            sB = [1.0] * k
            sC = [t / max(d) for t in d]
            rt = [t ** 0.5 for t in d]
            sD = [rt[i] * xA[i] for i in range(k)]

            ab, ac, ad = same_order(xA, sB), same_order(xA, sC), same_order(xA, sD)
            cd, bd = same_order(sC, sD), same_order(sB, sD)
            stat["AB"] += ab
            stat["AC"] += ac
            stat["AD"] += ad
            stat["CD"] += cd
            stat["BD"] += bd
            if not ad and not cd:
                stat["Dnew"] += 1
                if example is None:
                    example = (mode, k, grp, d, xA, sD)

    n = stat["n"]
    print("\n  非正则分量 %d 个（口径同 E32：三模式各 7000 步，分量 >=3 点）" % n)
    print("    两两同序的分量数：")
    print("      A ≡ B : %2d / %d" % (stat["AB"], n))
    print("      A ≡ C : %2d / %d" % (stat["AC"], n))
    print("      A ≡ D : %2d / %d" % (stat["AD"], n))
    print("      C ≡ D : %2d / %d" % (stat["CD"], n))
    print("      B ≡ D : %2d / %d" % (stat["BD"], n))
    print("    D 既不与 A 同序、也不与 C 同序 : %d / %d" % (stat["Dnew"], n))

    if example:
        mode, k, grp, d, xA, sD = example
        print("\n  例（[%s] V=%d），找一个 D 给出第三种序的点对：" % (mode, k))
        found = 0
        for i in range(k):
            for j in range(i + 1, k):
                if d[i] < d[j] and (xA[i] > xA[j]) and (sD[i] < sD[j]) and not same_order(sD, [t / max(d) for t in d]):
                    print("    A：点 %d(deg=%d) > 点 %d(deg=%d)   A 说度小的更大" % (grp[i], d[i], grp[j], d[j]))
                    print("    C：度序                           C 说点 %d 更小" % grp[i])
                    print("    D：点 %d %.4f < 点 %d %.4f        D 与 A 反、与 C 不同" % (
                        grp[i], sD[i], grp[j], sD[j]))
                    found = 1
                    break
            if found:
                break

    print("\n" + "-" * 78)
    if stat["Dnew"] > 0:
        print("  ⇒ D 在 %d/%d 个非正则分量上给出第三序：E32 的三选一不完整。" % (stat["Dnew"], n))
    else:
        print("  ⇒ D 的序被 A 或 C 覆盖，三选一在序层面已穷尽。")
    print("  ⇒ 但归一化放在哪一侧（左/右/两侧）本身是独立于函数形式的自由度。")


if __name__ == "__main__":
    main()
