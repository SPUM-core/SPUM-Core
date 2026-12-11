# -*- coding: utf-8 -*-
"""E29b 装置侧复核：三个模式里，正则分量是不是全部是纯团

外部报告称"装置内 86 个正则分量全部是纯团（度=2 团 73、度=3 团 9、度=4 团 4）"。
这话如果成立，那么本装置上"正则 ⇒ 顶点传递"恰好成立，
E25 那条"极比 1.000 ⇒ 没有大小差别"的读法结果就对——但理由是装置事实，不是定理。
本脚本自己数一遍。
"""

from collections import Counter, defaultdict

from legacy_scripts.openspum_engine import SPUM

N = 500
SEED = 20261208
BETA = 0.004
STEPS = 7000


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


def main():
    grand_reg = 0
    grand_clique = 0
    detail = Counter()
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(STEPS):
            g.step()
        groups = comps(g.adj, N)
        n_reg = 0
        n_reg_clique = 0
        deg_of_clique = Counter()
        nonreg = 0
        bad = []
        for grp in groups:
            degs = {len(g.adj[v]) for v in grp}
            if len(degs) == 1:
                n_reg += 1
                m = sum(len(g.adj[v]) for v in grp) // 2
                k = len(grp)
                if m == k * (k - 1) // 2:
                    n_reg_clique += 1
                    deg_of_clique[k - 1] += 1
                else:
                    bad.append((k, sorted(degs), m))
            else:
                nonreg += 1
        print(f"\n[{mode}] 分量 {len(groups)} 个"
              f"  V={sum(1 for v in range(N) if g.adj[v])}"
              f"  E={len(g.edges())}")
        print(f"  正则分量 {n_reg} 个，其中纯团 {n_reg_clique} 个，非团 {len(bad)} 个")
        print(f"  正则纯团按「每点度数」分档：{dict(sorted(deg_of_clique.items()))}")
        if bad:
            print(f"  ⚠ 正则但非团的分量（E27 型反例的候选）：{bad[:6]}")
        print(f"  非正则分量 {nonreg} 个")
        grand_reg += n_reg
        grand_clique += n_reg_clique
        detail.update(deg_of_clique)
    print("\n" + "=" * 66)
    print(f"三个模式合计：正则分量 {grand_reg} 个，其中纯团 {grand_clique} 个")
    print(f"按度数分档：{dict(sorted(detail.items()))}")
    if grand_reg == grand_clique:
        print("⇒ 正则 ⇒ 纯团，在本装置上零例外。")
        print("⇒ 「Perron 平」在本装置上确实等价于「真不可区分」，")
        print("   但这是装置事实（随机过程只长出团），不是定理。")


if __name__ == "__main__":
    main()