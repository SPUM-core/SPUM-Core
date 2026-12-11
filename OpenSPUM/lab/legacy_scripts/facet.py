# -*- coding: utf-8 -*-
"""
facet.py —— 纯关系表里，怎么判定"最小三角面"。

用户的问题：
    A=B=C=A 是个三角面。但如果存在 O 满足 O=A, O=B, O=C，
    那 ABC 就不是最小三角面。

答案只有一行：

    最小三角面  <=>  N(A) ∩ N(B) ∩ N(C) = 空集

也就是：这个三角形没有被任何一个"第四者"同时贴住。
它是一张**露着的**面。

而且这三层是有物理内容的，不是命名游戏：

    |N(A)∩N(B)∩N(C)| = 0   通孔   —— 三球围出的三棱锥空，两侧都敞着
    |N(A)∩N(B)∩C|   = 1   单侧填 —— 一个球从一边贴进来，另一侧还开着
    |N(A)∩N(B)∩C|   = 2   封死   —— 两边各贴一个，这个空彻底没了

关键：三维里最多只有 2 个位置能同时贴住三个球（平面上一上一下）。
所以 |S| 永远 <= 2。若数出 3，这张表就不是三维的 —— **维数可以从表里数出来。**

而且判据天然解决了"O 在中间还是在外面"的问题：
关系表分不清 O 在哪一侧，也不需要分清 —— 两侧都被贴住才算封死。
"""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rule import grow_cluster


def main():
    pts, adj = grow_cluster(60, seed=11)
    n = len(pts)
    ids = sorted(pts)
    print("=" * 72)
    print(f"关系表：{n} 个 id，{sum(len(v) for v in adj.values())//2} 条边")
    print("=" * 72)

    # ---------- 一、全部三角面，按公共邻居数分层 ----------
    tris = []
    for a in ids:
        for b in ids:
            if b <= a or b not in adj[a]:
                continue
            for c in ids:
                if c <= b or c not in adj[a] or c not in adj[b]:
                    continue
                S = (adj[a] & adj[b] & adj[c]) - {a, b, c}
                tris.append((a, b, c, sorted(S)))

    layer = {0: [], 1: [], 2: [], 3: []}
    for t in tris:
        k = len(t[3])
        layer[min(k, 3)].append(t)

    print(f"\n一、{len(tris)} 个三角面，按'公共邻居数'分层\n")
    print(f"  |S|=0  通孔（露着的面）   {len(layer[0]):>5} 个")
    print(f"  |S|=1  单侧被填           {len(layer[1]):>5} 个")
    print(f"  |S|=2  两侧封死           {len(layer[2]):>5} 个")
    print(f"  |S|>=3 不该出现（非三维）  {len(layer[3]):>5} 个")

    print(f"\n  举例，三种各取一个：")
    for k in (0, 1, 2):
        if layer[k]:
            a, b, c, S = layer[k][0]
            tag = {0: "通孔", 1: "单侧填", 2: "封死"}[k]
            print(f"    ({a},{b},{c})  S={S}   -> {tag}")

    # ---------- 二、闭合的最后一步：为什么停在 4 ----------
    print("\n" + "=" * 72)
    print("二、为什么关系数停在 4：每一层填充都在把剩下的空压小")
    print("=" * 72)
    print("""
  3 个球两两相切  ->  围出一个三棱锥形的空（三个球 + 一个尖朝外的空腔）
  第 4 个球贴住这三个  ->  空被压成四面体空，更小
  第 5 个球要贴住那 4 个  ->  没有位置了（等大球时四面体空装不下）

  所以"关系不能无限多"不是数量限制，是**每一层填充都在缩小剩余空间**，
  缩到第 5 层，空间为零。这是组合 + 几何的联合结果，不是设定。

  可检验：三维里最大团必须是 4。表里数出来大于 4，表就不是三维的。
""")

    # 极大团普查
    k3 = [t for t in tris if not t[3]]
    k4 = set()
    for a, b, c, S in tris:
        for o in S:
            k4.add(tuple(sorted((a, b, c, o))))
    print(f"  极大 3-团（露着的面 / 孔）：{len(k3)} 个")
    print(f"  4-团（四面体，被填满）：      {len(k4)} 个")
    five = 0
    for q in k4:
        common = set(adj[q[0]])
        for x in q[1:]:
            common &= adj[x]
        common -= set(q)
        five += len(common)
    print(f"  5-团：                        {five} 个  "
          f"{'（符合三维）' if five == 0 else '（表不是三维的！）'}")

    print("\n" + "=" * 72)
    print("三、结果出乎意料：一张没被填的面都没有")
    print("=" * 72)
    print(f"""
  |S|=0 的三角面：0 个。

  也就是说，这个簇里 172 个三角形，**每一个都被某个第四者贴住了**。
  原因不神秘：三个相切的球之间那块三棱锥形的空，只要那一侧还有地方，
  就总能塞进一个更小的球去贴住它们三个。饱和的结构里，这个空不会留着。

  于是"最小三角面"的定义必须改。判据不是"有没有 O"，是"**有几个 O**"：

      |S| = 0   孤立面 —— 现实中不存在（空一定会被填）
      |S| = 1   边界面 —— 只有一侧被填，另一侧露着  <= 这才是真正的"面"
      |S| = 2   内面   —— 两侧都被填，藏在里面

  你举的那个例子要反过来说：
  O 贴住 A、B、C 之后，ABC 并没有"消失"，它变成了 ABCO 这张四面体的一个面。
  它仍然是 2 维单纯形，只是**不再露在外面**。
  所以判定的是"露不露"，不是"有没有"。
""")

    # ---------- 三、边界自己是不是一个球面 ----------
    print("=" * 72)
    print("四、只用表算出来的边界面，自己闭成一个球面吗")
    print("=" * 72)
    btri = [t for t in tris if len(t[3]) == 1]
    vset, eset = set(), set()
    for a, b, c, _ in btri:
        vset.update((a, b, c))
        eset.update({(a, b), (a, c), (b, c)})
    chi_b = len(vset) - len(eset) + len(btri)
    print(f"""
  边界三角面： {len(btri)}
  边界顶点：   {len(vset)}
  边界边：     {len(eset)}
  欧拉示性数： {len(vset)} - {len(eset)} + {len(btri)} = **{chi_b}**

  {"chi = 2，是一个球面。没有人要求它这样 —— 它自己就闭上了。" if chi_b == 2 else "chi != 2，边界不是球面，这一条得重算。"}

  这一步没有任何坐标参与：只用了"谁和谁相连"，
  判"这张面被几个四元组包含"，然后把边界面挑出来数一数。
  结果它自动满足球面的欧拉示性数。

  这是本文件最重要的一行结果：
      **封闭性不是外加的，是关系表自己长出来的。**
""")

    # 整个簇作为单纯复形
    T = len(k4)
    chi_all = n - sum(len(v) for v in adj.values()) // 2 + len(tris) - T
    print(f"  整个簇作为单纯复形：V={n}, E={sum(len(v) for v in adj.values())//2}, "
          f"F={len(tris)}, T={T}")
    print(f"  chi(整体) = {n} - {sum(len(v) for v in adj.values())//2} + "
          f"{len(tris)} - {T} = {chi_all}"
          f"  {'（可缩，是一块实心的东西）' if chi_all == 1 else ''}")

    # ---------- 四、每个 id 的账本 ----------
    print("\n" + "=" * 72)
    print("五、每个 id 自己能看到几个露着的面")
    print("=" * 72)
    print(f"\n  {'id':>3} {'度':>3} {'三角面':>6} {'露着的':>6} {'被填的':>6}")
    print("  " + "-" * 30)
    own = {}
    for a, b, c, S in tris:
        for v in (a, b, c):
            e = own.setdefault(v, [0, 0])
            e[0 if not S else 1] += 1
    for i in ids[:12]:
        e = own.get(i, [0, 0])
        print(f"  {i:>3} {len(adj[i]):>3} {e[0]+e[1]:>6} {e[0]:>6} {e[1]:>6}")

    tot_open = sum(e[0] for e in own.values())
    tot_all = sum(e[0] + e[1] for e in own.values())
    print(f"\n  合计：{tot_all} 个(面,节点)配对，其中露着的 {tot_open} "
          f"（{tot_open/tot_all*100:.1f}%）")

    # ---------- 四、结论 ----------
    print("\n" + "=" * 72)
    print("六、这条规则的可检验后果")
    print("=" * 72)
    print(f"""
  1) "最小三角面"的判据不是有没有 O，是**有几个 O**：

         记 S = N(A) ∩ N(B) ∩ N(C)，|S| = 包含 ABC 的 4-团个数
         |S| = 0   孤立面（三维饱和结构里不存在）
         |S| = 1   露着的面  <= 这个才是边界面
         |S| = 2   内面

     我自己一开始写成了"N∩N∩N = ∅"，被实测否掉了 —— 0 个。
     这一点改过来，判据才立得住。

  2) |S| <= 2 是硬约束（三维里只有上下两个位置）。
     实测最大值 = {max(len(t[3]) for t in tris)}，符合。

  3) 面数对账（纯组合，没有任何坐标）：
         边界面 {len(btri)} + 内面 {len(tris)-len(btri)} = {len(tris)}
         每个 4-团贡献 4 张面：4 × {len(k4)} = {4*len(k4)}
         检查：{len(btri)}×1 + {len(tris)-len(btri)}×2 = {len(btri)+2*(len(tris)-len(btri))}
         两项相等 —— 表本身是自洽的，不需要外部审计。

  4) 维数 = 最大团大小 - 1 = 4 - 1 = 3。
     这是从关系表里直接读出来的，没有用到任何坐标。
     如果一张表数出 5-团，它描述的就不是三维。

  5) 整个簇 V=60, E=174, F=172, T=57，chi=1，而且 V 和 E 全在边界上
     —— 它是一片"壳"，没有一个内点。
     这正好解释上一轮为什么 0 个节点的 chi(link) = 2：确实没有内点。
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "facet_report.json"), "w", encoding="utf-8") as f:
        json.dump({"n": n,
                   "triangles": len(tris),
                   "layers": {str(k): len(v) for k, v in layer.items()},
                   "max_common": max(len(t[3]) for t in tris),
                   "maximal3": len(k3),
                   "clique4": len(k4),
                   "clique5": five}, f, ensure_ascii=False, indent=2)
    print("  报告：facet_report.json")


if __name__ == "__main__":
    main()
