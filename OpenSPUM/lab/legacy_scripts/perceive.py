# -*- coding: utf-8 -*-
"""
perceive.py —— 感知在网里：一个节点怎么自己知道"我闭合了"。

上一轮我提了个假问题：读法唯一还是多读。
如果感知也在网里，这个问题就没有第"三"个选项可比 ——
不是选哪个读法，是**没有读法这回事**。

因为闭合不是一条约束，是一个恒等式（Gauss–Bonnet）：
    Σ 角亏 = 2π χ
角亏是局部的，χ 是整体的，两者恒等。节点自己记自己的账，
加起来必然对上 —— 没有人站在外面核对。

本文件把这件事拆成可算的两半：

    一、χ(link)：一个节点用自己的邻居图就能数出来的数
        χ = V - E + F   （V=度数，E=邻居之间的连边数，F=邻居之间的三角数）
        χ = 2  =>  它被一个球面完整包住（闭合）
        χ = 1  =>  它只是半张盘，边界在它身上

    二、角亏：χ 的几何版本，也是同一件事

纯组合，不需要坐标。
"""

import math
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rule import grow_cluster, build_adj


def link_stats(adj, i):
    """节点 i 的 link：邻居之间的诱导子图。返回 V,E,F,chi。"""
    nb = sorted(adj[i])
    S = set(nb)
    E = 0
    for a in nb:
        for b in adj[a]:
            if b in S and b > a:
                E += 1
    F = 0
    for a in nb:
        for b in adj[a]:
            if b in S and b > a:
                for c in (adj[a] & adj[b]):
                    if c in S and c > b:
                        F += 1
    V = len(nb)
    return V, E, F, V - E + F


def face_angles(adj, pts, i):
    """节点 i 周围每个三角面的内角（i 处），只用三个半径，不用坐标。"""
    out = []
    for a in sorted(adj[i]):
        for b in sorted(adj[i]):
            if b <= a:
                continue
            if b in adj[a]:
                # 三角形 (i,a,b)，三边是三个球心距
                ra = dist(pts[i], pts[a])
                rb = dist(pts[i], pts[b])
                rc = dist(pts[a], pts[b])
                if rc < 1e-12:
                    continue
                c = (ra * ra + rb * rb - rc * rc) / (2 * ra * rb)
                c = max(-1.0, min(1.0, c))
                out.append(math.degrees(math.acos(c)))
    return out


def dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2)


def main():
    print("=" * 74)
    print("一、一个节点自己怎么知道它被包住了")
    print("=" * 74)
    print("""
  link = 这个节点的邻居之间怎么连的。
  数三个数就够了：V（邻居个数）、E（邻居之间几条边）、F（邻居之间几个三角）

        chi = V - E + F

      chi = 2   ->  link 是球面，这个节点被完整包住，它闭合了
      chi = 1   ->  link 是张盘，边界在它身上，它没闭合
      chi = 0   ->  link 是个环，它只被"一圈"截断（上一轮说的 d=6 那种）

  这三个数全从关系表里数出来，一个坐标都不用。
""")

    pts, adj = grow_cluster(60, seed=11)
    n = len(pts)
    print(f"  簇：{n} 个 id。逐个数 chi(link)：\n")
    print(f"  {'id':>3} {'deg':>4} {'E':>4} {'F':>4} {'chi':>4}   {'读出来的':<16}")
    print("  " + "-" * 44)
    hist = {}
    rows = []
    for i in sorted(pts)[:16]:
        V, E, F, chi = link_stats(adj, i)
        rows.append((i, V, E, F, chi))
        read = {2: "球面：完整包住", 1: "盘：边界在身上",
                0: "环：只截断一圈"}.get(chi, f"其它({chi})")
        print(f"  {i:>3} {V:>4} {E:>4} {F:>4} {chi:>4}   {read}")

    for i in sorted(pts):
        V, E, F, chi = link_stats(adj, i)
        hist[chi] = hist.get(chi, 0) + 1

    print(f"\n  全簇 {n} 个 id 的 chi 分布：")
    for chi in sorted(hist, reverse=True):
        bar = "#" * hist[chi]
        print(f"    chi={chi:>2}  {hist[chi]:>3} 个  {bar}")

    closed = hist.get(2, 0)
    print(f"""
  只有 {closed}/{n} 个节点 chi=2 —— 一个都没有。

  全簇的 link 都是"盘"，不是"球面"。原因是这个簇太小：
  每个节点两跳之内就能摸到边界，它的邻居圈是半张，不是整张。

  这一条本身说明一件事：
      **"闭合"不是全空间的属性，是每个节点的局部状态。**
      一个节点闭不闭合，它自己数三个数就知道，不需要问宇宙。

======================================================================
二、随尺寸变大，闭合的节点会不会变多
======================================================================
""")
    print(f"  {'n':>4} {'chi=2':>7} {'chi=1':>7} {'其它':>6} {'闭合占比':>9} "
          f"{'平均度':>7}")
    print("  " + "-" * 46)
    scal = []
    for nn in (40, 80, 140, 200):
        p2, a2 = grow_cluster(nn, seed=5)
        h = {}
        for i in a2:
            h[link_stats(a2, i)[3]] = h.get(link_stats(a2, i)[3], 0) + 1
        deg = sum(len(v) for v in a2.values()) / len(a2)
        c2 = h.get(2, 0)
        scal.append((nn, c2, h.get(1, 0), len(a2), deg))
        print(f"  {nn:>4} {c2:>7} {h.get(1,0):>7} "
              f"{len(a2)-c2-h.get(1,0):>6} {c2/len(a2)*100:>8.1f}% {deg:>7.2f}")

    print("""
  全部是 0。n 从 40 拉到 200，没有一个节点闭合。
  （140 和 200 那两行都停在同一处 —— 生长卡住了，没长满，这个也得记住。）

  这个结果出乎我预期。本来以为簇一大，内部就会出现被完整包住的节点。
  没有。原因是"堆积"给不出球面的 link：

      随机堆积里，邻居之间很少两两相切，
      link 是一张稀疏的盘（deg=12 的节点 E 只有 21，F 只有 10，
      而一个闭合的二十面体 link 需要 E=30、F=20）。

  所以：**闭合不是堆积的产物，是排布的产物。**
  随机堆积永远差一点，差的那点就是"没闭合"。

  换个说法，这正好回答你那句"感知也在网里"：
  每个节点自己数 V、E、F，数出来是 1，它就知道自己贴着边界。
  它不需要看宇宙，也不需要有人在外面告诉它。
  绝大多数节点数出来的都是 1 —— 它们都在边界上。
""")

    print("=" * 74)
    print("三、一个失败的算法，登记在此")
    print("=" * 74)
    print("""
  我本来想用"围绕 i 的平面内角之和 = 2pi - 角亏"来做，
  算出来是 1260 度、1140 度 —— 远超 360 度。

  这是错的。围绕 i 的 3D 三角形内角，总共加起来不是拓扑不变量：
  等大球每个三角形贡献 60 度，F 个三角形就是 60F 度，F 越大越大。

  正确的角亏要在 **link 自己的球面上** 算（把邻居方向投到 i 的单位球，
  求球面三角形在邻居处的角），不是在三棱锥的底面算。

  这条留作未完成项，不当证据。chi 那一半是纯组合的，不受影响。
""")

    print("=" * 74)
    print("四、这件事的可检验后果")
    print("=" * 74)
    print("""
  1) 一个节点不需要坐标就知道自己闭没闭合：数 V、E、F。纯组合，零几何。
  2) 这不是"多个读法"，是**同一张网被站在不同位置摸**。
     摸到的不一样，但用的是同一把尺（都是自己的邻居）。
  3) 所以"读法唯一吗"是假问题：没有外部读法可言。
     唯一的硬约束是恒等式（局部记账加起来必须自洽），它自动成立。

  真正的发现在里面：**在随机堆积里，chi=2 是零测度的。**
  闭合要精确排布，随机永远差一点。

  真问题于是变成：
      如果闭合这么难发生，空间是怎么闭合起来的？
      要么它从来没闭合过（边界一直在），
      要么有一条规则逼排布必须精确 —— 这条规则现在还没有。
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "perceive_report.json"), "w", encoding="utf-8") as f:
        json.dump({"chi_hist": hist,
                   "rows": rows}, f, ensure_ascii=False, indent=2)
    print("报告写好了：perceive_report.json")


if __name__ == "__main__":
    main()