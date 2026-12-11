# -*- coding: utf-8 -*-
"""G3b 校尺子：拿已知的球接触图喂给 G3，看它能不能认出来

已知接触图：
    K4        正四面体，4 球两两相切
    12围1     中心 1 球 + 12 个球（二十面体顶点分布），每球触中心与 5 邻 → 42 边
    二十面体   12 点 30 边（12 围 1 去掉中心球）
    立方体     8 点 12 边（8 球放立方体顶点，半径比调好可相切）

若这些认不出来 → G3 的读数不可用，后面所有否定结论作废。
"""

import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g3_jam import jam


def k4():
    return 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def ico12():
    """二十面体 12 顶点 30 边"""
    p = (1 + 5 ** 0.5) / 2
    v = []
    for a in (-1, 1):
        for b in (-p, p):
            v += [(0, a, b), (a, b, 0), (b, 0, a)]
    n = len(v)
    es = []
    # 边长：二十面体棱长 2
    for i in range(n):
        for j in range(i + 1, n):
            d = math.dist(v[i], v[j])
            if abs(d - 2) < 0.3:
                es.append((i, j))
    return n, es


def kiss13():
    n, es = ico12()
    es = es + [(12, i) for i in range(12)]
    return 13, es


def cube8():
    v = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    es = []
    for i in range(8):
        for j in range(i + 1, 8):
            if abs(math.dist(v[i], v[j]) - 1) < 1e-6:
                es.append((i, j))
    return 8, es


print("=" * 74)
print("G3b 校尺子：已知接触图能不能被认出来")
print("=" * 74)
print("  %-10s %4s %4s   recall  precision  最大悬空  判定" % ("图", "V", "E"))
cases = [("K4 四面体", k4), ("二十面体", ico12), ("12围1", kiss13), ("立方体", cube8)]
allok = True
for name, fn in cases:
    n, es = fn()
    r = [1.0] * n
    best = None
    for s in range(3):
        res = jam(es, n, r, steps=3000, seed=s)
        if best is None or res[0] + res[1] > best[0] + best[1]:
            best = res
    rec, prec, gap, ng, nt = best
    ok = rec > 0.95 and prec > 0.95
    allok &= ok
    print("  %-10s %4d %4d   %6.2f  %9.2f  %7.2f  %s" %
          (name, n, len(es), rec, prec, gap, "认出" if ok else "认不出"))

print("\n  尺子可用" if allok else "\n  尺子有问题，前面的否定结论全部作废")