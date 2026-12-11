# -*- coding: utf-8 -*-
"""
engine.py —— "关系定义存在"工程化 v1（单次跑，读一遍全部结论）

判据和动力学都在 spum_core.py 里，这里只负责跑一局并打印。
稳定性复核见 verify_engine.py，不要拿单次跑的数当定论。

python engine.py
"""
import json

from spum_core import (build, faces_of, judge, is_crystal, link_is_cycle,
                       enumerate_crystals, icosahedron, Universe)

SEED = 20261208


# ============================================================ 一、穷举

print("=" * 78)
print("一、只从关系表出发，穷举出所有可能的晶子")
print("=" * 78)
print("""
  判据（全部可由表算出，无参数）：
      每条关系的公共邻居恰好两个  +  连通  +  χ = 2
""")

print(f"  {'n':>4}{'关系数':>8}{'晶子个数':>10}   度序列")
print("  " + "-" * 50)
for n in range(4, 8):
    hits = enumerate_crystals(n)
    degs = sorted(set(tuple(sorted(
        (sum(1 for e in h if v in e) for v in range(n)), reverse=True)) for h in hits))
    print(f"  {n:>4}{3 * n - 6:>8}{len(hits):>10}   {degs[:3]}")

print("""
  ⇒ 4 元 1 个，5 元 0 个，6 元 15 个，7 元 252 个。

  5 元是 0，不是漏了。五个 id 唯一能闭合的形状是三棱双锥，
  但它的三条底边各有三个公共邻居 —— 表说不清哪两个是面。
  公理只给表、不给面，所以这个体在表上不成立。

  这是排他的第一层：不是"不许重叠"，是"表定不出来的体不存在"。
""")


# ============================================================ 二、十二元

print("=" * 78)
print("二、更大的晶子：十二元")
print("=" * 78)
n_ico, e_ico = icosahedron()
r_ico = judge(n_ico, e_ico)
adj_ico = build(n_ico, e_ico)
ok_ico = all(link_is_cycle(adj_ico, v) for v in range(n_ico))
print(f"  V={r_ico['V']}  E={r_ico['E']}  F={r_ico['F']}  χ={r_ico['chi']}  "
      f"是晶子吗：{is_crystal(n_ico, e_ico)}")
print(f"  每个 id 连 {sorted(set(len(a) for a in adj_ico))} 条，"
      f"每个 id 的邻居构成闭环吗：{ok_ico}")

print("""
  十二元那个体是表算出来的，不需要"十二个球相切"。

  一条纯表的判读：**一个 id 的邻居构成闭环，它就是被自己的关系完全包住的**，
  不需要坐标也知道它在里面。将来判内 / 外可以直接用。
""")


# ============================================================ 三、跑一局

print("=" * 78)
print("三、跑一局")
print("=" * 78)

STEPS = 60000
SIZES = [4, 4, 6, 7, 12]
u = Universe(sizes=SIZES, p_nuc=0.5, a_bridge=0.00625, seed=SEED)
u.run(STEPS)

print(f"""
  {STEPS} 步，种子 {SEED}：
    每步以 0.5 的概率成核一份（尺寸按 4/4/6/7/12 的权重取）
    场里每份晶子每步以 0.00625 的概率出去碰一次
""")
print(f"  {'成核次数':<20}{u.born:>10}")
print(f"  {'桥接尝试':<20}{u.bridge_tried:>10}")
print(f"  {'净湮灭次数':<20}{u.ann:>10}")
print(f"  {'末帧在场':<20}{len(u.alive):>10}")
print(f"  {'末帧尺寸谱':<20}{u.spectrum()}")
print(f"  {'湮灭质量对':<20}{dict(sorted(u.pairs.items()))}")
print(f"  {'账平 成核−2×湮灭':<20}{u.balance():>10}")
print()
ls = u.life_stats()
print(f"  {'尺寸':>6}{'样本':>8}{'平均寿命':>10}{'标准差':>10}{'最长':>8}")
print("  " + "-" * 44)
for k, s in ls.items():
    print(f"  {k:>6}{s['n']:>8}{s['mean']:>10.0f}{s['std']:>10.0f}{s['max']:>8}")

print("""
  ⇒ 稳定簇有（末帧在场），净湮灭有（一次消失两份，账严丝合缝）。
    寿命标准差 ≈ 均值 —— 几何分布的指纹：死亡随机，不是衰减，晶子不会老。

  **但这是单次跑。** 换种子、换率、换模板，这些数会不会动，见 verify_engine.py。
""")


# ============================================================ 四、为什么是净的

print("=" * 78)
print("四、湮灭为什么是净的：复合体本身不成立")
print("=" * 78)
print("""
  两份闭合要同时显化，必须共享东西。这里先举五种，穷举在 verify_engine.py 第五节。
""")

base = enumerate_crystals(4)[0]
cases = []

e = sorted(set(base) | {(0, 4), (0, 5), (0, 6), (4, 5), (4, 6), (5, 6)})
cases.append(("共用一个 id", 7, e))

e = sorted(set(base) | {(0, 1), (0, 4), (0, 5), (1, 4), (1, 5), (4, 5)})
cases.append(("共用一条关系", 6, e))

e = sorted(set(base) | {(0, 4), (1, 4), (2, 4)})
cases.append(("共用一整张面", 5, e))

e = sorted(set(base) | {(0, 4), (0, 5), (0, 6), (4, 5), (4, 6), (5, 6), (3, 4)})
cases.append(("加一条跨边", 8, e))

e = sorted(set(base) | {(0, 4), (0, 5), (0, 6), (4, 5), (4, 6), (5, 6), (3, 7), (4, 7)})
cases.append(("桥 id 同时连两边", 8, e))

print(f"  {'共享方式':<24}{'V':>3}{'E':>4}{'共邻≠2 的边':>13}{'χ':>4}  结论")
print("  " + "-" * 68)
for name, n, e in cases:
    res = judge(n, e)
    _, over = faces_of(n, e)
    chi = "-" if res is None else res["chi"]
    print(f"  {name:<24}{n:>3}{len(e):>4}{len(over):>13}{str(chi):>4}  "
          f"{'成立' if res and res['chi'] == 2 else '不成立'}")

print("""
  五种共享全部不成立。

      两份闭合同时显化 ⟹ 复合体不是面体 ⟹ 这组关系不成立 ⟹ 两个都不存在

  湮灭是排他的直接后果，不是"整体判废"这个解读。H-ALLORNOTHING 可撤。
""")


# ============================================================ 五、边界

print("=" * 78)
print("五、这一版定死了什么、还欠什么")
print("=" * 78)
print("""
  由公理直接给出、不再需要假设：

    · 面 —— 表的函数（每边恰两个公共邻居），不是输入。
      H-FACET-NONDET 在工程层被绕开：不是"表不能定面"，
      而是"表必须自己定面，定不出来就不存在"。
    · 判据 —— 面体 + χ=2，无参数。
    · 排他 —— 所有共享方式都不成立，算出来的。
    · 湮灭 —— 排他的后果。H-ALLORNOTHING 可撤。
    · 抗老化 —— 成立只取决于当下的表；寿命是几何分布，不是衰减。

  还欠着的（按要紧程度）：

    · 相遇还是均匀的。任取两份就能桥接，等于所有晶子完全混合。
      下一个真问题：谁和谁有机会碰上。局域性不能靠给 id 编号，得从关系长出来。
    · 成核是贴模板，不是长出来。且贴面堆积会破坏"表自定面"（底三角变成多余三角），
      所以生长不能靠堆积 —— 这条限制是硬的。
    · χ=2 现在是外部判据。它该不该由局部规则自然满足，没做。
""")

rep = {
    "seed": SEED,
    "enum": {str(k): len(enumerate_crystals(k)) for k in range(4, 8)},
    "icosa": {"V": n_ico, "E": len(e_ico), "F": r_ico["F"],
              "chi": r_ico["chi"], "link_is_cycle": ok_ico},
    "run": {"steps": STEPS, "born": u.born, "bridge": u.bridge_tried,
            "ann": u.ann, "alive": len(u.alive), "balance": u.balance(),
            "spec": u.spectrum(), "pairs": dict(sorted(u.pairs.items())),
            "lives": ls},
}
with open("engine_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：engine_report.json")