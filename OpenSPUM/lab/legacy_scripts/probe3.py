# -*- coding: utf-8 -*-
"""
probe3.py —— 账本判不出"圆"

probe2 里 B 规则（贴面合并）会一路并成一个 645 的庞然大物。
为什么会无限长大？因为账本对"形状"没有任何要求：
一个全是尖刺的体，账也是 12。

这一节把这件事摆出来。纯标准库。python probe3.py
"""
import itertools
import json
from collections import defaultdict


def degrees(n, edges):
    d = [0] * n
    for a, b in edges:
        d[a] += 1
        d[b] += 1
    return d


def ledger(n, edges):
    return sum(6 - x for x in degrees(n, edges))


def cliques(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return [t for t in itertools.combinations(range(n), 3)
            if t[1] in adj[t[0]] and t[2] in adj[t[0]] and t[2] in adj[t[1]]]


# ---------------------------------------------------------------- 正二十面体
n_ico = 12
e_ico = []
for i in range(1, 6):
    e_ico.append((i, i % 5 + 1))          # 北环
    e_ico.append((i + 5, (i % 5 + 1) + 5))  # 南环
    e_ico.append((0, i))                    # 北极
    e_ico.append((11, i + 5))               # 南极
    e_ico.append((i, i + 5))                # 斜
    e_ico.append((i, (i % 5 + 1) + 5))      # 斜
e_ico = sorted(set(tuple(sorted(e)) for e in e_ico))
f_ico = cliques(n_ico, e_ico)

# ---------------------------------------------------------------- 堆积体 n=20
edges = set()
faces = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]
for x in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]:
    edges.add(x)
next_v = 4
while next_v < 20:
    f = faces.pop(0)
    for x in f:
        edges.add(tuple(sorted((x, next_v))))
    faces += [tuple(sorted((f[0], f[1], next_v))),
              tuple(sorted((f[1], f[2], next_v))),
              tuple(sorted((f[0], f[2], next_v)))]
    next_v += 1
e_stk = sorted(edges)
f_stk = faces

print("=" * 78)
print("账本判不出\"圆\"")
print("=" * 78)

for name, n, e, f in [("正二十面体", n_ico, e_ico, f_ico),
                      ("堆积体（一路往上堆）", 20, e_stk, f_stk)]:
    d = degrees(n, e)
    print(f"\n  {name}：V={n}  E={len(e)}  F={len(f)}  χ={n-len(e)+len(f)}  "
          f"Σ(6-d)={ledger(n, e)}")
    print(f"    度分布：{sorted(d, reverse=True)}")
    print(f"    最小度 {min(d)}，度为 3 的点 {sum(1 for x in d if x == 3)} 个")

print("""
  ⇒ 两个都过账：χ=2，账 12。按账本，它们平级。

    但一个是二十面体 —— 每个点都连 5 条，最圆；
    另一个是刺猬 —— 十二个点只连 3 条、四个点连 12 条，一路尖出去。

  **账本对"圆"完全盲。**

  这不是小毛病。probe2 的 B 规则之所以并出一个 645 的怪物，
  就是因为账本一路给它盖章"闭合、合法"。
  堆积一次，新增一个度为 3 的点，账不变，形状变尖。
  于是"越长越合法"，永远停不下来。

  一个可能的自限机制就在这里（登记为候选，没验）：
      判据除了闭合，还要看度的分布 —— 圆 = 度集中在 5~6。
      度为 3 的点是"尖"，尖多了就不圆。
      合并天然产生尖，所以合并会自己把自己挡停。
  但要小心：一旦加上"度 ≥ 5"，就立刻把 12 请回来了
  （Σ(6-d)=12 且 d≥5 ⇒ 12 个度为 5 的点 ⇒ 二十面体那一族）。
  所以这条路一定会撞上 H-12-PROVENANCE，不能随手加。
""")

with open("probe3_report.json", "w", encoding="utf-8") as fh:
    json.dump({
        "icosahedron": {"V": n_ico, "E": len(e_ico), "F": len(f_ico),
                        "deg": sorted(degrees(n_ico, e_ico), reverse=True),
                        "ledger": ledger(n_ico, e_ico)},
        "stacked20": {"V": 20, "E": len(e_stk), "F": len(f_stk),
                      "deg": sorted(degrees(20, e_stk), reverse=True),
                      "ledger": ledger(20, e_stk)},
    }, fh, ensure_ascii=False, indent=2)

print("报告：probe3_report.json")