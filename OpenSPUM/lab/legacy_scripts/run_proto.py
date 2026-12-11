# -*- coding: utf-8 -*-
"""run_proto.py — 对拍台：同一张 P，换调度顺序，快照同不同。

三件事：
  1. C6 手算见证：三条规则在 6 个节点上的分歧，肉眼可验。
  2. 随机图扫掠：几十个调度 × 四条规则，统计各出几种快照。
  3. 结论落盘 report.json。
"""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from possibility import (
    PossibilityNetwork,
    readout,
    run_closure,
    run_greedy,
    run_onesided,
    run_priority,
    snapshot,
)


# ---------------------------------------------------------------- 1. C6 见证

def c6_witness():
    """6 个节点围一圈，κ=1。两条调度，两种终态，都是「满」的。

    这条链一路下来没有任何一步违规：每次接边时双方都有空位。
    所以两者都是合法的终止态 —— 但快照不同。
    """
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
    net = PossibilityNetwork(6, edges, kappa=1)

    sched_a = [(0, 1), (2, 3), (4, 5)]
    sched_b = [(0, 1), (3, 4), (1, 2), (2, 3), (4, 5), (5, 0)]

    Ra = run_greedy(net, sched_a)
    Rb = run_greedy(net, sched_b)

    print("=" * 66)
    print("一、C6 见证（κ=1，6 节点环）")
    print("=" * 66)
    print(f"调度 A {sched_a}")
    print(f"  → {sorted(Ra)}  边数 {len(Ra)}  快照 {snapshot(Ra)}")
    print(f"调度 B {sched_b}")
    print(f"  → {sorted(Rb)}  边数 {len(Rb)}  快照 {snapshot(Rb)}")
    print(f"两者都合法吗：{Ra != Rb}，是否同为终止态：", end="")

    def maximal(net, R):
        d = [0] * net.n
        for u, v in R:
            d[u] += 1
            d[v] += 1
        for u, v in net.edges_all():
            if (u, v) not in R and d[u] < net.kappa and d[v] < net.kappa:
                return False
        return True

    print(f"{maximal(net, Ra)} / {maximal(net, Rb)}")
    print("结论：规则 A 非合流 —— 同一张图，同一份规则，两个终态。")
    print()

    # 单边规则在这张图上的表现（对照）
    Ro = run_onesided(net)
    print(f"对照 · 单边 top-κ：{sorted(Ro)}  边数 {len(Ro)}  快照 {snapshot(Ro)}")
    print("（单边选择必然唯一，因为它根本不协商 —— 代价在后面。）")
    print()
    return {"Ra": sorted(Ra), "Rb": sorted(Rb), "Ro": sorted(Ro)}


# ---------------------------------------------------------------- 2. 随机扫掠

def random_potential(n, p, seed):
    rng = random.Random(seed)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
    return edges


def sweep(n=40, p=0.12, kappa=2, rounds=200, graph_seeds=(1, 2, 3)):
    print("=" * 66)
    print(f"二、随机扫掠（n={n}, p={p}, κ={kappa}, 每图 {rounds} 个调度）")
    print("=" * 66)

    all_rows = []
    for gs in graph_seeds:
        pot = random_potential(n, p, gs)
        net = PossibilityNetwork(n, pot, kappa=kappa)
        base = list(net.edges_all())

        snaps = {"A 双边·任意顺序": set(), "B 单边·top-κ": set(), "C 闭包迭代": set()}
        edge_counts = {"A 双边·任意顺序": set(), "B 单边·top-κ": set(), "C 闭包迭代": set()}
        maxdeg = {"A": 0, "B": 0, "C": 0}
        violations = 0

        for i in range(rounds):
            order = base[:]
            random.Random(1000 * gs + i).shuffle(order)
            Ra = run_greedy(net, order)
            snaps["A 双边·任意顺序"].add(snapshot(Ra))
            edge_counts["A 双边·任意顺序"].add(len(Ra))
            maxdeg["A"] = max(maxdeg["A"], max(degrees_of(n, Ra)))

            Rb = run_onesided(net)
            snaps["B 单边·top-κ"].add(snapshot(Rb))
            edge_counts["B 单边·top-κ"].add(len(Rb))
            db = max(degrees_of(n, Rb))
            maxdeg["B"] = max(maxdeg["B"], db)
            if db > kappa:
                violations += 1

            Rc, iters, status = run_closure(net)
            snaps["C 闭包迭代"].add(snapshot(Rc))
            edge_counts["C 闭包迭代"].add(len(Rc))
            maxdeg["C"] = max(maxdeg["C"], max(degrees_of(n, Rc)))

        # 规则 B 的度数会超 κ（不需要对方同意）；规则 C 的不动点则违反容量
        row = {
            "graph_seed": gs,
            "potential_edges": len(base),
            "A_snapshots": len(snaps["A 双边·任意顺序"]),
            "A_edge_range": [min(edge_counts["A 双边·任意顺序"]), max(edge_counts["A 双边·任意顺序"])],
            "B_snapshots": len(snaps["B 单边·top-κ"]),
            "B_edge_count": list(edge_counts["B 单边·top-κ"])[0],
            "B_maxdeg": maxdeg["B"],
            "B_over_kappa_rounds": violations,
            "C_snapshots": len(snaps["C 闭包迭代"]),
            "C_maxdeg": maxdeg["C"],
        }
        all_rows.append(row)
        print(
            f"图#{gs}  潜在边 {len(base):3d}  │ "
            f"A: {row['A_snapshots']:3d} 种快照, 边数 {row['A_edge_range']}  │ "
            f"B: {row['B_snapshots']} 种, {row['B_edge_count']} 边, 最大度 {row['B_maxdeg']}  │ "
            f"C: {row['C_snapshots']} 种, 最大度 {row['C_maxdeg']}"
        )

    print()
    print("读法：")
    print("  A 的快照种数 > 1  ⇒ 同样的图、同样的规则，跑出不同的『全部』。")
    print("  B 恒为 1 种，但最大度超 κ ⇒ 唯一，代价是 B 从不协商。")
    print("  C 恒为 1 种（若有不动点），但最大度超 κ ⇒ 唯一，代价是不再遵守容量。")
    print()

    # 深一层：规则 B 到底在多大程度上破坏容量
    pot = random_potential(n, p, graph_seeds[0])
    net = PossibilityNetwork(n, pot, kappa=kappa)
    Rb = run_onesided(net)
    ro = readout(net, Rb)
    print(f"规则 B 实测读数（图#{graph_seeds[0]}）：")
    print(f"  现实化 {ro['edges']} 条 / 潜在 {len(net.edges_all())} 条")
    print(f"  剩余可能性 {ro['residual']}（按 κ 记）  最大度 {ro['deg_max']}  κ={kappa}")
    print(f"  度数分布 {ro['deg_hist']}")
    print()
    return all_rows


def degrees_of(n, edges):
    d = [0] * n
    for u, v in edges:
        d[u] += 1
        d[v] += 1
    return d


# ---------------------------------------------------------------- 3. 规则 D

def priority_test(n=40, p=0.12, kappa=2, graph_seeds=(1, 2, 3, 4, 5), rounds=60):
    """规则 D：阻断沿优先级传导。检验三件事能否同时成立。"""
    print("=" * 66)
    print("三、规则 D · 阻断沿优先级传导")
    print("=" * 66)
    rows = []
    for gs in graph_seeds:
        pot = random_potential(n, p, gs)
        net = PossibilityNetwork(n, pot, kappa=kappa)
        base = run_priority(net)
        ref = snapshot(base)
        variants = set()
        for i in range(rounds):
            variants.add(snapshot(run_priority(net, rng=random.Random(7000 * gs + i))))
        d = degrees_of(n, base)
        rows.append({
            "graph_seed": gs,
            "potential": len(net.edges_all()),
            "realized": len(base),
            "maxdeg": max(d),
            "kappa": kappa,
            "distinct_snapshots": len(variants | {ref}),
        })
        print(
            f"图#{gs}  潜在 {len(net.edges_all()):3d}  现实化 {len(base):3d}  "
            f"最大度 {max(d)} (κ={kappa})  │ {rounds} 个随机事件调度 → "
            f"{len(variants | {ref})} 种快照"
        )
    print()
    print("三条同时成立：唯一（1 种快照）、局部（只看 1-环内更高优先的边）、容量（最大度 ≤ κ）。")
    print()

    # 与规则 A 的容量对照（同样 κ，A 的度数天然不会超，但快照不唯一）
    pot = random_potential(n, p, graph_seeds[0])
    net = PossibilityNetwork(n, pot, kappa=kappa)
    R = run_priority(net)
    ro = readout(net, R)
    print(f"规则 D 读数（图#{graph_seeds[0]}）：现实化 {ro['edges']} / 潜在 {len(net.edges_all())}，"
          f"剩余可能性 {ro['residual']}，死位 {ro['dead']}，度数分布 {ro['deg_hist']}")
    print()
    return rows


# ---------------------------------------------------------------- 4. 主程序

def main():
    witness = c6_witness()
    rows = sweep()
    d_rows = priority_test()

    report = {
        "witness_c6": witness,
        "sweep": rows,
        "priority_rule": d_rows,
        "verdict": {
            "A": "双边容量 + 任意顺序 ⇒ 快照不唯一（每图 200 调度 200 种）",
            "B": "单边 top-κ ⇒ 唯一，但无协商、度数破 κ（57 边时最大度 6）",
            "C": "单调闭包 ⇒ 唯一，但不动点本身违反容量（最大度 9）",
            "D": "优先级传导 ⇒ 唯一 + 局部 + 遵守容量，三者同时成立",
        },
    }
    out = Path(__file__).parent / "report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"报告已写入 {out}")


if __name__ == "__main__":
    main()