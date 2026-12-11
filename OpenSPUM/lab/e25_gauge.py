# -*- coding: utf-8 -*-
"""E25 标尺显式化：判据按"规范不变 / 规范依赖"重分类，并只用不变的重算一遍

作者的纠正（本轮）：
  · 尺寸是相互定义的；
  · 网络就是全部；球体内部不在网络之中；
  · 对任一球体来说，它无所谓大小。

后果：
  "球有半径、半径相同"这个口径要撤。于是凡用到长度、"半径"、"不重叠/硬心"的判据
  全部变成**规范依赖**——它们偷偷假设了一个标尺，不能混进拓扑判据。

本脚本做三件事：
  A 判据清册：逐条标出它用到什么、规范不变还是依赖。
  B 只用规范不变的判据重算三模式（计数、相等、连通、维数——不出现长度）。
  C "尺寸相互定义"的可算形式：邻接矩阵主特征向量（Perron）。
    方程 s(v) ∝ Σ_{u~v} s(u) 是齐次的 ⇒ 整体缩放是规范自由度 ⇒ 没有绝对大小。
    这不是推导出来的"真大小"，是**显式声明的规范选择**——正是"把标尺标出来"。
    读数只取比值与序。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

import sys
sys.setrecursionlimit(100000)


# ---------------- 判据清册 ----------------
REGISTER = [
    ("等距比 d/(r_i+r_j)", "半径", "D", "撤", "E13 用它对等距做读数；半径一撤，读数失效"),
    ("面扇上限 5（弦长推导）", "硬心/不重叠", "D", "撤", "5 是装置给球装硬心的产物，不是理论天花板"),
    ("正单纯形秩 k≤3", "只有'两两相等'", "I", "留", "E15 的 Gram 秩验证，只用相等与维数"),
    ("net = E−(3V−6)", "计数 + 维数3", "I", "留", "依赖维数 3，不依赖长度"),
    ("开口账 b−3", "纯计数", "I", "留", "E17，5 例校准全对"),
    ("三角属于几个体", "纯计数", "I", "留", "E21 升维判据"),
    ("χ₂ = V−E+F", "纯计数", "I", "留", ""),
    ("χ₃ = V−E+F−T", "纯计数", "I", "留", "3-ball 必须是 1"),
    ("体团（共享面连通）", "纯计数", "I", "留", "E22"),
    ("最大团 K_k", "纯计数", "I", "留", "三维可嵌入上限 K4，靠维数不靠长度"),
    ("E/V、E/n（密度）", "计数比值", "I", "留但只读比值", "绝对尺寸随 n 变，比值才是内容"),
    ("Perron 主特征向量", "纯网络", "I(至一个缩放)", "新增", "尺寸相互定义的显式规范形式，只读比值与序"),
]


def part_a():
    print("=" * 76)
    print("A 判据清册：用了什么，规范不变还是依赖")
    print("=" * 76)
    print(f"  {'判据':<26}{'用到的':<16}{'规范':<6}{'处置':<8}备注")
    for name, uses, gauge, act, note in REGISTER:
        tag = "不变" if gauge.startswith("I") else "依赖"
        print(f"  {name:<26}{uses:<16}{tag:<6}{act:<8}{note}")
    d = [r for r in REGISTER if r[2] == "D"]
    print(f"\n  → 规范依赖 {len(d)} 条，全部标红：{', '.join(r[0] for r in d)}")


# ---------------- B 只用规范不变的判据 ----------------
def edge_faces(g):
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def enum_k4(g):
    k4 = set()
    for a in range(g.n):
        for b in g.adj[a]:
            if a < b:
                for c in (g.adj[a] & g.adj[b]):
                    if b < c:
                        for d in (g.adj[a] & g.adj[b] & g.adj[c]):
                            if c < d:
                                k4.add((a, b, c, d))
    return sorted(k4)


def part_b(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    V = sum(1 for v in range(g.n) if g.adj[v])
    es = g.edges()
    tris = triangles(g)
    comps = components(g)
    k4 = enum_k4(g)
    deg = Counter(len(g.adj[v]) for v in range(g.n) if g.adj[v])
    inc = edge_faces(g)
    return {"mode": mode, "V": V, "E": len(es), "F": len(tris),
            "comps": len(comps), "T_body": len(k4),
            "faces_per_edge": dict(sorted(Counter(inc.get(e, 0) for e in es).items())),
            "degree_hist": dict(sorted(deg.items()))}


# ---------------- C 尺寸相互定义：Perron ----------------
def perron(g, nodes):
    ns = sorted(nodes)
    idx = {v: i for i, v in enumerate(ns)}
    m = len(ns)
    x = [1.0] * m
    for _ in range(800):
        y = [0.0] * m
        for v in ns:
            i = idx[v]
            acc = x[i]                     # A+I，避开二部图的周期振荡
            for w in g.adj[v]:
                if w in idx:
                    acc += x[idx[w]]
            y[i] = acc
        mx = max(y) or 1.0
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(m)) < 1e-13:
            x = y
            break
        x = y
    return {ns[i]: x[i] for i in range(m)}


def spearman(a, b):
    def rank(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[s[k]] = avg
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((ra[i] - ma) * (rb[i] - mb) for i in range(n))
    da = sum((ra[i] - ma) ** 2 for i in range(n)) ** 0.5
    db = sum((rb[i] - mb) ** 2 for i in range(n)) ** 0.5
    return num / (da * db) if da * db else 0.0


def part_c(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    print(f"\n  [{mode}] 尺寸相互定义（Perron，只读比值与序）")
    rows = []
    for c in sorted(components(g), key=len, reverse=True)[:6]:
        if len(c) < 3:
            continue
        s = perron(g, c)
        vals = list(s.values())
        mn, mx = min(vals), max(vals)
        dg = [len(g.adj[v]) for v in sorted(c)]
        rho = spearman([s[v] for v in sorted(c)], dg)
        rows.append({"size": len(c), "ratio": mx / mn, "rho_deg": rho,
                     "flat": mx / mn < 1.001, "deg_span": (min(dg), max(dg))})
        print(f"    分量 {len(c):>3} 节点｜s 的极比 {mx / mn:>7.3f}"
              f"｜与度的秩相关 ρ={rho:+.3f}｜度 {min(dg)}–{max(dg)}"
              f"{'（完全平：全对称）' if mx / mn < 1.001 else ''}")
    flat = sum(1 for r in rows if r["flat"])
    print(f"    → {len(rows)} 个分量里 s 完全平的有 {flat} 个")
    return rows


def main():
    part_a()
    print()
    print("=" * 76)
    print("B 只用规范不变的判据重算（不出现长度）")
    print("=" * 76)
    B = [part_b(m) for m in ("closure", "cut", "quantum")]
    for r in B:
        print(f"\n  [{r['mode']}] V={r['V']} E={r['E']} F={r['F']}"
              f" 分量={r['comps']} 体(K4)={r['T_body']}")
        print(f"    边上面数分布 {r['faces_per_edge']}")
        print(f"    度分布 {r['degree_hist']}")
    print()
    print("=" * 76)
    print("C 尺寸相互定义：Perron（显式声明的规范，只读比值与序）")
    print("=" * 76)
    C = {m: part_c(m) for m in ("closure", "cut", "quantum")}
    json.dump({"B": B, "C": C}, open("e25_gauge.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e25_gauge.json 已写")


if __name__ == "__main__":
    main()