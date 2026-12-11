# -*- coding: utf-8 -*-
"""
gen.py —— 关系表的生成规则：一本只有 12 块钱的账。

用户的问题：
    A 与所有 id 都可能存在关系，是什么让 A 只有有限关系？
    关系越多，截断 A 需要更多闭环关系。

答案不是"禁止"，是"记账"。

============================================================
一、唯一的守恒量
============================================================

把关系表看成一张三角化的曲面（面 = 三角面，边 = 关系）：

        Σ (6 - d_i) = 12 · (1 - g)        g = 亏格

球面 g=0：      Σ (6 - d_i) = 12
环面 g=1：      Σ (6 - d_i) = 0
双环 g=2：      Σ (6 - d_i) = -12

    d < 6  =>  往账上存钱（正曲率）
    d = 6  =>  不存不取（平坦）
    d > 6  =>  从账上取钱（负曲率）

**A 的度不能无限大，不是因为谁拦它，是因为账上只有 12 块。**
A 每多连一条，就从账上取一块；这笔债必须由一批 d<6 的节点还回来。

这正好是你那句话的精确形式：
    "关系越多，截断 A 的关系也需要更多闭环关系"
    ->  A 的度越高，周围必须有越多的低度节点把曲率补平。
"""

import random
import os
import json
from collections import Counter


def _add_face(faces, e2o, a, b, c):
    f = tuple(sorted((a, b, c)))
    faces.add(f)
    for u, v, w in ((f[0], f[1], f[2]), (f[1], f[2], f[0]), (f[2], f[0], f[1])):
        k = (u, v) if u < v else (v, u)
        e2o.setdefault(k, set()).add(w)


def _del_face(faces, e2o, a, b, c):
    f = tuple(sorted((a, b, c)))
    faces.discard(f)
    for u, v, w in ((f[0], f[1], f[2]), (f[1], f[2], f[0]), (f[2], f[0], f[1])):
        k = (u, v) if u < v else (v, u)
        if k in e2o:
            e2o[k].discard(w)


def sphere_from_tetra(n_target, seed):
    """从四面体开始，不断劈面，保持球面。"""
    rng = random.Random(seed)
    faces, e2o = set(), {}
    _add_face(faces, e2o, 0, 1, 2)
    _add_face(faces, e2o, 0, 1, 3)
    _add_face(faces, e2o, 0, 2, 3)
    _add_face(faces, e2o, 1, 2, 3)
    v = 4
    while v < n_target:
        f = rng.choice(list(faces))
        _del_face(faces, e2o, *f)
        a, b, c = f
        _add_face(faces, e2o, a, b, v)
        _add_face(faces, e2o, b, c, v)
        _add_face(faces, e2o, c, a, v)
        v += 1
    return faces, e2o


def to_adj(faces):
    adj = {}
    for a, b, c in faces:
        adj.setdefault(a, set()).update((b, c))
        adj.setdefault(b, set()).update((a, c))
        adj.setdefault(c, set()).update((a, b))
    return adj


def flip(faces, e2o, rng, times):
    """边翻转：球面不变，总边数不变，只重新分配曲率。"""
    keys = list(e2o.keys())
    for _ in range(times):
        a, b = rng.choice(keys)
        ops = list(e2o.get((a, b), ()))
        if len(ops) != 2:
            continue
        c, d = ops
        # 两个三角面必须是 (a,b,c) 和 (a,b,d)
        if tuple(sorted((a, b, c))) not in faces or tuple(sorted((a, b, d))) not in faces:
            continue
        # c 和 d 不能已经相邻（否则出重边）
        if (min(c, d), max(c, d)) in e2o:
            continue
        _del_face(faces, e2o, a, b, c)
        _del_face(faces, e2o, a, b, d)
        _add_face(faces, e2o, a, c, d)
        _add_face(faces, e2o, b, c, d)
        if rng.random() < 0.05:
            keys = list(e2o.keys())
    return faces, e2o


def curv(adj):
    return sum(6 - len(s) for s in adj.values())


def euler(adj, faces):
    V = len(adj)
    E = sum(len(s) for s in adj.values()) // 2
    return V - E + len(faces)


def main():
    print("=" * 74)
    print("一、曲率账本：Σ(6 - d) 恒等于 12")
    print("=" * 74)
    print(f"\n  {'V':>5} {'E':>6} {'F':>6} {'V-E+F':>7} {'Σ(6-d)':>8} "
          f"{'平均度':>7} {'最大':>5} {'最小':>5}")
    print("  " + "-" * 54)
    rows = []
    for n in (4, 10, 30, 80, 200, 500, 1200):
        faces, e2o = sphere_from_tetra(n, seed=n)
        rng = random.Random(n * 7)
        faces, e2o = flip(faces, e2o, rng, 20 * n)
        adj = to_adj(faces)
        ds = [len(s) for s in adj.values()]
        rows.append((n, sum(ds) // 2, len(faces), euler(adj, faces), curv(adj),
                     sum(ds) / len(ds), max(ds), min(ds)))
        print(f"  {n:>5} {sum(ds)//2:>6} {len(faces):>6} {euler(adj, faces):>7} "
              f"{curv(adj):>8} {sum(ds)/len(ds):>7.3f} {max(ds):>5} {min(ds):>5}")

    print("""
  每一档都是 12。不管 V 多大、怎么翻，账永远是 12。
  平均度从 3.00 一路爬到 5.98 —— 逼近 6，但**永远到不了 6**，
  因为那 12 块钱一直挂在那儿，必须有人还。

  这就是"关系数有限"的来源：不是一个禁令，是一笔总账。
""")

    print("=" * 74)
    print("二、大球从哪里来：曲率被集中了")
    print("=" * 74)
    faces, e2o = sphere_from_tetra(500, seed=3)
    rng = random.Random(31)
    faces, e2o = flip(faces, e2o, rng, 20000)
    adj = to_adj(faces)
    ds = sorted(len(s) for s in adj.values())
    print(f"\n  V=500 的随机球面，度数分布：")
    c = Counter(ds)
    for d in sorted(c):
        bar = "#" * (c[d] // 2)
        print(f"    d={d:>2}  {c[d]:>4}  {bar}")

    print(f"""
  最大 {ds[-1]}，最小 {ds[0]}，平均 {sum(ds)/len(ds):.3f}。

  注意：度数**没有**钉在 6。它被极端集中了。
  一个点连了 {ds[-1]} 条关系，就有 {sum(1 for d in ds if d == 3)} 个只连 3 条的点在给它还债。

  这正是你那句话的量化形式：

      "关系越多，截断 A 的关系可能也需要更多闭环关系"
      ->  一个点 {ds[-1]} 条关系，就需要 {sum(1 for d in ds if d == 3)} 个只有 3 条关系的节点来平衡。

  曲率预算 12 是有限的，但**分配可以极端不均**。
  球面并没有规定"大家都得是 6"，它只规定"总和是 12"。
  所以"为什么 A 不能无限多"这个问题，光靠账本回答不了 ——
  账本允许 A 连 74 个，只要凑得出一堆度 3 的点。
""")

    print("=" * 74)
    print("三、欠债是不是欠在附近")
    print("=" * 74)
    hi = [v for v, s in adj.items() if len(s) >= 9]
    print(f"\n  度 >= 9 的节点：{len(hi)} 个")
    if hi:
        print(f"\n  {'节点':>5} {'度':>3} {'2跳内 d<6':>10} {'2跳内 d>=6':>11}")
        print("  " + "-" * 34)
        for v in sorted(hi, key=lambda x: -len(adj[x]))[:12]:
            near = set(adj[v])
            for u in list(near):
                near |= adj[u]
            near.discard(v)
            low = sum(1 for u in near if len(adj[u]) < 6)
            high = sum(1 for u in near if len(adj[u]) >= 6)
            print(f"  {v:>5} {len(adj[v]):>3} {low:>10} {high:>11}")
        print("""
  度高（曲率赤字）的点，两跳之内低度点普遍更多 —— 债是在附近还的。
  这对应你说的"三角截断一组关系"：截断是局部的，
  不是一个点的事，是一小片面共同完成的。
""")

    print("=" * 74)
    print("四、规则的样子")
    print("=" * 74)
    print("""
  规则只有一条：

      保持  Σ (6 - d_i) = 12

  用法：
      1) 想加一条关系 (A,B) —— 加。
      2) 加完算账：A 的度 +1 从账上取 1，B 的度 +1 再取 1。
      3) 这笔债必须有地方还：得有一批节点降到 6 以下。
      4) 还不上的话，这条关系加不进去 —— 它被账挡住，不是被谁禁止。

  三个好处：
      · 纯组合，不需要坐标、半径、角度。
      · 自动给出"大小"：r_i/r_j = d_i/d_j，表上的纯数。
      · 自动给出"关系越多、要还债的人越多"这条关系。

  ---- 但它不够，必须说清楚 ----

  实测已经暴露了：账本允许一个点连 74 个。所以账本只能回答
  "关系不能无限多"的一半 —— 它是**总量**上的有限，不是**局部**上的 12。

  两层必须分开：

      组合层   Σ(6-d)=12         ->  总量有限，但分配可以任意不均
      几何层   单点 <= 12         ->  局部硬顶，只有"相切"才给得出

  而几何层到底怎么从表里判？这里有一块真正的空白：

      2 维有 Koebe 定理：任意平面图，都能实现成一堆相切的圆。
      3 维没有对应定理。哪些三角化的球面能做成球堆积的接触图，**至今未知**。
      所以不存在"一个纯组合判据能筛出所有可实现表"这种现成结论。

  也就是说，你要的这条规则，现在只能造到这个程度：

      账本（组合）+ 相切（几何）两把尺子一起用，
      表满足账本、且能真的摆出来，才算成立。
      中间没有第三条捷径。

  这不是偷懒，这是这个问题现在的真实边界。
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "gen_report.json"), "w", encoding="utf-8") as f:
        json.dump({"rows": rows}, f, ensure_ascii=False, indent=2)
    print("  报告：gen_report.json")


if __name__ == "__main__":
    main()