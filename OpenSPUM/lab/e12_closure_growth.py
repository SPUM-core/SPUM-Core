# -*- coding: utf-8 -*-
"""E12 让基底长出闭合子图

起点：E2a 判「闭合三角剖分 0/43，单分量 2 面边占比最大值 0.000」。
这个 0.000 不只是"合不拢"，是**三角面之间从不共用边**。

先诊断，再动手，不许跳过诊断。

诊断要回答三件事：
  D1 每条边被几个三角共用（分布）。若全为 1，说明三角是"贴"上去的，不是"叠"上去的。
  D2 底有没有 K4。K4 = 4 点两两相连 = 正四面体 = 最小的闭合三角剖分
     （6 条边各被 2 个面共用，χ = 4-6+4 = 2）。没有 K4 就没有最小单元。
  D3 团的最大尺寸。三维里 5 球不能两两相切（G5 实测最大团 4），
     所以图上出现 K5 反而是非物理信号，得盯住。

判据（与 e2a 完全一致，不自造）：
  闭合 = 分量内每条边恰被 2 个三角共用；再验 χ = V-E+F = 2、
  Σ(6-deg)/6 = χ（组合 Gauss-Bonnet 交叉校验）。
"""

import json
import sys
from collections import Counter, defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

N = 500


def edge_face_incidence(g):
    """每条边被几个三角共用（0/1/2/3+）。"""
    owner = defaultdict(int)
    for a, b, c in triangles(g):
        owner[(a, b)] += 1
        owner[(a, c)] += 1
        owner[(b, c)] += 1
    cnt = Counter()
    for a, b in g.edges():
        key = (a, b) if a < b else (b, a)
        cnt[owner.get(key, 0)] += 1
    return cnt, owner


def clique_stats(g):
    """K4 个数与最大团尺寸。"""
    tri = triangles(g)
    k4 = 0
    for a, b, c in tri:
        common = g.adj[a] & g.adj[b] & g.adj[c]
        for d in common:
            if d > c:
                k4 += 1
    # 最大团：从三角出发找共邻，再从 K4 找共邻
    maxk = 3 if tri else (2 if len(g.edges()) else 1)
    for a, b, c in tri:
        common = g.adj[a] & g.adj[b] & g.adj[c]
        for d in common:
            if d > c:
                maxk = max(maxk, 4)
                common4 = (g.adj[a] & g.adj[b] & g.adj[c] & g.adj[d])
                for e in common4:
                    if e > d:
                        maxk = max(maxk, 5)
    return k4, maxk


def closed_report(g):
    """与 e2a 同判据：分量内每条边恰被 2 面共用 → 闭合；再验 χ 与 GB。"""
    comps = [c for c in components(g) if len(c) > 2]
    fs = triangles(g)
    owner = defaultdict(int)
    for a, b, c in fs:
        owner[(a, b)] += 1
        owner[(a, c)] += 1
        owner[(b, c)] += 1
    closed, rows = 0, []
    for c in comps:
        es = [(x, y) for x in c for y in g.adj[x] if x < y]
        tri = [t for t in fs if t[0] in c]
        V, E, F = len(c), len(es), len(tri)
        two = sum(1 for e in es if owner.get(e, 0) == 2)
        is_closed = (E > 0 and two == E)
        chi = V - E + F
        gb = sum(6 - len(g.adj[x]) for x in c) / 6.0
        if is_closed:
            closed += 1
        rows.append({"V": V, "E": E, "F": F, "chi": chi, "gb": round(gb, 2),
                     "two_face_edges": two, "closed": is_closed})
    rows.sort(key=lambda r: -r["V"])
    return closed, rows


def diag(mode="closure", seed=20261208, burn=3000, steps=4000):
    g = SPUM(n=N, seed=seed, beta=0.004, mode=mode)
    for _ in range(burn + steps):
        g.step()
    inc, _ = edge_face_incidence(g)
    k4, maxk = clique_stats(g)
    closed, rows = closed_report(g)
    deg = [len(g.adj[v]) for v in range(g.n)]
    live = [d for d in deg if d > 0]
    res = {
        "mode": mode, "seed": seed,
        "nodes": g.n, "edges": len(g.edges()),
        "triangles": len(triangles(g)),
        "Z": round(2 * len(g.edges()) / max(1, len(live)), 2),
        "deg_mean": round(sum(live) / max(1, len(live)), 2),
        "deg_max": max(live) if live else 0,
        "edge_face_incidence": dict(sorted(inc.items())),
        "K4": k4, "max_clique": maxk,
        "closed_comps": closed, "comps": len(rows),
        "top_rows": rows[:6],
    }
    print(f"\n  [{mode}] N={g.n} E={len(g.edges())} F={len(triangles(g))} "
          f"Z={res['Z']} deg_max={res['deg_max']}")
    print(f"    边被几个三角共用: {dict(sorted(inc.items()))}")
    print(f"    K4={k4}  最大团={maxk}")
    print(f"    闭合三角剖分分量: {closed}/{len(rows)}")
    for r in rows[:4]:
        print(f"      V={r['V']:>3} E={r['E']:>3} F={r['F']:>3} χ={r['chi']:>2} "
              f"GB={r['gb']:>6} 2面边={r['two_face_edges']}")
    return res


def main():
    print("=" * 74)
    print("E12 诊断：为什么没有闭合子图")
    print("=" * 74)
    out = [diag(m) for m in ("closure", "cut", "quantum")]
    json.dump(out, open("e12_diag.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e12_diag.json 已写")
    print("\n判读：若 K4=0 且 2 面边=0，则基底缺的不是'合拢'，是最小单元。")


if __name__ == "__main__":
    main()