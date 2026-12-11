# -*- coding: utf-8 -*-
"""快检：h3 卡住态的岛，是"二维闭合壳"还是"三维实心团"？

拓扑涌现导论的个体是二维闭合三角剖分壳（χ=2，E=3N−6，平均度 6）；
球堆积里的接触团是三维实心团（E/N 远大于 3）。
用 E/(3N−6) 与平均度区分两者。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h3_compress as H3

r, L, x = H3.compress()
C = H3.overlaps(x, r, L)
n = len(r)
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
comp = {}
for i, j in C:
    comp.setdefault(find(i), set()).update([i, j])
islands = sorted(comp.values(), key=len, reverse=True)
rows = []
for s in islands:
    ns = len(s)
    es = sum(1 for i, j in C if i in s)
    rows.append({"n": ns, "E": es, "E_per_n": round(es / ns, 2),
                 "sat": round(es / (3 * ns - 6), 2),
                 "mean_deg": round(2 * es / ns, 2)})
print("卡住态 φ=%.3f  接触 %d  岛 %d" % (H3.phi_of(r, L), len(C), len(rows)))
print(" n    E   E/n   饱和比  平均度")
for d in rows:
    print("%3d %4d  %5.2f  %6.2f  %6.2f" % (d["n"], d["E"], d["E_per_n"], d["sat"], d["mean_deg"]))
sizes = [d["n"] for d in rows]
print("\n规模分布：中位 %d，最大 %d，落在 10–14 的 %d 个（共 %d 个）"
      % (sorted(sizes)[len(sizes)//2], max(sizes),
         sum(1 for s in sizes if 10 <= s <= 14), len(sizes)))
print("E/(3N−6) 全岛中位 %.2f（=1 是二维闭合壳，≈2 是三维实心团）"
      % sorted(d["sat"] for d in rows)[len(rows)//2])
json.dump(rows, open("shape_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)