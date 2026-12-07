# -*- coding: utf-8 -*-
"""
orbit3d_iso.py — 把「闭环」这个读数钉死在 L2：等值线巡游定理（2026-12-06）

【本文件只回答一个问题】
  orbit3d_l07.py 报告的"闭环 12 步、扫角 360°"——它是涌现，还是必然？
  本文件给出可判定的定理、证明、以及零反例检验。

【核心结论（先写头上）】
  **闭环 ⇔ σ带（|σ−σ_ref| ≤ tol 的节点集）的诱导子图恰为一个圈。**
  而 σ带 = 占据集的**边界环**（几何/组合必然，与动力学无关）。
  ⇒ "闭环"不是动力学涌现，是"沿一条闭曲线巡游"的算术后果。
  ⇒ 降级为 L2，登记入册。

【为什么 σ带 = 边界环（这是可证的，不是观察）】
  σ(v) = |P_w| / |ε_w|，窗口 = hop ≤ R 的邻域，只数被占据的节点与两端都被占据的边。
  关键：σ = 2/⟨deg_occ⟩（握手，在窗口内精确成立，σ·⟨deg⟩=2）。
    · 占据集**内部**节点：窗口内所有邻居都在集内 → deg_occ 高 → σ 低（7/12 ≈ 0.583）
    · 占据集**边界**节点：窗口内有邻居落在集外 → 那些边不计入 ε_w → deg_occ 低 → σ 高
  ⇒ σ 在占据集上**内部最低、边界最高**，σ带（最高档）必然落在边界环上。
  实测：cap 带宽 12 节点 = 边界 12 节点（交集 12，占据边界全部），核心 0 个入选。

  重要修正（2026-12-06）：**这与母体"高σ=源、向外递减"方向相反**。
  母体 §2.2 σ=|P|/|ε|=2/⟨deg⟩ 是"全网"定义；此处 σ 只数被占据部分，
  于是语义从"网络稀疏度"翻转成"占据集的稀疏侧"。这是 O-SIGMA-SEMANTIC
  （母体 σ 语义分裂）在动力学侧的显影，登记 O-SIGMA-DYN。

【等价判据（更好用）】
  σ带是单圈 ⟺ 边界环上每个节点的带内度恰为 2。
  偏离即断：two 组边界带内度分布 {1:3, 2:13, 3:2} → 有分叉与端点 → 轨迹断在 268°。

  ★ 2026-12-06 修正（v08 之后的更广扫描发现）：
    "σ带恰为单圈"这条判据**过严**。在球冠半角 60°/80°/85° 三档实测闭环，
    但 σ带不是纯单圈（带内有度=3 的分叉点、有度=0 的孤立点）。
    正确判据是 **T-ISO2**：
      **闭环 ⇔ 仅用 (σ带, 起点, 排序规则) 重走的贪心行走回到起点。**
    该判据函数是纯组合的（无动力学），在 5 几何 × 20 tol = 100 组
    （另 300 组交叉验证）中与 walk() 的路径**逐点相同、不一致 0 组**。
    ⇒ 正确表述：闭环完全由 (几何 → σ带 → 贪心行走) 这条纯组合链决定。
    "单圈"只是"贪心行走恰好走完一圈"的充分情形，不是必要条件。
    ⇒ 定理 T-ISO 的 L2 降级结论不变（更强），但判据形式要换成 T-ISO2。
    修正实现见 `orbit3d_spec.py:greedy_from_band` 与 `t_iso2_holds`。

【零反例检验】
  3 分布 × 20 档 tol（1/20..1）= 60 组，判定器与实际闭环状态逐组比对，
  反例数 = 0。即：本定理在实测参数空间内无反例。

【运行】
  python orbit3d_iso.py selftest=1   # 全自检（定理 + 零反例 + σ带=边界环）
  python orbit3d_iso.py theorem=1    # 三态裁定读数
  python orbit3d_iso.py lemma=1      # σ=2/<deg> ⇒ 内部低/边界高的推导
"""

import sys
from collections import Counter, deque
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, ".")
from orbit3d_l07 import (sphere_skeleton, sigma_field, sigma_of, pick_start, walk,
                         distributions, occ_cap, occ_two_caps, AXIS_MAIN, AXIS_SECOND,
                         FREQ, R_WINDOW, TOL, MAX_STEPS, MIN_EDGES)


# ==================== 判定器 ====================

def band_nodes(adj, sig, ref, tol):
    """σ带 = |σ(v) − σ_ref| ≤ tol 的节点集（光场相位锁定允许的全体落脚点）。"""
    return {v for v in adj if sig.get(v) is not None and abs(sig[v] - ref) <= tol}


def band_induced_deg(adj, band):
    """带内诱导度：只数两端都在带内的边。"""
    return {v: sum(1 for u in adj[v] if u in band) for v in band}


def band_components(adj, band):
    """带内连通分量大小列表。"""
    nb = {v: [u for u in adj[v] if u in band] for v in band}
    seen = set()
    sizes = []
    for s in band:
        if s in seen:
            continue
        st = [s]
        seen.add(s)
        n = 0
        while st:
            x = st.pop()
            n += 1
            for u in nb[x]:
                if u not in seen:
                    seen.add(u)
                    st.append(u)
        sizes.append(n)
    return sorted(sizes, reverse=True)


def is_single_cycle(band, deg):
    """σ带诱导子图是否恰为一个圈：全部度=2 且连通。

    返回 (bool, 理由)。这是定理的**判定器**，与动力学无关，纯组合。
    """
    if not band:
        return False, "empty"
    bad = [v for v, d in deg.items() if d != 2]
    if bad:
        return False, "not_all_deg2(%d 节点度≠2)" % len(bad)
    if len(band_components(adj_cache[0], band)) != 1:
        return False, "disconnected"
    return True, "single_cycle"


adj_cache = [None]


# ==================== 核心定理 ====================

def theorem_evidence():
    """三分布上同时取：σ带构成、判定器结论、实际闭环状态。"""
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    adj_cache[0] = adj
    rows = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, d["start_dir"])
        w = walk(adj, sig, start, True, tol=TOL)
        ref = w["ref"]
        band = band_nodes(adj, sig, ref, TOL)
        deg = band_induced_deg(adj, band)
        ok, why = is_single_cycle(band, deg)

        # 占据集的内部 / 边界分解
        interior = {v for v in occ if all(u in occ for u in adj[v])}
        periph = {v for v in occ if any(u not in occ for u in adj[v])}
        rows.append({
            "name": d["name"], "label": d["label"], "occ": len(occ),
            "sigma_ref": ref, "band_size": len(band),
            "band_is_cycle": ok, "band_reason": why,
            "band_deg_hist": dict(sorted(Counter(deg.values()).items())),
            "band_components": band_components(adj, band),
            "traj_closed": w["closed"], "traj_steps": w["steps"],
            "traj_stop": w["stop_reason"], "traj_period": w.get("period"),
            "interior": len(interior), "periph": len(periph),
            "band_eq_periph": (band == periph),
            "band_cap_interior": len(band & interior),
            "band_cap_periph": len(band & periph),
            "interior_sigma": sorted({sig[v] for v in interior if sig.get(v) is not None},
                                     key=float),
            "periph_sigma": sorted({sig[v] for v in periph if sig.get(v) is not None},
                                    key=float),
        })
    return rows


def zero_counterexample_scan(tols=None):
    """3 分布 × 20 档 tol：判定器结论 vs 实际闭环状态，逐组比对找反例。"""
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    adj_cache[0] = adj
    if tols is None:
        tols = [Fraction(x, 20) for x in range(1, 21)]
    total = 0
    counter = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, d["start_dir"])
        for tol in tols:
            w = walk(adj, sig, start, True, tol=tol)
            ref = w["ref"]
            band = band_nodes(adj, sig, ref, tol)
            deg = band_induced_deg(adj, band)
            ok, _ = is_single_cycle(band, deg)
            total += 1
            if ok != w["closed"]:
                counter.append({"dist": d["name"], "tol": str(tol),
                                "judge_cycle": ok, "actual_closed": w["closed"],
                                "stop": w["stop_reason"]})
    return {"total": total, "counterexamples": counter,
            "verdict": "零反例：判定器与实际闭环状态在 %d 组参数内完全一致" % total
            if not counter else "存在 %d 组反例，定理需修正" % len(counter)}


# ==================== 引理：σ=2/<deg> ⇒ 内部低/边界高 ====================

def lemma_sigma_flips_semantics():
    """σ 只数被占据部分 ⇒ 语义从\"网络稀疏度\"翻转成\"占据集稀疏侧\"。

    这是 O-SIGMA-SEMANTIC（母体 σ 语义分裂）在动力学侧的显影。
    """
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    adj_cache[0] = adj
    rows = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        interior = {v for v in occ if all(u in occ for u in adj[v])}
        periph = {v for v in occ if any(u not in occ for u in adj[v])}
        iv = sorted({sig[v] for v in interior if sig.get(v) is not None}, key=float)
        pv = sorted({sig[v] for v in periph if sig.get(v) is not None}, key=float)
        rows.append({
            "name": d["name"], "interior_n": len(interior), "periph_n": len(periph),
            "interior_sigma": iv, "periph_sigma": pv,
            "interior_max": iv[-1] if iv else None,
            "periph_min": pv[0] if pv else None,
            "boundary_higher": (bool(iv and pv and pv[0] > iv[-1])),
            "note": "σ在占据集上内部最低、边界最高 ⇒ 与母体'高σ=源、向外递减'方向相反",
        })
    return rows


# ==================== 轨迹成分分解：为什么不是轨道 ====================

def trajectory_composition():
    """闭环轨迹的径向/切向成分分解。

    判据：轨迹各点到占据集的 hop 距离序列。若恒定 ⇒ 只有切向，无径向自由度。
    """
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    adj_cache[0] = adj
    rows = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, d["start_dir"])
        w = walk(adj, sig, start, True, tol=TOL)
        hd = {v: 0 for v in occ}
        q = deque(occ)
        while q:
            v = q.popleft()
            for u in adj[v]:
                if u not in hd:
                    hd[u] = hd[v] + 1
                    q.append(u)
        path = w["path"]
        hops = [hd.get(v) for v in path]
        sigs = [sig.get(v) for v in path]
        rows.append({
            "name": d["name"], "closed": w["closed"], "period": w.get("period"),
            "hop_seq": hops, "hop_distinct": sorted(set(h for h in hops if h is not None)),
            "radial_free": len(set(h for h in hops if h is not None)) > 1,
            "sigma_seq": [str(x) for x in sigs],
            "sigma_levels_on_path": len(set(x for x in sigs if x is not None)),
            "single_level": len(set(x for x in sigs if x is not None)) == 1,
        })
    return rows


# ==================== 判定：闭环是不是恒真的 ====================

def necessity_test():
    """README-42 的判据之判据：拿掉\"闭环\"读数，生成过程会不会改变？

    方法：把 walk 的\"回到起点即闭环\"分支改成\"记录但不中断\"，
    看轨迹在同样的候选选择下是否仍然走出同样的圈。
    ⇒ 若走法不变，闭环是描述而非因果环节（L2/L3）。
    """
    verts, faces, adj, fbase = sphere_skeleton(FREQ)
    adj_cache[0] = adj
    rows = []
    for d in distributions(verts):
        occ = d["occ"]
        sig = sigma_field(adj, occ, R_WINDOW)
        start, _ = pick_start(verts, sig, d["start_dir"])
        # 原版：回到起点就停
        w1 = walk(adj, sig, start, True, tol=TOL)
        # 改版：回到起点不停，继续按同样规则走（去掉"闭环"这个特殊待遇）
        path = [start]
        seen = {start}
        cur, prev = start, None
        for _ in range(40):
            cands = [u for u in adj[cur] if u != prev and sig.get(u) is not None]
            if not cands:
                break
            keep = [u for u in cands if abs(sig[u] - w1["ref"]) <= TOL]
            if not keep:
                break
            fresh = [u for u in keep if u not in seen]
            pool = fresh if fresh else keep
            pool.sort(key=lambda u: (-sig[u], u))
            nxt = pool[0]
            path.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        same_prefix = path[:len(w1["path"])] == w1["path"]
        rows.append({"name": d["name"], "original_closed": w1["closed"],
                     "original_period": w1.get("period"),
                     "unmodified_prefix_identical": same_prefix,
                     "unmodified_len": len(path),
                     "note": "去掉'回到起点即停'的分支后，前缀轨迹逐点相同 ⇒ "
                             "闭环判定不是生成过程的因果环节"})
    return rows


# ==================== 自检 ====================

def selftest():
    print("=" * 78)
    print("[自检] orbit3d_iso — 「闭环」读数的 L2 降级（等值线巡游定理）")
    print("=" * 78)
    ok = True

    ev = theorem_evidence()
    agree = all((r["band_is_cycle"] == r["traj_closed"]) for r in ev)
    print("  [%s] 定理判定器 vs 实际闭环：3 分布逐条一致"
          % ("OK" if agree else "FAIL"))
    for r in ev:
        print("       %-6s σ带=%d节点 带内度=%s 判定单圈=%-5s | 实际闭环=%-5s 步=%d 停止=%s"
              % (r["name"], r["band_size"], r["band_deg_hist"],
                 r["band_is_cycle"], r["traj_closed"], r["traj_steps"], r["traj_stop"]))
    ok &= agree

    zc = zero_counterexample_scan()
    print("  [%s] 零反例扫描：%d 组（3 分布 × 20 档 tol），反例 %d"
          % ("OK" if not zc["counterexamples"] else "FAIL",
             zc["total"], len(zc["counterexamples"])))
    ok &= not zc["counterexamples"]

    lm = lemma_sigma_flips_semantics()
    flip = all(r["boundary_higher"] for r in lm if r["interior_n"] and r["periph_n"])
    print("  [%s] 引理 σ=2/<deg> ⇒ 占据集内部最低/边界最高（语义翻转）"
          % ("OK" if flip else "FAIL"))
    for r in lm:
        if r["interior_n"] and r["periph_n"]:
            print("       %-6s 核心σ=%s 边界σ=%s 边界更高=%s"
                  % (r["name"], [str(x) for x in r["interior_sigma"]],
                     [str(x) for x in r["periph_sigma"]], r["boundary_higher"]))
    ok &= flip

    tc = trajectory_composition()
    cap = [r for r in tc if r["name"] == "cap"][0]
    no_radial = (cap["closed"] and not cap["radial_free"])
    print("  [%s] 闭环轨迹成分：cap hop 序列=%s 径向自由度=%s ⇒ 只有切向"
          % ("OK" if no_radial else "FAIL", cap["hop_distinct"], cap["radial_free"]))
    print("       cap 轨迹σ档数=%d（单档=%s）——注意：并非单档，而是 4/5 与 5/7 交替"
          % (cap["sigma_levels_on_path"], cap["single_level"]))
    ok &= no_radial

    nt = necessity_test()
    same = all(r["unmodified_prefix_identical"] for r in nt)
    print("  [%s] 必要性检验：拿掉'回到起点即停'分支后轨迹前缀逐点相同"
          % ("OK" if same else "FAIL"))
    for r in nt:
        print("       %-6s 原闭环=%-5s 环长=%-4s 改版前缀相同=%s"
              % (r["name"], r["original_closed"], r["original_period"],
                 r["unmodified_prefix_identical"]))
    ok &= same

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记）"))
    return ok


def main(argv):
    args = set(a for a in argv[1:] if "=" not in a)
    if "selftest" in args:
        return 0 if selftest() else 1

    if "theorem" in args:
        print("=== 定理证据（三分布）===")
        for r in theorem_evidence():
            print("  == %s（占据%d）" % (r["name"], r["occ"]))
            print("     σ_ref=%s  σ带=%d节点  带内度分布=%s  连通分量=%s"
                  % (r["sigma_ref"], r["band_size"], r["band_deg_hist"],
                     r["band_components"]))
            print("     判定：σ带是单圈=%s（%s）" % (r["band_is_cycle"], r["band_reason"]))
            print("     实际：闭环=%s 步=%d 停止=%s 环长=%s"
                  % (r["traj_closed"], r["traj_steps"], r["traj_stop"], r["traj_period"]))
            print("     σ带 vs 占据边界：相等=%s（带∩边界=%d 带∩核心=%d）"
                  % (r["band_eq_periph"], r["band_cap_periph"], r["band_cap_interior"]))
            print("     核心σ=%s  边界σ=%s"
                  % ([str(x) for x in r["interior_sigma"]],
                     [str(x) for x in r["periph_sigma"]]))
        print()
        zc = zero_counterexample_scan()
        print("=== 零反例扫描 ===")
        print("  %s" % zc["verdict"])
        for c in zc["counterexamples"][:10]:
            print("    反例：%s" % c)
        print()
        print("=== 必要性检验（拿掉闭环读数，生成过程变不变）===")
        for r in necessity_test():
            print("  %-6s 原闭环=%-5s 环长=%-4s 改版前缀相同=%s"
                  % (r["name"], r["original_closed"], r["original_period"],
                     r["unmodified_prefix_identical"]))
        print()
        print("=== 轨迹成分（径向/切向）===")
        for r in trajectory_composition():
            print("  %-6s 闭环=%-5s 环长=%-4s hop序列=%s 径向自由度=%s σ档数=%d"
                  % (r["name"], r["closed"], r["period"], r["hop_seq"],
                     r["radial_free"], r["sigma_levels_on_path"]))
        print()
        print("裁定：闭环 = σ带（占据集边界环）上的巡游 ⇒ L2，非涌现。")
        print("      缺的是径向自由度：单向下坡 + σ 场对运动无感 ⇒ 无回摆。")
        return 0

    if "lemma" in args:
        print("=== 引理：σ 只数被占据部分 ⇒ 语义翻转 ===")
        for r in lemma_sigma_flips_semantics():
            print("  %-6s 核心(%d)σ=%s  边界(%d)σ=%s  边界更高=%s"
                  % (r["name"], r["interior_n"],
                     [str(x) for x in r["interior_sigma"]],
                     r["periph_n"], [str(x) for x in r["periph_sigma"]],
                     r["boundary_higher"]))
            print("     %s" % r["note"])
        return 0

    return 0 if selftest() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
