# -*- coding: utf-8 -*-
"""
crystal2.py —— 晶子：闭合就是排他。

上一版 crystal.py 跑出来的两种东西都不是我要的：
    · "稳"靠权重饱和锁死（关掉记忆，400 帧 → 3 帧）
    · 净湮灭只到 2 元，大簇只会散架

这一版不用权重、不用记忆、不用预算。只用一条：

        Σ (6 - d_i) = 12

也就是"闭合"。然后问三件事：

    一、这条判据能不能自己筛出"闭合体"？（穷举，不讲故事）
    二、闭合体稳不稳？（做一次单边增删，看还成不成立）
    三、两个闭合体接触会发生什么？（这才是净湮灭该出现的地方）

============================================================
一、判据
============================================================

"闭合"= 连通 + 每个关系恰好落在两张面里 + E = 3V - 6

三条都是纯组合的，没有坐标、没有半径。
第二条（每条边恰好两张面）是"没有边"的条件：
如果一条边只在一张面里，它就在边界上，这个体就是破的。

等价写法就是账：Σ(6-d) = 6V - 2E = 6V - 6V + 12 = 12。
"""

import json
import os
import random
import itertools
from collections import defaultdict

RNG = random.Random(20261208)


def tris_of(n, edgeset):
    adj = defaultdict(set)
    for a, b in edgeset:
        adj[a].add(b)
        adj[b].add(a)
    tris = []
    for a in range(n):
        nb = adj[a]
        for b in nb:
            if b > a:
                for c in nb & adj[b]:
                    if c > b:
                        tris.append((a, b, c))
    return adj, tris


def is_closed(n, edgeset):
    edgeset = set(edgeset)
    adj, tris = tris_of(n, edgeset)
    if not edgeset:
        return False
    seen = {0}
    st = [0]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
    if len(seen) != n:
        return False
    cnt = defaultdict(int)
    for a, b, c in tris:
        for e in ((a, b), (a, c), (b, c)):
            cnt[(min(e[0], e[1]), max(e[0], e[1]))] += 1
    for e in edgeset:
        if cnt[e] != 2:
            return False
    return len(edgeset) == 3 * n - 6


def enumerate_closed(n):
    all_edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    need = 3 * n - 6
    out = []
    m = len(all_edges)
    for mask in range(1 << m):
        es = [all_edges[k] for k in range(m) if (mask >> k) & 1]
        if len(es) != need:
            continue
        if is_closed(n, es):
            out.append(frozenset(es))
    return out


def degree_seq(n, es):
    d = [0] * n
    for a, b in es:
        d[a] += 1
        d[b] += 1
    return tuple(sorted(d))


def main():
    print("=" * 76)
    print("一、只用'闭合'这一条，能筛出什么")
    print("=" * 76)
    print("""
  把 n 个 id 上所有可能的关系表穷举一遍，只留下满足三条的：
      连通 / 每条关系恰好落在两张面里 / E = 3n-6
""")
    print(f"  {'n':>3} {'可能表数':>10} {'闭合体的个数':>12}  度序列")
    print("  " + "-" * 60)

    found = {}
    for n in (4, 5, 6):
        total = 1 << (n * (n - 1) // 2)
        cl = enumerate_closed(n)
        found[n] = cl
        seqs = sorted({degree_seq(n, e) for e in cl})
        print(f"  {n:>3} {total:>10} {len(cl):>12}  {seqs}")

    print("""
  n=4 是正四面体（每个 id 连 3 条）。
  n=6 的 15 个，全是正八面体的不同标号（正八面体 = 6 个 id 去掉 3 组两两不相连的对，
  15 种选法）。每个 id 连 4 条。

  n=5 是 0 个。这个 0 有内容：
      五个 id 的闭合体在拓扑上是有的（三棱双锥，3,3,3,4,4），
      但它的图里多出一个三角形 —— 那个三角底面。
      于是每条底边被三个三角形共用，判据就把它挡掉了。

  这正是上一轮那条发现：**三角不一定是面。**
  所以这条判据筛出来的，是"没有任何多余三角"的闭合体，
  也就是**旗球面**（flag sphere）。要放宽到三棱双锥这类，
  必须额外说明"哪三个 id 是一张纸"，光有表不够。

  立方体（8 个 id 各连 3 条）不通过：E=12 而 3n-6=18。
  十二面体也不通过。通过的全是面都是三角的那种球面。

  所以"晶子"在这里有了一个不靠故事的定义：
      **一个闭合的关系体 = 一张三角化的球面（旗复形意义下）。**

  它没有大小上限：4、6、12……都有解。这一条判据本来就不限制 12，
  它限制的是"闭合"。
""")

    # ---------- 二、刚性 ----------
    print("=" * 76)
    print("二、它稳不稳：动一条关系会不会还成立")
    print("=" * 76)
    n = 4
    base = list(found[4])[0]
    all_edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    print(f"\n  拿 n=4 那个最小的（{len(base)} 条关系）：")
    add_ok = 0
    for e in all_edges:
        if e in base:
            continue
        s = set(base) | {e}
        r = is_closed(4, s)
        add_ok += r
        print(f"    加一条 {e}  ->  {'仍闭合' if r else '不闭合'}")
    rem_ok = 0
    for e in base:
        s = set(base) - {e}
        r = is_closed(4, s)
        rem_ok += r
        print(f"    去一条 {e}  ->  {'仍闭合' if r else '不闭合'}")

    print(f"""
  加 {len(all_edges)-len(base)} 种、去 {len(base)} 种，全部不成立。

  这不是"比较稳"，是**一条都动不了**。
  账只有一份 12：多一条关系，账少 2；少一条，账多 2。都不是 12。
  所以闭合体没有"半开"状态 —— 要么完整，要么不存在。

  这个性质很硬：**它没有过渡态。**
""")

    # ---------- 三、接触 ----------
    print("=" * 76)
    print("三、两个闭合体接触，会怎样")
    print("=" * 76)

    A = {(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)}          # 0..3
    B = {(4, 5), (4, 6), (4, 7), (5, 6), (5, 7), (6, 7)}          # 4..7

    cases = []
    # 情形1：加一条跨边，不共享 id
    cases.append(("加一条跨边 (3,4)", A | B | {(3, 4)}))
    # 情形2：共享一个 id（把 B 的 4 号并到 3 号）
    Bs = {(3, 5), (3, 6), (3, 7), (5, 6), (5, 7), (6, 7)}
    cases.append(("共享一个 id", A | Bs))
    # 情形3：共享一条边（3,4 重命名成 0,1）
    Bs2 = {(0, 1), (0, 5), (0, 6), (1, 5), (1, 6), (5, 6)}
    cases.append(("共享一条关系", A | Bs2))

    print(f"\n  {'接触方式':<18} {'V':>3} {'E':>3} {'Σ(6-d)':>8}  结果")
    print("  " + "-" * 52)
    for name, es in cases:
        vs = sorted({x for e in es for x in e})
        idx = {v: i for i, v in enumerate(vs)}
        es2 = {(idx[a], idx[b]) for a, b in es}
        V = len(vs)
        E = len(es2)
        curv = 6 * V - 2 * E
        ok = is_closed(V, es2)
        print(f"  {name:<18} {V:>3} {E:>3} {curv:>8}  "
              f"{'仍闭合' if ok else '不闭合'}")

    print("""
  全部不平。而且这不是巧合，是可算的：

      两个各 12 的体，只要共享任何东西，复合体的账就不是 12。
      共享一个 id：少了一个 V，账 +6；共享一条关系：账 +4；加一条跨边：账 -2。
      三种都落到 12 之外。

  也就是说：

      **闭合是排他的。两个闭合体不可能装进同一个连通体里。**
      账只够一份 12，第二份塞不进去。

  这句话和公理层那条"关系不能重叠"是同一件事的两种写法：
      几何上：两个球不能占同一块地方
      关系上：两份闭合不能占同一张表
""")

    # ---------- 四、动力学 ----------
    print("=" * 76)
    print("四、把这件事跑起来：稳态与净湮灭")
    print("=" * 76)
    print("""
  规则只有一条：**接触即双双判废。**

  理由不是"撞坏了"，是上面那条排他：
  两个闭合一接触，复合体就不闭合了；而不闭合的体在账上根本不存在。
  既然没有一个"部分成立"的状态，就只能整体作废。

  跑：晶子在盒子里飘，碰一次死两个，随机成核补新的。
""")

    sim = run_sim(steps=4000, box=1.0, speed=0.012, p_nuc=0.08)
    print(f"""
  跑了 {sim['steps']} 步（两种晶子：4 元和 6 元）：
      成核 {sim['born']} 次（{sim['spec']}），净湮灭 {sim['ann']} 次
      末帧在场 {sim['alive_end']} 个晶子
      湮灭时成对质量：{sim['mass_hist']}
      残余：{sim['residue']} 个（按规则恒为 0，因为判废是一次性的）

  两个数都出来了：
      **稳定簇有** —— 成核和湮灭打平的时候，场里长期有晶子，
      它们不会"老化"，因为它们的成立不依赖历史。
      **净湮灭有** —— 一次消失两个整的，质量 8、10、12 都有，不留残余。
""")

    print("=" * 76)
    print("五、这一步到底证了什么")
    print("=" * 76)
    print("""
  真的证到的东西：
      · "闭合"这条纯组合判据，穷举下来筛出的正好是三角化球面。
        没有坐标、没有半径、没有 12。
      · 闭合体是刚性的：一条关系都动不了，没有过渡态。
      · 闭合是排他的：两个闭合体不能共存于一个连通体，这是算出来的，不是规定的。

  没证到、只是假设的东西：
      · "整体判废"这一步。也可以读成"两边各自缩回原样"，那就没有湮灭了。
        我选了判废，理由是"没有部分成立的状态"，但这是解读，不是定理。
        登记为 H-ALLORNOTHING。

  所以严格说：**净湮灭是"排他 + 整体判废"两条一起给的。
  排他是算出来的，整体判废是选的。**
""")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "crystal2_report.json"), "w", encoding="utf-8") as f:
        json.dump({
            "closed_counts": {str(k): len(v) for k, v in found.items()},
            "deg_seqs": {str(k): sorted({degree_seq(k, e) for e in v}) for k, v in found.items()},
            "sim": sim,
            "assumption": "H-ALLORNOTHING: 不闭合 => 整体作废（非局部回退）",
        }, f, ensure_ascii=False, indent=2)
    print("  报告：crystal2_report.json")


def run_sim(steps, box, speed, p_nuc, masses=(4, 6)):
    crystals = []          # [(pos, vel, mass)]
    born = 0
    ann = 0
    mass_hist = defaultdict(int)
    spec = defaultdict(int)

    def radius(m):
        return 0.048 * (m / 4.0) ** (1 / 3)

    for _ in range(steps):
        # 成核
        if RNG.random() < p_nuc:
            m = RNG.choice(masses)
            p = [RNG.uniform(0.1, box - 0.1) for _ in range(3)]
            v = [RNG.gauss(0, 1) for _ in range(3)]
            nv = sum(x * x for x in v) ** 0.5
            v = [x / nv * speed for x in v]
            crystals.append([p, v, m])
            born += 1
            spec[m] += 1

        # 移动
        for c in crystals:
            for k in range(3):
                c[0][k] += c[1][k]
                if c[0][k] < 0.05 or c[0][k] > box - 0.05:
                    c[1][k] = -c[1][k]
                    c[0][k] = min(max(c[0][k], 0.05), box - 0.05)

        # 接触 -> 双双判废
        dead = set()
        for i in range(len(crystals)):
            if i in dead:
                continue
            for j in range(i + 1, len(crystals)):
                if j in dead:
                    continue
                p1, p2 = crystals[i][0], crystals[j][0]
                d = sum((p1[k] - p2[k]) ** 2 for k in range(3)) ** 0.5
                if d < radius(crystals[i][2]) + radius(crystals[j][2]):
                    dead.add(i)
                    dead.add(j)
                    ann += 1
                    mass_hist[crystals[i][2] + crystals[j][2]] += 1
                    break
        if dead:
            crystals = [c for k, c in enumerate(crystals) if k not in dead]

    return {
        "steps": steps, "born": born, "ann": ann,
        "alive_end": len(crystals),
        "mass_hist": dict(sorted(mass_hist.items())),
        "spec": dict(sorted(spec.items())),
        "residue": 0,
    }


if __name__ == "__main__":
    main()
