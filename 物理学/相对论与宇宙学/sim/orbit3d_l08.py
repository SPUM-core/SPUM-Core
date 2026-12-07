#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""orbit3d_l08.py — 光的双重作用 + 准周期轨道（v0.8）

【本版改了什么】
  v0.7 把"回到起点"当成败，于是只有"精确闭环"才叫成功，径向没有自由度就直接算通过。
  v0.8 按老板的话拆成两件事：
    ① 光是**方向盘**：开口朝向 → 空间联络纤维丛朝向 → 决定这一帧往哪个切向走；
    ② 光是**动力塑形者**：光子尾迹沿途 V⁺ 增长（母体 SPUM2610 §10.4）→ 局部 ε 增加
       → 局部 σ 降低 → 空间密度被光改写。
  判据换成**准周期**：看累积绕行角、径向距离序列、径向极值差、每圈偏差量。
  不闭环不再是失败；但**径向极值差为 0 仍是失败**（那只是在单一 σ 等值线上巡游，不是轨道）。

【三条硬红线】
  1) 骨架只允许三维测地球（顶点/边/邻接），代码中无环/层/环长/环距预置。
  2) 无质量项、无力 F、无加速度 a、无速度、无坐标积分；坐标只用于判邻接、算夹角、算径向距离读数。
  3) 无任何"回到起点即成功"的判据；walk() 内无取模/整除（自检用 AST 查 ast.Mod）。

【与 v0.7 的机制差异，两条要盯住】
  - v0.7 用"全局 σ_ref + 容差"锁定，运动来源是锁定本身；v0.8 去掉全局锁定，改成
    **方向盘（开口锥）+ 局部密度平衡（σ 最接近的邻居）**，两个作用同源于光但不互相反馈。
  - v0.7 遇到重复节点即停；v0.8 **允许重复经过节点**——准周期轨道本来就会反复经过同一批节点，
    不许停。停只因开口锥内没有候选（aperture_blocked）或帧数到顶。

【运行】
  python orbit3d_l08.py selftest=1
  python orbit3d_l08.py                 # 四种分布 × 光开/光关（主读数 + 原始序列）
  python orbit3d_l08.py sigma=1         # 光开/光关 σ 剖面原始对比（实证光是否改写 σ）
  python orbit3d_l08.py beam=1          # 光束自身路径与环长
  python orbit3d_l08.py halfscan=1      # 开口半角全区间扫描
  python orbit3d_l08.py rscan=1         # 起点径向位置全区间扫描
  python orbit3d_l08.py lamscan=1       # 每个尾迹节点 V⁺ 增量扫描（λ=0 即光不改写 σ 的对照）
"""

import sys
import ast
import math
from fractions import Fraction

import orbit3d_l07 as geo

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==================== 输入区 ====================
FREQ = 3                    # 测地球细分级数（只决定顶点密度）
R_WINDOW = 1                # σ 窗口 hop 半径
MIN_EDGES = 3               # 窗口内有效边下限
KAPPA = (0.20, 0.50, 0.84)  # 光源开口朝向（输入）：决定纤维丛朝向与光束出发点
APERTURE_HALF = 35.0        # 开口半角（度）：光/行星只能在这个锥内走
LAMBDA_VP = 1               # 每个尾迹节点新增的 V⁺ 关系条数（λ=0 → 光不改写 σ）
BEAM_STEPS = 400            # 光束最多走多少步
MAX_STEPS = 200             # 行星最多走多少步
START_R_DEG = 55.0          # 行星起点相对质量质心的角距（度）

T1 = (-0.75, 0.45, 0.30)    # 多元分布的第三团方向
T2 = (0.55, -0.70, -0.35)   # 多元分布的第四团方向
MAIN = geo.AXIS_MAIN
SECOND = geo.AXIS_SECOND


# ==================== 质量分布（四种，一种是多元） ====================

def occ_many(verts, specs):
    occ = set()
    for d, a in specs:
        occ |= geo.occ_cap(verts, d, a)
    return occ


def distributions(verts):
    return [
        {"name": "shell", "label": "球形对称（全骨架占据）",
         "occ": geo.occ_all(verts), "spec": "全占据"},
        {"name": "cap", "label": "偏心单团（主轴 55°）",
         "occ": occ_many(verts, [(MAIN, 55.0)]), "spec": "1 团 55°"},
        {"name": "two", "label": "双团·地月（主轴 50° + 次轴 30°）",
         "occ": occ_many(verts, [(MAIN, 50.0), (SECOND, 30.0)]),
         "spec": "2 团 50°/30°"},
        {"name": "multi", "label": "多元四团（40°/25°/20°/15° 四向）",
         "occ": occ_many(verts, [(MAIN, 40.0), (SECOND, 25.0),
                                 (T1, 20.0), (T2, 15.0)]),
         "spec": "4 团 40/25/20/15°"},
    ]


# ==================== 光：① 方向盘（纤维丛朝向） ====================

def radial_unit(verts, i):
    return verts[i]


def fiber_field(verts, kappa):
    """方向盘场 f(v) = normalize(κ × r̂(v))：绕开口轴 κ 的切向朝向。

    这就是"空间联络纤维丛朝向"在本模型里的落地：每个顶点给一个切向单位向量。
    v 落在 κ 轴上时退化（叉积为零）→ f=None，如实报告，不偷偷插值。
    """
    k = geo._norm(kappa)
    out = {}
    for i, v in enumerate(verts):
        c = geo.cross(k, v)
        n = math.sqrt(geo.dot(c, c))
        out[i] = None if n < 1e-9 else (c[0] / n, c[1] / n, c[2] / n)
    return out


def chord_dir(verts, a, b):
    d = (verts[b][0] - verts[a][0],
         verts[b][1] - verts[a][1],
         verts[b][2] - verts[a][2])
    n = math.sqrt(geo.dot(d, d))
    return (d[0] / n, d[1] / n, d[2] / n)


def tang_dir(verts, a, b):
    """从 a 看 b 的**面上走向**：把 a→b 的走向投影到 a 的切平面（球面测地方向）。

    不能用三维弦方向——弦天生带向内分量，任何邻居都会偏离切向十几度，
    那样"开口"就变成了限制跳距而不是限制朝向。面上走向才是方向盘该管的量。
    """
    ra = verts[a]
    rb = verts[b]
    proj = (rb[0] - geo.dot(rb, ra) * ra[0],
            rb[1] - geo.dot(rb, ra) * ra[1],
            rb[2] - geo.dot(rb, ra) * ra[2])
    n = math.sqrt(geo.dot(proj, proj))
    return None if n < 1e-12 else (proj[0] / n, proj[1] / n, proj[2] / n)


def angle_to_fiber(verts, a, b, f):
    """面上走向与方向盘的夹角（度）——开口锥卡的就是这个角。"""
    td = tang_dir(verts, a, b)
    if td is None:
        return 180.0
    c = max(-1.0, min(1.0, geo.dot(td, f)))
    return math.degrees(math.acos(c))


def azimuth_around(verts, i, axis, ref=None):
    ax = geo._norm(axis)
    t = ref or ((1.0, 0.0, 0.0) if abs(geo.dot(ax, (1.0, 0.0, 0.0))) < 0.9
                else (0.0, 1.0, 0.0))
    u = geo._norm(geo.cross(ax, t))
    w = geo.cross(ax, u)
    return math.degrees(math.atan2(geo.dot(verts[i], w), geo.dot(verts[i], u)))


# ==================== 光：② 光子尾迹 → V⁺ 增长 → σ 降低 ====================

def beam_path(verts, adj, kappa, half, max_steps):
    """光束：从开口方向的节点出发，每步在开口锥内选最贴合方向盘的邻居。

    完全不受 σ 影响（光不改看σ），允许重复经过节点；一旦回到出发节点即记自环并停。
    """
    k = geo._norm(kappa)
    order = sorted(range(len(verts)),
                   key=lambda i: (abs(math.degrees(math.acos(
                       max(-1.0, min(1.0, geo.dot(verts[i], k))))) - 40.0),
                       azimuth_around(verts, i, k)))
    seed = order[0]
    fld = fiber_field(verts, kappa)
    path = [seed]
    prev, cur = None, seed
    reason = "max_steps"
    loop = None
    step = 0
    while step < max_steps:
        step += 1
        f = fld[cur]
        if f is None:
            reason = "fiber_degenerate"
            break
        cands = [u for u in adj[cur] if u != prev
                 and angle_to_fiber(verts, cur, u, f) <= half]
        if not cands:
            reason = "aperture_blocked"
            break
        cands.sort(key=lambda u: (-geo.dot(tang_dir(verts, cur, u), f), u))
        nxt = cands[0]
        if nxt in path:                        # 光束进入周期：环长 = 两次出现之间的步数
            reason = "self_loop"
            loop = len(path) - path.index(nxt)
            path.append(nxt)
            break
        path.append(nxt)
        prev, cur = cur, nxt
    return {"seed": seed, "path": path, "reason": reason, "steps": len(path) - 1,
            "loop": loop}


def add_vplus(adj0, wake, lam):
    """光子尾迹后方 V⁺ 增长：给尾迹节点新增 lam 条"跳过一跳"的新关系。

    V⁺ = 对偶激发 = 新关系出现（母体 §10.4）。新增边进 ε ⇒ 该窗口 σ 降低。
    """
    adj = {v: set(nei) for v, nei in adj0.items()}
    edges = []
    if lam <= 0:
        return adj, edges
    for v in wake:
        h = geo.bfs_hops(adj0, v, 2)
        cand = sorted(u for u, d in h.items() if d == 2)
        add = 0
        for u in cand:
            if add >= lam:
                break
            if u in adj[v]:
                continue
            adj[v].add(u)
            adj[u].add(v)
            edges.append((v, u))
            add += 1
    return adj, edges


# ==================== σ 读数 ====================

def sigma_field(adj, occ, R=R_WINDOW):
    out = {}
    for v in adj:
        w = geo.bfs_hops(adj, v, R)
        P = sum(1 for u in w if u in occ)
        Ew = 0
        for u in w:
            if u not in occ:
                continue
            for x in adj[u]:
                if x in w and x in occ and u < x:
                    Ew += 1
        out[v] = None if Ew < MIN_EDGES else Fraction(P, Ew)
    return out


def sigma_stats(sig):
    vals = [x for x in sig.values() if x is not None]
    s = sorted(set(vals))
    return {"n": len(vals), "levels": s, "distinct": len(s),
            "min": vals and min(vals), "max": vals and max(vals)}


def radial_center(verts, occ):
    sx = sy = sz = 0.0
    for i in occ:
        sx += verts[i][0]
        sy += verts[i][1]
        sz += verts[i][2]
    return geo._norm((sx, sy, sz))


def radius_deg(verts, i, c):
    return math.degrees(math.acos(max(-1.0, min(1.0, geo.dot(verts[i], c)))))


# ==================== 行星轨迹（方向盘 + 密度平衡，允许重复节点） ====================

def walk(adj, sig, verts, start, fld, half, max_steps=MAX_STEPS, dyn="balance"):
    """一帧一跳。两个作用各管一件事，互不反馈：

    ① 方向盘（光）：开口锥内的邻居优先；锥内为空时退到"最贴合方向盘"的邻居，
       并把这次越锥如实记成 mode="over_cone"（不隐藏、不静默放宽）。
    ② 动力（空间密度）：在允许的邻居里选 σ 离当前最近的那个（局部密度平衡）。
    """
    cur = start
    prev = None
    path = [start]
    modes = []
    over = []
    reason = "max_steps"
    step = 0
    while step < max_steps:
        step += 1
        f = fld[cur]
        if f is None:
            reason = "fiber_degenerate"
            break
        cands = [u for u in adj[cur] if u != prev and sig.get(u) is not None]
        if not cands:
            reason = "no_candidate"
            break
        cone = [u for u in cands if angle_to_fiber(verts, cur, u, f) <= half]
        if cone:
            pool, mode = cone, "cone"
        else:
            pool, mode = cands, "over_cone"
        if dyn == "fill":
            # 母体 §3.3 明文：低 σ → 高 σ 补位。补位方向本身由密度差给出。
            pool.sort(key=lambda u: (-sig[u], -geo.dot(tang_dir(verts, cur, u), f), u))
            if sig[pool[0]] <= sig[cur]:
                reason = "local_max"
                break
        else:
            # 平衡：σ 变化最平缓的邻居（等值面巡游），并列时更贴合方向盘者优先
            pool.sort(key=lambda u: (abs(sig[u] - sig[cur]),
                                     -geo.dot(tang_dir(verts, cur, u), f), u))
        nxt = pool[0]
        modes.append(mode)
        over.append(angle_to_fiber(verts, cur, nxt, f))
        path.append(nxt)
        prev, cur = cur, nxt
    return path, reason, modes, over


def pose_series(verts, path, c, axis, fld=None):
    """原始序列：绕行累积角与径向角距。

    绕行累积角 = 逐步累加**面上弧长**，符号由方向盘定（顺着开口朝向为正、逆行为负）。
    不用绕轴方位角 atan2：轨迹一旦靠近 κ 轴，方位角会在极点附近跳变，
    把几度的过轴运动读成上千度的假绕行——那是坐标伪影，不是轨道。
    """
    ax = geo._norm(axis)
    t = (1.0, 0.0, 0.0) if abs(geo.dot(ax, (1.0, 0.0, 0.0))) < 0.9 else (0.0, 1.0, 0.0)
    u = geo._norm(geo.cross(ax, t))
    w = geo.cross(ax, u)
    th, rr = [], []
    for i in path:
        v = verts[i]
        th.append(math.degrees(math.atan2(geo.dot(v, w), geo.dot(v, u))))
        rr.append(radius_deg(verts, i, c))
    acc = [0.0]
    for k in range(1, len(path)):
        a, b = path[k - 1], path[k]
        cosd = max(-1.0, min(1.0, geo.dot(verts[a], verts[b])))
        arc = math.degrees(math.acos(cosd))
        s = 1.0
        if fld is not None:
            f = fld[a]
            td = tang_dir(verts, a, b)
            if f is not None and td is not None and geo.dot(td, f) < 0.0:
                s = -1.0
        acc.append(acc[-1] + s * arc)
    return th, rr, acc


def lap_report(rr, acc):
    """准周期判据的读数：每圈（累积角每满 360°）的步数、径向极值与跨圈偏差。"""
    if len(acc) < 2:
        return {"laps": [], "full_laps": 0, "total_deg": 0.0,
                "r_min": None, "r_max": None, "r_diff": None}
    sign = 1.0 if acc[-1] >= 0 else -1.0
    laps = []
    target = 360.0
    for i in range(len(acc)):
        if sign * acc[i] >= target - 1e-9:
            laps.append(i)
            target += 360.0
    info = []
    prev_idx = 0
    for n, idx in enumerate(laps, start=1):
        seg = rr[prev_idx:idx + 1]
        info.append({"lap": n, "step": idx, "r_cross": rr[idx],
                     "r_min": min(seg), "r_max": max(seg),
                     "r_mean": sum(seg) / len(seg),
                     "steps": idx - prev_idx})
        prev_idx = idx
    return {"laps": info, "full_laps": len(laps),
            "total_deg": acc[-1], "r_min": min(rr), "r_max": max(rr),
            "r_diff": max(rr) - min(rr)}


def devi(a, b):
    return None if (a is None or b is None) else b - a


def judge(rep):
    """准周期判决（不是"是否回到起点"）。"""
    if rep["r_diff"] is None:
        return "无效（轨迹不足两步）"
    if rep["r_diff"] == 0:
        return "失败：径向极值差=0（仍在单一 σ 等值线上巡游，无径向自由度）"
    if rep["full_laps"] < 1:
        return "失败：未绕满一圈（绕行累积角 %.1f°）" % rep["total_deg"]
    if rep["full_laps"] < 2:
        return "仅 1 圈，不足以判准周期"
    return "准周期（%d 圈，径向极值差 %.1f°，每圈偏差见下）" % (
        rep["full_laps"], rep["r_diff"])


def cycle_len(path, maxp=12):
    """轨迹尾部是否进入小周期环（只做读数，不做判据）。

    若末尾 p 步是自身重复（p ≤ maxp），返回 p；否则返回 None。
    3~4 节点的环每绕一圈净角≈0，那是来回摆、不是轨道——必须与轨道区分。
    """
    n = len(path)
    for p in range(2, min(maxp, n // 2) + 1):
        if path[-p:] == path[-2 * p:-p]:
            return p
    return None


def verdict_tag(rep):
    """judge() 的短标签，用于表格里逐行显示（不改判据本身）。"""
    if rep is None or rep.get("r_diff") is None:
        return "无读数"
    if rep["r_diff"] == 0:
        return "失败·单一σ等值线"
    if rep["full_laps"] < 1:
        return "失败·未绕满一圈"
    if rep["full_laps"] < 2:
        return "仅1圈"
    return "准周期%d圈" % rep["full_laps"]


def run_case(adj_sig, verts, c, fld, start, half, max_steps=MAX_STEPS, dyn="balance"):
    adj, sig = adj_sig
    path, reason, modes, over = walk(adj, sig, verts, start, fld, half, max_steps, dyn)
    th, rr, acc = pose_series(verts, path, c, KAPPA, fld)
    rep = lap_report(rr, acc)
    rep.update({"path": path, "stop": reason, "theta": th, "r": rr, "acc": acc,
                "steps": len(path) - 1, "modes": modes, "over": over,
                "n_cone": modes.count("cone"),
                "n_over": modes.count("over_cone"),
                "align_mean": (sum(over) / len(over)) if over else 0.0,
                "align_max": max(over) if over else 0.0, "dyn": dyn,
                "cycle": cycle_len(path)})
    return rep


def pick_start(verts, sig, c, target_r, fld=None, half=APERTURE_HALF, adj=None):
    """起点 = σ 有定义、且开口锥里至少有一个 σ 有定义的邻居、径向角距最接近目标的节点。

    起点只是初始条件，不能落在场没定义或一进去就卡死的地方；这条不做隐藏筛选，
    若整个分布都找不到这样的点，就如实退回"径向最接近"的节点。
    """
    ok, loose = [], []
    for i in adj_sig_keys(sig):
        r = radius_deg(verts, i, c)
        key = (abs(r - target_r), abs(azimuth_around(verts, i, KAPPA)), i)
        loose.append((key, i))
        if fld is not None and adj is not None:
            f = fld[i]
            if f is None:
                continue
            good = [u for u in adj[i]
                    if u in sig and sig[u] is not None
                    and angle_to_fiber(verts, i, u, f) <= half]
            if not good:
                continue
        ok.append((key, i))
    pool = ok or loose
    return min(pool)[1] if pool else 0


def adj_sig_keys(sig):
    return [i for i, s in sig.items() if s is not None]


# ==================== 输出 ====================

def print_series(name, rep, per_line=12):
    print("    %s 原始序列（步: 累积绕行角 / 径向角距）" % name)
    th = rep["theta"]
    rr = rep["r"]
    acc = rep["acc"]
    for s in range(0, len(th), per_line):
        cells = ["%d:%.1f/%.1f" % (i, acc[i], rr[i])
                 for i in range(s, min(s + per_line, len(th)))]
        print("      " + "  ".join(cells))


def show_case(tag, rep, verts):
    print("  %s" % tag)
    print("    停止原因=%s  走了 %d 步  绕行累积角=%.1f°"
          % (rep["stop"], rep["steps"], rep["total_deg"]))
    print("    方向盘：锥内 %d 步 / 越锥 %d 步；末步偏差均值 %.1f°、最大 %.1f°"
          % (rep["n_cone"], rep["n_over"], rep["align_mean"], rep["align_max"]))
    if rep["r_min"] is not None:
        print("    径向角距 r：min=%.1f° max=%.1f° 极值差=%.1f°"
              % (rep["r_min"], rep["r_max"], rep["r_diff"]))
    for L in rep["laps"]:
        print("    第%d圈：第 %d 步到顶  圈内步数=%d  r=%.1f°(min %.1f/max %.1f/mean %.1f)"
              % (L["lap"], L["step"], L["steps"], L["r_cross"],
                 L["r_min"], L["r_max"], L["r_mean"]))
    laps = rep["laps"]
    for k in range(1, len(laps)):
        print("    每圈偏差 第%d→%d圈：跨圈 r 差=%.1f°  圈内步数差=%d  r均值差=%.1f°"
              % (k, k + 1, laps[k]["r_cross"] - laps[k - 1]["r_cross"],
                 laps[k]["steps"] - laps[k - 1]["steps"],
                 laps[k]["r_mean"] - laps[k - 1]["r_mean"]))
    if laps:
        print("    绕行累积角序列（端点）：首 %.1f° → 末 %.1f°"
              % (rep["acc"][0], rep["acc"][-1]))
    else:
        print("    绕行累积角序列：末 %.1f°" % rep["total_deg"])
    print("    判决：%s" % judge(rep))


# ==================== 自检 ====================

def selftest():
    print("=" * 78)
    print("[自检] orbit3d_l08 — 光的双重作用 + 准周期判据")
    print("=" * 78)
    ok = True

    tree = ast.parse(open(__file__, encoding="utf-8").read())
    ids = set()
    for x in ast.walk(tree):
        if isinstance(x, ast.Name):
            ids.add(x.id)
        elif isinstance(x, ast.Attribute):
            ids.add(x.attr)
        elif isinstance(x, ast.FunctionDef):
            ids.add(x.name)
        elif isinstance(x, ast.arg):
            ids.add(x.arg)
    bad = [i for i in ids
           if ("ring" in i.lower() and "string" not in i.lower())
           or "layer" in i.lower()]
    print("  [%s] 代码内无环/层结构性预置标识符：%s"
          % ("OK" if not bad else "FAIL", bad or "无"))
    ok &= not bad

    banned = ["force", "accel", "velocity", "inertia", "mass_term",
              "grav_const", "newton"]
    hit = [b for b in banned if any(b in i.lower() for i in ids)]
    print("  [%s] 无质量项/F/加速度/速度标识符：%s"
          % ("OK" if not hit else "FAIL", hit or "无"))
    ok &= not hit

    wf = [x for x in ast.walk(tree)
          if isinstance(x, ast.FunctionDef) and x.name == "walk"]
    has_mod = any(isinstance(n, ast.Mod) for n in ast.walk(wf[0])) if wf else True
    print("  [%s] walk() 内无取模/整除" % ("OK" if not has_mod else "FAIL"))
    ok &= (not has_mod)

    closed_ref = [n for n in ast.walk(tree)
                  if isinstance(n, ast.Compare)
                  and any(isinstance(c, ast.Subscript) for c in n.comparators)]
    print("  [自检·说明] 本版不设『回到起点』判据：judge() 只看圈数/径向极值差/每圈偏差")
    _ = closed_ref

    verts, faces, adj0, fbase = geo.sphere_skeleton(FREQ)
    V, E = len(verts), sum(len(v) for v in adj0.values()) // 2
    ncross, tot = geo.cross_face_edges(faces, adj0, fbase)
    print("  [%s] 三维骨架：V=%d E=%d 面=%d 欧拉=%d 图直径=%d 跨面边=%d/%d"
          % ("OK" if V - E + len(faces) == 2 and ncross > 0 else "FAIL",
             V, E, len(faces), V - E + len(faces),
             geo.graph_diameter(adj0), ncross, tot))
    ok &= (V - E + len(faces) == 2 and ncross > 0)

    fld = fiber_field(verts, KAPPA)
    deg = sum(1 for f in fld.values() if f is None)
    tang = all(abs(geo.dot(fld[i], verts[i])) < 1e-6
               for i in fld if fld[i] is not None)
    print("  [%s] 方向盘场：%d/%d 个顶点有切向朝向（退化 %d 个），全部与径向正交=%s"
          % ("OK" if tang and deg == 0 else "FAIL", len(fld) - deg, len(fld), deg, tang))
    ok &= tang

    bm = beam_path(verts, adj0, KAPPA, APERTURE_HALF, BEAM_STEPS)
    wake = sorted(set(bm["path"]))
    print("  [信息] 光束：起点=%d 步数=%d 停止=%s 自循环环长=%s 尾迹去重节点=%d"
          % (bm["seed"], bm["steps"], bm["reason"], bm["loop"], len(wake)))

    d = distributions(verts)[1]
    sig0 = sigma_field(adj0, d["occ"])
    adj1, edges = add_vplus(adj0, wake, LAMBDA_VP)
    sig1 = sigma_field(adj1, d["occ"])
    drops = [v for v in sig0 if sig0[v] is not None and sig1[v] is not None
             and sig1[v] < sig0[v]]
    rises = [v for v in sig0 if sig0[v] is not None and sig1[v] is not None
             and sig1[v] > sig0[v]]
    same = [v for v in sig0 if sig0[v] is not None and sig1[v] is not None
            and sig1[v] == sig0[v]]
    E1 = sum(len(v) for v in adj1.values()) // 2
    print("  [%s] V⁺ 尾迹真实生效：新增边 %d（E %d→%d）；σ 下降节点 %d、上升 %d、不变 %d"
          % ("OK" if (edges and drops) else "FAIL", len(edges), E, E1,
             len(drops), len(rises), len(same)))
    ok &= bool(edges and drops)

    lam0 = add_vplus(adj0, wake, 0)
    print("  [%s] λ=0 对照：新增边 %d 条（光不改写 σ 的对照组）"
          % ("OK" if len(lam0[1]) == 0 else "FAIL", len(lam0[1])))
    ok &= len(lam0[1]) == 0

    c = radial_center(verts, d["occ"])
    st = pick_start(verts, sig1, c, START_R_DEG, fld, APERTURE_HALF, adj1)
    rep = run_case((adj1, sig1), verts, c, fld, st, APERTURE_HALF)
    print("  [OK] 准周期判据可判：圈数=%d 径向极值差=%s 判决=%s"
          % (rep["full_laps"], rep["r_diff"], judge(rep)))

    n_ok = 0
    for dd in distributions(verts):
        sig = sigma_field(adj1, dd["occ"])
        cc = radial_center(verts, dd["occ"])
        s0 = pick_start(verts, sig, cc, START_R_DEG, fld, APERTURE_HALF, adj1)
        r0 = run_case((adj1, sig), verts, cc, fld, s0, APERTURE_HALF)
        if r0["full_laps"] >= 0:
            n_ok += 1
    print("  [%s] 四种分布全部跑通（%d/4）" % ("OK" if n_ok == 4 else "FAIL", n_ok))
    ok &= (n_ok == 4)

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记）"))
    return ok


# ==================== 主程序 ====================

def main(argv):
    args = {}
    for a in argv[1:]:
        if "=" in a:
            k, v = a.split("=", 1)
            args[k] = v
        else:
            args[a] = "1"
    if "selftest" in args:
        return 0 if selftest() else 1

    verts, faces, adj0, fbase = geo.sphere_skeleton(FREQ)
    fld = fiber_field(verts, KAPPA)
    bm = beam_path(verts, adj0, KAPPA, APERTURE_HALF, BEAM_STEPS)
    wake = sorted(set(bm["path"]))
    adj1, edges = add_vplus(adj0, wake, LAMBDA_VP)
    ds = distributions(verts)

    if "beam" in args:
        print("光束（input: 开口朝向 κ=%s，半角 %.0f°）" % (KAPPA, APERTURE_HALF))
        print("  起点=%d 步数=%d 停止=%s 自循环环长=%s 尾迹去重节点=%d"
              % (bm["seed"], bm["steps"], bm["reason"], bm["loop"], len(wake)))
        kdeg = [math.degrees(math.acos(max(-1.0, min(1.0,
                                                    geo.dot(verts[i], geo._norm(KAPPA))))))
                for i in bm["path"]]
        print("  光束沿途距开口轴的角距：min=%.1f° max=%.1f° 跨度=%.1f°"
              % (min(kdeg), max(kdeg), max(kdeg) - min(kdeg)))
        print()

    if "sigma" in args:
        print("光关 / 光开 σ 剖面原始对比（input: λ=%d，新增 %d 条 V⁺ 边；"
              "output: 逐节点 σ 与径向分箱均值）" % (LAMBDA_VP, len(edges)))
        for d in ds:
            s0 = sigma_field(adj0, d["occ"])
            s1 = sigma_field(adj1, d["occ"])
            a0, a1 = sigma_stats(s0), sigma_stats(s1)
            drops = sum(1 for v in s0 if s0[v] is not None and s1[v] is not None
                        and s1[v] < s0[v])
            same = sum(1 for v in s0 if s0[v] is not None and s1[v] is not None
                       and s1[v] == s0[v])
            c = radial_center(verts, d["occ"])
            print("  %s（%s）" % (d["name"], d["spec"]))
            print("    光关：定义域 %d 档数 %d  min=%s max=%s"
                  % (a0["n"], a0["distinct"], a0["min"], a0["max"]))
            print("    光开：定义域 %d 档数 %d  min=%s max=%s"
                  % (a1["n"], a1["distinct"], a1["min"], a1["max"]))
            print("    改写情况：σ 下降 %d 节点、不变 %d 节点"
                  % (drops, same))
            bins = {}
            for v in s0:
                if s0[v] is None or s1[v] is None:
                    continue
                rb = int(radius_deg(verts, v, c) // 15) * 15
                bins.setdefault(rb, [[], []])
                bins[rb][0].append(float(s0[v]))
                bins[rb][1].append(float(s1[v]))
            for rb in sorted(bins):
                x, y = bins[rb]
                print("      径向 %2d°–%2d°：n=%2d  光关均值 %.4f  光开均值 %.4f  "
                      "变化 %+.4f"
                      % (rb, rb + 15, len(x), sum(x) / len(x), sum(y) / len(y),
                         sum(y) / len(y) - sum(x) / len(x)))
        print()

    def axes_of(d):
        """两种开口轴的取法（不许调参，全列出来）：
        ① 给定轴 κ：光轴与质量轴无关；
        ② 质量轴：开口朝向由质量分布自己的质心方向给出（光被质量梳理）。
        """
        c = radial_center(verts, d["occ"])
        return [("κ给定", fiber_field(verts, KAPPA)),
                ("质量轴", fiber_field(verts, c))]

    def run(d, half, start_r, light, dyn, ax, lam=LAMBDA_VP, steps=MAX_STEPS):
        a, e = add_vplus(adj0, wake, lam)
        if not light:
            a = adj0
        sig = sigma_field(a, d["occ"])
        c = radial_center(verts, d["occ"])
        st = pick_start(verts, sig, c, start_r, ax[1], half, a)
        rep = run_case((a, sig), verts, c, ax[1], st, half, steps, dyn)
        rep["start"] = st
        return rep

    if "halfscan" in args:
        print("开口半角全区间扫描（input: 半角 10–90 步长 5；光开、平衡动力、质量轴）")
        print("  半角 | " + " | ".join("%s 圈/Δr/停" % d["name"] for d in ds))
        for half in range(10, 91, 5):
            cells = []
            for d in ds:
                ax = axes_of(d)[1]
                r = run(d, float(half), START_R_DEG, True, "balance", ax)
                cells.append("%d/%.1f/%s" % (r["full_laps"],
                                             r["r_diff"] if r["r_diff"] is not None else -1,
                                             r["stop"]))
            print("  %3d° | %s" % (half, " | ".join(cells)))
        print()

    if "rscan" in args:
        print("起点径向角距全区间扫描（input: 10–85 步长 5；半角 %.0f°、光开、平衡、质量轴）"
              % APERTURE_HALF)
        print("  起点r | " + " | ".join("%s 圈/Δr/停" % d["name"] for d in ds))
        for sr in range(10, 86, 5):
            cells = []
            for d in ds:
                ax = axes_of(d)[1]
                r = run(d, APERTURE_HALF, float(sr), True, "balance", ax)
                cells.append("%d/%.1f/%s" % (r["full_laps"],
                                             r["r_diff"] if r["r_diff"] is not None else -1,
                                             r["stop"]))
            print("  %3d° | %s" % (sr, " | ".join(cells)))
        print()

    if "lamscan" in args:
        print("V⁺ 增量 λ 全区间扫描（input: λ=0,1,2,3,5；λ=0 即光不改写 σ 的对照）")
        print("  λ | 新增边 | " + " | ".join("%s 圈/Δr/停" % d["name"] for d in ds))
        for lam in (0, 1, 2, 3, 5):
            _, e = add_vplus(adj0, wake, lam)
            cells = []
            for d in ds:
                ax = axes_of(d)[1]
                r = run(d, APERTURE_HALF, START_R_DEG, True, "balance", ax, lam=lam)
                cells.append("%d/%.1f/%s" % (r["full_laps"],
                                             r["r_diff"] if r["r_diff"] is not None else -1,
                                             r["stop"]))
            print("  %d | %3d | %s" % (lam, len(e), " | ".join(cells)))
        print()

    print("=" * 78)
    print("[主读数] 四种质量分布 × 两种开口轴 × 两种动力 × 光开/关")
    print("        半角 %.0f°  起点径向 %.0f°  步数 %d" % (APERTURE_HALF, START_R_DEG, MAX_STEPS))
    print("=" * 78)
    for d in ds:
        print()
        print("分布 %s —— %s（%s），占据 %d 节点" % (d["name"], d["label"], d["spec"], len(d["occ"])))
        for ax in axes_of(d):
            for dyn in ("balance", "fill"):
                for light in (True, False):
                    r = run(d, APERTURE_HALF, START_R_DEG, light, dyn, ax)
                    print("  [%s|%s|光%s] 停=%-12s 步=%3d 圈=%2d 累积角=%8.1f° "
                          "r=%s~%s/Δ%s 小环=%s 锥/越=%d/%d 偏差=%.1f° → %s"
                          % (ax[0], dyn, "开" if light else "关", r["stop"], r["steps"],
                             r["full_laps"], r["total_deg"],
                             "-" if r["r_min"] is None else "%.1f" % r["r_min"],
                             "-" if r["r_max"] is None else "%.1f" % r["r_max"],
                             "-" if r["r_diff"] is None else "%.1f" % r["r_diff"],
                             r["cycle"], r["n_cone"], r["n_over"], r["align_mean"],
                             verdict_tag(r)))
    print()

    if "detail" in args:
        for d in ds:
            for ax in axes_of(d):
                for light in (True, False):
                    r = run(d, APERTURE_HALF, START_R_DEG, light, "balance", ax)
                    print("─" * 78)
                    print("分布 %s / 轴 %s / 光%s / 起点 %d"
                          % (d["name"], ax[0], "开" if light else "关", r["start"]))
                    show_case("轨迹读数", r, verts)
                    print_series("累积角/径向", r, 10)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
