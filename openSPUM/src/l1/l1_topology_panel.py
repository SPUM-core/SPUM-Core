# -*- coding: utf-8 -*-
"""l1_topology_panel.py — 第一阶段模块④：拓扑量面板（δ / Δμ / d_topo / σ）。

读数口径（复用既有层间接口，禁忌 10——基于 L0-L4 扩展）：
  σ      ：全局 σ = |V| / |E|（L3 sigma_global，GT-008；节点级 σ_v = 2/deg 见
            L1 sigma_of，悬停 title 呈现）
  δ      ：δ_κ = |{v : deg(v) < κ}| / |V|（L3 delta，κ=6 平坦阈值、正角亏端；
            注册定义 δ_2 在三角剖分下恒 0 无信息量，故面板用 δ_κ，与 L3 闭合
            判据口径一致）
  Δμ     ：锚点漂移率（L3 anchor_drift，GT-006；按 id 对齐的度质心漂移 + churn）
  d_topo ：帧间拓扑距离 |E_t Δ E_{t+1}| / max(|E_t|, |E_{t+1}|)（L3 dtopo，GT-007）
  辅助    ：V / E / χ（欧拉示性数）/ 洞数 / Σ(6−deg)（第零阶段验收量，整数）

约束：
  · 禁忌 8 ：面板读数全部来自组合计数与比值，不含任何几何常数（L1 的
              angle_defect / def_sum 含几何常数项，面板不采用，故不引入）。
  · 禁忌 12：Δμ / d_topo 均为事件账式帧间差值，不引入任何物理量。

用法:
  python l1_topology_panel.py selftest=1
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
for _d in ("l0", "l1", "l3"):
    _p = os.path.join(_SRC, _d)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402
import l1_projection as L1  # noqa: E402
import l3_projection as L3  # noqa: E402

KAPPA = L1.KAPPA


def _stats(net):
    """只读统计（包一层 L0Core 取 stats，口径与内核一致；无副作用）。"""
    return L0Core(net).stats()


def frame_metrics(prev, cur, kappa=KAPPA):
    """单帧拓扑量面板读数。prev=None（第 0 帧）时 Δμ / d_topo 记 None。

    cur 为当前帧 RotNet；prev 为上一帧 RotNet 快照（或 None）。
    """
    s = _stats(cur)
    ids = cur.ids()
    m = {
        "V": s["V"], "E": s["E"], "F": s["F"], "chi": s["chi"],
        "holes": s["n_holes"], "max_hole": s["max_hole"],
        "deficit": sum(6 - cur.deg(v) for v in ids),
        "sigma": L3.sigma_global(cur),
        "delta_kappa": L3.delta(cur, k=kappa),
    }
    if prev is None:
        m.update(dmu=None, churn=None, d_topo=None, d_norm=None, d_w=None)
    else:
        ad = L3.anchor_drift(prev, cur)
        dt = L3.dtopo(prev, cur)
        m.update(dmu=ad["dmu"], churn=ad["churn"],
                 d_topo=dt["d_topo"], d_norm=dt["d_norm"], d_w=dt["d_w"])
    return m


def panel_text_lines(m):
    """把面板读数格式化为文本行（供 SVG <text> 逐行嵌入）。"""
    out = [
        f"V={m['V']}  E={m['E']}  chi={m['chi']}  洞={m['holes']}  "
        f"deficit = {m['deficit']}（Σ(6−deg)）",
        f"sigma = V/E = {m['sigma']:.4f}   delta_kappa = {m['delta_kappa']:.4f}",
    ]
    dmu = "-" if m["dmu"] is None else f"{m['dmu']:.4f}"
    ch = "-" if m["churn"] is None else f"{m['churn']:.4f}"
    dt = "-" if m["d_topo"] is None else f"{m['d_topo']:.4f}"
    out.append(f"dmu = {dmu}   churn = {ch}   d_topo = {dt}")
    return out


def selftest():
    """面板自检：icosa 种子 δ_κ=1.0（全 deg5 ⇒ 全正角亏端）、σ=V/E、
    deficit=6V−2E 恒等。"""
    ok = True
    core = L0Core(RotNet(SEEDS["icosa"]()), cap=12)
    prev = None
    for t in range(5):
        m = frame_metrics(prev, core.net)
        V, E = m["V"], m["E"]
        id_ok = abs(m["deficit"] - (6 * V - 2 * E)) < 1e-9
        sig_ok = abs(m["sigma"] - (V / E)) < 1e-12
        dk_ok = (m["delta_kappa"] == 1.0 if t == 0
                 else 0.0 <= m["delta_kappa"] <= 1.0)
        ok &= id_ok and sig_ok and dk_ok
        print(f"  [{'OK' if id_ok and sig_ok and dk_ok else 'FAIL'}] t={t} "
              f"deficit={m['deficit']} sigma={m['sigma']:.4f} delta_k={m['delta_kappa']:.4f}")
        if prev is None:
            assert m["dmu"] is None and m["d_topo"] is None
        else:
            assert m["dmu"] is not None and m["d_topo"] is not None
        prev = _snap(core.net)
        core.frame()
    print(f"  [{'ALL OK' if ok else 'FAILED'}] l1_topology_panel.selftest")
    return ok


def _snap(net):
    c = RotNet({v: list(r) for v, r in net.rot.items()})
    c.nid = net.nid
    return c


if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
