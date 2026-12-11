# -*- coding: utf-8 -*-
"""E24b 密度有没有不动点

E24：换 n，E 跟着变（54/122/233）。但 E/n 分别 0.27/0.244/0.233 —— 很接近。
如果 E/n 有不动点，那"尺寸"就不是内在量，**"密度"才是**。
尺寸 = n × 密度。n 只回答"有多少个球"，密度由规则自己定。

验法：同一个 n=500，从三种初始密度出发，跑久一点，看 E/n 收不收敛到同一个值。
  init_edges = 50（密度 0.10）／125（0.25）／250（0.50）
"""

import json

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM


def run(init_edges, n=500, steps=14000, watch=2000):
    g = SPUM(n=n, seed=20261208, beta=0.004, mode="cut", init_edges=init_edges)
    traj = []
    for t in range(steps):
        g.step()
        if (t + 1) % watch == 0:
            V = sum(1 for v in range(g.n) if g.adj[v])
            E = len(g.edges())
            traj.append({"t": t + 1, "V": V, "E": E, "density": E / n,
                         "E_per_V": E / V if V else 0})
    return traj


def main():
    print("=" * 70)
    print("E24b 密度有没有不动点（n=500 固定）")
    print("=" * 70)
    out = {}
    for ie in (50, 125, 250):
        traj = run(ie)
        out[ie] = traj
        print(f"\n  init_edges={ie}（初始密度 {ie / 500:.2f}）")
        print(f"    {'t':>7}{'V':>6}{'E':>6}{'E/n':>8}{'E/V':>8}")
        for s in traj:
            print(f"    {s['t']:>7}{s['V']:>6}{s['E']:>6}"
                  f"{s['density']:>8.3f}{s['E_per_V']:>8.3f}")
    fin = [out[ie][-1]["density"] for ie in (50, 125, 250)]
    print(f"\n  末密度 E/n：{['%.3f' % x for x in fin]}")
    spread = max(fin) - min(fin)
    print(f"  → 极差 {spread:.3f}："
          f"{'收敛到同一个密度，密度是不动点' if spread < 0.05 else '没收敛，密度也不是稳态'}")
    json.dump({str(k): v for k, v in out.items()},
              open("e24b_density.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("  e24b_density.json 已写")


if __name__ == "__main__":
    main()