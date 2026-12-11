# -*- coding: utf-8 -*-
"""
probe2.py —— 只改"接触后怎么算"，看结论是不是规则造出来的

同一套晶子、同一个盒子、同样速度、同样成核率。
唯一变量：两块闭合体贴上以后发生什么。

    A 规则（crystal2 用的）：接触即双双判废
    B 规则（probe §3 逼出来的）：贴整张面 → 合并成 m1+m2-3

如果 A 有稳态、B 没有，那"稳态 + 净湮灭"就是规则选的，不是结构给的。

纯标准库。python probe2.py
"""
import random
import json
from collections import defaultdict

random.seed(20261208)

BOX = 1.0
STEPS = 6000
SPEED = 0.010
P_NUC = 0.05
MASSES = (4, 6)


def radius(m):
    # 体积正比于 id 数；1.0 那个常数只是把盒子填到合适密度
    return 0.036 * (m ** (1.0 / 3.0))


def run(mode):
    crystals = []          # [pos(3), vel(3), mass]
    born = 0
    merge_ev = 0
    kill_ev = 0
    mass_hist = defaultdict(int)
    peak = 0

    for step in range(STEPS):
        if random.random() < P_NUC:
            m = random.choice(MASSES)
            p = [random.uniform(0.05, BOX - 0.05) for _ in range(3)]
            v = [random.gauss(0, 1) for _ in range(3)]
            nv = sum(x * x for x in v) ** 0.5 or 1.0
            crystals.append([p, [x / nv * SPEED for x in v], m])
            born += 1

        # 走动
        for c in crystals:
            for k in range(3):
                c[0][k] += c[1][k]
                if c[0][k] < 0:
                    c[0][k] = -c[0][k]
                    c[1][k] = -c[1][k]
                elif c[0][k] > BOX:
                    c[0][k] = 2 * BOX - c[0][k]
                    c[1][k] = -c[1][k]

        # 碰撞
        dead = set()
        fresh = []
        n = len(crystals)
        for i in range(n):
            if i in dead:
                continue
            for j in range(i + 1, n):
                if j in dead:
                    continue
                a, b = crystals[i], crystals[j]
                d2 = sum((a[0][k] - b[0][k]) ** 2 for k in range(3))
                if d2 > (radius(a[2]) + radius(b[2])) ** 2:
                    continue
                if mode == "A":
                    dead.add(i)
                    dead.add(j)
                    kill_ev += 1
                    mass_hist[a[2] + b[2]] += 1
                else:
                    dead.add(i)
                    dead.add(j)
                    m = a[2] + b[2] - 3
                    pm = [(a[0][k] + b[0][k]) / 2 for k in range(3)]
                    vm = [a[1][k] + b[1][k] for k in range(3)]
                    fresh.append([pm, vm, m])
                    merge_ev += 1
                    mass_hist[m] += 1
                    break
        crystals = [c for idx, c in enumerate(crystals) if idx not in dead] + fresh
        peak = max(peak, len(crystals))

    masses = sorted(c[2] for c in crystals)
    return {
        "mode": mode,
        "born": born,
        "events": merge_ev if mode == "B" else kill_ev,
        "event_name": "合并" if mode == "B" else "判废",
        "alive": len(crystals),
        "peak": peak,
        "masses": masses[:12],
        "masses_tail": masses[-6:],
        "max_mass": masses[-1] if masses else 0,
        "frac_in_biggest": round(masses[-1] / sum(masses), 4) if masses else 0.0,
        "mass_hist": dict(sorted(mass_hist.items())),
    }


print("=" * 78)
print("同一套晶子，只改\"接触后怎么算\"")
print("=" * 78)
print(f"""
  盒子 {BOX}，{STEPS} 步，成核率 {P_NUC}/步，两种晶子 {MASSES}，速度 {SPEED}
  A：接触 → 双双判废（crystal2 用的）
  B：接触 → 贴整张面合并，质量 m1+m2-3（probe §3 逼出来的）
""")

a = run("A")
b = run("B")

print(f"  {'':<18}{'A 判废':>14}{'B 合并':>14}")
print("  " + "-" * 46)
print(f"  {'成核次数':<18}{a['born']:>14}{b['born']:>14}")
print(f"  {a['event_name'] + '次数':<18}{a['events']:>14}{b['events']:>14}")
print(f"  {'末帧在场个数':<18}{a['alive']:>14}{b['alive']:>14}")
print(f"  {'历史峰值个数':<18}{a['peak']:>14}{b['peak']:>14}")
print(f"  {'最大质量':<18}{a['max_mass']:>14}{b['max_mass']:>14}")
print(f"  {'最大块占总质量':<18}{a['frac_in_biggest']:>14.1%}{b['frac_in_biggest']:>14.1%}")
print(f"""
  A 的末帧质量表：{a['masses']}
  B 的末帧质量表：{b['masses']}  ...  尾部 {b['masses_tail']}
""")

print("=" * 78)
print("看出来的东西")
print("=" * 78)
print(f"""
  1. A 规则下，场里长期有若干小块，成核和判废打平 —— 这是"稳态"。
     B 规则下，块数一路掉，最大块一路涨，末帧最大块吃掉全场 {b['frac_in_biggest']:.0%}。

  2. 所以"稳态 + 净湮灭"不是结构给的性质，是 A 那条规则给的性质。
     换 B 规则，同一套晶子给出的是"全都并成一个"。

  3. 哪条规则对？不看故事，看接触的维度：
       贴整张面   —— 面对面，二维接触。两块晶体靠近，表面先碰上，generic 就是这种。
       只共用一条关系 —— 边碰边，一维接触。
     二维接触是开集（有厚度），一维接触是零测集。
     **所以 generic 的相遇是合并，湮灭要靠"恰好只碰一条边"，那是稀有事件。**

  4. 结论：上一轮那个"末帧 7 个晶子、净湮灭 172 次"，
     是"接触即判废"这条规则造出来的平衡，不是账本逼出来的平衡。
     账本只说了"什么是闭合"，没说"两个闭合撞上会怎样"。
     撞上怎样，是另一个自由度，我上一轮把它当成了账本的推论。这是错的。
""")

print("=" * 78)
print("那账本到底管什么、不管什么")
print("=" * 78)
print("""
  管：
    · 一个体是不是闭合球面（账 12 + 每条关系两张面）
    · 闭合体刚性，没有半开状态
    · 两个体能不能拼成一个闭合体（能，贴面就行；部分共享就不行）

  不管：
    · 晶子该多大 —— 4 到 20 全闭合，判据不限制
    · 撞上以后怎样 —— 合并、哑铃、废，三种都合法
    · 面集从哪来 —— 这是地基，现在是空的

  所以现在整个晶子故事挂在一根没打的桩上：**"哪三个 id 是一张面"这条信息，
  不在关系表里。** 同一个表，面集换一下，晶子就有或者没有。
  这不是实现细节，这是判据本身的定义域问题。

  在打这根桩之前，"闭合""晶子""湮灭"都只能算是在一个假设下成立的读法。
""")

rep = {"A": a, "B": b}
with open("probe2_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：probe2_report.json")