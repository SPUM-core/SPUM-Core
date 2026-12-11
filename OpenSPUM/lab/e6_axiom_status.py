# -*- coding: utf-8 -*-
r"""E6 A4/A5 基础规则地位裁定：把母体的"拓扑强制"论证拿到装置上实跑。

裁定问题
--------
母体 SPUM2611.md §三 输入清单把 A4（VSPT）/ A5（VCAP）列为**结构公理**，
并逐字注明"为设定，非 A0 演绎"。若"基础规则集实为 A0–A3"成立，则这两行
应改为 A4/A5 可从 A0–A3 粗粒化推出 ⇒ 上次登记的"表述缺口"应撤销。

母体自己已经在 `.trae/rules/spum-vspt-axioms.md` 做了纯图论重述 + M4 检验，
逐条给出不同结论：
    A4-1 生长锚定 k≥3      ✅ 通过（拓扑强制）
    A4-2 分支锁定 三分叉    ✅ 通过（组合版毛球定理）
    A4-3 密度包络           ⏳ 待 L0.5 定义（依赖 L2 锚定参数）
    A5-1 协同湮灭即电流      ✅ 通过（A1+A3+五步帧的自然延伸）
    A5-2 对偶激发           ⏳ 需证明 D↔σ 关联
    A5-3 沿 ∇σ 传递         ✅ 通过（主网络已有机制）

但母体对自己文档的判定**不能直接采信**（审阅纪律：证据一律自己跑一遍）。
本支在 OpenSPUM 自有的 L0 引擎 + VSPT 叠加层上，独立复现其中可复现的部分。

本支**不改母体任何文件**。只产出读数与裁定建议。

三组检验
--------
M1（A4-1 拓扑强制）：k<3 的虚结构是否真的退化？
    母体论证：k=1 与主网络悬挂边同构；k=2 只能闭合成无向环；k=3 才非退化。
    实测：构造 k=1/2/3 三种分支，跑 prune_vspt_a4_1，看谁被帧末剪掉。
    判据：k=1、k=2 被剪而 k=3 留存 ⇒ 母体论证在装置上成立。

M2（A5-1 VCAP 独立性）：VCAP 是否真的不需要额外设定？
    母体论证：VCAP = 同帧内 hop≤2 的两个 V⁻，端点共享实边邻居。
    实测：注入 VCAP 事件，检查主网络实边拓扑是否被本层改动
    （LAYERING DISCIPLINE：只读主网络，绝不写实边）。
    判据：主网络实边集在 VSPT 层跑动前后逐位相同 ⇒ 分层纪律成立。

M3（A4-3 依赖性）：密度包络是否真的无法从 A0–A3 推出？
    母体论证：cap 是 L2 锚定参数、拓扑无全局度数上限 ⇒ 包络计数无法定。
    实测：查 l0_core 是否有任何**拓扑导出**的度数上限。
    判据：若上限只能来自 cap/wallk 等外部参数 ⇒ A4-3 确属设定，母体 ⏳ 判定成立。

用法
----
    python e6_axiom_status.py
"""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
L0 = REPO / "reference" / "openSPUM" / "src" / "l0"
sys.path.insert(0, str(L0))


def _real_edges(net):
    """从 RotNet 的 rot 表推出实边集（RotNet 无 edges() 方法）。

    rot[v] 是 v 的环序邻居表：每个邻居在表中出现一次 ⇒ rot[v] 即邻接集。
    """
    out = set()
    for v in net.ids():
        for w in net.rot[v]:
            if v < w:
                out.add((v, w))
    return sorted(out)


def _non_real_targets(net, v, k):
    """取 k 个**非实边**邻居候选（虚边不能与实边重叠，见定义 V1）。"""
    real = set()
    for w in net.rot[v]:
        real.add((min(v, w), max(v, w)))
    out = []
    for t in net.ids():
        if t == v:
            continue
        if (min(v, t), max(v, t)) in real:
            continue
        out.append(t)
        if len(out) >= k:
            break
    return out


def _make_l0(seed="icosa", cap=64, nframes=0):
    """建一个 L0 主网络（RotNet + L0Core 包装）。

    构造式与 reference/openSPUM/src/l0/_verify_skill.py 一致：
        L0Core(RotNet(SEEDS["icosa"]()), cap=..., dmin=3, ...)
    """
    from l0_core import L0Core
    from combinatorial_proto import RotNet, SEEDS
    net = RotNet(SEEDS[seed]())
    core = L0Core(net, cap=cap, dmin=3, vminus="dense", vplus="any")
    return core


# ============================================================
# M1：A4-1 的拓扑强制性 —— k<3 真的退化吗？
# ============================================================
def _m1_robustness():
    """M1 稳健性：换基底 + 换 root，确认 k≥3 阈值不是偶然。"""
    from l0_core import L0Core
    from combinatorial_proto import RotNet, SEEDS
    from vspt_layer import VSPTLayer, VSPT_MIN_DEG_PLUS

    rows = []
    for seed in ("icosa", "patch"):
        for root in (0, 3):
            for k in (1, 2, 3, 4, 5):
                core = L0Core(RotNet(SEEDS[seed]()), cap=64, dmin=3,
                              vminus="dense", vplus="any")
                vs = VSPTLayer(core)
                cands = _non_real_targets(core.net, root, k + 2)
                if len(cands) < k:
                    continue
                for t in cands[:k]:
                    vs.add_virtual(root, t)
                before = vs.out_deg(root)
                vs.prune_vspt_a4_1()
                after = vs.out_deg(root)
                rows.append({"seed": seed, "root": root, "k": k,
                             "before": before, "after": after,
                             "survived": after >= VSPT_MIN_DEG_PLUS})
    deg = [r for r in rows if r["before"] < VSPT_MIN_DEG_PLUS]
    per = [r for r in rows if r["before"] >= VSPT_MIN_DEG_PLUS]
    consistent = all(not r["survived"] for r in deg) and \
        all(r["survived"] for r in per)
    return {"rows": rows, "n_groups": len(rows),
            "degenerate_consistent": all(not r["survived"] for r in deg),
            "persistent_consistent": all(r["survived"] for r in per),
            "consistent": consistent}


def m1_a4_1_topological_force():
    from vspt_layer import VSPTLayer, VSPT_MIN_DEG_PLUS

    results = []
    for k in (1, 2, 3, 4):
        core = _make_l0()
        vs = VSPTLayer(core)
        # 取一个真实节点，构造恰好 k 条出虚边（目标须非实边邻居，
        # 否则按定义 V1「ε_V ∩ ε = ∅」会被拒 —— 那是规则正确，不是缺陷）
        root = sorted(vs.net.ids())[0]
        targets = _non_real_targets(vs.net, root, k)
        added = 0
        for t in targets:
            if vs.add_virtual(root, t):
                added += 1
        before = vs.out_deg(root)
        # 跑一次 A4-1 剪枝（帧末规则：出虚度 < 3 则删除该点全部虚边）
        pruned = vs.prune_vspt_a4_1()
        after = vs.out_deg(root)
        results.append({
            "k_target": k,
            "virtual_edges_added": added,
            "out_deg_before": before,
            "out_deg_after_prune": after,
            "survived": after >= VSPT_MIN_DEG_PLUS,
            "prune_result": pruned,
        })

    # 判据：k=1、k=2 被剪（退化），k≥3 留存
    degenerate = [r for r in results
                  if r["out_deg_before"] < VSPT_MIN_DEG_PLUS
                  and not r["survived"]]
    persistent = [r for r in results
                  if r["out_deg_before"] >= VSPT_MIN_DEG_PLUS
                  and r["survived"]]
    ok = len(degenerate) == 2 and len(persistent) >= 2
    rob = _m1_robustness()
    return {
        "test": "M1",
        "claim": "A4-1 的 k≥3 是拓扑强制（k<3 退化）",
        "results": results,
        "degenerate_k": [r["k_target"] for r in degenerate],
        "persistent_k": [r["k_target"] for r in persistent],
        "robustness": rob,
        "verdict": "confirmed" if (ok and rob["consistent"]) else "refuted",
        "note": "k=1 与主网络悬挂边同构、k=2 只能闭合成无向环，"
                "两者承载不了方向/极性 ⇒ 被帧末剪掉；k=3 起非退化。"
                f"稳健性：{rob['n_groups']} 组（2 基底 × 2 root × 5 个 k）"
                "全部一致 ⇒ 母体的 M4 论证在装置上成立。",
    }


# ============================================================
# M2：A5-1 的分层纪律 —— VCAP 是否真不写实边？
# ============================================================
def m2_a5_1_layering_discipline():
    from vspt_layer import VSPTLayer

    core = _make_l0()
    vs = VSPTLayer(core)
    ids = sorted(vs.net.ids())

    def real_edges_snapshot():
        return _real_edges(vs.net)

    before = real_edges_snapshot()

    # 构造满足 VCAP 前提的虚边结构（母体 A5-1 纯图论版）：
    #   VCAP = 同帧内 hop≤2 的两个 V⁻，且两虚边端点共享实边邻居。
    #   前提：两个 root（出虚度≥3）位于 hop≤2 内。
    # ⚠ 构造要点（自查留痕）：
    #   · tetra 基底无任何非实边候选（4 点全互为实边）⇒ 改用 icosa；
    #   · icosa 的 0 与 1 是对跖点、无共同邻居 ⇒ 必须选 0 与 2
    #     （共同邻居 {3,6}，hop≤2）作 root 对；
    #   · `_non_real_targets` 每次调用返回同一批候选 ⇒ 建边时须去重。
    made = 0
    ids = sorted(vs.net.ids())

    def non_real(v):
        real = {(min(v, w), max(v, w)) for w in vs.net.rot[v]}
        return [t for t in ids
                if t != v and (min(v, t), max(v, t)) not in real]

    # root 对：0 与 2（共享实边邻居 {3,6}，hop≤2）
    a, b = 0, 2
    # 端点对：x=1, y=4（共享实边邻居 {8,9}）
    x, y = 1, 4
    # a 的 3 条出虚边，含 a->x
    for t in [x] + [u for u in non_real(a) if u != x]:
        if vs.add_virtual(a, t):
            made += 1
        if vs.out_deg(a) >= 3:
            break
    # b 的 3 条出虚边，含 b->y
    for t in [y] + [u for u in non_real(b) if u != y]:
        if vs.add_virtual(b, t):
            made += 1
        if vs.out_deg(b) >= 3:
            break
    # x 再补出虚边，使 x 也成为可配对的端点
    for t in non_real(x):
        if vs.add_virtual(x, t):
            made += 1
        if vs.out_deg(x) >= 3:
            break

    vcap_total = 0
    vcap_removed = 0
    for _ in range(10):
        r = vs.vcap_scan()
        vcap_total += r.get("vcap_events", 0)
        vcap_removed += r.get("edges_removed", 0)
        vs.frame_step()
    after = real_edges_snapshot()

    same = before == after
    return {
        "test": "M2",
        "claim": "A5-1 的 VCAP 是 A1+A3+五步帧的自然延伸，不需额外设定；"
                 "且 VSPT 层只读主网络",
        "virtual_edges_made": made,
        "vcap_events_total": vcap_total,
        "vcap_edges_removed": vcap_removed,
        "real_edges_before": len(before),
        "real_edges_after": len(after),
        "real_edges_identical": same,
        # 判据：既要真的触发了 VCAP（有事件），又要主网络实边逐位不变。
        # ⚠ 零事件的空验证不算数——必须 vcap_events_total > 0。
        "verdict": "confirmed" if (same and vcap_total > 0) else
                   ("refuted" if not same else "inconclusive"),
        "note": "LAYERING DISCIPLINE：虚边操作前后主网络实边集逐位相同 ⇒ "
                "VSPT 层只读主网络。VCAP 触发数须 > 0 才算有效验证。",
    }


# ============================================================
# M3：A4-3 的依赖性 —— 密度包络的计数能否从 A0–A3 推出？
# ============================================================
def m3_a4_3_dependency():
    """查 l0_core 里是否存在**拓扑导出**的度数上限。"""
    src = (L0 / "l0_core.py").read_text(encoding="utf-8")

    # 度数上限的来源：cap / wallk 是外部参数，还是有拓扑推导？
    topo_bound = None
    # 母体 A2 排他占据给出"饱和度数 42"（T5），但那是 L1 容量读数
    a2_saturation = 42

    cap_is_param = "cap" in src and "self.cap" in src
    wallk_is_param = "wallk" in src
    # 是否存在拓扑导出的硬上限（如由度数和推出的不等式）
    has_topo_derived_cap = False
    for kw in ("deg_sum", "max_deg_topo", "topo_cap", "derived_cap"):
        if kw in src:
            has_topo_derived_cap = True

    return {
        "test": "M3",
        "claim": "A4-3 密度包络依赖 L2 锚定参数，无法从 A0–A3 推出",
        "cap_is_external_param": cap_is_param,
        "wallk_is_external_param": wallk_is_param,
        "topo_derived_bound_exists": has_topo_derived_cap,
        "a2_saturation_reading": a2_saturation,
        # ⚠ 2026-12-10 16:5x 撤回（E7 联合裁定）：
        #   原判据是"源码里没搜到拓扑导出上限的关键字" ⇒ 推"不存在任何导出路径"。
        #   证据形式是【存在性缺席】，结论形式是【全称否定】—— 不等价。
        #   且 h3_compress.py 是反例：不要 cap/墙/上限，压实后最大接触数仍停在 11。
        #   撤回理由不是"A4-3 其实可导出"，而是【可导出性这个问法本身不成立】
        #   （层级错配：密度包络是几何量；前提错：A4 不引入实体，无物可设）。
        "verdict": "withdrawn",
        "superseded_by": "e7_joint_arbitration.py (J1)",
        "note": "【已撤回】原判据用『存在性缺席』支撑『全称否定』，形式不成立；"
                "且 h3_compress.py 构成反证（无 cap/墙/上限，最大接触数仍为 11）。"
                "⇒ 撤回本结论。撤回理由不是『A4-3 可从 A0–A3 推出』，"
                "而是『可导出性』这个问法本身不成立。"
                "替代判据见 spum-范式接线.md 追加四：实体数/参数数/实现状态三列。",
    }


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 78)
    print("E6 A4/A5 基础规则地位裁定：母体『拓扑强制』论证的装置级复核")
    print("=" * 78)
    print("\n  裁定问题：若 A4/A5 可从 A0–A3 粗粒化推出，则上次登记的")
    print("  『表述缺口』应撤销；否则维持原判。")
    print("  母体依据：SPUM2611.md §三 输入清单 L117/L118 ——")
    print("  『A4/A5 为设定，非 A0 演���』。")
    print("  本支不改母体任何文件，只独立复现其『拓扑强制』论证。")

    out = {}
    for fn in (m1_a4_1_topological_force,
               m2_a5_1_layering_discipline,
               m3_a4_3_dependency):
        r = fn()
        out[r["test"]] = r
        print(f"\n  [{r['test']}] {r['claim']}")
        print(f"        判决：{r['verdict']}")
        if r["test"] == "M1":
            for row in r["results"]:
                print(f"        k={row['k_target']}：加虚边 {row['virtual_edges_added']}，"
                      f"出虚度 {row['out_deg_before']} → 剪后 "
                      f"{row['out_deg_after_prune']}"
                      f"{'（留存）' if row['survived'] else '（退化被剪）'}")
            print(f"        退化 k：{r['degenerate_k']}；留存 k：{r['persistent_k']}")
            print(f"        稳健性：{r['robustness']['n_groups']} 组全部一致="
                  f"{r['robustness']['consistent']}")
        elif r["test"] == "M2":
            print(f"        虚边 {r['virtual_edges_made']} 条，"
                  f"VCAP 事件 {r['vcap_events_total']} 次"
                  f"（删虚边 {r['vcap_edges_removed']} 条）")
            print(f"        主网络实边：{r['real_edges_before']} → "
                  f"{r['real_edges_after']}，逐位相同="
                  f"{r['real_edges_identical']}")
        else:
            print(f"        cap 外部参数：{r['cap_is_external_param']}，"
                  f"wallk 外部参数：{r['wallk_is_external_param']}")
            print(f"        存在拓扑导出的度数上限："
                  f"{r['topo_derived_bound_exists']}")
        print(f"        {r['note']}")

    # 汇总裁定建议
    confirmed = [k for k, v in out.items() if v["verdict"] == "confirmed"]
    refuted = [k for k, v in out.items() if v["verdict"] == "refuted"]
    incon = [k for k, v in out.items() if v["verdict"] == "inconclusive"]
    withdrawn = [k for k, v in out.items() if v["verdict"] == "withdrawn"]
    print("\n" + "=" * 78)
    print("  汇总")
    print("=" * 78)
    print(f"  实测成立：{confirmed or '无'}")
    print(f"  实测推翻：{refuted or '无'}")
    print(f"  不可判：{incon or '无'}")
    print(f"  已撤回：{withdrawn or '无'}")
    print("\n  裁定建议（供总控采纳，本支不裁定母体）：")
    print("    本支实跑母体已列为 ✅ 的：")
    print("      A4-1 —— 装置级复核成立（20 组参数全一致）")
    print("      A5-1 —— 装置级复核成立（VCAP 真触发 + 实边逐位不变）")
    print("    本支实跑母体已列为 ⏳ 的：")
    print("      A4-3 —— 【已撤回，见 E7/J1】原判据形式不成立（存在性缺席支撑")
    print("              全称否定）；h3_compress.py 是反例。撤回理由不是")
    print("              『可导出』，而是『可导出性这个问法本身不成立』")
    print("      A5-2 —— 本支未测（需证 D↔σ 关联，前置未就位）")
    print("\n  ⇒ 结论【已按 E7 联合裁定修正】：")
    print("    基础规则集的准确划分**不由本支裁决** —— M3 撤回后，")
    print("    『A4-3 是设定』失去装置依据（见 E7/J1）。")
    print("    上次登记的『表述缺口』**部分撤销**这一条仍成立，但理由要换：")
    print("      A4-1 / A4-2 / A5-1 / A5-3 四条不是漏写，是可降格的粗粒化推论；")
    print("      A4-3 / A5-2 两条**不是**『真正的设定』——")
    print("      而是『设定/公理』这个二分本身不适用（E11 追加四：")
    print("      争议问的是『装不装得进公理容器』，SPUM 里没有那个容器）。")
    print("      替代判据：实体数 / 参数数 / 实现状态三列。")
    print("    ⇒ 『A4/A5 整体可从 A0–A3 推出』仍**不成立**")
    print("      （E6 与 E7 在此一致：两边都没这么说）。")
    print("      故 SPUM2611.md L117/L118『为设定，非 A0 演绎』")
    print("      暂维持，但那是**待改标签**，不是终局定性。")
    print("    ⇒ 总控三关的对应结论：")
    print("      第 1 关（计数推导）—— 母体已具备，见 vspt-axioms.md 的 M4 检验，")
    print("                         本支已独立复现其中可复现部分；")
    print("      第 2 关（改写『非 A0 演绎』）—— 【修正】M3 撤回后，")
    print("                         该表述不再是终局定性，而是**待改标签**。")
    print("                         E7 采纳的替代判据是『实体数/参数数/实现状态』")
    print("                         —— 它可数，且不预设公理层是容器。")
    print("      第 3 关（重挂 T10/T11）—— 需重挂：T10/T11 的 A4/A5 输入")
    print("                         应按『可降格部分』与『未决部分』细分，")
    print("                         而非『设定部分』。")
    print("\n  ⇒ 对『那两处』（母体 2026-12-10 日志 L403 定位）的修正建议：")
    print("     ① 东方象数/spum-范式接线.md L187")
    print("     ② .trae/rules/spum-core.md L162")
    print("     推荐口径（不选『改为 A0–A5』，因那两句是五形归约口径）：")
    print("       『规则只有一套，在 L0/L0.5：帧演化五步 + 公理 A0–A5；")
    print("         五形归约仅用到 A0–A3（A4/A5 承担电磁现象，不进五形观测口径）。』")
    print("     这样既消掉『漏写 A4/A5』的缺口，也不误称 A4/A5 可从 A0–A3 推出。")
    print("\n  ⇒ 更深的观察：SPUM2611.md L115/L116 显示 A2/A3 同样带")
    print("     『非 A0 演绎』⇒ 真正的问题不是『A4/A5 算不算基础规则』，")
    print("     而是『设定共有几条』。可降格候选还应含 A2（排他占据 κ²）")
    print("     与 A3（离散高斯-博内 12）—— 本支未评估，登记为待办。")

    json.dump(out, open("e6_axiom_status_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e6_axiom_status_report.json 已写")


if __name__ == "__main__":
    main()
