# -*- coding: utf-8 -*-
"""E29c 同一条定性结论在多个快照上的稳定性 + 计数口径

外部报告称"装置内 86 个正则分量全部是纯团（度=2:73、度=3:9、度=4:4）"。
我用 e25 的原参数（n=500, seed=20261208, beta=0.004, 7000 步）数出来是 46 个
（度=2:31、度=3:4、度=4:2、度=1:6、度=5:2、度=6:1）。

定性结论（正则 ⇒ 纯团）复现；计数不复现。所以这里做两件事：
  1  一次跑到底，沿途每 1000 步取一个快照，看"正则非团"会不会在某个快照出现
  2  把每个快照的计数打出来，说明 86 这类数字是口径/快照的函数
"""

from collections import Counter

from legacy_scripts.openspum_engine import SPUM

N = 500
SEED = 20261208
BETA = 0.004
STEPS = 14000
SNAP = 1000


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


def scan(g):
    groups = comps(g.adj, N)
    reg = 0
    clique = 0
    bad = []
    by_deg = Counter()
    for grp in groups:
        degs = {len(g.adj[v]) for v in grp}
        if len(degs) != 1:
            continue
        reg += 1
        k = len(grp)
        m = sum(len(g.adj[v]) for v in grp) // 2
        if m == k * (k - 1) // 2:
            clique += 1
            by_deg[k - 1] += 1
        else:
            bad.append((k, degs.pop(), m))
    return len(groups), reg, clique, by_deg, bad


def main():
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        print(f"\n[{mode}] 逐千步快照")
        print(f"  {'步':>6} {'分量':>5} {'正则':>5} {'其中纯团':>8} {'度分布':<34} 正则非团")
        total_reg = 0
        total_clq = 0
        any_bad = []
        for step in range(1, STEPS + 1):
            g.step()
            if step % SNAP == 0:
                nc, reg, clq, by_deg, bad = scan(g)
                total_reg += reg
                total_clq += clq
                dist = ",".join(f"{d}:{c}" for d, c in sorted(by_deg.items()))
                print(f"  {step:>6} {nc:>5} {reg:>5} {clq:>8} {dist:<34} {len(bad)}")
                if bad:
                    any_bad.extend(bad)
        print(f"  快照累计：正则 {total_reg} 个，其中纯团 {total_clq} 个")
        if any_bad:
            print(f"  ⚠ 出现正则非团分量 {len(any_bad)} 个：{any_bad[:8]}")
        else:
            print("  ⇒ 全部快照零例外：正则 ⇒ 纯团。")


if __name__ == "__main__":
    main()