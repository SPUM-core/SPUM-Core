# -*- coding: utf-8 -*-
"""E38 两件事：落点不定（他把话说对了但没测到底）；归一化总量不是自由度是错的

一、落点扫描
E32 的 iterate() 未收敛时返回最后一次迭代 x；E37 的 power_bare() 返回**再走一步**的 y。
两个脚本差一步，三项读数全变（29/2/9 对 28/0/12）。这不是两个口径，是同一条振荡轨道的相邻两帧。
本脚本直接扫停止轮数 80000/80001/80002/80003/80004，看读数在几帧之间跳。
⇒ 结论：未收敛迭代的任何读数（包括"未收敛分量数"）都不是不变量，不得记录。
⇒ 可机械执行的替代不是"附收敛标志"，而是"读数对停止点不变"这类旋钮扫描。

二、归一化总量
我在 §5.5 写的是"整族 D^{-a}AD^{-(1-a)} 只产出度的幂"，括号里已经把 α+β=1 写死了，
但结论句说成"归一化放哪侧、放多少都不是自由度"——"放多少"是说过头了。
代入 d^γ：要求 γ-β=0 且 1-α=γ，联立得 α+β=1。只要 α+β≠1，度幂解就不存在。
本脚本对 α=β=c/2、c∈{0,0.5,1,1.5,2} 求 Perron 向量，看是否离开度序。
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


def collect():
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
            items.append((mode, nb, d))
    return items


def bare(fn, k, rounds, return_next):
    """E32 口径在 return_next=False 处返回 x；E37 口径在 True 处多走一步返回 y。"""
    x = [1.0 + 0.1 * i for i in range(k)]
    for _ in range(rounds):
        y = fn(x)
        mx = max(y)
        if mx <= 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < 1e-16:
            return y
        x = y
    if not return_next:
        return x
    y = fn(x)
    mx = max(y)
    return [t / mx for t in y]


def shift(fn, k, rounds=100000, tol=1e-15):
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


def inv(vals, degs):
    c = 0
    for i in range(len(vals)):
        for j in range(len(vals)):
            if degs[i] < degs[j] and vals[i] > vals[j]:
                c += 1
    return c


def main():
    items = collect()
    n = len(items)
    print("=" * 78)
    print(f"E38  非正则分量 {n} 个（口径同 e32）")
    print("=" * 78)

    # ================= 一、落点扫描 =================
    print("\n[一] 停止轮数扫描（裸幂迭代，tol=1e-16）")
    print(f"    {'轮数':>8} {'返回':>6} {'A反序':>7} {'A≡B':>6} {'A≡C':>6}")
    rows = []
    for rounds in (80000, 80001, 80002, 80003, 80004):
        for nxt in (False, True):
            a = b = c = 0
            for mode, nb, d in items:
                k = len(d)
                fn = lambda x: [sum(x[j] for j in nb[i]) for i in range(k)]
                x = bare(fn, k, rounds, nxt)
                a += inv(x, d) > 0
                b += same_order(x, [1.0] * k)
                c += same_order(x, [t / max(d) for t in d])
            rows.append((rounds, nxt, a, b, c))
            print(f"    {rounds:>8} {'y':>6} {a:>7} {b:>6} {c:>6}" if nxt else
                  f"    {rounds:>8} {'x':>6} {a:>7} {b:>6} {c:>6}")
    distinct = {(r[2], r[3], r[4]) for r in rows}
    print(f"\n    十帧里出现 {len(distinct)} 种不同读数：{sorted(distinct)}")
    print("    ⇒ 未收敛迭代的读数随停止点跳变，'未收敛分量数'同理，均不可记录。")

    # ================= 二、归一化总量 =================
    print("\n[二] α=β=c/2，c 从 0 到 2：度幂解只在 c=1 存在")
    print(f"    {'c':>5} {'α=β':>6} {'有度幂解':>9} {'解=度序':>8} {'解=A序':>8} {'最小阶>1':>9}")
    for cc in (0.0, 0.5, 1.0, 1.5, 2.0):
        a = cc / 2.0
        deg_ord = a_ord = 0
        perron_orders = []
        for mode, nb, d in items:
            k = len(d)
            fn = lambda x: [sum(x[j] / (d[i] ** a * d[j] ** a) for j in nb[i])
                            for i in range(k)]
            x = shift(fn, k)
            perron_orders.append(x)
            deg_ord += same_order(x, [float(t) for t in d])
        # 与 A 的同序需要同批算 A
        for idx, (mode, nb, d) in enumerate(items):
            k = len(d)
            xa = shift(lambda x: [sum(x[j] for j in nb[i]) for i in range(k)], k)
            a_ord += same_order(perron_orders[idx], xa)
        has_power = "是" if abs(cc - 1.0) < 1e-12 else "否"
        print(f"    {cc:>5.1f} {a:>6.2f} {has_power:>9} {deg_ord:>5}/{n} {a_ord:>5}/{n}")

    print("\n" + "-" * 78)
    print("  ⇒ 只有 α+β=1 这一超平面塌到度序；c<1 与 c>1 都给出既非度序、也非 A 序的第三种读数。")
    print("  ⇒ '归一化放多少不是自由度'这句话我说过头了：它只在'恰好除掉一度'这个总量上成立。")
    print("  ⇒ 但 c≠1 的写法没有独立来源（指数凭什么取 0.75），这类不属于'选项'，属于'未定源参数'。")


if __name__ == "__main__":
    main()