# -*- coding: utf-8 -*-
"""E23 拆掉 n 之后，尺寸靠什么稳住

三臂已经跑过（见 e23_stdout.txt）：
  anchor（原 attach 规则）  指数爆炸：12000 步 V=18059、E=20181、坟场 35127
  open_edge / face          一步死干净（吸收态：没有开口 → 不再出生 → 只剩断 → 归零）

⇒ 原规则里 n 不是背景，是**压尺寸的唯一部件**。

本脚本换压尺寸的东西：不用参数，用硬约束。
  witness    两端没有共同邻居的关系必须剪 —— 剪掉的是"画不出位置的关系"
  cap_faces  一条关系最多 5 个面 —— 几何上限，已由面扇弦长验过

看：靠约束能不能把尺寸压成一个稳态。
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legacy_scripts.openspum_engine_born import BornSPUM


def run(label, steps=12000, watch=3000, **kw):
    g = BornSPUM(**kw)
    traj = []
    for t in range(steps):
        g.step()
        if (t + 1) % watch == 0:
            s = g.stats()
            s["t"] = t + 1
            traj.append(s)
    return label, g, traj


def main():
    print("=" * 78)
    print("E23 拆掉 n：尺寸靠什么稳住")
    print("=" * 78)
    arms = [
        ("A 裸的（原规则，无 n）", dict(birth="anchor")),
        ("E 只在开口面生 + 面数上限5", dict(birth="face", cap_faces=5,
                                     init="triangles", init_nodes=60)),
        ("F 只在开口边生 + 面数上限5", dict(birth="open_edge", cap_faces=5,
                                      init="triangles", init_nodes=60)),
        ("G 同 E 但出生率×5", dict(birth="face", cap_faces=5, rate=0.01,
                              init="triangles", init_nodes=60)),
    ]
    out = {}
    for label, kw in arms:
        label, g, traj = run(label, **kw)
        print(f"\n  [{label}]  {kw}")
        print(f"    {'t':>7}{'V':>8}{'E':>8}{'平均度':>8}{'最大度':>7}{'坟场':>8}")
        for s in traj:
            print(f"    {s['t']:>7}{s['V']:>8}{s['E']:>8}"
                  f"{s['avg_deg']:>8.2f}{s['max_deg']:>7}{s['graveyard']:>8}")
        vs = [s["V"] for s in traj]
        if len(vs) >= 3:
            g1 = vs[2] / max(vs[1], 1)
            g2 = vs[3] / max(vs[2], 1)
            verdict = ("爆（指数）" if g2 > 1.2 else
                       "塌（归零）" if vs[-1] == 0 else
                       "稳住了" if 0.7 < g2 < 1.3 else "在漂")
            print(f"    → {verdict}：末段增速 ×{g2:.2f}")
        else:
            verdict = "?"
        out[label] = {"traj": traj, "kw": {k: str(v) for k, v in kw.items()},
                      "verdict": verdict}
    json.dump(out, open("e23_engine_no_n.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e23_engine_no_n.json 已写")


if __name__ == "__main__":
    main()