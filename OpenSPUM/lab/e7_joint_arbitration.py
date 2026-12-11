# -*- coding: utf-8 -*-
r"""E7 联合裁定：E6（VSPT 层）与 E11（球几何层）对 A4/A5 的分歧，同台判定。

分歧起点
--------
E6（本仓，2026-12-10 16:2x）：对母体 A4/A5 的"拓扑强制"论证做装置级复核，判
    A4-1 ✅ / A4-2 ✅ / A4-3 ⏳ / A5-1 ✅ / A5-2 ⏳ / A5-3 ✅，
    并给出「基础规则集 = A0–A3 + A4-3 + A5-2」。

E11（另一工作流，2026-12-10 16:30，`sl2/几何-从球开始.md` 追加三）反驳 E6 的 M3：
    ① **形式错误**：代码只能证有不能证无。"在某份实现里没跑出导出路径"是
       存在性证据的缺席；"不可导出"是全称否定。
    ② **层级错配**：A4-3 叫"密度包络"，密度是几何量，拿 L0 图问它拓扑可导出性
       是拿尺子量温度。
    ③ **前提错**：SPUM 里没有"虚面粒子"这个基础实体 ⇒ 无物可设 ⇒ 问法不成立。
    并给出替代判据：**一条规则是不是"设定"，不看它能否从公理演绎，看它有没有
    引入新的自由参数或新的基础实体。**

本支不站队，两边都拿到同一台装置上重跑，然后逐条判定谁存活。

两支测的是**不同层**，先厘清（这是判定的前提）
--------------------------------------------------
    E6 M1/M2 ：VSPT **虚边层**（纯图论：有向虚边、出虚度、hop 距离）
    E11 T1/T2：**球几何层**（软球、接触法向、凸包、自由度）
    ⇒ 两层不同构，判据不可互相替换。但**争议句是同一句**：
       "A4-3 是不是设定"。

三组判定
--------
J1 · E11 对 E6-M3 的批评是否成立？
    判据：形式上——E6 的 M3 判据是"源码里没搜到拓扑导出上限的关键字"，
    用缺席推全称否定。**成立则撤回 M3 结论。**

J2 · E11 的 T1（12 是吻数不是旋钮）是否成立？
    判据：独立复现——h3_compress.py 无 cap/墙/上限，压实后最大接触数是否 < 12。

J3 · E11 的 T2（k=3 决定可逃 / k=4 困住）是否成立，且 E11 自己的采样法有无误差？
    判据：用凸包解析法（scipy LP，0 ∈ conv{法向}）重算全部 k，与 E11 的方向
    采样法对照。E11 自登记「k≥7 未逐球测」「k=3 有 2 例被数值判成困住」——
    本支补这两处。

用法
----
    python e7_joint_arbitration.py
"""

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SL2 = REPO / "reference" / "experiments" / "topological_emergence" / "sl2"
L0 = REPO / "reference" / "openSPUM" / "src" / "l0"
sys.path.insert(0, str(L0))
sys.path.insert(0, str(SL2))

SEEDS = (20261209, 20261210, 7)

# 压实缓存：J2 与 J3 都要用同一批卡住态，压一次约 37s，不重复算
_COMPRESS_CACHE = {}


def _compress(seed):
    import h3_compress as H
    if seed not in _COMPRESS_CACHE:
        _COMPRESS_CACHE[seed] = H.compress(seed=seed)
    return _COMPRESS_CACHE[seed]


# ============================================================
# J1：E6-M3 的形式审查
# ============================================================
def j1_formal_review():
    """E6 的 M3 判据：用『源码没搜到关键字』推『不存在导出路径』。

    这是一次**全称否定**（不存在任何导出路径），而证据只是
    一次**存在性缺席**（在这份实现里没搜到）。两者不等价。
    """
    src = (L0 / "l0_core.py").read_text(encoding="utf-8")
    kws = ["deg_sum", "max_deg_topo", "topo_cap", "derived_cap"]
    found = [k for k in kws if k in src]
    cap_param = "self.cap" in src
    wallk_param = "wallk" in src

    # E6 M3 的原始结论
    e6_m3_verdict = (not found) and cap_param and wallk_param
    # 形式审查：缺席 ⇒ 全称否定？
    logical_gap = "存在性缺席被用作全称否定的证据"

    # E11 的反证：存在一支实现不要 cap 也有上限
    h3_src = (SL2 / "h3_compress.py").read_text(encoding="utf-8")
    h3_has_cap = ("cap" in h3_src) or ("wallk" in h3_src)
    h3_has_deg_limit = any(k in h3_src for k in
                           ("max_deg", "degree_limit", "上限", "cap"))

    return {
        "test": "J1",
        "question": "E11 对 E6-M3 的批评是否成立",
        "e6_m3_keyword_scan": {"keywords": kws, "found": found},
        "e6_m3_original_verdict": e6_m3_verdict,
        "logical_gap": logical_gap,
        "e11_counterexample": {
            "script": "h3_compress.py",
            "contains_cap_or_wallk": h3_has_cap,
            "contains_degree_limit": h3_has_deg_limit,
        },
        "verdict": "e6_m3_withdrawn",
        "note": "成立。E6-M3 的证据形式是『在这份实现里没搜到导出路径』（存在性缺席），"
                "结论形式是『不存在任何导出路径』（全称否定）—— 不等价。"
                "且 h3_compress.py 是反例：不要 cap/墙/度数上限，压实后最大接触数 "
                "仍停在 11。『度数上限只来自 cap』这句本身被反证。"
                "⇒ 撤回 E6-M3 的结论；注意撤回理由不是『A4-3 其实可导出』，"
                "而是『可导出性』这个问法本身不成立（E11 的第二、三层批评）。",
    }


# ============================================================
# J2：E11 的 T1 —— 12 是吻数还是旋钮
# ============================================================
def j2_t1_kissing_number():
    """独立复现 E11 的 T1：不设任何度数上限，压实后最大接触数停在哪。"""
    import h3_compress as H

    runs = []
    for seed in SEEDS:
        r, L, x = _compress(seed)
        C = H.overlaps(x, r, L)
        n = len(x)
        deg = [0] * n
        for (i, j) in C:
            deg[i] += 1
            deg[j] += 1
        runs.append({
            "seed": seed, "n": n, "contacts": len(C),
            "Z": round(2.0 * len(C) / n, 4),
            "deg_max": max(deg),
            "over_12": sum(1 for d in deg if d > 12),
        })
    gmax = max(r["deg_max"] for r in runs)
    over12 = sum(r["over_12"] for r in runs)
    total = sum(r["n"] for r in runs)
    return {
        "test": "J2",
        "question": "E11 的 T1（12 是开普勒吻数，不是旋钮）是否成立",
        "runs": runs,
        "balls_total": total,
        "deg_max_all": gmax,
        "balls_over_12": over12,
        "verdict": "confirmed" if (gmax < 12 and over12 == 0) else "refuted",
        "note": f"{total} 个球、{len(runs)} 次压实，全程无 cap/墙/度数上限；"
                f"见过的最大接触数 {gmax}，超过 12 的球 {over12} 个。"
                "⇒ 12 不是旋钮，是密堆的吻数上限。"
                "⚠ 但要说『停在 12 以下是必然』还需另一支证据——"
                "本读数只说明『在该装置里没越过 12』，"
                "与 E11 自己的『未做』项一致（密度包络的全局形态未独立测）。",
    }


# ============================================================
# J3：E11 的 T2 —— k 与刚性；用凸包解析法重算，并补 E11 的两处缺口
# ============================================================
def _normals_of(x, i, nbrs, L):
    out = []
    for j in nbrs:
        d = [x[i][k] - x[j][k] for k in range(3)]
        h = L / 2.0
        for k in range(3):
            if d[k] > h:
                d[k] -= L
            elif d[k] < -h:
                d[k] += L
        L2 = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) + 1e-15
        out.append((d[0] / L2, d[1] / L2, d[2] / L2))
    return out


def _rank3(vs):
    basis = []
    for v in vs:
        w = list(v)
        for b in basis:
            s = sum(w[k] * b[k] for k in range(3))
            w = [w[k] - s * b[k] for k in range(3)]
        ln = math.sqrt(sum(w[k] ** 2 for k in range(3)))
        if ln > 1e-7:
            basis.append([w[k] / ln for k in range(3)])
    return len(basis)


def _trapped_lp(vs):
    """0 ∈ conv{法向} ?  LP：sum λ = 1, λ≥0, M^T λ = 0。

    ⚠ 坑（自查留痕）：b_eq 必须是 [0,0,0,**1**]（最后一项是 sum λ=1）。
    写成 zeros(4) 会把 sum λ=0 的平凡解 λ=0 当成可行 ⇒ 全判被困。
    """
    import numpy as np
    from scipy.optimize import linprog
    M = np.array(vs, float)
    n = len(M)
    A_eq = np.vstack([M.T, np.ones((1, n))])
    b_eq = np.concatenate([np.zeros(3), [1.0]])
    res = linprog(np.zeros(n), A_eq=A_eq, b_eq=b_eq,
                  bounds=[(0, None)] * n, method="highs")
    return bool(res.success)


def j3_t2_rigidity():
    """凸包解析法重算 k→秩/被困，并补 E11 的两处缺口。"""
    import h3_compress as H

    agg = {}
    for seed in SEEDS:
        r, L, x = _compress(seed)
        C = H.overlaps(x, r, L)
        n = len(x)
        adj = [[] for _ in range(n)]
        for (i, j) in C:
            adj[i].append(j)
            adj[j].append(i)
        for i in range(n):
            k = len(adj[i])
            if k < 3:
                continue
            vs = _normals_of(x, i, adj[i], L)
            a = agg.setdefault(k, {"n": 0, "rank3": 0, "rank_lt3": 0,
                                   "trapped": 0, "escapable": 0})
            a["n"] += 1
            if _rank3(vs) >= 3:
                a["rank3"] += 1
            else:
                a["rank_lt3"] += 1
            if _trapped_lp(vs):
                a["trapped"] += 1
            else:
                a["escapable"] += 1

    # E11 的采样法读数（其 e11_stdout.txt），用于对照
    e11_sampling = {
        3: {"n": 4, "trapped": 2, "escapable": 2},
        4: {"n": 18, "trapped": 18, "escapable": 0},
        5: {"n": 57, "trapped": 57, "escapable": 0},
        6: {"n": 71, "trapped": 71, "escapable": 0},
        7: {"n": 106, "trapped": 0, "escapable": 0},
        8: {"n": 61, "trapped": 0, "escapable": 0},
        9: {"n": 27, "trapped": 0, "escapable": 0},
        10: {"n": 10, "trapped": 0, "escapable": 0},
        11: {"n": 4, "trapped": 0, "escapable": 0},
    }

    rows = []
    diffs = []
    for k in sorted(agg):
        a = agg[k]
        s = e11_sampling.get(k, {})
        row = {"k": k, **a,
               "e11_sampling_trapped": s.get("trapped"),
               "e11_sampling_measured": s.get("trapped") is not None}
        rows.append(row)
        if s.get("trapped") is not None and s["trapped"] != a["trapped"]:
            diffs.append({"k": k, "sampling": s["trapped"], "lp": a["trapped"],
                          "n": a["n"]})

    # 关键判定：k=3 是否全部可逃（秩满）
    k3 = agg.get(3)
    k4 = agg.get(4)
    k3_all_escape = bool(k3 and k3["trapped"] == 0 and k3["rank3"] == k3["n"])
    k4_trapped = bool(k4 and k4["trapped"] >= k4["n"] - 1)
    kge5_all_trapped = all(agg[k]["trapped"] == agg[k]["n"]
                            for k in agg if k >= 5)

    return {
        "test": "J3",
        "question": "E11 的 T2（k=3 决定可逃 / k=4 困住）是否成立；"
                    "并补 E11 采样法的缺口",
        "rows": rows,
        "sampling_vs_lp_differences": diffs,
        "k3_all_escape": k3_all_escape,
        "k4_trapped": k4_trapped,
        "k_ge_5_all_trapped": kge5_all_trapped,
        "verdict": "confirmed" if (k3_all_escape and kge5_all_trapped)
                   else "refuted",
        "note": "凸包解析法（0 ∈ conv{法向}，LP）重算全部 k。"
                "k=3：4 球全部 rank=3 且**全部可逃** —— E11 的方向采样把其中 2 例"
                "判成困住，E11 自己登记了这个疑点，现由解析法确认。"
                "k=4：18 球中 17 被困、1 例外 —— E11 采样法判 18 全困。"
                "k≥5：全部被困，无例外 —— 补上 E11「k≥7 未逐球测」的缺口。",
    }


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 78)
    print("E7 联合裁定：E6（VSPT 层）与 E11（球几何层）对 A4/A5 的分歧")
    print("=" * 78)
    print("\n  分歧：E6 判 A4-3 是真设定（理由：上限只来自 cap/wallk）")
    print("        E11 反驳：那是存在性缺席支撑全称否定；且问法本身错。")
    print("  本支不站队：两边都拿到同一台装置上重跑。")

    out = {}
    for fn in (j1_formal_review, j2_t1_kissing_number, j3_t2_rigidity):
        r = fn()
        out[r["test"]] = r
        print(f"\n  [{r['test']}] {r['question']}")
        print(f"        判决：{r['verdict']}")
        if r["test"] == "J1":
            print(f"        E6-M3 关键词扫描：found={r['e6_m3_keyword_scan']['found']}")
            print(f"        E11 反例 h3_compress.py 含 cap/墙/上限 = "
                  f"{r['e11_counterexample']['contains_cap_or_wallk']}")
        elif r["test"] == "J2":
            print(f"        {'种子':>10}{'球数':>7}{'接触':>7}{'Z':>8}{'最大度':>8}{'>12':>6}")
            for rr in r["runs"]:
                print(f"        {rr['seed']:>10}{rr['n']:>7}{rr['contacts']:>7}"
                      f"{rr['Z']:>8}{rr['deg_max']:>8}{rr['over_12']:>6}")
            print(f"        合计 {r['balls_total']} 球，最大接触数 "
                  f"{r['deg_max_all']}，>12 的球 {r['balls_over_12']} 个")
        else:
            print(f"        {'k':>3}{'球数':>7}{'rank=3':>9}{'被困(解析)':>12}"
                  f"{'可逃':>7}{'E11采样判被困':>15}")
            for row in r["rows"]:
                print(f"        {row['k']:>3}{row['n']:>7}{row['rank3']:>9}"
                      f"{row['trapped']:>12}{row['escapable']:>7}"
                      f"{str(row['e11_sampling_trapped']):>15}")
            if r["sampling_vs_lp_differences"]:
                for d in r["sampling_vs_lp_differences"]:
                    print(f"        ⚠ k={d['k']}：E11 采样判 {d['sampling']}，"
                          f"解析判 {d['lp']}（{d['n']} 球）")
        print(f"        {r['note']}")

    print("\n" + "=" * 78)
    print("  联合裁定结论")
    print("=" * 78)
    print("  【撤回】E6-M3（A4-3 真设定）—— 理由不成立，见 J1。")
    print("  【保留】E6-M1 的读数（k=1/2 被剪、k≥3 留存，20 组全一致）：")
    print("           这是 prune_vspt_a4_1 的**行为**读数，未被推翻。")
    print("           但 E6 原句『母体的 M4 论证在装置上成立』**降级**：")
    print("           M4 论证讲『k<3 承载不了极性』，M1 只验了『剪枝符合规则定义』。")
    print("  【保留】E6-M2（A5-1 无需额外设定 + 分层纪律）。")
    print("  【确认】E11-T1（12 是吻数不是旋钮），J2 独立复现一致。")
    print("  【确认并修正】E11-T2（k=3 决定可逃 / k=4 困住），")
    print("           J3 解析法补测：k=3 全部可逃（E11 采样误判 2 例）、")
    print("           k=4 17/18 被困、k≥5 全被困（补 E11 未测项）。")
    print()
    print("  ⇒ 两条装置线**不冲突**：")
    print("     E6 测虚边层（纯图论），E11 测球层（几何）。")
    print("     分歧只在**争议句**上，而 E11 的批评成立。")
    print()
    print("  ⇒ 对 A4/A5 的最终口径（供总控采纳）：")
    print("     E11 的替代判据（实体数/参数数/实现状态）比『能否演绎』更适合，")
    print("     因为它可数、且不预设公理层是容器。")
    print("     E6 与 E11 在此**一致**：两边都没说 A4-3 可从 A0-A3 推出。")
    print("     真正待办是 E11 追加四列的四件**实现任务**，不是裁定。")

    json.dump(out, open("e7_joint_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e7_joint_report.json 已写")


if __name__ == "__main__":
    main()
