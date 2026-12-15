# -*- coding: utf-8 -*-
"""E12b 复核尺子：e2a 的"0.000"是真的吗

E2a 的闭合判据段：
    for r in rows:
        tot = sum(r["inc"].values())
        two = r["inc"].get("2", 0)      # ← inc 的键是 int，这里按 str 取
hist = Counter(owner[e] for e in es)    # 键是 int
dict(sorted(hist.items()))              # 仍是 int 键
⇒ .get("2") 恒为 0 ⇒ two=0 ⇒ "全闭合 0"、"占比 0.000"

本脚本用完全独立的算法重判，不看任何中间字典：
  对每个连通分量，取分量内的边集与面集（三个顶点都在分量内），
  逐条边数它被几个面共用。全部恰为 2 ⇒ 闭合。
  再独立验算 χ = V-E+F 与组合 Gauss-Bonnet Σ(6-deg)/6，两者必须相等且 =2。
"""

import json
import os
from collections import defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

N = 500


def audit(g):
    fs = triangles(g)
    faces = set(fs)
    comps = [c for c in components(g) if len(c) > 2]
    out = []
    for c in comps:
        cs = set(c)
        # 分量内的面：三个顶点都在 c 里
        tri = [t for t in fs if t[0] in cs and t[1] in cs and t[2] in cs]
        # 分量内的边
        es = [(x, y) for x in c for y in g.adj[x] if x < y]
        # 逐条边独立数面（不用任何预建字典）
        two, nottwo, over = 0, 0, 0
        detail = []
        for (x, y) in es:
            n = 0
            for t in tri:
                if (x in t) and (y in t):
                    n += 1
            if n == 2:
                two += 1
            else:
                nottwo += 1
                if n > 2:
                    over += 1
            detail.append(((x, y), n))
        V, E, F = len(c), len(es), len(tri)
        chi = V - E + F
        gb = sum(6 - len(g.adj[x]) for x in c) / 6.0
        out.append({"V": V, "E": E, "F": F, "chi": chi, "gb": round(gb, 3),
                    "two": two, "nottwo": nottwo, "over3": over,
                    "closed": (E > 0 and nottwo == 0),
                    "chi_eq_gb": abs(chi - gb) < 0.01})
    out.sort(key=lambda r: (-r["closed"], -r["V"]))
    return out


def main():
    print("=" * 76)
    print("E12b 复核尺子：闭合子图到底有没有")
    print("=" * 76)
    res = {}
    for mode in ("closure", "cut", "quantum"):
        g = SPUM(n=N, seed=20261208, beta=0.004, mode=mode)
        for _ in range(3000 + 4000):
            g.step()
        rows = audit(g)
        closed = [r for r in rows if r["closed"]]
        print(f"\n  [{mode}] 分量 {len(rows)}，闭合 {len(closed)}")
        if closed:
            print(f"    {'V':>4}{'E':>5}{'F':>5}{'χ':>4}{'GB':>6}  每条边面数=2")
            for r in closed[:8]:
                print(f"    {r['V']:>4}{r['E']:>5}{r['F']:>5}{r['chi']:>4}"
                      f"{r['gb']:>6}  {r['two']}/{r['E']}"
                      f"{'  χ=GB ✓' if r['chi_eq_gb'] else '  χ≠GB ✗'}")
        else:
            # 给出最大分量的残缺形态，便于判断离闭合差多远
            r = rows[0]
            print(f"    最大分量 V={r['V']} E={r['E']} F={r['F']}："
                  f"{r['two']} 条边恰 2 面，{r['nottwo']} 条不是"
                  f"（其中 >2 面 {r['over3']} 条）")
        res[mode] = {"comps": len(rows),
                     "closed": len(closed),
                     "closed_rows": closed,
                     "max_two_face_ratio": round(
                         max([r["two"] / r["E"] for r in rows if r["E"]] or [0]), 3)}
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "e12b_verify.json")
    json.dump(res, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e12b_verify.json 已写")


if __name__ == "__main__":
    main()