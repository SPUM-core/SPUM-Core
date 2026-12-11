# -*- coding: utf-8 -*-
"""E3c 度流方向：slide 是不是偏好高 degree 节点。

E3b 结论：slide 把度方差从 3.26 推到 5.73（+76%），但聚类反而下降。
问题：度流的方向是什么？a 减 1、c 加 1，c 是倾向高度还是低度？

三种 c 选择策略对照（其余规则完全相同）：
    uniform  均匀选（当前实现的真实行为）
    high     偏好度最高的候选
    low      偏好度最低的候选

记录每次 slide 的 (deg_a, deg_c)，统计度流与方差终值。

判据：
    uniform 的 var 明显高于 low、接近 high → 均匀候选已偏向高度
    uniform 居中                              → 中性漂变，增长另有来源
    uniform 接近 low                          → 反偏好（约束 c∉adj[b] 逼向低度）
"""

import json
import random

from observe import bridges
from verdict import ESTABLISHED, PARTIAL, row, table
from e2d_slide import base_graph

STEPS = 10000
SAMPLE = 2000
SEED = 20261208


def slide_variant(g, rng, bridges_set, policy):
    """执行一次 slide，返回 (deg_a, deg_c, deg_b) 的前值。"""
    nodes = [v for v in range(g.n) if g.degree(v) >= 3]
    if not nodes:
        return None
    rng.shuffle(nodes)
    for a in nodes[:60]:
        da = g.degree(a)
        nb = [b for b in g.adj[a]
              if (min(a, b), max(a, b)) not in bridges_set]
        rng.shuffle(nb)
        for b in nb:
            cand = [c for c in g.adj[a] if c != b and c not in g.adj[b]]
            if not cand:
                continue
            if policy == "high":
                c = max(cand, key=lambda x: g.degree(x))
            elif policy == "low":
                c = min(cand, key=lambda x: g.degree(x))
            else:
                c = cand[rng.randrange(len(cand))]
            da, db, dc = g.degree(a), g.degree(b), g.degree(c)
            g.delete(a, b)
            g.add(c, b)
            return (da, dc, db)
    return None


def var_of(g):
    degs = [g.degree(v) for v in range(g.n)]
    mean = sum(degs) / len(degs)
    return sum((d - mean) ** 2 for d in degs) / len(degs)


def run_arm(policy, steps=STEPS):
    g = base_graph()
    rng = random.Random(SEED + 12)
    flows = []
    trace = []
    idle = 0
    for f in range(1, steps + 1):
        r = slide_variant(g, rng, set(bridges(g)), policy)
        if r is None:
            idle += 1
        else:
            flows.append(r)
        if f % SAMPLE == 0:
            trace.append({"step": f, "var": round(var_of(g), 3),
                          "idle_pct": round(100 * idle / SAMPLE, 1)})
            idle = 0
    mean_da = sum(x[0] for x in flows) / len(flows) if flows else 0
    mean_dc = sum(x[1] for x in flows) / len(flows) if flows else 0
    return {"policy": policy, "var": round(var_of(g), 3),
            "mean_deg_a": round(mean_da, 3),
            "mean_deg_c": round(mean_dc, 3),
            "delta": round(mean_dc - mean_da, 3),
            "trace": trace}


def main():
    print("=" * 86)
    print("E3c 度流方向：slide 是否偏好高 degree（三策略对照）")
    print("=" * 86)

    arms = [run_arm("uniform"), run_arm("high"), run_arm("low")]

    print(f"  {'策略':<10}{'终值方差':>10}{'均 deg_a':>10}{'均 deg_c':>10}{'Δ(c−a)':>9}")
    for a in arms:
        print(f"  {a['policy']:<10}{a['var']:>10.2f}{a['mean_deg_a']:>10.2f}"
              f"{a['mean_deg_c']:>10.2f}{a['delta']:>+9.2f}")

    print("\n  方差轨迹：")
    for i, s in enumerate(arms[0]["trace"]):
        row_s = f"    步 {s['step']:>5}"
        for a in arms:
            row_s += f"  {a['policy']}={a['trace'][i]['var']:>6.2f}"
        print(row_s)

    u, h, l = arms
    # 判断 uniform 落在 high 与 low 之间的相对位置
    if h["var"] - l["var"] > 0.01:
        pos = (u["var"] - l["var"]) / (h["var"] - l["var"])
    else:
        pos = 0.5

    if pos > 0.66:
        verdict = ESTABLISHED
        note = f"uniform 贴近 high（位置 {pos:.0%}）：均匀候选已偏向高度"
    elif pos < 0.34:
        verdict = PARTIAL
        note = f"uniform 贴近 low（位置 {pos:.0%}）：约束逼向低度"
    else:
        verdict = PARTIAL
        note = f"uniform 居中（位置 {pos:.0%}）：中性漂变"

    rows = [
        row("终值方差", f"high {h['var']} / uniform {u['var']} / low {l['var']}",
            "ok", ""),
        row("度流 Δ(c−a)", f"uniform {u['delta']:+.2f}", "ok",
            "正=流向高度，负=流向低度"),
        row("uniform 相对位置", f"{pos:.0%}（0=low，1=high）", verdict, note),
    ]
    table(rows, "\n判决")

    json.dump({"arms": [{k: v for k, v in a.items() if k != "trace"}
                        for a in arms],
               "traces": {a["policy"]: a["trace"] for a in arms},
               "position": pos, "verdict": verdict, "note": note},
              open("e3c_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e3c_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
