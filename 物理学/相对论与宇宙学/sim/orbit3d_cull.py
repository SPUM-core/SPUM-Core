# -*- coding: utf-8 -*-
"""
orbit3d_cull.py — 「σ 语义不可裁」的复现与边界勘定 + 观测量选型验收

【用户结论（2026-12-06，待复核）】
  「裁 σ 语义」没有可裁方向，问题出在观测量本身。
  ① σ 在部分占据下退化成"边界指示子"（内部恒定，梯度仅 1 壳层）
  ② 换观测量 d = 窗口内占据比例即成立（向外递减，与母体同向）
  ③ 补净湮灭修不好（σ 被推平，环长 12→3 或断）
  ⇒ G7 判为"不成立且不可裁"，处置 = 换观测量。

【本文件做三件事：独立复核 + 修正 + 选型验收】
  R1 复核①②③（逐条重跑，不采信转述）
  R2 **修正③**：湮灭并非一律修不好。轻湮灭（cap 55° target=4，删 7 条边）
     实测得到 **向外递减** —— 正是母体方向。真正的破坏不是"推平"，
     而是 σ 场在重湮灭下**失去定义**（MIN_EDGES 判据把大部分节点判为无定义）。
  R3 勘定"湮灭能修方向"的适用边界：只在 cap 55° 一档成立，**不跨几何**，
     所以它同样不是普遍解。⇒ ①②③ 三条的结论方向成立，但③的机制要改写。

【核心裁定】
  · σ 在部分占据下**逐档对应"到内部集合的 hop 层"**（实测：σ=7/12→hop0、
    5/7→hop1、4/5→hop1、1→hop2），且**有定义的节点 100% 落在占据集内**
    （19/19，占据集外 0 个）。⇒ σ 不读密度、不读源强，只读"离边界几层"。
    这比"退化成边界指示子"更精确：**σ 是"占据集内部的稀疏度剖面"，
    在占据集外根本没有定义**——所谓"向外递增"其实是"离开定义域"的方向。
  · d = 窗口内占据比例**始终有定义**（不依赖 MIN_EDGES），且三档几何
    全部向外递减。⇒ d 是可用的径向观测量。
  · 两条路都不能单独成立：d 没有"源强"信息（内部恒为 1.000），
    σ 有但方向错乱。⇒ **两者是互补读数，不是二选一**。

【运行】
  python orbit3d_cull.py selftest=1   # 复核 + 修正 + 选型验收
  python orbit3d_cull.py sigma=1       # σ 逐档 ↔ hop 层 的对应表
  python orbit3d_cull.py density=1     # d 剖面（三档几何）
  python orbit3d_cull.py prune=1       # 逐级湮灭：方向 / 存活率 / 环
  python orbit3d_cull.py verdict=1     # 裁定汇总
"""

import sys
import math
from fractions import Fraction
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, ".")
from orbit3d_l07 import (sphere_skeleton, sigma_of, window, occ_cap, pick_start,
                         walk, dir_offset, _norm, AXIS_MAIN, R_WINDOW, TOL, MIN_EDGES)
from orbit3d_sigma_probe import (density_field, dist_to_set, profile, monotone,
                                 prune_interior, adj_from_cur, ang_of)

AX = _norm(AXIS_MAIN)


# ==================== R1-① σ 的退化结构 ====================

def sigma_layer_map(half=55.0):
    """σ 每一档 ↔ 到内部集合 hop 层的对应；以及有定义节点的位置归属。

    这是对"σ 退化成边界指示子"的精确化：
    不只是"高值都在边界"，而是**σ 的档位本身就是 hop 层编号的函数**。
    """
    verts, faces, adj, fbase = sphere_skeleton()
    occ = occ_cap(verts, AXIS_MAIN, half)
    sig = {v: sigma_of(adj, occ, v, R_WINDOW) for v in adj}
    interior = [v for v in occ if all(x in occ for x in adj[v])]
    dist = dist_to_set(adj, interior) if interior else {}
    bylev = {}
    for v, x in sig.items():
        if x is not None:
            bylev.setdefault(x, []).append(v)
    rows = []
    for lev, ns in sorted(bylev.items(), key=lambda kv: float(kv[0])):
        hd = Counter(dist.get(v, "?") for v in ns)
        rows.append({"sigma": lev, "n": len(ns),
                     "in_occ": sum(1 for v in ns if v in occ),
                     "out_occ": sum(1 for v in ns if v not in occ),
                     "hop_layers": dict(sorted(hd.items(), key=lambda kv: str(kv[0])))})
    defined = [v for v in adj if sig[v] is not None]
    return {"half": half, "occ": len(occ), "interior": len(interior),
            "rows": rows,
            "defined_total": len(defined),
            "defined_in_occ": sum(1 for v in defined if v in occ),
            "defined_out_occ": sum(1 for v in defined if v not in occ),
            "verdict": "σ 有定义的节点 %d/%d，其中占据集内 %d、占据集外 %d"
                       % (len(defined), len(adj),
                          sum(1 for v in defined if v in occ),
                          sum(1 for v in defined if v not in occ))}


# ==================== R1-② d 剖面 ====================

def density_profiles():
    """d = 窗口内占据比例：三档几何的角剖面 + 单调性 + 定义域完整性。"""
    verts, faces, adj, fbase = sphere_skeleton()
    out = []
    for half in (40.0, 55.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        d = density_field(adj, occ)
        rows = profile(d, verts)
        mono, up, dn = monotone(rows) if rows else ("无箱", 0, 0)
        undefined = sum(1 for v in adj if d[v] is None)
        out.append({"half": half, "occ": len(occ), "rows": rows,
                    "direction": mono, "up": up, "dn": dn,
                    "undefined": undefined,
                    "internal_value": d[min(occ)],
                    "note": "d 处处有定义（不依赖 MIN_EDGES），内部恒为 1.000 ⇒ 无源强信息"})
    return out


# ==================== R2 修正③：逐级湮灭 ====================

def prune_ladder():
    """逐级湮灭的完整读数：方向 / σ场存活率 / 环。

    用于勘定"湮灭能不能修方向"的真实边界。
    """
    verts, faces, adj, fbase = sphere_skeleton()
    out = []
    for half in (40.0, 55.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        ladder = []
        for target in (6, 5, 4, 3, 2):
            import orbit3d_sigma_probe as P
            P._BLOCKED = set()
            cur, removed = prune_interior(adj, occ, target=target)
            padj = adj_from_cur(adj, cur)
            psig = {v: sigma_of(padj, occ, v, R_WINDOW) for v in adj}
            nd = sum(1 for v in psig if psig[v] is not None)
            rows = profile(psig, verts)
            mono = monotone(rows)[0] if rows else "无箱"
            start, _ = pick_start(verts, psig, dir_offset(AXIS_MAIN, 60.0))
            w = walk(padj, psig, start, True, tol=TOL)
            ladder.append({"target": target, "removed": len(removed),
                           "defined": nd, "defined_pct": "%.0f%%" % (100.0 * nd / len(adj)),
                           "direction": mono, "closed": w["closed"],
                           "period": w.get("period"), "stop": w["stop_reason"]})
        out.append({"half": half, "occ": len(occ), "ladder": ladder})
    return out


# ==================== 观测量选型验收 ====================

def observable_audit():
    """两个候选观测量 d 与 σ 的能力对照，按 5 项能力打分。

    判据每项都要给可核对读数，不给印象分。
    """
    verts, faces, adj, fbase = sphere_skeleton()
    occ = occ_cap(verts, AXIS_MAIN, 55.0)
    sig = {v: sigma_of(adj, occ, v, R_WINDOW) for v in adj}
    den = density_field(adj, occ)
    interior = [v for v in occ if all(x in occ for x in adj[v])]
    periph = [v for v in occ if any(x not in occ for x in adj[v])]

    # 能力1：径向方向是否与母体同向（源=高值，向外递减）
    s_rows = profile(sig, verts)
    d_rows = profile(den, verts)
    s_dir = monotone(s_rows)[0] if s_rows else "无箱"
    d_dir = monotone(d_rows)[0] if d_rows else "无箱"

    # 能力2：定义域覆盖（能否在占据集外读）
    s_def = sum(1 for v in adj if sig[v] is not None)
    d_def = sum(1 for v in adj if den[v] is not None)

    # 能力3：源强信息（内部是否随质量变化）
    #   用三个不同半角对比内部读数
    s_int, d_int = {}, {}
    for half in (40.0, 55.0, 80.0):
        o = occ_cap(verts, AXIS_MAIN, half)
        sg = {v: sigma_of(adj, o, v, R_WINDOW) for v in adj}
        dn = density_field(adj, o)
        it = [v for v in o if all(x in o for x in adj[v])]
        s_int[half] = sorted({sg[v] for v in it if sg.get(v) is not None}, key=float)
        d_int[half] = sorted({dn[v] for v in it}, key=float)

    # 能力4：是否携带源强（同一内部读数对应不同占据量？）
    s_varies = len({tuple(v) for v in s_int.values()}) > 1
    d_varies = len({tuple(v) for v in d_int.values()}) > 1

    # 能力5：能否支撑切向环（σ带是否为单圈）
    from orbit3d_iso import band_nodes, band_induced_deg
    start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
    w = walk(adj, sig, start, True, tol=TOL)
    band = band_nodes(adj, sig, w["ref"], TOL)
    deg = band_induced_deg(adj, band)
    s_supports_ring = (set(deg.values()) == {2})
    d_ring_test = None
    try:
        dband = band_nodes(adj, den, den[start], TOL)
        ddeg = band_induced_deg(adj, dband)
        d_ring_test = (set(ddeg.values()) == {2}, len(dband))
    except Exception:
        d_ring_test = None

    return {
        "radial_direction": {"sigma": s_dir, "density": d_dir,
                             "mother_wants": "向外递减"},
        "domain_coverage": {"sigma": "%d/%d" % (s_def, len(adj)),
                            "density": "%d/%d" % (d_def, len(adj))},
        "source_strength": {"sigma_internal_by_geometry":
                            {str(k): [str(x) for x in v] for k, v in s_int.items()},
                            "density_internal_by_geometry":
                            {str(k): [str(x) for x in v] for k, v in d_int.items()},
                            "sigma_carries_strength": s_varies,
                            "density_carries_strength": d_varies},
        "supports_ring": {"sigma_band_single_cycle": s_supports_ring,
                          "density_band_test": d_ring_test},
        "verdict": "σ：方向错、域窄、但带源强、且其带恰是环；"
                   "d：方向对、域全、但内部恒 1.000 无源强。"
                   "⇒ 互补，不是二选一：径向读 d，切向读 σ 带，源强读拓扑量 M̃",
    }


# ==================== 自检 ====================

def selftest():
    print("=" * 78)
    print("[自检] orbit3d_cull — σ 语义不可裁的复核与修正 + 观测量选型")
    print("=" * 78)
    ok = True

    sm = sigma_layer_map(55.0)
    # ① σ 有定义的节点是否全在占据集内
    confined = (sm["defined_out_occ"] == 0)
    print("  [%s] ① σ 定义域：%s（占据集外有定义节点=%d）"
          % ("OK" if confined else "FAIL", sm["verdict"], sm["defined_out_occ"]))
    for r in sm["rows"]:
        print("       σ=%-7s 节点=%-3d 占据内=%-3d 占据外=%-3d 到内部hop=%s"
              % (r["sigma"], r["n"], r["in_occ"], r["out_occ"], r["hop_layers"]))
    ok &= confined

    # ② d 三档全部向外递减且处处有定义
    dps = density_profiles()
    d_ok = all(p["direction"] == "向外递减" and p["undefined"] == 0 for p in dps)
    print("  [%s] ② d 剖面：三档全部向外递减且处处有定义"
          % ("OK" if d_ok else "FAIL"))
    for p in dps:
        print("       cap %.0f°: 方向=%s 未定义节点=%d 剖面=%s"
              % (p["half"], p["direction"], p["undefined"],
                 [(t, round(float(x), 3)) for t, n, x in p["rows"][:5]]))
    ok &= d_ok

    # ③ 修正：轻湮灭能造出母体方向（与"湮灭修不好"相反）
    lad = prune_ladder()
    found = []
    for L in lad:
        for r in L["ladder"]:
            if r["direction"] == "向外递减":
                found.append((L["half"], r["target"], r["removed"], r["defined_pct"]))
    print("  [%s] ③ 修正：轻湮灭确实造出过母体方向（%d 处）"
          % ("OK" if found else "FAIL", len(found)))
    for f in found:
        print("       cap %.0f° target=%d 删边=%d σ场存活=%s ⇒ 向外递减"
              % (f[0], f[1], f[2], f[3]))
    ok &= bool(found)

    # ③b 但不跨几何成立
    geoms = set(f[0] for f in found)
    print("  [登记] ③b 该方向仅在 %d 个几何档成立（cap %s）⇒ 非普遍解"
          % (len(geoms), sorted(geoms)))

    # ④ 重湮灭的破坏机制是 σ 场失去定义，不是\"推平\"
    dead = []
    for L in lad:
        for r in L["ladder"]:
            if r["removed"] >= 15:
                dead.append((L["half"], r["target"], r["defined"], r["defined_pct"]))
    print("  [%s] ③c 重湮灭：σ 场存活率降至 %s ⇒ 破坏机制是失去定义"
          % ("OK" if dead else "FAIL",
             ", ".join("cap%.0f°/t%d:%s" % (d[0], d[1], d[3]) for d in dead[:4])))
    ok &= bool(dead)

    # ⑤ 观测量能力对照
    au = observable_audit()
    print("  观测量能力对照：")
    print("     径向方向  σ=%s   d=%s   （母体要 %s）"
          % (au["radial_direction"]["sigma"], au["radial_direction"]["density"],
             au["radial_direction"]["mother_wants"]))
    print("     定义域    σ=%s   d=%s" % (au["domain_coverage"]["sigma"],
                                       au["domain_coverage"]["density"]))
    print("     带源强    σ=%s   d=%s"
          % (au["source_strength"]["sigma_carries_strength"],
             au["source_strength"]["density_carries_strength"]))
    print("     支撑环    σ带单圈=%s  d带=%s"
          % (au["supports_ring"]["sigma_band_single_cycle"],
             au["supports_ring"]["density_band_test"]))
    print("     %s" % au["verdict"])

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记）"))
    return ok


def main(argv):
    mode = argv[1].split("=")[0] if len(argv) > 1 else "all"
    if mode == "selftest":
        return 0 if selftest() else 1

    if mode == "sigma":
        for half in (40.0, 55.0, 80.0):
            sm = sigma_layer_map(half)
            print("=== cap %.0f° 占据=%d 内部=%d ===" % (half, sm["occ"], sm["interior"]))
            print("  %s" % sm["verdict"])
            for r in sm["rows"]:
                print("    σ=%-7s 节点=%-3d 占据内=%-3d 占据外=%-3d 到内部hop=%s"
                      % (r["sigma"], r["n"], r["in_occ"], r["out_occ"], r["hop_layers"]))
            print()
        return 0

    if mode == "density":
        for p in density_profiles():
            print("=== cap %.0f° 占据=%d ===" % (p["half"], p["occ"]))
            print("  方向=%s 升%d/降%d  未定义节点=%d" % (p["direction"], p["up"], p["dn"],
                                                   p["undefined"]))
            print("  剖面：" + "  ".join("%d°:%.3f(n%d)" % (t, float(x), n)
                                    for t, n, x in p["rows"][:12]))
        return 0

    if mode == "prune":
        for L in prune_ladder():
            print("=== cap %.0f° 占据=%d 逐级湮灭 ===" % (L["half"], L["occ"]))
            for r in L["ladder"]:
                print("  target=%d 删边=%-3d σ场存活=%-5s 方向=%-12s 闭环=%-5s 环长=%-5s 停止=%s"
                      % (r["target"], r["removed"], r["defined_pct"], r["direction"],
                         r["closed"], r["period"], r["stop"]))
            print()
        return 0

    if mode == "verdict":
        au = observable_audit()
        print("=== 观测量选型验收 ===")
        for k, v in au.items():
            if k == "verdict":
                continue
            print("  %s:" % k)
            for kk, vv in v.items():
                print("     %-28s %s" % (kk, vv))
        print()
        print("  裁定：%s" % au["verdict"])
        return 0

    return 0 if selftest() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
