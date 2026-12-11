# -*- coding: utf-8 -*-
"""H6 对照臂：在命题4 自己的对象上做同一个"解体"测试

H6 主臂在三维接触团上得到解体点 0.76–0.91，远高于 1/3。是阈值错，还是对象错？
这里换成理论自己写的对象——二维闭合三角剖分壳（正二十面体细分球面），
同一套"移除顶点 → 剩余面片是否碎开"的判据，看阈值落在哪里。

若二维壳也给不出 1/3，则结论是：1/3 不是连通性阈值，而是曲率容量阈值
（d0 ≤ 6 那条），两种"解体"不是同一个机制。
"""
import json
import random


def icosphere(subdiv=3):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0),
         (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
         (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
         (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [tuple(c / sum(x * x for x in p) ** 0.5 for c in p) for p in V]
    for _ in range(subdiv):
        cache = {}
        nF = []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k in cache:
                return cache[k]
            m = tuple((V[a][i] + V[b][i]) / 2 for i in range(3))
            n = sum(c * c for c in m) ** 0.5
            V.append(tuple(c / n for c in m))
            cache[k] = len(V) - 1
            return cache[k]

        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nF += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = nF
    return V, F


def largest_patch(removed, F):
    alive = [k for k, f in enumerate(F)
             if not (f[0] in removed or f[1] in removed or f[2] in removed)]
    if not alive:
        return 0.0
    edge_owner = {}
    for k in alive:
        a, b, c = F[k]
        for e in ((a, b), (b, c), (c, a)):
            edge_owner.setdefault((min(e), max(e)), []).append(k)
    parent = {k: k for k in alive}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for k, fs in edge_owner.items():
        for x in range(1, len(fs)):
            a, b = find(fs[0]), find(fs[x])
            if a != b:
                parent[a] = b
    cnt = {}
    for k in alive:
        r = find(k)
        cnt[r] = cnt.get(r, 0) + 1
    return max(cnt.values()) / len(alive)


def main():
    V, F = icosphere(3)
    n = len(V)
    E = set()
    for a, b, c in F:
        for e in ((a, b), (b, c), (c, a)):
            E.add((min(e), max(e)))
    print("=" * 78)
    print("H6 对照臂：二维闭合三角剖分壳  顶点 %d  面 %d  边 %d  平均度 %.2f  欧拉 %d"
          % (n, len(F), len(E), 2 * len(E) / n, n - len(E) + len(F)))
    print("=" * 78)
    trials = 10
    stars = []
    for t in range(trials):
        rg = random.Random(7000 + t)
        order = list(range(n))
        rg.shuffle(order)
        removed = set()
        star = None
        for step, v in enumerate(order, 1):
            removed.add(v)
            lf = largest_patch(removed, F)
            if star is None and lf < 0.5:
                star = step / n
                break
        if star:
            stars.append(star)
    stars.sort()
    med = stars[len(stars) // 2] if stars else None
    print("  解体点 ρ_N：中位 %s  区间 %s–%s（%d/%d 次触到）"
          % ("%.3f" % med if med else "未触到",
             "%.2f" % stars[0] if stars else "—",
             "%.2f" % stars[-1] if stars else "—",
             len(stars), trials))
    print("  对照：理论值 1/3 = 0.333；三角格点渗流 p_c(占据)=0.5 → 移除 0.5")
    json.dump({"V": n, "F": len(F), "rho_median": med, "all": stars},
              open("h6b_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("  h6b_report.json 已写")


if __name__ == "__main__":
    main()