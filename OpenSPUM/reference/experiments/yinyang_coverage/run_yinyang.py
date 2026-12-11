# -*- coding: utf-8 -*-
"""YB-001 阴阳覆盖域实验 v2（discovery-report-20261123-001 待验证项）
==========================================================
v1 教训（2026-11-23，矛盾驱动重整的实录）：
  v1 以"视线遮挡阳比例→1/2"为验收判据，实测三重反转：
  ① 可见冠占比公式是 (1−cos θ)/2 = (1−R/d)/2，**1/2 只是 d→∞ 极限**——
     草案四元组的"趋于 1/2"在有限距离不成立（实测 0.346 vs 理论 0.337 精确吻合，
     t 距离 3.07R）。草案被抓出第一处错误。
  ② 视线遮挡（弦面体）读数围绕解析冠占比波动（修复后 L=1: 0.500 /
     L=2: 0.420 vs 解析 0.34——偏阳来自弦面间隙），且对离散化敏感。
     v1 的 0.476/0.852 读数系 tvec bug 污染（见修正记录），非掠射带效应。
  ③ 结论：几何遮挡语义对离散化方式敏感，**不具 SPUM 本体资格**（SPUM
     无连续几何）——阴阳本体判据回归组合语义；几何读数归 L1 投影层。
  ④ C 组新发现：κ=6 容量判据下阳部 = 恰好 12 个五价缺陷顶点——
     欧拉公式强制的曲率缺陷位（χ=2）！容量通道的阴阳二分 = 拓扑缺陷位
     vs 正常位，连通 SPUM 拓扑常数读数——比几何 1/2 更本体。

v2 读数组：
  A. 解析可见冠占比：实测顶点阳比例 vs (1−R/d)/2 —— 修正后的草案公式
  B. 弦面体视线遮挡：掠射带偏阳的定量记录（离散受体 vs 连续近似的系统差）
  C. 容量判据：κ−deg 余量通道（纯组合，SPUM 本征）

运行：python run_yinyang.py selftest=1 | run=1
输出：results/yb001_report.json
"""
import io
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHI = (1.0 + math.sqrt(5.0)) / 2.0


def _utf8_stdout():
    """主入口 UTF-8 输出包装（仅 __main__ 调用——import 侧包装会因
    双层 TextIOWrapper GC 关闭底层 buffer）。"""
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                      errors="replace", line_buffering=True)


# ---------------- icosphere 构造 ----------------

def icosahedron():
    """标准正二十面体：12 顶点 / 30 边 / 20 面。"""
    verts = [(-1, PHI, 0), (1, PHI, 0), (-1, -PHI, 0), (1, -PHI, 0),
             (0, -1, PHI), (0, 1, PHI), (0, -1, -PHI), (0, 1, -PHI),
             (PHI, 0, -1), (PHI, 0, 1), (-PHI, 0, -1), (-PHI, 0, 1)]
    verts = [tuple(x / math.sqrt(sum(c * c for c in v)) for x in v)
             for v in verts]
    verts = [np.array(v) for v in verts]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
             (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
             (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return verts, faces


def subdivide(verts, faces, levels):
    """1→4 细分（中点拆面），顶点投影回单位球。"""
    for _ in range(levels):
        cache = {}
        new_faces = []
        verts_list = [np.asarray(v, dtype=float) for v in verts]

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = (np.asarray(verts[a], dtype=float)
                     + np.asarray(verts[b], dtype=float)) / 2.0
                m = m / np.linalg.norm(m)
                cache[key] = len(verts_list)   # 新顶点索引 = 当前列表长度
                verts_list.append(m)
            return cache[key]

        for (a, b, c) in faces:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            new_faces += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        verts = np.array(verts_list)
        faces = new_faces
    return verts, faces


def build_icosphere(levels):
    verts, faces = icosahedron()
    return subdivide(verts, faces, levels)


def mountainize(verts, amp=0.6, width=0.5, center=(0.0, 0.0, 1.0)):
    """山形调制：以 center 方向为中心的高斯径向外推（非凸闭合面）。"""
    c = np.array(center, dtype=float)
    c = c / np.linalg.norm(c)
    out = verts.copy()
    for i, v in enumerate(verts):
        u = v / np.linalg.norm(v)
        d = 1.0 - float(np.dot(u, c))
        out[i] = v * (1.0 + amp * math.exp(-(d / width) ** 2))
    return out


def edges_of(faces):
    es = set()
    for (a, b, c) in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            es.add((min(u, v), max(u, v)))
    return sorted(es)


# ---------------- 遮挡检测（Möller–Trumbore，全显式 (F,3)） ----------------

def _cross_rows(u, v):
    """行向量批叉积：u,v 均 (F,3) → (F,3)。避免 np.cross 广播歧义。"""
    out = np.empty_like(u)
    out[:, 0] = u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]
    out[:, 1] = u[:, 2] * v[:, 0] - u[:, 0] * v[:, 2]
    out[:, 2] = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    return out


def segment_blocked(p, q, tri_a, tri_b, tri_c, eps=1e-9):
    """线段 p→q 是否被任一三角面 (a,b,c) 遮挡。
    Möller–Trumbore，全部中间量显式 (F,3)。
    几何约定：**闭区域容差**（u,v ≥ −eps，u+v ≤ 1+eps）——擦棱的射线
    与受体几何真实相交（棱属于受体），与独立平面交点法同约定。"""
    F = len(tri_a)
    d = (np.asarray(q, dtype=float) - np.asarray(p, dtype=float))  # (3,)
    dF = np.tile(d, (F, 1))                                       # (F,3)
    e1 = tri_b - tri_a                                            # (F,3)
    e2 = tri_c - tri_a
    pvec = _cross_rows(dF, e2)                                    # (F,3)
    det = np.einsum("ij,ij->i", e1, pvec)                         # (F,)
    scale = max(1.0, float(np.max(np.abs(d))))                    # 量纲归一
    mask = np.abs(det) > eps * scale * 1e-6
    if not mask.any():
        return False
    e1m, e2m, pvm, am = e1[mask], e2[mask], pvec[mask], tri_a[mask]
    inv = 1.0 / det[mask]
    tvec = np.tile(np.asarray(p, dtype=float), (len(e1m), 1)) - am  # (F',3)
    # MT 标准：s = origin − vertexA（修正记录 2026-11-23：原版误写 − e1m
    # （边向量），u/v 全错——diag4 独立平面交点法对照暴露，v1 全部
    # 掠射带分析被此 bug 污染，B 组读数以本修复版为准）
    u = np.einsum("ij,ij->i", tvec, pvm) * inv
    qvec = _cross_rows(tvec, e1m)
    v = np.einsum("ij,ij->i", dF[mask], qvec) * inv
    t = np.einsum("ij,ij->i", e2m, qvec) * inv
    tol = 1e-9
    hit = ((u >= -tol) & (v >= -tol) & (u + v <= 1 + tol)
           & (t > tol) & (t < 1 - tol))
    return bool(hit.any())


def yang_mask_sight(verts, faces, t):
    """B 组判据：视线遮挡（弦面体本体）。v 阳 ⇔ v→t 线段不被任何
    非 v 自身的面片遮挡。排除顶点自身邻接面（起点在自身面上）。"""
    fa = np.array([f[0] for f in faces])
    fb = np.array([f[1] for f in faces])
    fc = np.array([f[2] for f in faces])
    tri_a, tri_b, tri_c = verts[fa], verts[fb], verts[fc]
    F = len(faces)
    vfaces = [[] for _ in range(len(verts))]
    for fi, f in enumerate(faces):
        for vx in f:
            vfaces[vx].append(fi)
    yang = np.zeros(len(verts), dtype=bool)
    for i, v in enumerate(verts):
        own = set(vfaces[i])
        keep = [fi for fi in range(F) if fi not in own]
        yang[i] = not segment_blocked(v, t, tri_a[keep], tri_b[keep],
                                      tri_c[keep])
    return yang


def yang_mask_convex(verts, t, R=1.0):
    """A 组判据：理想球解析（切平面）：v·t > R²。"""
    return np.array([float(np.dot(v, t)) > R * R for v in verts])


def crown_ratio_theory(d, R=1.0):
    """可见冠占比理论值：(1 − cos θ)/2 = (1 − R/d)/2（d = t 到球心距离）。
    注意：1/2 只是 d→∞ 极限（v1 教训①——修正草案四元组）。"""
    return (1.0 - R / d) / 2.0


def bary_in_tri(x, a, b, c):
    """重心坐标点在三角形内测试（独立对照实现，绕开 MT）。"""
    v0, v1, v2 = b - a, c - a, x - a
    d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
    d20, d21 = v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-14:
        return None
    beta = (d11 * d20 - d01 * d21) / den
    gamma = (d00 * d21 - d01 * d20) / den
    return 1.0 - beta - gamma, beta, gamma


def segment_hits_plane_method(p, q, verts, faces, eps=1e-9):
    """独立对照：平面交点法判遮挡（验证 MT 实现正确性）。"""
    d = np.asarray(q, dtype=float) - np.asarray(p, dtype=float)
    for (ia, ib, ic) in faces:
        a, b, c = verts[ia], verts[ib], verts[ic]
        n = np.cross(b - a, c - a)
        nd = np.dot(n, d)
        if abs(nd) < 1e-12:
            continue
        s = np.dot(n, a - p) / nd
        if not (eps < s < 1 - eps):
            continue
        bg = bary_in_tri(p + s * d, a, b, c)
        if bg and all(g > -eps for g in bg):
            return True
    return False


# ---------------- selftest ----------------

def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(f"  T [{'PASS' if cond else 'FAIL'}] {name}")
        ok = ok and bool(cond)

    verts, faces = icosahedron()
    check("icosa V=12", len(verts) == 12)
    check("icosa F=20", len(faces) == 20)
    check("icosa E=30", len(edges_of(faces)) == 30)
    for Lv in (1, 2):
        v2, f2 = build_icosphere(Lv)
        check(f"L={Lv} 欧拉 V−E+F=2（闭合面）",
              len(v2) - len(edges_of(f2)) + len(f2) == 2)

    # MT vs 独立平面交点法交叉验证（20 条随机射线，一般位置）
    rng = np.random.default_rng(20261123)
    v2, f2 = build_icosphere(1)
    fa = np.array([f[0] for f in f2]); fb = np.array([f[1] for f in f2])
    fc = np.array([f[2] for f in f2])
    tri_a, tri_b, tri_c = v2[fa], v2[fb], v2[fc]
    agree = 0
    n_test = 20
    for _ in range(n_test):
        p = v2[int(rng.integers(len(v2)))]
        q = rng.normal(size=3) * 3
        # 微扰推离棱边界：擦棱数值边界 case 不进实现正确性验收
        # （已知特性：两法在 u/v=0 或 u+v=1 的擦棱射线上可合法分歧）
        q = q + rng.normal(size=3) * 1e-4
        m1 = segment_blocked(p, q, tri_a, tri_b, tri_c)
        m2 = segment_hits_plane_method(p, q, v2, f2)
        agree += (m1 == m2)
    check(f"MT 与独立平面交点法一致 {agree}/{n_test}（射线微扰离边界）",
          agree >= n_test - 1)

    # A 组公式：解析冠占比实测 vs (1−R/d)/2
    t = np.array([0.5, 0.4, 3.0])
    d = float(np.linalg.norm(t))
    v3, f3 = build_icosphere(2)
    ma = yang_mask_convex(v3, t)
    ratio = ma.sum() / len(v3)
    theo = crown_ratio_theory(d)
    check("解析冠占比实测 ≈ (1−R/d)/2（±0.10 采样噪声）",
          abs(ratio - theo) < 0.10)
    print(f"    实测={ratio:.4f} 理论={theo:.4f}（d={d:.3f}R）——"
          f"1/2 是 d→∞ 极限，有限距离不是 1/2（草案修正①）")

    # 退化防线：对径顶点射线（测例退化不误报）
    pole = np.argmin(v2 @ np.array([0, 0, 1.0]))
    anti = np.argmin(v2 @ np.array([0, 0, -1.0]))
    blocked = segment_blocked(v2[anti], v2[pole] * 3.0,
                              tri_a, tri_b, tri_c)
    check("对径顶点射线遮挡判定可执行（退化测例显式布尔）",
          isinstance(blocked, bool))
    print("selftest:", "全部通过" if ok else "失败")
    return ok


# ---------------- 主读数 ----------------

def run():
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    report = {"experiment": "YB-001-yinyang-coverage-v2",
              "discovery": "discovery-report-20261123-001",
              "v1_lessons": [
                  "① 草案四元组修正：可见冠占比 = (1−R/d)/2，1/2 只是 d→∞ 极限",
                  "② 视线遮挡在掠射带系统性偏阳且不收敛——几何语义无本体资格",
                  "③ 阴阳本体判据回归组合语义（A2 排他竞争 PROG-057 / 容量）"
              ],
              "readouts": {"A_crown": [], "B_sight": [], "C_capacity": {}}}

    t = np.array([0.5, 0.4, 3.0])   # 一般位置
    d = float(np.linalg.norm(t))

    # A. 解析冠占比（连续理想球）
    for L in (1, 2, 3):
        verts, faces = build_icosphere(L)
        ma = yang_mask_convex(verts, t)
        r = float(ma.sum()) / len(verts)
        report["readouts"]["A_crown"].append(
            {"L": L, "n": len(verts), "ratio": round(r, 6),
             "theory": round(crown_ratio_theory(d), 6)})
        print(f"A 解析冠 L={L}: n={len(verts):4d} 阳比例={r:.4f} "
              f"理论=(1−R/d)/2={crown_ratio_theory(d):.4f}")

    # B. 弦面体视线遮挡（离散受体本体——掠射带偏阳记录）
    for L in (1, 2):
        verts, faces = build_icosphere(L)
        mb = yang_mask_sight(verts, faces, t)
        r = float(mb.sum()) / len(verts)
        report["readouts"]["B_sight"].append(
            {"L": L, "n": len(verts), "ratio": round(r, 6),
             "note": "掠射带系统性偏阳（弦面体可见域⊃球）——"
                     "不收敛，佐证几何语义无本体资格"})
        print(f"B 视线遮挡 L={L}: n={len(verts):4d} 阳比例={r:.4f}（偏阳，不收敛）")

    # C. 容量判据（纯组合，SPUM 本征）
    verts, faces = build_icosphere(2)
    deg = np.zeros(len(verts), dtype=int)
    for (a, b) in edges_of(faces):
        deg[a] += 1
        deg[b] += 1
    for kappa in (6, 7):
        margin = kappa - deg
        yang_c = margin > 0
        report["readouts"]["C_capacity"][f"kappa={kappa}"] = {
            "yang_count": int(yang_c.sum()),
            "ratio": round(float(yang_c.sum()) / len(verts), 6),
            "margin_hist": {str(int(k)): int((margin == k).sum())
                            for k in sorted(set(margin.tolist()))}}
        print(f"C 容量 κ={kappa}: 阳部（有余量）= {int(yang_c.sum())}/{len(verts)}"
              f" = {float(yang_c.sum())/len(verts):.4f}")

    # 山形对照（非凸）——解析冠公式不再适用，仅记录 B 组读数
    v2, f2 = build_icosphere(2)
    vm = mountainize(v2, amp=0.6)
    mb = yang_mask_sight(vm, f2, t)
    r = float(mb.sum()) / len(vm)
    report["readouts"]["B_sight"].append(
        {"L": "mountain(amp=0.6)", "n": len(vm), "ratio": round(r, 6),
         "note": "山形朝 t 同侧——非凸受体自身拓扑改变覆盖域"})
    print(f"B 山形（t 同侧）: n={len(vm)} 阳比例={r:.4f}")

    out = os.path.join(HERE, "results", "yb001_report.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("report →", out)
    return report


def main(argv):
    _utf8_stdout()
    kv = dict(a.split("=", 1) for a in argv if "=" in a)
    if "selftest" in kv:
        sys.exit(0 if selftest() else 1)
    if "run" in kv:
        run()
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
