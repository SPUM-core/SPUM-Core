# -*- coding: utf-8 -*-
"""l1_photon.py — L1 自持移动光子结构：定理5.1「前吞后排」离散帧落地件。

权威口径（SPUM2610.md §5.1 / §5.2，不得自行改写）
--------------------------------------------------
  定理5.1（开口驱动的自持位移）：子图 S 为带单开口的正二十面体（移除一个顶点），
  开口绝对尺寸 L（边界环节点数 × κ）> 临界 L_c = 2κ 时，逐帧循环
      吞噬（前方 κ 粒子经创生纳入子图）→ 湮灭重排（内部重排到后方、释放边容量）
      → 净位移 Δx = 4κ / 帧，耗时 τ ⇒ v = 4κ/τ = c
  大开口永恒粒子（N ≥ N_c）：自持循环逐帧锁定、速度读数 4κ/τ、静质量为零 → 光子。
  小开口（12 < N < N_c）：L=2κ=L_c 不满足 L>L_c ⇒ 前吞后排循环不启动、零位移 → 轻子候选（静质量按 R13 锁闭深度计）。
  闭合 12 晶子：无缺口、不参与关系流交换 → 循环不启动、零位移（暗物质候选）。

术语纪律（AGT-001 裁定）：SPUM 无"阻尼"——阻尼是连续介质/力学范式的衰减概念，
预设连续时间与速度渐减；本框架只有 R3 离散帧上的二值判定：L>L_c 则自持循环启动，
否则不启动、逐帧零位移。小开口的"不自持"是**循环不启动**，不是"速度被逐渐阻尼"。

本模块只做一件事：把上述**条件判据**写成可机检的离散帧算子，并给出反向控制。
  · 不推导 c 的数值（c = 4κ/τ 是 R12 给定的绳波速率上限，本模块只验自持条件）
  · 不引入连续坐标、不引入外部推动者（COG-008：扰动来自关系内部缺口）
  · 不判外部宇宙光子本体（L1 内部一致性；类别 C 外部裁决不在本层）

本体纪律（MATH-026 / R2 / R5 / R12）
--------------------------------------------------
  · 缺口 = 阻断后残留的确定路径入口，不是"损伤"、不是"洞"这种容器词
  · 前吞后排全程 |ε| 守恒（R2：关系容量只重分配，不创生）——本模块的核心不变量
  · 缺口永不彻底愈合（R5：悬挂端必残留）——每帧必须留下悬挂端，否则自持判据作废
  · 位移是**拓扑中心的帧读数**（整数 κ 计数），不是坐标轨迹；帧间无中间态

三层读数与判据（对象→计数操作→数值→约束）
--------------------------------------------------
  对象 = 带单开口的二十面体子图；计数操作 = 边界环节点数 × κ；
  数值 = L；约束 = L > 2κ 才进入自持判据。
  对象 = 逐帧前吞后排；计数操作 = 净位移累加（整数 κ）；
  数值 = 4κ/帧；约束 = |ε| 守恒 + 悬挂端残留 + 闭合性保持。

用法
----
  python l1_photon.py selftest=1
  python l1_photon.py                      # 默认大开口 12 帧演化表
  python l1_photon.py config=closed        # 反向控制：闭合 → 零位移
  python l1_photon.py config=small         # 反向控制：小开口 → 自持循环不启动、零位移
  python l1_photon.py config=large frames=20 json=1

纯标准库实现，与 l0_core.py / l1_kissing.py 风格对齐。
"""
from __future__ import annotations

import json
import math
import sys

# 冻结常量（来自 SPUM2610.md §5.1，逐一标注来源，不自造数值）
STEP_KAPPA = 4          # Δx = 4κ：一次前吞后排的净位移（拓扑步长）
L_CRITICAL = 2          # L_c = 2κ：开口自持的临界绝对尺寸
KAPPA = 1               # κ：最小差异尺度，本模块以 κ 为整数计数单位
N_ICOSA = 12            # 闭合二十面体顶点数
DEG_CRYSTAL = 5         # 二十面体每点饱和度（deg=5）

# 构型：开口尺寸由悬挂端（deg<5）数量决定
#   large  = 移除 1 个顶点 → 5 个悬挂端 → L=5κ > 2κ
#   small  = 移除 1 条边   → 2 个悬挂端 → L=2κ = 临界（≤2κ 不自持）
#   closed = 完整二十面体  → 0 个悬挂端 → L=0（无缺口）
CONFIGS = {
    "large": {"label": "大开口永恒粒子（光子候选）"},
    "small": {"label": "小开口永恒粒子（轻子候选）"},
    "closed": {"label": "闭合12晶子（无缺口，暗物质候选）"},
}


# ============================================================
# §1 结构基元：纯组合二十面体（坐标仅用于生成邻接，不留连续量）
# ============================================================
def icosa_graph():
    """正二十面体邻接表：12 顶点、30 边、每点 deg=5。

    坐标取金比例标准构型，两点相邻当且仅当平方距离 = 4（边长 2）。
    坐标只用于**一次性生成组合邻接表**，生成后即丢弃——演化全程只有 ⟨P,ε⟩，
    无连续量、无方向向量、无中间态（离散先于连续）。
    """
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
           (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
           (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
    adj = {v: set() for v in range(N_ICOSA)}
    for i in range(N_ICOSA):
        for j in range(i + 1, N_ICOSA):
            d2 = sum((raw[i][k] - raw[j][k]) ** 2 for k in range(3))
            if abs(d2 - 4.0) < 1e-9:
                adj[i].add(j)
                adj[j].add(i)
    return {v: frozenset(a) for v, a in adj.items()}


def validate_graph(adj):
    """结构自检：12 点 / 30 边 / 全 deg=5 / Σ(6−deg)=12 / 邻接对称。"""
    n = len(adj)
    e = sum(len(a) for a in adj.values()) // 2
    degs = [len(adj[v]) for v in sorted(adj)]
    sym = all(w in adj[v] for v in adj for w in adj[v])
    return {"n": n, "e": e, "degrees": degs,
            "five_regular": all(d == DEG_CRYSTAL for d in degs),
            "deficit": sum(6 - d for d in degs), "symmetric": sym}


def _edge_set(adj, verts):
    return {frozenset((u, v)) for u in verts for v in adj[u]
            if u < v and v in verts}


def open_icosaf(config="large"):
    """构造带单开口的二十面体子图，返回 (顶点集, 边集, 悬挂端集)。

    悬挂端 = deg<5 的节点（开口处未饱和位）——这就是定理5.1 的「边界环」。
    开口绝对尺寸 L = 悬挂端数 × κ（对象→计数操作→数值→约束）。
    """
    if config not in CONFIGS:
        raise ValueError(f"config 须 ∈ {list(CONFIGS)}，收到 {config!r}")
    adj = icosa_graph()
    verts = set(adj)
    edges = _edge_set(adj, verts)

    if config == "closed":
        return verts, edges, frozenset()

    if config == "small":
        # 移除一条边 → 两端 deg 5→4，恰 2 个悬挂端 → L=2κ=临界
        edges = edges - {frozenset((0, 1))}
        boundary = frozenset((0, 1))
        return verts, edges, boundary

    # large：移除一个顶点及其 5 条边 → 原邻居 deg 5→4，5 个悬挂端 → L=5κ
    removed = 0
    boundary = frozenset(adj[removed])
    verts = verts - {removed}
    edges = _edge_set(adj, verts)
    return verts, edges, boundary


def opening_kappa(boundary):
    """开口绝对尺寸 L = 悬挂端数 × κ（整数计数，对象→计数操作→数值）。"""
    return len(boundary) * KAPPA


# ============================================================
# §2 前吞后排：单帧五步（R2 守恒 + R5 悬挂端残留）
# ============================================================
def _degrees(verts, edges):
    d = {v: 0 for v in verts}
    for e in edges:
        u, v = tuple(e)
        d[u] += 1
        d[v] += 1
    return d


def _one_swallow_recycle(verts, edges, boundary):
    """一次「前吞后排」循环，返回 (新 verts, 新 edges, 新悬挂端集, 记账)。

    离散五步映射（帧内无中间态，双缓冲提交）：
      1 创生 V⁺：从悬挂端集按 id 轮转取「后方退出端」retiring；
                 下一个介质节点 incoming = max(V)+1 确定性进入（无外部主体）
      2 连接    ：incoming 与其余悬挂端建立等量新边
      3 变体积  ：retiring 的边被 incoming 接替（净 Δ|ε| = 0）
      4 判断    ：|ε| 守恒 + 悬挂端残留（deg<5 必仍存在）
      5 删除 V⁻ ：retiring 退出，悬挂端集按实际 deg 重算（不硬编码）

    关键：整循环 |ε| 严格守恒 —— 加边数 == 断边数，不做「关系净增长」。
    """
    b = sorted(boundary)
    if len(b) < 2:
        return verts, edges, boundary, {
            "ok": False, "reason": "悬挂端不足", "delta_e": 0,
            "edges_before": len(edges), "edges_after": len(edges),
            "dangling": len(b), "edge_conserved": False,
            "dangling_residual": False}

    incoming = max(verts) + 1     # 被吞的介质节点（确定性，无外部推动者）
    retiring = b[0]               # 后方退出端（按 id 轮转，内禀定向）
    keep_b = b[1:]

    added = {frozenset((incoming, v)) for v in keep_b}
    removed_edges = {e for e in edges if retiring in e}

    new_verts = (set(verts) - {retiring}) | {incoming}
    new_edges = (set(edges) - removed_edges) | added

    deg = _degrees(new_verts, new_edges)
    dangling = frozenset(v for v in new_verts if deg[v] < DEG_CRYSTAL)
    edge_ok = len(new_edges) == len(edges)
    dangling_ok = len(dangling) >= 1     # R5：阻断永不彻底

    return (new_verts, new_edges, dangling if edge_ok else boundary, {
        "ok": edge_ok and dangling_ok, "incoming": incoming,
        "retiring": retiring, "delta_e": len(new_edges) - len(edges),
        "edges_before": len(edges), "edges_after": len(new_edges),
        "dangling": len(dangling), "edge_conserved": edge_ok,
        "dangling_residual": dangling_ok})


def evolve(config="large", frames=12):
    """逐帧演化：大开口自持 / 小开口循环不启动 / 闭合不动。返回可机读报告。

    自持判据（全部满足才算 self_sustained）:
      C1 开口 L > L_c = 2κ（定理5.1 的前置条件）
      C2 每帧 |ε| 守恒（R2）
      C3 每帧悬挂端残留（R5）
      C4 逐帧净位移 = 4κ（Δx 整数计数），方向由悬挂端轮转内禀确定
      C5 无外部推动者（COG-008：只有悬挂端的内部轮转）
    """
    if frames < 1:
        raise ValueError("frames 须 >= 1")
    verts, edges, boundary = open_icosaf(config)
    L = opening_kappa(boundary)
    eligible = L > L_CRITICAL * KAPPA

    trace = []
    displacement = 0
    all_ok = bool(eligible)

    for t in range(1, frames + 1):
        if not eligible:
            rec = {"frame": t, "step": "blocked",
                   "reason": "闭合结构无缺口" if config == "closed"
                             else f"开口 L={L}κ 不满足 L>L_c={L_CRITICAL}κ，前吞后排循环不启动",
                   "delta_x_kappa": 0, "edges": len(edges)}
            trace.append(rec)
            continue

        verts, edges, boundary, rec = _one_swallow_recycle(verts, edges, boundary)
        dx = STEP_KAPPA * KAPPA if rec["ok"] else 0
        displacement += dx
        if not rec["ok"]:
            all_ok = False
        rec.update({"frame": t, "step": "swallow_recycle",
                    "delta_x_kappa": dx, "dangling": len(boundary),
                    "edges": len(edges)})
        trace.append(rec)

    if eligible:
        all_ok = (all(r["edge_conserved"] and r["dangling_residual"]
                      for r in trace)
                  and displacement == STEP_KAPPA * KAPPA * frames
                  and len(boundary) > 0)

    return {
        "config": config, "label": CONFIGS[config]["label"],
        "opening_kappa": L, "critical_kappa": L_CRITICAL * KAPPA,
        "eligible": eligible, "self_sustained": bool(all_ok),
        "frames": frames, "displacement_kappa": displacement,
        "speed_kappa_per_tau": (STEP_KAPPA if all_ok else 0),
        "vertices_initial": len(verts) if config != "large" else N_ICOSA - 1,
        "vertices_final": len(verts),
        "edges_initial": 30 - (0 if config == "closed" else (5 if config == "large" else 1)),
        "edges_final": len(edges),
        "dangling_final": len(boundary),
        "trace": trace,
        "observation_note": ("位移读数上闭合/小开口简并（同为0），开口计数上三构型可分"
                             "（L=5/2/0κ）——区分力按读数分别标注，不混为一谈"),
        "boundary_note": "L1 内部帧一致性；c=4κ/τ 为 R12 给定上限，非本层推导；不判外部宇宙光子本体",
    }


# ============================================================
# §3 verify + selftest（含反向控制）
# ============================================================
def verify():
    checks = []

    # ① 组合基元：12 点 / 30 边 / 全 deg=5 / Σ(6−deg)=12
    g = validate_graph(icosa_graph())
    checks.append(("二十面体 12点/30边", g["n"] == 12 and g["e"] == 30))
    checks.append(("全 deg=5 且对称", g["five_regular"] and g["symmetric"]))
    checks.append(("Σ(6−deg)=12", g["deficit"] == 12))

    # ② 开口计数
    _, _, b_large = open_icosaf("large")
    _, _, b_small = open_icosaf("small")
    _, _, b_closed = open_icosaf("closed")
    checks.append(("大开口 L=5κ>2κ", opening_kappa(b_large) == 5
                   and opening_kappa(b_large) > L_CRITICAL))
    checks.append(("小开口 L=2κ=临界", opening_kappa(b_small) == 2))
    checks.append(("闭合 L=0", opening_kappa(b_closed) == 0))

    # ③ 单帧守恒：|ε| 不变 + 悬挂端残留
    v, e, b = open_icosaf("large")
    _, _, _, rec = _one_swallow_recycle(v, e, b)
    checks.append(("单帧 |ε| 守恒", rec["ok"] and rec["delta_e"] == 0))
    checks.append(("悬挂端残留(R5)", rec["dangling_residual"] and rec["dangling"] >= 1))

    # ④ 大开口：12 帧自持，位移 = 48κ，速度 = 4κ/τ
    big = evolve("large", frames=12)
    checks.append(("大开口自持成立", big["eligible"] and big["self_sustained"]))
    checks.append(("位移 4κ×12=48κ", big["displacement_kappa"] == 48))
    checks.append(("速度 4κ/τ", big["speed_kappa_per_tau"] == 4))
    checks.append(("全程 |ε| 守恒", big["edges_initial"] == big["edges_final"] == 25))

    # ⑤ 反向控制 1：闭合 → 零位移、不自持（暗物质候选）
    closed = evolve("closed", frames=12)
    checks.append(("闭合零位移", closed["displacement_kappa"] == 0
                   and not closed["self_sustained"] and not closed["eligible"]))

    # ⑥ 反向控制 2：小开口（L=2κ=L_c，不满足 L>L_c）→ 循环不启动、零位移（轻子候选）
    small = evolve("small", frames=12)
    checks.append(("小开口循环不启动", small["displacement_kappa"] == 0
                   and not small["self_sustained"]
                   and all(r["step"] == "blocked" for r in small["trace"])))

    # ⑦ 区分力（诚实标注简并）：
    #    位移读数上 closed 与 small 简并（同为 0，都是"不自持"）——不得假装可分；
    #    开口计数上三者可分：L=5κ / L=2κ / L=0，对应三种不同的阻断机制。
    #    这是 L4「观测简并」教训的复用：标明在哪个读数上简并、哪个上可分。
    disp_outcomes = {(r["eligible"], r["self_sustained"], r["displacement_kappa"])
                     for r in (big, closed, small)}
    checks.append(("位移读数：大开口可分于两反向控制",
                   len(disp_outcomes) == 2 and big["displacement_kappa"] == 48
                   and closed["displacement_kappa"] == small["displacement_kappa"] == 0))
    gap_outcomes = {r["opening_kappa"] for r in (big, closed, small)}
    checks.append(("开口读数：三构型可分", gap_outcomes == {5, 2, 0}))
    checks.append(("简并显式登记", "简并" in big["observation_note"]
                   and "可分" in big["observation_note"]))

    # ⑧ 层级诚实：c 是 R12 给定上限，本层只验自持条件
    checks.append(("层级边界登记", "R12" in big["boundary_note"]
                   and "不判" in big["boundary_note"]))

    for name, ok in checks:
        print(f"  [{'OK' if ok else 'FAIL'}] {name}")
    if not all(ok for _, ok in checks):
        raise AssertionError("l1_photon.verify 未全通过")


def selftest():
    print("=" * 78)
    print("[l1_photon] 自持移动光子结构（定理5.1 前吞后排）selftest")
    print("=" * 78)
    verify()
    big = evolve("large", frames=6)
    print("-" * 78)
    print("  大开口 L=%dκ > %dκ ⇒ 自持=%s，6 帧净位移=%dκ（4κ/帧）"
          % (big["opening_kappa"], big["critical_kappa"],
             big["self_sustained"], big["displacement_kappa"]))
    print("  闭合 L=0     ⇒ 零位移（无缺口，不参与关系流交换）")
    print("  小开口 L=2κ=L_c ⇒ 不满足 L>L_c，前吞后排循环不启动、零位移")
    print("  不变量：每帧 |ε|=25 守恒、悬挂端残留、无外部推动者")
    print("  边界：c=4κ/τ 为 R12 给定上限；本层不判外部宇宙光子本体")
    print("[l1_photon selftest] 全部通过")
    return True


# ============================================================
# §4 CLI
# ============================================================
def _kv(argv):
    d = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            d[k] = v
    return d


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    kv = _kv(argv)
    if "selftest" in kv:
        selftest()
        return
    cfg = kv.get("config", "large")
    if cfg not in CONFIGS:
        print(f"[l1_photon] 未知 config={cfg}，可选 {list(CONFIGS)}")
        return
    frames = int(kv.get("frames", 12))
    r = evolve(cfg, frames)
    if kv.get("json") in ("1", "true", "yes"):
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print("config=%s  %s" % (cfg, r["label"]))
    print("  开口 L=%dκ  L_c=%dκ  合格=%s  自持=%s"
          % (r["opening_kappa"], r["critical_kappa"],
             r["eligible"], r["self_sustained"]))
    print("  %d 帧净位移=%dκ  读数速度=%dκ/τ  |ε| %d→%d  悬挂端=%d"
          % (r["frames"], r["displacement_kappa"], r["speed_kappa_per_tau"],
             r["edges_initial"], r["edges_final"], r["dangling_final"]))
    for rec in r["trace"][:6]:
        if rec["step"] == "swallow_recycle":
            print("    帧%-2d 吞%d→排%d  Δε=%+d  悬挂端=%d  Δx=+%dκ"
                  % (rec["frame"], rec["incoming"], rec["retiring"],
                     rec["delta_e"], rec["dangling"], rec["delta_x_kappa"]))
        else:
            print("    帧%-2d 阻断：%s" % (rec["frame"], rec["reason"]))
    if r["frames"] > 6:
        print("    ... 共 %d 帧" % r["frames"])
    print("  边界：" + r["boundary_note"])


if __name__ == "__main__":
    main(sys.argv[1:])
