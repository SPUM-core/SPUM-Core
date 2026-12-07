#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""orbit3d_sigma_probe.py — σ 口径诊断：G7 / O-SIGMA-DYN 的实测量

【只回答一个问题】
  「σ 向外递增，与母体'高σ=源、向外递减'反向」——这到底是
  （A）符号/口径选错，可以靠"裁定方向"修好；还是
  （B）这个 σ 定义在部分占据的骨架上根本给不出径向梯度，
       无论怎么裁方向都修不好？

【三个口径并列对照（同一 cap，同一骨架，freq=3）】
  cur      : σ = |P_w ∩ occ| / |ε_w ∩ occ|（l07 现行，窗口 hop≤1）
  density  : d = |W(v) ∩ occ| / |W(v)|（窗口被占据比例 = 质量密度读数）
  pruned   : 对 cap 内部施加"净湮灭"（§4.1：闭合子图内禁创生、许湮灭）
             后，再用 cur 口径重算

【判读量】
  · 每个口径的 σ/d 随角距 θ 的剖面（5° 分箱，n≥3 才记）
  · 单调性方向：向外递增 / 平坦 / 向外递减
  · 梯度存在的"壳层厚度"：σ 偏离内部中位值超过 10% 的节点，其 hop 距离分布
  · 湮灭后能否保持 deg≥2 + 连通；湮灭后环还在不在、半径变不变

【运行】
  python orbit3d_sigma_probe.py selftest=1
  python orbit3d_sigma_probe.py profile=1        # 三口径角剖面
  python orbit3d_sigma_probe.py shell=1          # 梯度壳层厚度 vs 窗口半径
  python orbit3d_sigma_probe.py prune=1          # 净湮灭后的剖面 + 重走环
  python orbit3d_sigma_probe.py all=1            # 全跑
"""

import sys
import math
from fractions import Fraction
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, ".")
from orbit3d_l07 import (sphere_skeleton, sigma_of, window, occ_cap, pick_start,
                         walk, dir_offset, _norm, AXIS_MAIN, R_WINDOW, TOL, MIN_EDGES)

AX = _norm(AXIS_MAIN)


# ==================== 基础读数 ====================

def ang_of(verts, v, axis=AX):
    c = sum(verts[v][k] * axis[k] for k in range(3))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def hop_dist(adj, src, maxh=6):
    """从 src 出发的 hop 距离表（只用于诊断）。"""
    d = {src: 0}
    frontier = [src]
    for h in range(1, maxh + 1):
        nxt = []
        for u in frontier:
            for x in adj[u]:
                if x not in d:
                    d[x] = h
                    nxt.append(x)
        frontier = nxt
        if not frontier:
            break
    return d


def density_field(adj, occ, R=R_WINDOW):
    """d(v) = 窗口内被占据节点比例。质量密度读数，不做边计数。"""
    out = {}
    for v in adj:
        w = window(adj, v, R)
        out[v] = Fraction(sum(1 for u in w if u in occ), len(w))
    return out


def dist_to_set(adj, seeds, maxh=6):
    """每个节点到给定集合的最短 hop 距离（集合内为 0）。"""
    d = {s: 0 for s in seeds}
    frontier = list(seeds)
    for h in range(1, maxh + 1):
        nxt = []
        for u in frontier:
            for x in adj[u]:
                if x not in d:
                    d[x] = h
                    nxt.append(x)
        frontier = nxt
        if not frontier:
            break
    return d


def profile(field, verts, step=5, minn=3, maxdeg=90):
    """按角距分箱的读数剖面。返回 [(θ_bin, n, 中位值)]。"""
    bins = defaultdict(list)
    for v, x in field.items():
        if x is None:
            continue
        a = ang_of(verts, v)
        if a > maxdeg:
            continue
        bins[int(a // step) * step].append(x)
    rows = []
    for k in sorted(bins):
        vals = sorted(bins[k])
        if len(vals) < minn:
            continue
        rows.append((k, len(vals), vals[len(vals) // 2]))
    return rows


def monotone(rows, rel=0.02):
    """剖面单调性方向。用相邻有效箱的中位值比较，累计升/降计数。"""
    up = dn = 0
    for i in range(1, len(rows)):
        a, b = rows[i - 1][2], rows[i][2]
        if a == 0:
            continue
        if b > a * (1 + rel):
            up += 1
        elif b < a * (1 - rel):
            dn += 1
    if up and not dn:
        return "向外递增", up, dn
    if dn and not up:
        return "向外递减", up, dn
    if not up and not dn:
        return "平坦", up, dn
    return "非单调", up, dn


# ==================== 净湮灭（闭合子图内许湮灭、禁创生） ====================

def prune_interior(adj, occ, target=2):
    """对占据集内部施加净边删除：反复删"两端度最高的边"，直到无可删。

    硬约束：删后两端 deg≥2（悬挂边禁令 §3.4）、cap 子图保持连通。
    纯确定性（度最高优先，同度取顶点序小），不调参。
    """
    cur = {u: set(x for x in adj[u] if x in occ) for u in occ}

    def deg(u):
        return len(cur[u])

    def connected():
        if not occ:
            return True
        s = min(occ)
        seen = {s}
        fr = [s]
        while fr:
            nx = []
            for u in fr:
                for x in cur[u]:
                    if x not in seen:
                        seen.add(x)
                        nx.append(x)
            fr = nx
        return len(seen) == len(occ)

    removed = []
    guard = 0
    while guard < 5000:
        guard += 1
        cand = sorted((u for u in occ if deg(u) > target), key=lambda u: (-deg(u), u))
        if not cand:
            break
        u = cand[0]
        nbrs = sorted(cur[u], key=lambda x: (-deg(x), x))
        done = False
        for x in nbrs:
            if deg(x) - 1 < 2 or deg(u) - 1 < 2:
                continue
            cur[u].discard(x)
            cur[x].discard(u)
            if connected():
                removed.append((u, x))
                done = True
                break
            cur[u].add(x)
            cur[x].add(u)
        if not done:
            # 该节点无法再降度：把它标为"已到底"
            cur[u] = cur[u]  # no-op
            target_u_block(u)
            if all(deg(v) <= target or v in _BLOCKED for v in occ):
                break
    return cur, removed


_BLOCKED = set()


def target_u_block(u):
    _BLOCKED.add(u)


def adj_from_cur(adj, cur):
    """把剪过的内部邻接并回全局邻接表（cap 外不变）。"""
    new = {u: list(adj[u]) for u in adj}
    for u in cur:
        new[u] = [x for x in adj[u] if (x not in cur) or (x in cur[u])]
    return new


# ==================== 自检 ====================

def selftest():
    global _BLOCKED
    ok = []
    verts, faces, adj, fbase = sphere_skeleton()
    half = 55.0
    occ = occ_cap(verts, AXIS_MAIN, half)
    sig = {v: sigma_of(adj, occ, v, R_WINDOW) for v in adj}

    # 1) 内部节点 σ 完全一致（说明 cur 口径在均匀区是常数，不读密度）
    inter = [v for v in occ if all(x in occ for x in adj[v])]
    vals = {sig[v] for v in inter if sig[v] is not None}
    ok.append(("内部节点 σ 是否恒定", "是（%s），σ 不读密度" % (sorted(vals) or "空")
               if len(vals) <= 1 else "否：%s" % sorted(vals)))

    # 2) 高于内部值的节点全部落在"占据集边界壳"（距内部集合 1 hop）
    base = sorted(vals)[0] if vals else None
    if base is not None:
        ds = dist_to_set(adj, inter)
        hi = [v for v in occ if sig[v] is not None and sig[v] > base * Fraction(11, 10)]
        far = [v for v in hi if ds.get(v, 99) > 1]
        ok.append(("梯度是否只在边界 1 壳内", "是（%d 个高值节点全部距内部=1 hop）" % len(hi)
                   if not far else "否：%d/%d 个高值节点距内部 >1 hop" % (len(far), len(hi))))
    else:
        ok.append(("梯度是否只在边界 1 壳内", "无内部样本"))

    # 3) density 口径在内部=1，向外递减
    dfield = density_field(adj, occ)
    rows = profile(dfield, verts)
    ok.append(("density 口径单调性", monotone(rows)[0]))

    # 4) 湮灭保持连通 + deg≥2
    _BLOCKED = set()
    cur, removed = prune_interior(adj, occ, target=2)
    mind = min(len(cur[u]) for u in cur)
    ok.append(("湮灭后 min deg", "%d（悬挂边禁令 %s）" % (mind, "满足" if mind >= 2 else "违反")))
    ok.append(("湮灭删边数", "%d / 内部边 %d" % (len(removed), sum(len(cur[u]) for u in cur) // 2 + len(removed))))

    # 5) 湮灭后 cur 口径重建的剖面方向
    padj = adj_from_cur(adj, cur)
    psig = {v: sigma_of(padj, occ, v, R_WINDOW) for v in adj}
    prows = profile(psig, verts)
    ok.append(("湮灭后 cur 口径单调性", monotone(prows)[0]))

    # 6) 判据：换口径会改变方向 ⇒ 方向由口径决定，"裁方向"无效
    dirs = [monotone(rows)[0], monotone(prows)[0]]
    ok.append(("口径是否改变方向", "是：density=%s / pruned-σ=%s" % (dirs[0], dirs[1])
               if dirs[0] != dirs[1] else "否：两种口径方向一致（%s，说明方向不依赖口径）" % dirs[0]))

    print("=== orbit3d_sigma_probe 自检 ===")
    for i, (k, v) in enumerate(ok, 1):
        print("  %d. %-26s : %s" % (i, k, v))
    print("  自检 %d 项完成" % len(ok))
    return ok


# ==================== 三口径剖面 ====================

def show_profile():
    verts, faces, adj, fbase = sphere_skeleton()
    for half in (40.0, 55.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        print("\n### cap 半角 %.0f°，占据 %d 节点" % (half, len(occ)))
        cur = {v: sigma_of(adj, occ, v, R_WINDOW) for v in adj}
        den = density_field(adj, occ)
        for name, f in (("cur  σ=|P∩occ|/|ε∩occ|", cur), ("density d=占据比例", den)):
            rows = profile(f, verts)
            d, up, dn = monotone(rows)
            print("  [%s] 方向=%s 升%d/降%d" % (name, d, up, dn))
            print("    " + "  ".join("%d°:%.3f(n%d)" % (t, float(x), n) for t, n, x in rows[:10]))


# ==================== 梯度壳层厚度 ====================

def show_shell():
    verts, faces, adj, fbase = sphere_skeleton()
    print("\n### 梯度壳层：σ 偏离内部值 >10% 的节点，到内部集合的 hop 距离")
    for half in (40.0, 55.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        sig = {v: sigma_of(adj, occ, v, R_WINDOW) for v in adj}
        inter = [v for v in occ if all(x in occ for x in adj[v])]
        if not inter:
            print("  半角 %.0f°：无全占据内部节点（占据集太薄）" % half)
            continue
        base = min(sig[v] for v in inter if sig[v] is not None)
        dist = dist_to_set(adj, inter, maxh=4)
        hi = [v for v in occ if sig[v] is not None and sig[v] > base * Fraction(11, 10)]
        c = Counter(dist.get(v, ">3") for v in hi)
        print("  半角 %.0f°：内部 σ=%.4f，高值节点 %d 个，距内部 %s"
              % (half, float(base), len(hi), dict(sorted(c.items(), key=lambda kv: str(kv[0])))))


# ==================== 净湮灭后的剖面与环 ====================

def show_prune():
    global _BLOCKED
    verts, faces, adj, fbase = sphere_skeleton()
    print("\n### 净湮灭：cap 内部逐级降度，看 σ 剖面方向与环是否存续")
    for half in (40.0, 55.0, 80.0):
        occ = occ_cap(verts, AXIS_MAIN, half)
        print("\n  半角 %.0f°，占据 %d" % (half, len(occ)))
        for target in (3, 2):
            _BLOCKED = set()
            cur, removed = prune_interior(adj, occ, target=target)
            if not cur:
                continue
            padj = adj_from_cur(adj, cur)
            psig = {v: sigma_of(padj, occ, v, R_WINDOW) for v in adj}
            rows = profile(psig, verts)
            d = monotone(rows)[0] if rows else "无有效箱"
            mind = min(len(cur[u]) for u in cur) if cur else 0
            # 重走
            start, off = pick_start(verts, psig, dir_offset(AXIS_MAIN, 60.0))
            w = walk(padj, psig, start, True, tol=TOL)
            rad = None
            if w["closed"]:
                a = [ang_of(verts, v) for v in w["path"]]
                rad = sum(a) / len(a)
            print("    target deg=%d：删边 %d，min deg=%d，σ 方向=%s，闭环=%s，环长=%s，环角半径=%s"
                  % (target, len(removed), mind, d, "是" if w["closed"] else "否",
                     w["period"], ("%.2f°" % rad) if rad is not None else "—"))
            print("      剖面：" + "  ".join("%d°:%.3f" % (t, float(x)) for t, n, x in rows[:8]))


def main(argv):
    mode = argv[1].split("=")[0] if len(argv) > 1 else "all"
    if mode in ("selftest",):
        selftest()
    elif mode == "profile":
        show_profile()
    elif mode == "shell":
        show_shell()
    elif mode == "prune":
        show_prune()
    else:
        selftest()
        show_profile()
        show_shell()
        show_prune()


if __name__ == "__main__":
    main(sys.argv)
