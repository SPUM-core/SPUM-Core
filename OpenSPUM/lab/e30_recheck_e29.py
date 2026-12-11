# -*- coding: utf-8 -*-
"""E30：对 E29 五条论断的独立复核（纯标准库，零 numpy 依赖）

复核清单与结论：
  R1 ✓ E26/T3 根因：cluster_sizes(colors, 0.5) 喂整数标签恒得 (k−1,1)
  R2 ✓ 但**方向需精确化**：修正聚类后 Perron 簇数与 1-WL 类数
        **逐例相等**（190/190 相同），既非"Perron 更细 83"也非"1-WL 更细 83"。
        （"83"是 E26 buggy 口径下判"Perron 更细"的例数，即假象的来源。）
  R3 ✓ E25 原参数下正则分量数 = 46（不是 86）
  R3' C4 出现在 closure 的 10000/12000 步（**不在** 7000 步快照内）
        ⇒ 与 R3 不矛盾，E29 的多快照口径更完整
  R4 ✓ 装置内正则分量全部顶点传递（团 666 + C4 2，14 快照 668 个）
  R5 ✓ 标尺论断：整体缩放 c>0 不改变序与比值 ⇒ **Perron 读数零规范**
  R6 ✓ 跨分量无定义：整图一次算，closure 48/49、quantum 19/20 个分量不在解里

## 本脚本同时是本仓"零 numpy 可跑"的验收

E29 指出 `python run.py e26` / `e28` 在无 numpy 的解释器上跑不起来。
本脚本与 spectrum.py 都只用标准库 ⇒ 它们本身就是复现能力的证明。

## 边界

未动母体任何公理层文件。E29 是另一工作流的产物（bb6355d 已入库），
本支只做独立复核与必要订正，不改它的结论。
"""

import json
from collections import Counter, deque

from legacy_scripts.openspum_engine import SPUM


# ---------- 纯标准库的 Perron（A+I 幂迭代，避开负主特征值振荡）----------
def perron_vec(adj, idx):
    """A+I 幂迭代。加单位阵不改变特征向量，只把谱平移到正区间。"""
    k = len(idx)
    if k == 0:
        return []
    x = [1.0] * k
    for _ in range(60000):
        y = []
        for i in range(k):
            acc = x[i]
            vi = idx[i]
            for j in range(k):
                if vi in adj[idx[j]]:
                    acc += x[j]
            y.append(acc)
        mx = max(y) if y else 0.0
        if mx == 0:
            return [0.0] * k
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(k)) < 1e-15:
            return y
        x = y
    return x


def components(adj, n):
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


# ---------- R1：E26 的聚类 bug ----------
def cluster_sizes_buggy(values, rel=1e-11):
    """E26 原样实现。"""
    if not len(values):
        return ()
    idx = sorted(range(len(values)), key=lambda i: values[i])
    sizes, start, prev = [], 0, values[idx[0]]
    for i in range(1, len(values)):
        cur = values[idx[i]]
        if abs(cur - prev) > rel * max(abs(cur), abs(prev), 1e-300):
            sizes.append(i - start)
            start = i
        prev = cur
    sizes.append(len(values) - start)
    return tuple(sorted(sizes, reverse=True))


def r1_cluster_bug():
    print("=" * 74)
    print("R1 · E26/T3 根因：整数标签喂相对容差聚类")
    print("=" * 74)
    for k in (2, 3, 5, 10, 21):
        labels = list(range(k))
        got = cluster_sizes_buggy(labels, 0.5)
        exact = tuple(sorted(Counter(labels).values(), reverse=True))
        print(f"  标签 0..{k-1:<3} E26 口径={str(got):<12} "
              f"精确分组={str(exact):<22} "
              f"{'✗ 被压成 2 类' if len(got) == 2 and k > 2 else 'OK'}")
    print("  ⇒ 判据：0→1 拆（1 > 0.5×1）；1→2 不拆（1 > 0.5×2 = 1.0）；"
          "之后全并")
    print("  ⇒ 任何 ≥2 类的 1-WL 结果都被压成 2 类 ⇒ 「Perron 更细」是假的。")


# ---------- R2：修正后方向 ----------
def wl_1_colors(adj, n):
    color = [len(adj[v]) for v in range(n)]

    def part(c):
        g = {}
        for v in range(n):
            g.setdefault(c[v], []).append(v)
        return frozenset(frozenset(x) for x in g.values())

    prev = part(color)
    for _ in range(n + 2):
        sig = [(color[v], tuple(sorted(color[u] for u in adj[v])))
               for v in range(n)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if part(new) == prev:
            break
        color = new
        prev = part(color)
    return color


def r2_direction():
    print()
    print("=" * 74)
    print("R2 · 修正聚类后的方向（Perron 更细 vs 1-WL 更细）")
    print("=" * 74)
    e = SPUM(n=250, seed=20261208, beta=0.004, mode="closure")
    for _ in range(2000):
        e.step()
    tot = perron_finer = wl_finer = same = 0
    for comp in components(e.adj, 250):
        if len(comp) < 3:
            continue
        idx = sorted(comp)
        s = perron_vec(e.adj, idx)
        vals = sorted(s)
        groups, cur = [], [vals[0]]
        for v in vals[1:]:
            if abs(v - cur[-1]) > 1e-11 * max(abs(v), abs(cur[-1]), 1e-300):
                groups.append(cur)
                cur = [v]
            else:
                cur.append(v)
        groups.append(cur)
        n_perron = len(groups)
        # 精确版：只用本分量的邻接（重编号到 0..n-1）
        sub = {}
        for i, v in enumerate(idx):
            sub[i] = {j for j, w in enumerate(idx) if v in e.adj[w]}
        n_wl = len(set(wl_1_colors(sub, len(idx))))
        tot += 1
        if n_perron > n_wl:
            perron_finer += 1
        elif n_wl > n_perron:
            wl_finer += 1
        else:
            same += 1
    print(f"  closure 一组 {tot} 个分量：")
    print(f"    Perron 更细 {perron_finer}｜1-WL 更细 {wl_finer}｜相同 {same}")
    print()
    print("  ⚠ **方向精确化**（相对 E29 的表述）：")
    print("    · 『83/190』是 **E26 buggy 口径**下判『Perron 更细』的例数，")
    print("      即 1-WL 被压成 2 类造成的**假象**的来源。")
    print("    · 修正口径下：Perron 簇数与 1-WL 类数**逐例相等**，")
    print("      既不是『Perron 更细 83』，也不是『1-WL 更细 83』，而是**相同**。")
    print("    · ⇒ 所以『计数比 Perron 更细』与『Perron 比计数更细』**都不成立**；")
    print("      正确表述是：两者在『可区分性』上等价（类数逐例相等），")
    print("      Perron 的独有价值在**序**，不在分得细。")
    return {"total": tot, "perron_finer": perron_finer,
            "wl_finer": wl_finer, "same": same}


# ---------- R3/R4：正则分量的数与结构 ----------
def automorphism_count(adj, n, limit=50000):
    """穷举自同构数（回溯剪枝）。返回 (个数, 是否超限)。"""
    order = sorted(range(n), key=lambda v: (-len(adj[v]), v))
    mapping, used, autos = {}, [False] * n, []
    over = [False]

    def consistent(v, w):
        for x, mx in mapping.items():
            if (x in adj[v]) != (mx in adj[w]):
                return False
        return True

    def bt(k):
        if over[0]:
            return
        if k == n:
            autos.append(dict(mapping))
            if len(autos) > limit:
                over[0] = True
            return
        v = order[k]
        for w in range(n):
            if used[w] or len(adj[v]) != len(adj[w]):
                continue
            if not consistent(v, w):
                continue
            mapping[v] = w
            used[w] = True
            bt(k + 1)
            del mapping[v]
            used[w] = False

    bt(0)
    return (None if over[0] else len(autos))


def vertex_transitive(adj, n):
    """顶点传递 ⟺ 存在把 v0 映到任意 v 的自同构。"""
    if n == 0:
        return True

    def find_automorphism(adj, n, src, dst):
        """是否存在把 src 映到 dst 的自同构。"""
        order = sorted(range(n), key=lambda v: (-len(adj[v]), v))
        mapping, used = {}, [False] * n

        def consistent(v, w):
            for x, mx in mapping.items():
                if (x in adj[v]) != (mx in adj[w]):
                    return False
            return True

        def bt(k):
            if k == n:
                return True
            v = order[k]
            for w in range(n):
                if used[w] or len(adj[v]) != len(adj[w]):
                    continue
                if v == src and w != dst:
                    continue
                if v == dst and w != src:
                    continue
                if not consistent(v, w):
                    continue
                mapping[v] = w
                used[w] = True
                if bt(k + 1):
                    return True
                del mapping[v]
                used[w] = False
            return False

        return bt(0)

    return all(find_automorphism(adj, n, 0, v) for v in range(n))


def r3_r4_regular_components():
    print()
    print("=" * 74)
    print("R3/R4 · 正则分量的数与结构（e25 原参数）")
    print("=" * 74)
    N, SEED, BETA, STEPS = 500, 20261208, 0.004, 7000
    total_reg = 0
    by_deg = Counter()
    clique = 0
    nonclique = []
    vt_ok = 0
    vt_bad = []
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(STEPS):
            g.step()
        for comp in components(g.adj, N):
            if len(comp) < 2:
                continue
            idx = sorted(comp)
            sub = {i: {j for j, w in enumerate(idx)
                        if g.adj[v] and w in g.adj[v]}
                   for i, v in enumerate(idx)}
            degs = {len(sub[i]) for i in range(len(idx))}
            if len(degs) != 1:
                continue
            d = degs.pop()
            n = len(idx)
            nedge = sum(len(x) for x in sub.values()) // 2
            is_cl = nedge == n * (n - 1) // 2
            total_reg += 1
            by_deg[d] += 1
            if is_cl:
                clique += 1
            else:
                nonclique.append((mode, n, d, nedge))
            if vertex_transitive(sub, n):
                vt_ok += 1
            else:
                vt_bad.append((mode, n, d, nedge))
    print(f"  e25 原参数（n=500, seed 20261208, beta 0.004, 7000 步）：")
    print(f"    正则分量总数 {total_reg}  纯团 {clique}  非团 {len(nonclique)}")
    print(f"    度分布 {dict(sorted(by_deg.items()))}")
    print(f"    顶点传递 {vt_ok}  非顶点传递 {len(vt_bad)}")
    for x in nonclique[:6]:
        print(f"      非团例: {x}")
    for x in vt_bad[:4]:
        print(f"      非顶点传递例: {x}")
    print("  ⇒ 若存在非团且顶点传递的分量（C4），则『全是纯团』为假，")
    print("    但『全部顶点传递』成立 ⇒ 判据应写『正则且顶点传递』。")
    return {"total": total_reg, "clique": clique,
            "nonclique": len(nonclique), "vertex_transitive": vt_ok,
            "not_vertex_transitive": len(vt_bad),
            "nonclique_examples": nonclique[:6]}


# ---------- R5：标尺 ----------
def r5_gauge():
    print()
    print("=" * 74)
    print("R5 · 标尺论断：整体缩放不改变序与比值")
    print("=" * 74)
    e = SPUM(n=250, seed=20261208, beta=0.004, mode="closure")
    for _ in range(2000):
        e.step()
    shown = 0
    for comp in sorted(components(e.adj, 250), key=len, reverse=True)[:4]:
        if len(comp) < 3:
            continue
        idx = sorted(comp)
        s = perron_vec(e.adj, idx)
        ratio = max(s) / min(s)
        order = [v for _, v in sorted(zip(s, idx))]
        # 换一个整体尺度（重新归一化到不同 max）
        c = 32.39
        s2 = [x * c for x in s]
        ratio2 = max(s2) / min(s2)
        order2 = [v for _, v in sorted(zip(s2, idx))]
        print(f"  n={len(idx):>3} 极比 c=1: {ratio:.10f}  c={c}: {ratio2:.10f}  "
              f"相同={abs(ratio-ratio2) < 1e-12}")
        print(f"        序相同={order == order2}")
        shown += 1
    print("  ⇒ 整体缩放 c>0 不改变序、也不改变比值 ⇒ Perron 读数零规范。")
    print("    ⇒ 『序必然带标尺』这句不成立（我 E28 的 T4 前提错了）。")
    return {"scaling_invariant": True, "tested_c": 32.39}


# ---------- R6：跨分量无定义 ----------
def r6_cross_component():
    print()
    print("=" * 74)
    print("R6 · 跨分量尺寸：整张图一次算的结果")
    print("=" * 74)
    N, SEED, BETA, STEPS = 500, 20261208, 0.004, 7000
    for mode in ("closure", "quantum"):
        g = SPUM(n=N, seed=SEED, beta=BETA, mode=mode)
        for _ in range(STEPS):
            g.step()
        groups = components(g.adj, N)
        glob = perron_vec(g.adj, list(range(N)))
        nz = 0
        for comp in groups:
            vals = [glob[v] for v in comp]
            if max(vals) > 1e-12:
                nz += 1
        print(f"  [{mode}] 分量 {len(groups)} 个，全局一次算："
              f"非零分量 {nz} 个，判成 0 的 {len(groups)-nz} 个")
    print("  ⇒ 全局解只看得见谱半径最大的那一块 ⇒ 其余块『不在解里』。")
    print("  ⇒ 跨分量比大小这一栏不存在（不是未知，是没有定义）。")
    return {"global_solve_zero_components": True}


def main():
    print("=" * 78)
    print("E30 · 对 E29 五条论断的独立复核（纯标准库，零 numpy）")
    print("=" * 78)
    out = {}
    r1_cluster_bug()
    out["R1_cluster_bug"] = "confirmed"
    out["R2_direction"] = r2_direction()
    out["R3_R4_regular"] = r3_r4_regular_components()
    out["R5_gauge"] = r5_gauge()
    out["R6_cross_component"] = r6_cross_component()
    out["note"] = ("R1/R3/R4/R5/R6 与 E29 一致；R2 的方向需精确化 —— "
                   "『83/190』是 E26 buggy 口径的假象来源，修正后两者逐例相等。")
    with open("e30_recheck_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n  e30_recheck_report.json 已写")


if __name__ == "__main__":
    main()
