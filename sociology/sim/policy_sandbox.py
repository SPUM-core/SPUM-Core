# -*- coding: utf-8 -*-
"""SPUM 社会学·政策沙盘（δ 级联预警，Phase 5.3）。

对【当前这张网络】现场扫描碎裂拐点，而不是套用一个普适常数 δ_critical——
Phase 1 验证报告已记录：E6 的桥接网络是构造性拓扑，真实组织的中介冗余介于
"纯增长网"与"唯一桥"之间，δ_critical 未做连续参数标定。故临界值是
当前拓扑（δ、κ、冗余度）的函数，必须逐网络现算（[模拟标定]）。

方法
----
1. 测当前 δ（悬挂端率，C1.5）、κ（介数集中度，C3.2）、δ_now；
2. 用 shocks.find_critical_failure 逐步提高随机删边比例 F，扫出
   "最大连通分量占比 LCF(F)" 曲线与最陡拐点 critical_frac；
3. 对每个候选冲击 F，对照曲线分级：
   - 可吸收：F < 0.5·critical_frac 且 LCF(F) ≥ 0.80
   - 局部危机：0.5·critical_frac ≤ F < critical_frac，或 0.50 ≤ LCF < 0.80
   - 系统性风险：F ≥ critical_frac，或 LCF < 0.50
4. 建议只谈"控制 δ/∇σ、增加并联通道降低 κ、把冲击压进 H_social"，
   不承诺消除（R5 社会版：悬挂端与级联风险不可归零）。

用法
----
    python sim/policy_sandbox.py                 # 合成社会 + 三档情景
    python sim/policy_sandbox.py --f 0.05 0.15 0.25
    python sim/policy_sandbox.py --edges net.csv --steps 20
"""
from __future__ import annotations

import argparse
import io
import os
import random
import sys

try:
    from . import metrics as M
    from . import shocks as SH
except ImportError:  # pragma: no cover
    _HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.dirname(_HERE))
    from sim import metrics as M
    from sim import shocks as SH


def lcf_at(curve, f):
    """从扫描曲线读删边比例 f 处的最大分量占比（线性插值）。"""
    xs = [x for x, _ in curve]
    ys = [y for _, y in curve]
    if f <= xs[0]:
        return ys[0]
    if f >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= f <= xs[i + 1]:
            t = (f - xs[i]) / (xs[i + 1] - xs[i]) if xs[i + 1] > xs[i] else 0.0
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def classify(f, critical_frac, lcf):
    """三档分级。"""
    if f >= critical_frac or lcf < 0.50:
        return "系统性风险", "red"
    if f >= 0.5 * critical_frac or lcf < 0.80:
        return "局部危机", "amber"
    return "可吸收", "green"


def assess(G, shocks_f, steps=20, seed=11, l_lock=0.5, delta_override=None):
    """返回沙盘评估结果 dict。"""
    delta_now = M.dangling_rate(G) if delta_override is None else delta_override
    kappa = M.concentration_centrality(G)
    gini = M.degree_gini(G)
    scan = SH.find_critical_failure(G, random.Random(seed), steps=steps)
    critical_frac = scan["critical_frac"]
    steepest = scan["steepest_drop"]
    scenarios = []
    for f in shocks_f:
        lcf = lcf_at(scan["curve"], f)
        level, _ = classify(f, critical_frac if critical_frac is not None else 1.0, lcf)
        scenarios.append({"F": f, "LCF": lcf, "level": level})
    return {
        "delta_now": delta_now, "kappa": kappa, "gini": gini,
        "critical_frac": critical_frac, "steepest_drop": steepest,
        "curve": scan["curve"], "scenarios": scenarios,
        "l_lock": l_lock,
    }


def render(res, source) -> str:
    out = ["=" * 66, "SPUM 社会学·政策沙盘（δ 级联预警，Phase 5.3）",
           f"数据来源：{source}", "=" * 66]
    out.append("\n— 当前拓扑基线（可复算）—")
    out.append(f"  悬挂端率 δ_now = {res['delta_now']:.3f}（R5：恒 > 0，不可归零）")
    out.append(f"  介数集中度 κ   = {res['kappa']:.3f}（越高=枢纽越集中、越怕定向攻击）")
    out.append(f"  度数基尼       = {res['gini']:.3f}")
    cf = res["critical_frac"]
    out.append(f"  现场碎裂拐点 critical_frac = {cf if cf is not None else '未扫到'}"
               f"（随机删边比例，最陡骤降 {res['steepest_drop']*100:.0f}%）")
    out.append("  说明：该拐点是当前拓扑的函数，不是普适常数 [模拟标定]；")
    out.append("        δ 越高、κ 越大、中介冗余越少，拐点越靠左（越脆弱）。")
    out.append("\n— 外部冲击情景（F=一帧内随机删边比例）—")
    out.append(f"  {'F':>5s} {'最大分量占比LCF':>14s} {'F/临界':>8s}  分级")
    for s in res["scenarios"]:
        ratio = s["F"] / cf if cf else float("inf")
        mark = {"可吸收": "● 可吸收", "局部危机": "◐ 局部危机", "系统性风险": "✕ 系统性风险"}[s["level"]]
        out.append(f"  {s['F']*100:4.0f}% {s['LCF']:14.3f} {ratio:8.2f}  {mark}")
    out.append("\n— 拓扑侧建议（仅控制 δ/∇σ，不承诺消除，R5）—")
    worst = max(res["scenarios"], key=lambda s: s["F"])
    if res["kappa"] > 0.15:
        out.append("  · κ 偏高（>0.15，verify_thresholds 社会尺度模拟标定）：对最高介数节点")
        out.append("    做'并联通道'（SOC-010 路径C），用冗余桥把碎裂拐点右移。")
    if res["delta_now"] > 0.15:
        out.append("  · δ 偏高：降低悬挂端率（为 deg<2 节点补第二连接边），抬高级联触发所需的删边量。")
    out.append("  · 制度锁定 L_lock 用于在冲击后加速替代边重建（SOC-016：新通道先于崩溃建立）；")
    out.append("    锁定过强则阻碍重建、过弱则无锚，目标是把 LCF 维持在 H_social 区间。")
    if worst["level"] == "系统性风险":
        out.append("  ⚠ 当前最高情景已越过硬拐点：应优先降 κ/δ，而非在冲击发生后再补救。")
    out.append("\n声明：任何政策都不能消除 δ 与级联（R5 不完美）；本沙盘只比较当前拓扑")
    out.append("      对不同冲击的脆弱区间，辅助把 δ/∇σ 控制进 H_social，不做结果承诺。")
    out.append("=" * 66)
    return "\n".join(out)


def demo_graph(seed=11):
    """桥接枢纽式社会（冗余度介于纯增长网与唯一桥之间），演示拐点扫描。"""
    from verify_sociology import bridge_network
    S, hub = bridge_network(k=5, c=20, inner_p=0.25, gateways=1, seed=seed)
    return S


def main(argv=None):
    ap = argparse.ArgumentParser(description="SPUM 政策沙盘（δ 预警）")
    ap.add_argument("--edges", help="边表 CSV；缺省用合成桥接社会")
    ap.add_argument("--f", type=float, nargs="+", default=[0.05, 0.10, 0.20],
                    help="一个或多个候选冲击删边比例（0~1）")
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--l-lock", type=float, default=0.5, dest="l_lock")
    ap.add_argument("--seed", type=int, default=11)
    args = ap.parse_args(argv)

    if args.edges:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from dashboard import load_graph_from_csv
        G = load_graph_from_csv(args.edges)
        source = f"CSV {args.edges}"
    else:
        # 让 verify_sociology 可导入（它在 社会学/ 根）
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        G = demo_graph(args.seed)
        source = "合成桥接枢纽社会（5 社区×20，唯一网关，演示）"
    res = assess(G, args.f, steps=args.steps, seed=args.seed, l_lock=args.l_lock)
    print(render(res, source))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
