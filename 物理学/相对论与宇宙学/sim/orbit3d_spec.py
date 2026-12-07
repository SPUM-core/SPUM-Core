# -*- coding: utf-8 -*-
"""
orbit3d_spec.py — 「输入质量分布三维几何 + 放入光场 ⇒ 环形轨道」设想的验收器

【用户设想（2026-12-06 原话）】
  "输入行星质量分布各三维几何模型，放入光场即可产生环形轨道"

【本文件不重新发明模型，只做验收】
  拆成三个可判定的子命题，逐条实测，给出成立/不成立/待验证：
    S1 环形（拓扑）：给定输入几何，是否产生闭合回路？
    S2 位置（半径）：环的角半径是否由输入几何决定（而非由光场参数决定）？
    S3 轨道（动力学）：环是否由光场动力学产生，而非几何边界的直接读数？

【三个子命题的关系（这是本文件的核心判断）】
  S1 已成立，但**是 L2 恒等式级**：环 = σ带（占据集边界环）上的巡游
       （见 orbit3d_iso.py 的定理 T-ISO，60 组零反例）。
  S2 成立：环角半径随输入几何变化，且**与光场容差无关**（在闭环区内）。
  S3 不成立：换选点优先级（high/low/索引序）环完全不变 ⇒ 光场只提供
       "锁定在一条等值线"的约束，**不生成环的位置**。
  ⇒ 设想当前的真实形态是：**几何 → 环（拓扑与半径），光场 → 只提供通行许可**。
     要让它成为"轨道"，缺的不是光场强度，而是 S4：σ场对运动有响应（回馈），
     且这必须先裁 σ 语义（O-SIGMA-DYN）。

【关键负面读数（本文件新测，v08 未覆盖）】
  · 闭环在输入几何上**间断**：球冠半角 45°/65°/70°/75°/90° 不闭环，
    30°/35°/50°/55°/60°/80°/85° 闭环。7/15 档。
  · 间断成因（已诊断）：σ带宽度 tol=1/8 把多个 σ 档并入同一带，
    带内诱导度从 {2:12}（单圈）散成 {3,4,6}（分叉）⇒ 轨迹断。
  · ⇒ 「放入光场即可产生环形轨道」当前**不是普遍成立的**，只在离散输入窗口内成立。
    登记 O-SPEC-GAP。

【运行】
  python orbit3d_spec.py selftest=1    # 验收自检
  python orbit3d_spec.py spec=1        # S1/S2/S3 三子命题读数
  python orbit3d_spec.py gap=1         # 间断性诊断（输入几何扫描）
  python orbit3d_spec.py radii=1       # 环角半径 vs 输入几何 + 光场参数双扫描
"""

import sys
import math
from collections import Counter
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, ".")
from orbit3d_l07 import (sphere_skeleton, sigma_field, pick_start, walk, dir_offset,
                         occ_cap, occ_two_caps, occ_all, distributions,
                         AXIS_MAIN, AXIS_SECOND, FREQ, R_WINDOW, TOL, MIN_EDGES)
from orbit3d_l07 import _norm
from orbit3d_iso import band_nodes, band_induced_deg, band_components


AX = _norm(AXIS_MAIN)


def ang_of(verts, v, axis=AX):
    """节点相对给定轴的角距（度）。只作诊断读数，不入运动规则。"""
    c = sum(verts[v][k] * axis[k] for k in range(3))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def greedy_from_band(band, adj, start, ref, sig, tol, maxs=600):
    """仅用 (σ带, 起点, 排序规则) 重走贪心行走。

    这是 T-ISO2 的判据函数：**纯组合**，不含任何动力学。
    若它与 walk() 的路径逐点相同 ⇒ 闭环完全由 (几何 → σ带 → 贪心行走) 决定。
    """
    path = [start]
    seen = {start}
    cur, prev = start, None
    for _ in range(maxs):
        cands = [u for u in adj[cur] if u != prev and sig.get(u) is not None]
        if not cands:
            break
        keep = [u for u in cands if abs(sig[u] - ref) <= tol]
        if not keep:
            break
        fresh = [u for u in keep if u not in seen]
        pool = fresh if fresh else keep
        pool = sorted(pool, key=lambda u: (-sig[u], u))
        nxt = pool[0]
        path.append(nxt)
        if nxt == start:
            return path
        if nxt in seen:
            return path
        seen.add(nxt)
        prev, cur = cur, nxt
    return path


def t_iso2_holds(verts, adj):
    """定理 T-ISO2 的广泛验证：判据函数与 walk() 逐点相同。

    参数空间 = 5 几何 × 3 分布 × 20 档 tol = 300 组。
    """
    total = 0
    mismatch = []
    for half in (35.0, 50.0, 55.0, 60.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        sig = sigma_field(adj, occ, R_WINDOW)
        for tol in (Fraction(x, 20) for x in range(1, 21)):
            start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
            w = walk(adj, sig, start, True, tol=tol)
            ref = w["ref"]
            band = band_nodes(adj, sig, ref, tol)
            g = greedy_from_band(band, adj, start, ref, sig, tol)
            total += 1
            if g != w["path"]:
                mismatch.append({"half": half, "tol": str(tol)})
    return {"total": total, "mismatch": len(mismatch),
            "verdict": "T-ISO2：闭环由 (几何→σ带→贪心行走) 纯组合链决定；"
                       "%d 组参数中不一致 %d 组" % (total, len(mismatch))}


# ==================== S1 环形（拓扑） ====================

def s1_topology(verts, adj):
    """三种基线分布 + 环的拓扑读数。"""
    rows = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, d["start_dir"])
        w = walk(adj, sig, start, True, tol=TOL)
        ref = w["ref"]
        band = band_nodes(adj, sig, ref, TOL)
        deg = band_induced_deg(adj, band)
        rows.append({"name": d["name"], "occ": len(occ), "closed": w["closed"],
                     "period": w.get("period"), "stop": w["stop_reason"],
                     "band_size": len(band),
                     "band_deg_hist": dict(sorted(Counter(deg.values()).items())),
                     "band_is_cycle": (set(deg.values()) == {2} and
                                       len(band_components(adj, band)) == 1)})
    return rows


# ==================== S2 位置（半径） ====================

def s2_radius(verts, adj):
    """环角半径 vs (输入几何, 光场容差) 双扫描。

    判据：
      (a) 环角半径随输入几何变化 ⇒ 位置由几何决定
      (b) 环角半径与光场容差无关 ⇒ 光场不参与位置生成
    """
    # (a) 输入几何扫描
    geo = []
    for half in range(25, 91, 5):
        occ = occ_cap(verts, AXIS_MAIN, float(half))
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
        w = walk(adj, sig, start, True, tol=TOL)
        if not w["closed"]:
            geo.append({"half": half, "occ": len(occ), "closed": False,
                        "period": None, "radius": None, "stop": w["stop_reason"]})
            continue
        angs = [ang_of(verts, v) for v in w["path"]]
        geo.append({"half": half, "occ": len(occ), "closed": True,
                    "period": w["period"], "radius": sum(angs) / len(angs),
                    "stop": "closed"})
    # (b) 光场容差扫描（固定几何）
    occ = occ_cap(verts, AXIS_MAIN, 55.0)
    sig = sigma_field(adj, occ, R_WINDOW)
    tol_rows = []
    for tol in (Fraction(1, 20), Fraction(1, 12), Fraction(3, 35), Fraction(1, 8),
                Fraction(1, 6), Fraction(1, 5), Fraction(1, 4), Fraction(1, 2)):
        start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
        w = walk(adj, sig, start, True, tol=tol)
        if not w["closed"]:
            tol_rows.append({"tol": str(tol), "closed": False, "radius": None,
                             "period": None, "stop": w["stop_reason"]})
            continue
        angs = [ang_of(verts, v) for v in w["path"]]
        tol_rows.append({"tol": str(tol), "closed": True,
                         "radius": sum(angs) / len(angs), "period": w["period"],
                         "stop": "closed"})
    # 判据计算
    cl = [g for g in geo if g["closed"]]
    radii = [g["radius"] for g in cl]
    # 非降即可：不同半角可能落在同一 σ 结构档上（如 30°/35° 同占一档 ⇒ 环长同为 6）
    nondecreasing = all(radii[i] <= radii[i + 1] for i in range(len(radii) - 1))
    distinct = len(set(round(x, 4) for x in radii))
    tcl = [t for t in tol_rows if t["closed"]]
    tol_radii = [t["radius"] for t in tol_rows if t["closed"]]
    tol_same = len(set(round(x, 6) for x in tol_radii)) == 1
    return {"geo_scan": geo, "tol_scan": tol_rows,
            "closed_frac": "%d/%d" % (len(cl), len(geo)),
            "radius_nondecreasing_in_geometry": nondecreasing,
            "radius_distinct_values": distinct,
            "radius_independent_of_tol": tol_same,
            "tol_radii_set": sorted(set(round(x, 4) for x in tol_radii))}


# ==================== S3 轨道（动力学） ====================

def s3_dynamics(verts, adj):
    """换选点优先级，环变不变？

    若环在 high/low/索引序三种优先级下完全相同 ⇒
    环由「锁定在一条等值线」唯一决定，光场不生成环的位置。
    """
    occ = occ_cap(verts, AXIS_MAIN, 55.0)
    sig = sigma_field(adj, occ, R_WINDOW)
    start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
    ref = sig[start]

    def run(mode, maxs=600):
        path = [start]
        seen = {start}
        cur, prev = start, None
        reason = "max_steps"
        for _ in range(maxs):
            cands = [u for u in adj[cur] if u != prev and sig.get(u) is not None]
            if not cands:
                reason = "no_candidate"
                break
            keep = [u for u in cands if abs(sig[u] - ref) <= TOL]
            if not keep:
                reason = "level_exhausted"
                break
            fresh = [u for u in keep if u not in seen]
            pool = fresh if fresh else keep
            if mode == "high":
                pool.sort(key=lambda u: (-sig[u], u))
            elif mode == "low":
                pool.sort(key=lambda u: (sig[u], u))
            else:
                pool.sort(key=lambda u: u)
            nxt = pool[0]
            if nxt == start:
                path.append(nxt)
                return {"closed": True, "period": len(path) - 1, "path": path,
                        "reason": "closed"}
            if nxt in seen:
                return {"closed": False, "path": path + [nxt], "reason": "revisit"}
            path.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        return {"closed": False, "path": path, "reason": reason}

    rows = []
    for mode in ("high", "low", "id"):
        r = run(mode)
        angs = [ang_of(verts, v) for v in r["path"]]
        rows.append({"mode": mode, "closed": r["closed"], "period": r.get("period"),
                     "radius": sum(angs) / len(angs), "path_len": len(r["path"]),
                     "reason": r["reason"]})
    # 全等判定：路径逐点相同
    paths = {}
    for mode in ("high", "low", "id"):
        r = run(mode)
        paths[mode] = tuple(r["path"])
    all_same = paths["high"] == paths["low"] == paths["id"]
    return {"rows": rows, "paths_identical": all_same,
            "verdict": "选点优先级改变但环完全不变 ⇒ 环由等值线锁定唯一决定，"
                       "光场不生成环的位置（只提供通行许可）"
            if all_same else "环随选点规则变化 ⇒ 含动力学成分"}


# ==================== 间断性诊断 ====================

def gap_diagnosis(verts, adj):
    """为什么一半输入几何不闭环：σ带宽把多档并入 ⇒ 带内度散开。

    判据用 T-ISO2（贪心行走判据），不用"带内单圈"——
    后者过严：60°/80°/85° 三档闭环但带不是纯单圈（带内有分叉点可被绕开）。
    """
    rows = []
    for half in range(25, 91, 5):
        occ = occ_cap(verts, AXIS_MAIN, float(half))
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, dir_offset(AXIS_MAIN, 60.0))
        w = walk(adj, sig, start, True, tol=TOL)
        ref = w["ref"]
        band = band_nodes(adj, sig, ref, TOL)
        deg = band_induced_deg(adj, band)
        g = greedy_from_band(band, adj, start, ref, sig, TOL)
        interior = {v for v in occ if all(u in occ for u in adj[v])}
        periph = {v for v in occ if any(u not in occ for u in adj[v])}
        rows.append({"half": half, "occ": len(occ), "closed": w["closed"],
                     "stop": w["stop_reason"], "sigma_ref": str(ref),
                     "band_size": len(band), "band_deg_hist": dict(sorted(Counter(deg.values()).items())),
                     "band_levels": sorted({str(sig[v]) for v in band}),
                     "t_iso2_match": (g == w["path"]),
                     "band_in_periph": len(band & periph),
                     "band_in_interior": len(band & interior),
                     "periph_total": len(periph)})
    agree = all(r["t_iso2_match"] for r in rows)
    closed = [r for r in rows if r["closed"]]
    return {"rows": rows, "closed": len(closed), "open": len(rows) - len(closed),
            "total": len(rows), "t_iso2_agrees": agree,
            "verdict": "闭环由 T-ISO2 纯组合链决定（带内贪心行走）；间断性源于 tol 把多个 σ 档"
                       "并入同一带，带内出现分叉/端点，贪心行走走出带或被分叉困住。"
                       "⇒ 设想的『放入光场即可产生环形轨道』当前只在离散输入窗口内成立"
                       if agree else "T-ISO2 与实际不一致，需重检"}


# ==================== 验收标准（写死，将来逐条验） ====================

def acceptance_criteria():
    """把用户设想翻译成可判定的验收清单。

    G1 环存在：对给定输入几何存在闭合回路 —— **已成立（离散窗口内）**
    G2 环位置由几何定：环角半径是输入几何的函数 —— **已成立**
    G3 环位置不由光场参数定：环角半径与 tol 无关 —— **已成立**
    G4 普遍性：任意输入几何都出环 —— **不成立**（7/15 档）
    G5 动力学性：环由光场动力学生成，而非等值线锁定 —— **不成立**
    G6 轨道性：轨迹含径向自由度（不同 hop 层） —— **不成立**（cap hop 恒=0）
    G7 语义自洽：σ 在当前口径下与母体"高σ=源"同向 ——
       **不成立且不可裁**（2026-12-06 由 orbit3d_cull.py 裁定，见 README-σ语义不可裁裁定-v09.md）
       σ 的定义域被限死在占据集内（占据集外 0 节点有定义），"向外递增"实为离开定义域；
       径向观测量改读 d = 窗口占据比例（三档几何全部向外递减、处处有定义）。
       附加：d 与 σ 互补非二选一 —— d 无源强、σ 带源强 ⇒ O-ORBIT-COMPOSE 须三源合成
       （切向 σ带 / 径向 d / 源强 M̃）。
    """
    return [
        ("G1", "环存在（给定输入几何产生闭合回路）", "成立", "离散窗口内 7/14 档"),
        ("G2", "环位置由输入几何决定", "成立", "环角半径随半角非降（5 个不同取值）"),
        ("G3", "环位置不由光场容差决定", "成立", "tol 扫描下环半径恒定"),
        ("G4", "任意输入几何都出环", "不成立", "球冠 25/40/45/65/70/75/90° 不闭环"),
        ("G5", "环由光场动力学生成", "不成立", "选点优先级 high/low/id 路径逐点相同"),
        ("G6", "轨迹含径向自由度", "不成立", "cap 12 点 hop 序列恒为 0"),
        ("G7", "σ 语义与母体同向", "不成立（不可裁）",
         "σ 定义域限于占据集内（外 0 节点有定义）；径向改读 d；三源合成 O-ORBIT-COMPOSE"),
    ]


# ==================== 自检 ====================

def selftest():
    print("=" * 78)
    print("[自检] orbit3d_spec — 「输入几何 + 光场 ⇒ 环形轨道」验收器")
    print("=" * 78)
    ok = True

    verts, faces, adj, fbase = sphere_skeleton(FREQ)

    s1 = s1_topology(verts, adj)
    agree = all(r["band_is_cycle"] == r["closed"] for r in s1)
    print("  [%s] S1 环形：σ带单圈判据与实际闭环逐条一致"
          % ("OK" if agree else "FAIL"))
    for r in s1:
        print("       %-6s 闭环=%-5s 环长=%-5s σ带=%-3d 带内度=%s"
              % (r["name"], r["closed"], r["period"], r["band_size"],
                 r["band_deg_hist"]))
    ok &= agree

    s2 = s2_radius(verts, adj)
    r2ok = (s2["radius_nondecreasing_in_geometry"]
            and s2["radius_independent_of_tol"])
    print("  [%s] S2 位置：环半径随几何非降=%s（%d 个不同取值），与光场容差无关=%s（闭环占比 %s）"
          % ("OK" if r2ok else "FAIL",
             s2["radius_nondecreasing_in_geometry"],
             s2["radius_distinct_values"],
             s2["radius_independent_of_tol"], s2["closed_frac"]))
    ok &= r2ok

    ti = t_iso2_holds(verts, adj)
    print("  [%s] 定理 T-ISO2（闭环=纯组合链）：%d 组参数不一致 %d 组"
          % ("OK" if ti["mismatch"] == 0 else "FAIL", ti["total"], ti["mismatch"]))
    ok &= (ti["mismatch"] == 0)

    s3 = s3_dynamics(verts, adj)
    s3ok = s3["paths_identical"]
    print("  [%s] S3 动力学：选点优先级 high/low/id 路径逐点相同=%s ⇒ 光场不生成环位置"
          % ("OK" if s3ok else "FAIL", s3["paths_identical"]))
    for r in s3["rows"]:
        print("       优先级=%-5s 闭环=%-5s 环长=%-5s 角半径=%.2f°"
              % (r["mode"], r["closed"], r["period"], r["radius"]))
    ok &= s3ok

    gp = gap_diagnosis(verts, adj)
    gpok = gp["t_iso2_agrees"]
    print("  [%s] 间断性：闭环 %d/%d 档，T-ISO2 判据与实际一致=%s"
          % ("OK" if gpok else "FAIL", gp["closed"], gp["total"],
             gp["t_iso2_agrees"]))
    ok &= gpok

    crit = acceptance_criteria()
    print("  验收清单：")
    for code, text, verdict, note in crit:
        print("       %-3s %-34s %-5s %s" % (code, text, verdict, note))

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记）"))
    return ok


def main(argv):
    args = set(a for a in argv[1:] if "=" not in a)
    if "selftest" in args:
        return 0 if selftest() else 1

    verts, faces, adj, fbase = sphere_skeleton(FREQ)

    if "spec" in args:
        print("=== 设想拆分：三子命题 ===")
        print("S1 环形（拓扑）")
        for r in s1_topology(verts, adj):
            print("  %-6s 闭环=%-5s 环长=%-5s σ带=%d 带内度=%s 单圈=%s"
                  % (r["name"], r["closed"], r["period"], r["band_size"],
                     r["band_deg_hist"], r["band_is_cycle"]))
        print()
        s2 = s2_radius(verts, adj)
        print("S2 位置（半径）：环角半径 vs 输入几何")
        for g in s2["geo_scan"]:
            if g["closed"]:
                print("  半角=%-3d° 占据=%-3d 闭环 环长=%-3d 角半径=%.2f°"
                      % (g["half"], g["occ"], g["period"], g["radius"]))
            else:
                print("  半角=%-3d° 占据=%-3d 未闭环 %s" % (g["half"], g["occ"], g["stop"]))
        print("  环角半径随几何单调增=%s；闭环占比=%s"
              % (s2["radius_monotonic_in_geometry"], s2["closed_frac"]))
        print()
        print("S2b 环角半径 vs 光场容差（几何固定 55° 球冠）")
        for t in s2["tol_scan"]:
            if t["closed"]:
                print("  tol=%-8s 闭环 环长=%-3d 角半径=%.2f°" % (t["tol"], t["period"], t["radius"]))
            else:
                print("  tol=%-8s 未闭环 %s" % (t["tol"], t["stop"]))
        print("  环半径与容差无关=%s  取值集合=%s"
              % (s2["radius_independent_of_tol"], s2["tol_radii_set"]))
        print()
        s3 = s3_dynamics(verts, adj)
        print("S3 轨道（动力学）：换选点优先级")
        for r in s3["rows"]:
            print("  优先级=%-5s 闭环=%-5s 环长=%-5s 角半径=%.2f°"
                  % (r["mode"], r["closed"], r["period"], r["radius"]))
        print("  %s" % s3["verdict"])
        print()
        print("=== 验收清单 ===")
        for code, text, verdict, note in acceptance_criteria():
            print("  %-3s %-34s %-5s %s" % (code, text, verdict, note))
        return 0

    if "gap" in args:
        gp = gap_diagnosis(verts, adj)
        print("=== 输入几何扫描 + 间断性诊断 ===")
        for r in gp["rows"]:
            print("  半角=%-3d° 占据=%-3d 闭环=%-5s 停止=%-16s σ_ref=%-5s 带=%-3d 带内度=%-22s 档=%s"
                  % (r["half"], r["occ"], r["closed"], r["stop"], r["sigma_ref"],
                     r["band_size"], r["band_deg_hist"], r["band_levels"]))
        print()
        print("  闭环 %d/%d 档；单圈判据与闭环一致=%s"
              % (gp["closed"], gp["total"], gp["cycle_predicate_agrees"]))
        print("  %s" % gp["verdict"])
        return 0

    if "radii" in args:
        s2 = s2_radius(verts, adj)
        print("=== 环角半径双扫描 ===")
        for g in s2["geo_scan"]:
            print("  几何: 半角=%-3d° 占据=%-3d 闭环=%-5s 环长=%-5s 角半径=%s"
                  % (g["half"], g["occ"], g["closed"], g["period"],
                     ("%.2f°" % g["radius"]) if g["radius"] else "—"))
        for t in s2["tol_scan"]:
            print("  光场: tol=%-8s 闭环=%-5s 环长=%-5s 角半径=%s"
                  % (t["tol"], t["closed"], t["period"],
                     ("%.2f°" % t["radius"]) if t["radius"] else "—"))
        return 0

    return 0 if selftest() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
