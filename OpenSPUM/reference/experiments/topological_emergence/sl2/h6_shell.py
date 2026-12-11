# -*- coding: utf-8 -*-
"""H6 外壳解体：开口占比越过阈值，个体是否解体

判据前置见 05_判据_H6.md（跑之前落盘，不事后补）。

对象：h3 卡住态（120 球，接触图单连通块）。
机制：冻结构型，逐个移除球（局部湮灭），移除顺序分"低度优先"与"随机"两种。
解体：剩余图最大连通块 < 剩余节点的 50%。

不改引擎、不加物理参数。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h3_compress as H3


def build(seed=20261208):
    """用 h3 的压缩流程拿到卡住态；h3 内部固定种子，这里只取一次构型。"""
    r, L, x = H3.compress()
    C = H3.overlaps(x, r, L)
    return r, L, x, C


def largest_frac(nodes, edges):
    parent = {v: v for v in nodes}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, j in edges:
        if i in parent and j in parent:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    cnt = {}
    for v in nodes:
        k = find(v)
        cnt[k] = cnt.get(k, 0) + 1
    return (max(cnt.values()) / len(nodes)) if cnt else 0.0


def run(order, C, n):
    """按 order 逐个移除，返回解体点（ρ_N, ρ_E）与曲线。"""
    deg = [0] * n
    adj = [[] for _ in range(n)]
    for i, j in C:
        adj[i].append(j)
        adj[j].append(i)
        deg[i] += 1
        deg[j] += 1
    E0 = len(C)
    removed = set()
    gone_edges = 0
    curve = []
    rho_star = None
    for step, v in enumerate(order, 1):
        gone_edges += sum(1 for u in adj[v] if u not in removed)
        removed.add(v)
        nodes = [u for u in range(n) if u not in removed]
        edges = [(i, j) for i, j in C if i not in removed and j not in removed]
        lf = largest_frac(nodes, edges)
        curve.append({"rho_N": step / n, "rho_E": gone_edges / E0, "largest": lf})
        if rho_star is None and lf < 0.5:
            rho_star = (step / n, gone_edges / E0, step)
        if lf == 0:
            break
    return rho_star, curve


def orders(C, n, trials=10):
    import random
    deg = [0] * n
    for i, j in C:
        deg[i] += 1
        deg[j] += 1
    low = []
    rnd = []
    for t in range(trials):
        rg = random.Random(1000 + t)
        a = sorted(range(n), key=lambda v: (deg[v], rg.random()))
        low.append(a)
        b = list(range(n))
        rg.shuffle(b)
        rnd.append(b)
    return low, rnd, deg


def main():
    print("=" * 78)
    print("H6 外壳解体   判据前置见 05_判据_H6.md")
    print("=" * 78)
    r, L, x, C = build()
    n = len(r)
    print("卡住态：φ=%.3f  球 %d  接触 %d  Z=%.2f  最大接触 %d"
          % (H3.phi_of(r, L), n, len(C), 2 * len(C) / n,
             max(sum(1 for i, j in C if i == v or j == v) for v in range(n))))
    low, rnd, deg = orders(C, n)

    res = {}
    for name, olist in (("低度优先", low), ("随机", rnd)):
        stars = []
        curves = []
        for o in olist:
            st, cv = run(o, C, n)
            if st:
                stars.append(st)
            curves.append(cv)
        if stars:
            rn = sorted(s[0] for s in stars)
            re_ = sorted(s[1] for s in stars)
            med_n = rn[len(rn) // 2]
            med_e = re_[len(re_) // 2]
        else:
            med_n = med_e = None
        res[name] = {"rho_N_median": med_n, "rho_E_median": med_e,
                     "n_trials": len(stars), "spread": rn if stars else []}
        print("  [%s] 解体点 ρ_N 中位 %s（%d/%d 次触到）  ρ_E 中位 %s  区间 %s"
              % (name,
                 "%.3f" % med_n if med_n else "未触到",
                 len(stars), len(olist),
                 "%.3f" % med_e if med_e else "—",
                 ("%.2f–%.2f" % (rn[0], rn[-1])) if stars else "—"))

    print("\n判据核对")
    a, b = res["低度优先"]["rho_N_median"], res["随机"]["rho_N_median"]
    if a is None or b is None:
        print("  A/B/C：至少一种策略未触到解体，无法判")
    else:
        print("  A 表面优先更致命：低度 %.3f vs 随机 %.3f，差 %.3f → %s"
              % (a, b, b - a, "PASS" if b - a > 0.05 else "FAIL"))
        okB = 0.26 <= a <= 0.40
        print("  B 阈值落在 1/3 附近：ρ_N=%.3f ∈[0.26,0.40] → %s"
              % (a, "PASS" if okB else "FAIL"))
        in_perc = abs(a - 0.312) < 0.05
        print("  C 不是普通渗流：与三维点渗流 p_c≈0.312 的差 %.3f → %s"
              % (abs(a - 0.312),
                 "FAIL（与渗流阈值不可区分，1/3 更像渗流常数）" if in_perc
                 else "PASS（与渗流阈值可分）"))
        if abs(a - b) < 0.03 and not (0.26 <= a <= 0.40):
            print("  D 对象域：两策略差 <0.03 且远离 1/3 → 三维实心团与二维壳不是同一件事")

    out = {"state": {"phi": H3.phi_of(r, L), "N": n, "E": len(C),
                     "Z": 2 * len(C) / n}, "res": res}
    json.dump(out, open("h6_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  h6_report.json 已写")


if __name__ == "__main__":
    main()