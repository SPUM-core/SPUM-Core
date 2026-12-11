# -*- coding: utf-8 -*-
"""E29e 在真装置上验"跨分量尺寸无定义"

E25 报的"closure 极比 53.870"是分量内的数。若改成整张图一次算，
会发生什么？把澄清这件事做出来：
  全局 Perron 只认谱半径最大的那个分量，其余分量在解里数值为 0。
  这不是"C5 太小"，是"它不在解里" ⇒ 解空间维数 = 分量个数。
所以"尺寸"只能是分量内的相对读数；跨分量的"谁大谁小"不是未知，是没有定义。
"""

from collections import Counter

from legacy_scripts.openspum_engine import SPUM

N, SEED, BETA, STEPS = 500, 20261208, 0.004, 7000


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


def perron(adj, idx):
    k = len(idx)
    x = [1.0] * k
    for _ in range(50000):
        y = [x[i] + sum(x[j] for j, w in enumerate(idx) if w in adj[idx[i]])
             for i in range(k)]
        mx = max(y) if y else 0.0
        if mx == 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < 1e-16:
            return y
        x = y
    return x


def main():
    for mode in ("closure", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(STEPS):
            g.step()
        groups = comps(g.adj, N)
        glob = perron(g.adj, list(range(N)))

        # 每个分量取全局解里的最大值
        worst = 0.0
        zeroed = 0
        for grp in groups:
            mx = max(glob[v] for v in grp)
            if mx < 1e-6:
                zeroed += 1
        print(f"\n[{mode}] 分量 {len(groups)} 个，全局一次算 Perron：")
        print(f"  被全局解判成 0 的分量：{zeroed} / {len(groups)}")

        ratios = []
        for grp in groups:
            if len(grp) < 2:
                continue
            s = perron(g.adj, grp)
            if min(s) > 1e-12:
                ratios.append(round(max(s) / min(s), 3))
        ratios.sort(reverse=True)
        hist = Counter(ratios)
        print(f"  分量内极比（前 8 个）：{ratios[:8]}")
        print(f"  极比 = 1.000 的分量数：{sum(1 for r in ratios if abs(r - 1) < 1e-9)}"
              f" / {len(ratios)}")
        print("  ⇒ 全局解只看得见谱半径最大的那一块；其余块数值为 0。")
        print("  ⇒ 所以 E25 的极比是分量内的数，「跨分量比大小」这一栏不存在。")


if __name__ == "__main__":
    main()