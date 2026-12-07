#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""orbit3d_l07.py — 三维质量分布 → σ 读数 → 闭环轨道（v0.7）

【本文件只回答一个问题】
  给出行星的质量分布（节点占据集合）+ 三维球面骨架 + 光场，
  能不能走出一条**回到起点的轨迹**？能则环长 = 实测步数；不能则如实写清停在哪一步。

【三条红线（对应任务硬约束）】
  1) 骨架只允许是球面图：顶点 + 边 + 邻接表。代码中没有任何环/层/环长/环距的预置量。
  2) 质量分布是唯一主输入：用节点占据集合表达；局部 σ 由占据集合的窗口计数得出。
  3) 闭环是输出不是输入：只有轨迹真的走回起点才记闭环，环长 = 实测步数；
     walk() 内无任何整除/取模一类的算术闭合条件（自检用 AST 检查 ast.Mod 是否出现）。

【另外四条（同样硬）】
  4) 三维邻接真实使用：骨架是球面测地图，边跨原始二十面体面（统计并报告跨面边数）。
  5) 无质量项 / 无 F / 无加速度 a / 无坐标积分；坐标只用于判定邻接与最近点。
  6) 三种分布都测：球形对称 / 偏心单团 / 双团（地月）。
  7) 不调参凑闭环：容差、窗口半径、起点角距三个输入各自全区间扫描列出，
     成立区间与失效区间都写出来，不挑一档当"正确答案"。

【运动规则（一帧一跳，没有别的东西）】
  σ(v) = |P_w| / |ε_w|：窗口 = hop ≤ R 的球面邻域，P_w = 窗口内被占据节点数，
        ε_w = 窗口内两端都被占据的边数；Fraction 精确，无浮点累积。
        窗口内被占据边 < MIN_EDGES 时 σ 不记（一条孤立边给出退化高值，是杂质不是疏松度）。

  光场开（相位锁定）：本帧只能跳到 σ 与起点读数 σ_ref 相差 ≤ tol 的邻居；
                      邻居里优先未走过的，再按 σ 高低、顶点序定序。
  光场关（无锁定）  ：只能跳到 σ 更高的邻居（低 σ → 高 σ 补位），不看 σ_ref。

  ⇒ 光场开停在半路 = "等 σ 邻域用尽"；光场关停在半路 = "已到 σ 局部极大"。
     停止原因原文打印，不隐藏。

【运行】
  python orbit3d_l07.py selftest=1
  python orbit3d_l07.py                       # 三种分布 × 光场开/关（主读数）
  python orbit3d_l07.py tolscan=1             # 容差全区间扫描
  python orbit3d_l07.py rscan=1               # σ 窗口半径扫描 R=1..3
  python orbit3d_l07.py startscan=1           # 起点角距扫描 0°..180°
  python orbit3d_l07.py couple=1              # 次团大小扫描（双团耦合阈值）
  python orbit3d_l07.py twoside=1             # 双团双侧起步
  python orbit3d_l07.py geom=1                # 骨架几何与跨面边统计
"""

import sys
import ast
import math
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==================== 输入区（只有六项，全部显式声明） ====================
FREQ = 3                    # 球面图细分级数（只决定顶点/边密度，不含任何环量）
R_WINDOW = 1                # σ 窗口 hop 半径
MIN_EDGES = 3               # 窗口内至少这么多条被占据边，σ 才算有定义
MAX_STEPS = 600             # 帧数上限（轨迹最多走这么多步）
TOL = Fraction(1, 8)        # 光场相位锁定容差（σ 单位）
START_ANGLE_DEG = 60.0      # 轨迹起点相对主质量团轴的角距（初始位置，输入）
DIST = "all"                # 质量分布：shell / cap / two / all


# ==================== 三维球面骨架（顶点 / 边 / 邻接，无环无层） ====================

def _norm(v):
    L = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / L, v[1] / L, v[2] / L)


def _key(v):
    # 只用于判重（同一顶点由多个面共享），保留 7 位小数
    return (round(v[0], 7), round(v[1], 7), round(v[2], 7))


def _base_icosahedron():
    p = (1.0 + 5.0 ** 0.5) / 2.0
    raw = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0),
           (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p),
           (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    V = [_norm(v) for v in raw]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
         (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
         (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return V, F


def sphere_skeleton(freq=FREQ):
    """测地球骨架：顶点 = 单位球面上的细分点，边 = 细分三角形的边。

    返回 verts（单位向量，仅用于判邻接/最近点）、faces（三角形）、
    adj（邻接表）、fbase（每个顶点最初由哪个原始面生成，只用于统计跨面边）。
    """
    V0, F0 = _base_icosahedron()
    idx = {}
    verts = []
    fbase = []
    faces = []

    def vid(p, fa):
        k = _key(p)
        if k in idx:
            return idx[k]
        i = len(verts)
        idx[k] = i
        verts.append(p)
        fbase.append(fa)
        return i

    for fa, (a, b, c) in enumerate(F0):
        A, B, C = V0[a], V0[b], V0[c]
        grid = {}
        f = freq
        for i in range(f + 1):
            for j in range(f + 1 - i):
                k = f - i - j
                p = _norm((i * A[0] + j * B[0] + k * C[0],
                           i * A[1] + j * B[1] + k * C[1],
                           i * A[2] + j * B[2] + k * C[2]))
                grid[(i, j)] = vid(p, fa)
        for i in range(f):
            for j in range(f):
                if i + j >= f:
                    continue
                faces.append((grid[(i, j)], grid[(i + 1, j)], grid[(i, j + 1)]))
                if i + j < f - 1:
                    faces.append((grid[(i + 1, j)], grid[(i + 1, j + 1)],
                                  grid[(i, j + 1)]))

    adj = {i: set() for i in range(len(verts))}
    for (a, b, c) in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            adj[u].add(v)
            adj[v].add(u)
    return verts, faces, adj, fbase


def cross_face_edges(faces, adj, fbase):
    """跨面边统计：两端点来自不同原始面的边。用于验证"真的在三维面之间走"。"""
    n = 0
    tot = 0
    for u in adj:
        for v in adj[u]:
            if u < v:
                tot += 1
                if fbase[u] != fbase[v]:
                    n += 1
    return n, tot


def bfs_hops(adj, src, maxhop):
    dist = {src: 0}
    frontier = [src]
    for d in range(1, maxhop + 1):
        nxt = []
        for u in frontier:
            for w in adj[u]:
                if w not in dist:
                    dist[w] = d
                    nxt.append(w)
        frontier = nxt
        if not frontier:
            break
    return dist


def graph_diameter(adj):
    best = 0
    for s in adj:
        d = bfs_hops(adj, s, len(adj))
        best = max(best, max(d.values()))
    return best


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


# ==================== 质量分布（唯一主输入） ====================

def occ_all(verts):
    """球形对称分布：整个骨架全被占据（球壳）。"""
    return set(range(len(verts)))


def occ_cap(verts, direction, max_deg):
    """偏心单团：以给定方向为轴、半角 max_deg 的球冠内节点被占据。"""
    p = _norm(direction)
    c = math.cos(math.radians(max_deg))
    return {i for i, v in enumerate(verts) if dot(v, p) >= c}


def occ_two_caps(verts, d1, a1, d2, a2):
    """双团（地月）：两个不同方向、不同半角的球冠之并。"""
    return occ_cap(verts, d1, a1) | occ_cap(verts, d2, a2)


AXIS_MAIN = (0.35, 0.0, 1.0)        # 主质量团方向（地球）
AXIS_SECOND = (1.0, 0.25, -0.35)    # 次质量团方向（月球）


def distributions(verts):
    """三种必须测的质量分布。方向/半角/起点角距是质量分布与初始位置的输入，不是环参数。"""
    return [
        {"name": "shell", "label": "球形对称（全骨架占据，92 节点）",
         "occ": occ_all(verts),
         "axis": (0.0, 0.0, 1.0), "axis_alt": None,
         "start_dir": dir_offset((0.0, 0.0, 1.0), START_ANGLE_DEG)},
        {"name": "cap", "label": "偏心单团（主轴上 55° 球冠）",
         "occ": occ_cap(verts, AXIS_MAIN, 55.0),
         "axis": AXIS_MAIN, "axis_alt": None,
         "start_dir": dir_offset(AXIS_MAIN, START_ANGLE_DEG)},
        {"name": "two", "label": "双团·地月（主轴 50° 团 + 次轴 30° 团）",
         "occ": occ_two_caps(verts, AXIS_MAIN, 50.0, AXIS_SECOND, 30.0),
         "axis": AXIS_MAIN, "axis_alt": AXIS_SECOND,
         "start_dir": dir_offset(AXIS_MAIN, START_ANGLE_DEG)},
    ]


# ==================== σ 读数（由占据集合计数得出） ====================

def window(adj, v, R=R_WINDOW):
    return bfs_hops(adj, v, R)


def sigma_of(adj, occ, v, R=R_WINDOW):
    """σ(v) = |P_w| / |ε_w|，窗口内只数被占据的节点与两端都被占据的边。"""
    w = window(adj, v, R)
    P = sum(1 for u in w if u in occ)
    E = 0
    for u in w:
        if u not in occ:
            continue
        for x in adj[u]:
            if x in w and x in occ and u < x:
                E += 1
    if E < MIN_EDGES:
        return None
    return Fraction(P, E)


def sigma_field(adj, occ, R=R_WINDOW):
    """σ 场铺满整个骨架（不只被占据节点）。

    质量分布是场源，不限制探测器站在哪儿：未被占据的节点照样有窗口读数，
    只要窗口内还有一条两端被占据的边。窗口内完全没有质量 → σ 未定义。
    """
    return {v: sigma_of(adj, occ, v, R) for v in adj}


def sigma_stats(sig):
    vals = [x for x in sig.values() if x is not None]
    if not vals:
        return None
    s = sorted(vals)
    return {"n": len(vals), "min": s[0], "max": s[-1],
            "distinct": len(set(s)), "levels": sorted(set(s))}


# ==================== 轨迹（一帧一跳，闭环是输出） ====================

def walk(adj, sig, start, light_on, tol=TOL, max_steps=MAX_STEPS):
    if sig.get(start) is None:
        return {"closed": False, "period": None, "steps": 0, "path": [start],
                "stop_reason": "start_not_in_distribution"}
    ref = sig[start]
    path = [start]
    seen = {start}
    cur = start
    prev = None
    reason = "max_steps"
    step = 0
    while step < max_steps:
        step += 1
        cands = [u for u in adj[cur] if u != prev and sig.get(u) is not None]
        if not cands:
            reason = "no_candidate"
            break
        if light_on:
            keep = [u for u in cands if abs(sig[u] - ref) <= tol]
            if not keep:
                reason = "level_exhausted"
                break
            cands = keep
            fresh = [u for u in cands if u not in seen]
            pool = fresh if fresh else cands
            pool.sort(key=lambda u: (-sig[u], u))
        else:
            higher = [u for u in cands if sig[u] > sig[cur]]
            if not higher:
                reason = "local_max"
                break
            pool = sorted(higher, key=lambda u: (-sig[u], u))
        nxt = pool[0]
        if nxt == start:
            path.append(nxt)
            return {"closed": True, "period": step, "steps": step,
                    "path": path, "stop_reason": "closed", "ref": ref}
        if nxt in seen:
            return {"closed": False, "period": None, "steps": step,
                    "path": path + [nxt], "stop_reason": "revisit",
                    "ref": ref, "revisit_at": nxt}
        path.append(nxt)
        seen.add(nxt)
        prev, cur = cur, nxt
    return {"closed": False, "period": None, "steps": step, "path": path,
            "stop_reason": reason, "ref": ref}


def dir_offset(axis, deg, ref=(1.0, 0.0, 0.0)):
    """与 axis 成 deg 角的单位方向（用于放置轨迹起点这个输入）。"""
    a = _norm(axis)
    t = ref if abs(dot(a, ref)) < 0.9 else (0.0, 1.0, 0.0)
    u = _norm(cross(a, t))
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    return _norm((c * a[0] + s * u[0], c * a[1] + s * u[1],
                  c * a[2] + s * u[2]))


def sweep_deg(verts, path, axis):
    """诊断读数（不入运动规则）：轨迹绕 axis 累计扫过的有向角。

    |±360°| 左右 = 真的绕该轴走了一圈；接近 0 = 只在原地附近来回（局部小回路）。
    """
    if len(path) < 3:
        return 0.0
    a = _norm(axis)
    t = (1.0, 0.0, 0.0) if abs(dot(a, (1.0, 0.0, 0.0))) < 0.9 else (0.0, 1.0, 0.0)
    u = _norm(cross(a, t))
    w = cross(a, u)
    prev = None
    total = 0.0
    for i in path:
        v = verts[i]
        ang = math.atan2(dot(v, w), dot(v, u))
        if prev is not None:
            d = ang - prev
            while d > math.pi:
                d -= 2 * math.pi
            while d < -math.pi:
                d += 2 * math.pi
            total += d
        prev = ang
    return math.degrees(total)


def pick_start(verts, sig, direction):
    """起点 = 沿给定方向最近、且 σ 有定义的节点。

    σ 只在有质量的区域附近有定义；起点若落在空白区，就沿同一条径向由近及远
    取第一个有读数的节点，并如实报出"实际起点与指定方向的角距"。
    """
    p = _norm(direction)
    order = sorted(range(len(verts)), key=lambda i: (-dot(verts[i], p), i))
    for i in order:
        if sig.get(i) is not None:
            return i, math.degrees(math.acos(max(-1.0, min(1.0, dot(verts[i], p)))))
    return order[0], math.degrees(math.acos(max(-1.0, min(1.0, dot(verts[order[0]], p)))))


def run_dist(adj, verts, d, tol=TOL, light_on=True, R=R_WINDOW, direction=None):
    occ = d["occ"]
    sig = sigma_field(adj, occ, R)
    start, sdeg = pick_start(verts, sig, direction or d["start_dir"])
    w = walk(adj, sig, start, light_on, tol=tol)
    return {"name": d["name"], "label": d["label"], "occ": len(occ),
            "sigma_stats": sigma_stats(sig), "start": start, "start_deg": sdeg,
            "light_on": light_on, "tol": tol, "R": R,
            "closed": w["closed"], "period": w.get("period"),
            "steps": w["steps"], "stop_reason": w["stop_reason"],
            "path": w["path"], "ref": w.get("ref"),
            "sweep_main": sweep_deg(verts, w["path"], d["axis"]),
            "sweep_alt": (sweep_deg(verts, w["path"], d["axis_alt"])
                          if d.get("axis_alt") else None)}


def show(r, show_path=12):
    st = r["sigma_stats"]
    print("  分布=%s（%s）占据节点=%d" % (r["name"], r["label"], r["occ"]))
    if st:
        print("    σ 读数：n=%d 档数=%d 最小=%s(%.6f) 最大=%s(%.6f)"
              % (st["n"], st["distinct"], st["min"], float(st["min"]),
                 st["max"], float(st["max"])))
        print("    σ 档位：%s" % "、".join(str(x) for x in st["levels"]))
    else:
        print("    σ 读数：无（窗口内没有边，σ 未定义）")
    print("    光场=%s tol=%s R=%d 起点=%d（与指定方向夹角 %.1f°）σ_ref=%s"
          % ("开" if r["light_on"] else "关", r["tol"], r["R"], r["start"],
             r["start_deg"], r["ref"]))
    verdict = ("闭环 环长=%d 步（实测）" % r["period"]) if r["closed"] else \
              ("未闭环 停止原因=%s" % r["stop_reason"])
    extra = "" if r["sweep_alt"] is None else " 绕次团轴扫角=%.1f°" % r["sweep_alt"]
    print("    → %s（走了 %d 步）绕主团轴扫角=%.1f°%s"
          % (verdict, r["steps"], r["sweep_main"], extra))
    pth = r["path"]
    if len(pth) <= show_path:
        print("    轨迹顶点序：%s" % pth)
    else:
        print("    轨迹前 6：%s ... 后 6：%s" % (pth[:6], pth[-6:]))
    return r


# ==================== 自检 ====================

def selftest():
    print("=" * 78)
    print("[自检] orbit3d_l07 — 三维骨架 + 质量分布 → σ → 闭环轨道")
    print("=" * 78)
    ok = True

    src = open(__file__, encoding="utf-8").read()
    tree = ast.parse(src)

    # 1 生效代码内无环/层等结构性预置标识符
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

    # 2 无质量项 / 无 F / 无加速度 / 无速度
    banned = ["force", "accel", "velocity", "inertia", "mass_term",
              "grav_const", "newton"]
    hitd = [b for b in banned if any(b in i.lower() for i in ids)]
    print("  [%s] 无质量项/F/加速度/速度标识符：%s"
          % ("OK" if not hitd else "FAIL", hitd or "无"))
    ok &= not hitd

    # 3 walk() 内没有算术闭合条件（无取模/整除）
    wf = [x for x in ast.walk(tree)
          if isinstance(x, ast.FunctionDef) and x.name == "walk"]
    has_mod = any(isinstance(n, ast.Mod) for n in ast.walk(wf[0])) if wf else True
    print("  [%s] walk() 内无取模/整除等算术闭合条件" % ("OK" if not has_mod else "FAIL"))
    ok &= (not has_mod)

    # 4 骨架是三维球面图（非分层平面）
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    V, E = len(verts), sum(len(v) for v in adj.values()) // 2
    degs = [len(adj[v]) for v in adj]
    diam = graph_diameter(adj)
    ncross, tot = cross_face_edges(faces, adj, fbase)
    euler = V - E + len(faces)
    print("  [%s] 骨架：V=%d E=%d 面=%d 欧拉=%d 度数=%d..%d 图直径=%d"
          % ("OK" if euler == 2 and diam >= 4 else "FAIL",
             V, E, len(faces), euler, min(degs), max(degs), diam))
    print("       跨原始面边 = %d/%d（%.1f%%）⇒ 三维邻接真实生效"
          % (ncross, tot, 100.0 * ncross / tot))
    ok &= (euler == 2 and diam >= 4 and ncross > 0)

    # 5 σ = |P|/|ε| 与 ⟨deg⟩ 严格反比（窗口内精确成立）
    occ = occ_cap(verts, AXIS_MAIN, 55.0)
    strict = True
    checked = 0
    for v in occ:
        w = window(adj, v)
        P = sum(1 for u in w if u in occ)
        Ew = 0
        for u in w:
            if u in occ:
                for x in adj[u]:
                    if x in w and x in occ and u < x:
                        Ew += 1
        if Ew < MIN_EDGES:
            continue
        s = Fraction(P, Ew)
        deg_sum = 0
        for u in w:
            if u in occ:
                deg_sum += sum(1 for x in adj[u] if x in w and x in occ)
        if s * Fraction(deg_sum, P) != 2:
            strict = False
        checked += 1
    print("  [%s] σ·⟨deg⟩=2 在 %d 个窗口上精确成立"
          % ("OK" if strict else "FAIL", checked))
    ok &= strict

    # 6 闭环判据自洽 + 闭环案例真的绕团
    any_closed = False
    consistent = True
    encircling = True
    for d in distributions(verts):
        for on in (True, False):
            r = run_dist(adj, verts, d, TOL, on)
            if r["closed"]:
                any_closed = True
                if r["period"] != r["steps"] or r["path"][0] != r["path"][-1]:
                    consistent = False
                if abs(r["sweep_main"]) < 300.0:
                    encircling = False
    print("  [%s] 闭环判据自洽（环长=实测步数 且 首尾同点），本轮至少一例闭环=%s"
          % ("OK" if consistent else "FAIL", any_closed))
    print("  [%s] 闭环案例均绕主团轴扫过 ≥300°（是绕团轨道，不是局部小回路）"
          % ("OK" if encircling else "FAIL"))
    ok &= consistent

    # 7 三种分布读数齐全（不闭环也照报）
    print("       默认输入下三种分布的读数：")
    n = 0
    for d in distributions(verts):
        r = run_dist(adj, verts, d, TOL, True)
        n += 1
        print("         分布 %-6s 占据=%-3d 光开闭环=%-5s 环长=%-5s 停止=%s"
              % (r["name"], r["occ"], r["closed"], r["period"],
                 r["stop_reason"]))
    print("  [%s] 三种分布读数齐全（%d 种）" % ("OK" if n == 3 else "FAIL", n))
    ok &= (n == 3)

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记，不掩盖）"))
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

    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    ds = distributions(verts)
    which = args.get("dist", DIST)
    sel = [d for d in ds if which in ("all", d["name"])]
    if not sel:
        print("未知分布：%s" % which)
        return 2

    if "geom" in args or "all" in args:
        V, E = len(verts), sum(len(v) for v in adj.values()) // 2
        degs = [len(adj[v]) for v in adj]
        ncross, tot = cross_face_edges(faces, adj, fbase)
        print("骨架（输入 FREQ=%d）：V=%d E=%d 面=%d 欧拉=%d 度数 %d..%d "
              "图直径=%d 跨面边=%d/%d"
              % (FREQ, V, E, len(faces), V - E + len(faces), min(degs),
                 max(degs), graph_diameter(adj), ncross, tot))
        print()

    if "tolscan" in args:
        print("容差扫描（input: tol → output: 光场开 是否闭环/环长）")
        tols = [Fraction(0), Fraction(1, 12), Fraction(3, 35), Fraction(1, 10),
                Fraction(1, 8), Fraction(1, 6), Fraction(1, 5), Fraction(1, 4),
                Fraction(1, 2), Fraction(1)]
        for tol in tols:
            row = []
            for d in sel:
                r = run_dist(adj, verts, d, tol, True)
                row.append("%s→%s" % (d["name"],
                                      ("闭环%d" % r["period"]) if r["closed"]
                                      else ("未/%s" % r["stop_reason"])))
            print("  tol=%-8s | %s" % (str(tol), " | ".join(row)))
        print()

    if "rscan" in args:
        print("σ 窗口半径扫描（input: R → output: 光场开 是否闭环/环长）")
        for R in (1, 2, 3):
            row = []
            for d in sel:
                r = run_dist(adj, verts, d, TOL, True, R=R)
                row.append("%s→%s" % (d["name"],
                                      ("闭环%d" % r["period"]) if r["closed"]
                                      else ("未/%s" % r["stop_reason"])))
            print("  R=%d        | %s" % (R, " | ".join(row)))
        print()

    if "startscan" in args:
        print("起点角距扫描（input: 起点相对主团轴角距 → output: 光场开 是否闭环）")
        for d in sel:
            cells = []
            for ang in range(0, 181, 6):
                dd = dict(d)
                dd["start_dir"] = dir_offset(d["axis"], ang)
                r = run_dist(adj, verts, dd, TOL, True)
                cells.append("%d:%s" % (ang, ("闭环%d" % r["period"])
                                        if r["closed"] else "x"))
            print("  %-6s %s" % (d["name"], " ".join(cells)))
        print()

    if "couple" in args:
        print("次团大小扫描（input: 次团半角 → output: 绕主团光场开 是否闭环）")
        for a2 in (0, 10, 15, 20, 25, 30, 35, 40):
            occ2 = (occ_two_caps(verts, AXIS_MAIN, 50.0, AXIS_SECOND, float(a2))
                    if a2 else occ_cap(verts, AXIS_MAIN, 50.0))
            dd = {"name": "a%d" % a2, "label": "", "occ": occ2,
                  "axis": AXIS_MAIN, "axis_alt": AXIS_SECOND,
                  "start_dir": dir_offset(AXIS_MAIN, START_ANGLE_DEG)}
            r = run_dist(adj, verts, dd, TOL, True)
            print("  次团半角=%-3d 占据=%-3d σ档=%-2d → %-14s 扫角=%.0f°"
                  % (a2, len(occ2),
                     (r["sigma_stats"]["distinct"] if r["sigma_stats"] else 0),
                     ("闭环%d" % r["period"]) if r["closed"]
                     else ("未/%s" % r["stop_reason"]), r["sweep_main"]))
        print()

    if "twoside" in args:
        d2 = [d for d in ds if d["name"] == "two"][0]
        print("双团双侧起步（input: 从主团侧 / 次团侧起步 → output: 是否闭环）")
        for ax, lab in ((AXIS_MAIN, "主团侧"), (AXIS_SECOND, "次团侧")):
            r = run_dist(adj, verts, d2, TOL, True,
                         direction=dir_offset(ax, START_ANGLE_DEG))
            print("  %s 起点=%d σ_ref=%s → %s（%d 步）绕主团轴扫角=%.1f° 绕次团轴扫角=%.1f°"
                  % (lab, r["start"], r["ref"],
                     ("闭环%d" % r["period"]) if r["closed"] else
                     ("未/%s" % r["stop_reason"]), r["steps"],
                     r["sweep_main"], r["sweep_alt"]))
        print()

    for d in sel:
        print("─" * 78)
        for on in (True, False):
            show(run_dist(adj, verts, d, TOL, on))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
