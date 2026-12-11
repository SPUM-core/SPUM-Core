# -*- coding: utf-8 -*-
"""H5 自由膨胀下的湮灭检验（A0 的直接检验）

A0：度数 0 即不存在。H3 的卡住态 Z=6.83、无孤立球，所以这条从未被读数覆盖。
这里让盒子逐步放大（φ 下降），每级弛豫后读：接触数、Z、度 0 的球数、
最大连通块、岛数。两条臂只差每级弛豫步数，用来判读数是否依赖速率。

判据前置见 02_判据前置.md。
"""
import json
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h3_compress as H3

N = H3.N
PHI_STOP = 0.05
GROW = 0.02          # 每级盒子放大 2%
ARMS = [("slow", 400), ("fast", 50)]


def contacts_deg(x, r, L):
    C = H3.overlaps(x, r, L)
    deg = [0] * len(r)
    for (i, j) in C:
        deg[i] += 1
        deg[j] += 1
    return C, deg


def comps_of(deg, C, n):
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, j in C:
        a, b = find(i), find(j)
        if a != b:
            parent[a] = b
    sizes = {}
    for v in range(n):
        if deg[v] == 0:
            continue
        k = find(v)
        sizes[k] = sizes.get(k, 0) + 1
    return sorted(sizes.values(), reverse=True)


def run_arm(name, relax_steps):
    r, L, x = H3.compress()
    C, deg = contacts_deg(x, r, L)
    phi = H3.phi_of(r, L)
    rows = []
    first_deg0 = None
    first_shatter = None
    while phi > PHI_STOP:
        L *= (1.0 + GROW)
        x = H3.relax(x, r, L, relax_steps, lr=0.02)
        C, deg = contacts_deg(x, r, L)
        phi = H3.phi_of(r, L)
        z = 2.0 * len(C) / N
        d0 = sum(1 for d in deg if d == 0)
        cs = comps_of(deg, C, N)
        maxc = cs[0] if cs else 0
        if d0 > 0 and first_deg0 is None:
            first_deg0 = phi
        if maxc < N / 2 and first_shatter is None:
            first_shatter = phi
        rows.append({"phi": phi, "E": len(C), "Z": z, "deg0": d0,
                     "maxcomp": maxc, "comps": len(cs)})
        if d0 == N:
            break
    print("  [%s] 每级弛豫 %d 步  记录 %d 级  末 φ=%.3f  接触 %d  Z=%.2f  度0 %d  最大块 %d"
          % (name, relax_steps, len(rows), rows[-1]["phi"], rows[-1]["E"],
             rows[-1]["Z"], rows[-1]["deg0"], rows[-1]["maxcomp"]), flush=True)
    print("     首次出现度0：%s   首次碎裂（最大块<N/2）：%s"
          % ("φ=%.3f" % first_deg0 if first_deg0 else "未出现",
             "φ=%.3f" % first_shatter if first_shatter else "未出现"))
    return {"arm": name, "relax": relax_steps, "rows": rows,
            "first_deg0": first_deg0, "first_shatter": first_shatter}


def main():
    print("=" * 78)
    print("H5 自由膨胀：%d 球，从 H3 卡住态出发，盒子每级放大 %.0f%%" % (N, GROW * 100))
    print("=" * 78)
    out = {}
    for name, steps in ARMS:
        out[name] = run_arm(name, steps)

    a, b = out["slow"], out["fast"]
    print("\n判据核对（前置版见 02_判据前置.md）")
    okA = a["first_deg0"] is not None
    print("  A 湮灭可达：慢臂首次度0 %s → %s"
          % ("φ=%.3f" % a["first_deg0"] if a["first_deg0"] else "未出现",
             "PASS" if okA else "FAIL"))
    if okA and a["first_shatter"]:
        same = abs(a["first_deg0"] - a["first_shatter"]) < 1e-9
        print("  B 有核：度0 出现在 φ=%.3f，碎裂在 φ=%.3f → %s"
              % (a["first_deg0"], a["first_shatter"],
                 "FAIL（同时发生，度0 只是碎片的副产品）" if same
                 else "PASS（两者分开，度0 是独立判据）"))
    else:
        print("  B 有核：缺一条读数，无法判")
    if a["first_deg0"] and b["first_deg0"]:
        d = abs(a["first_deg0"] - b["first_deg0"])
        print("  C 不依赖弛豫速度：慢 φ*=%.3f  快 φ*=%.3f  差 %.3f → %s"
              % (a["first_deg0"], b["first_deg0"], d,
                 "PASS" if d < 0.05 else "FAIL（只报区间）"))
    else:
        print("  C 不依赖弛豫速度：至少一臂未出现度0，无法判")

    with open("h5_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\n  h5_report.json 已写")


if __name__ == "__main__":
    main()