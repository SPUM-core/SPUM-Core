# -*- coding: utf-8 -*-
"""l0_gap.py — 环序缺口诊断：洞 = 环序缺口 = 气的位置。

依据
    docs/潜态池_第二破缺源_架构提案.md §2.4
    —— 洞不是"空间空位"，是环序缺口的拓扑读数：
       对节点 v，环序相邻邻居对 (a, b)（b = succ(v, a)）若 adj(a, b) == False，
       则 (v, a, b) 不构成三角面，而是共同落在一个 k≥4 的洞上。
       "气的位置" = 该缺口；"气的大小" = 洞的长度。

核心关系（恒等式，脚本内自证）
    缺口对数（环序相邻对中 adj==False 的总数）
      == 所有洞的顶点数之和 Σ_{洞} k
    —— 因为一个 k 边形洞在它的 k 个顶点处各贡献一个缺口对。

用法（在 src/l0/ 下）
    python l0_gap.py selftest=1                        # 度量判别力 + 恒等式自证
    python l0_gap.py seed=patch                        # 单帧缺口读数
    python l0_gap.py seed=patch nframes=12             # 逐帧追踪缺口演化
    python l0_gap.py seed=patch nframes=6 verbose=1    # 列出每个缺口的节点/邻居/洞长

注：本脚本是**诊断工具**，只读、无副作用，不注册 L0-Ax 断言，不改任何帧规则。
"""

import sys
from collections import Counter

from combinatorial_proto import RotNet, SEEDS, seed_bipyramid
from l0_core import L0Core


# ============================================================
# 1. 核心：环序缺口
# ============================================================
def ring_gaps(net):
    """返回 {v: [(a, b, hole_size), ...]}，每个元素是一个环序缺口。

    (a, b) 是 v 的环序相邻邻居对（b = succ(v, a)），hole_size 是它们共同
    落进的洞的长度（≥4）。三角面（adj(a,b)==True）不产生缺口。
    """
    gaps = {}
    for v in net.ids():
        r = net.rot[v]
        d = len(r)
        for i in range(d):
            a = r[i]
            b = r[(i + 1) % d]
            if not net.adj(a, b):
                # 缺口对应的面 = 从 (a, v) 出发的面环（a→v→b→…），
                # 因为 dart_next(a,v) = (v, succ(v,a)) = (v, b)。
                hole = len(net.face_of((a, v)))
                gaps.setdefault(v, []).append((a, b, hole))
    return gaps


def gap_summary(net):
    """一致性读数：环序缺口 vs 面洞分布。"""
    faces = net.faces()
    lens = Counter(len(f) for f in faces)
    tri = lens.get(3, 0)
    holes = {k: n for k, n in sorted(lens.items()) if k >= 4}
    n_holes = sum(holes.values())
    hole_vertex_sum = sum(k * n for k, n in holes.items())

    gaps = ring_gaps(net)
    total_gaps = sum(len(g) for g in gaps.values())

    return {
        "V": net.V(), "E": net.E(), "F": len(faces),
        "tri": tri,
        "n_holes": n_holes,
        "hole_dist": holes,
        "hole_vertex_sum": hole_vertex_sum,
        "total_gaps": total_gaps,
        "nodes_with_gap": sum(1 for g in gaps.values() if g),
        "consistent": total_gaps == hole_vertex_sum,
    }


def track_events(prev, cur, t):
    """比较相邻两帧的 gap_summary，返回本帧（t）发生的判据转变事件列表。

    判据（提案 §2.4，两套读数分别追踪）：
      - 洞 = k≥4 面环 = 眼；洞闭合 = 被锥化填满（n_holes → 0）。
      - 气（位置）= 环序缺口；气归零 = 缺口对耗尽（total_gaps → 0），
        即所有环序相邻邻居对都成了三角面，不再暴露洞。
      二者由恒等式「缺口对 == 洞顶点和」绑定，但 n_holes（洞的个数）与
      total_gaps（缺口对的个数）是不同读数，故分别判定、分别报告。
    """
    ev = []
    dh = cur["n_holes"] - prev["n_holes"]
    dg = cur["total_gaps"] - prev["total_gaps"]

    if dh < 0:
        if cur["n_holes"] == 0:
            ev.append(f"洞闭合（被锥化填满）：洞 {prev['n_holes']} → 0")
        else:
            ev.append(f"洞减少：{prev['n_holes']} → {cur['n_holes']}（-{-dh}）")
    elif dh > 0:
        ev.append(f"洞开启：{prev['n_holes']} → {cur['n_holes']}（+{dh}）")

    if dg < 0:
        if cur["total_gaps"] == 0:
            ev.append(f"气归零（缺口对耗尽）：{prev['total_gaps']} → 0")
        else:
            ev.append(f"气减少：{prev['total_gaps']} → {cur['total_gaps']}（-{-dg}）")
    elif dg > 0:
        ev.append(f"气恢复/新增缺口：{prev['total_gaps']} → {cur['total_gaps']}（+{dg}）")

    return ev


# ============================================================
# 2. 打印
# ============================================================
_HDR = (f"{'t':>4} {'V':>5} {'E':>6} {'F':>6} {'三角':>5} {'洞':>4} "
        f"{'缺口对':>6} {'洞顶点':>6} {'有缺口节点':>8}  {'洞大小分布':>14}  一致")


def _fmt_summary(t, s):
    dist = "{" + ",".join(f"{k}:{v}" for k, v in s["hole_dist"].items()) + "}"
    mark = "✓" if s["consistent"] else "✗"
    return (f"{t:4d} {s['V']:5d} {s['E']:6d} {s['F']:6d} {s['tri']:5d} "
            f"{s['n_holes']:4d} {s['total_gaps']:6d} {s['hole_vertex_sum']:6d} "
            f"{s['nodes_with_gap']:8d}  {dist:>14s}  {mark}")


def _print_gaps(net, gaps):
    """节点级：列出每个有缺口的节点及其环序缺口。"""
    rows = [(v, g) for v, g in gaps.items() if g]
    if not rows:
        print("  （无环序缺口：所有相邻邻居对都是三角面，气全满）")
        return
    for v, g in sorted(rows):
        parts = []
        for a, b, hole in g:
            parts.append(f"({a},{b})→洞{hole}")
        print(f"  v{v:3d} deg={net.deg(v):2d} 缺口{len(g)}: " + "  ".join(parts))


# ============================================================
# 3. 自检：度量判别力 + 恒等式自证
# ============================================================
def selftest():
    print("=" * 92)
    print("[l0_gap selftest] 环序缺口度量判别力 + 恒等式自证")
    print(_HDR)
    print("-" * 92)
    ok_all = True

    def chk(name, net, exp_holes=None, exp_gaps=None, exp_nodes=None):
        nonlocal ok_all
        s = gap_summary(net)
        good = s["consistent"]
        if exp_holes is not None and s["n_holes"] != exp_holes:
            good = False
        if exp_gaps is not None and s["total_gaps"] != exp_gaps:
            good = False
        if exp_nodes is not None and s["nodes_with_gap"] != exp_nodes:
            good = False
        ok_all &= good
        print(("  ok  " if good else "  FAIL") + " " + _fmt_summary(0, s)
              + f"   ({name})")

    # 闭合三角剖分：无洞 ⇒ 无缺口
    chk("tetra V=4", RotNet(SEEDS["tetra"]()), 0, 0, 0)
    chk("icosa V=12", RotNet(SEEDS["icosa"]()), 0, 0, 0)
    chk("octa V=6", RotNet(seed_bipyramid(4)), 0, 0, 0)
    chk("bipyramid-5 V=7", RotNet(seed_bipyramid(5)), 0, 0, 0)
    # 开放种子：1 个 12 边形洞 ⇒ 12 个缺口对（洞的 12 个顶点各贡献一个）
    chk("patch-2 V=19", RotNet(SEEDS["patch"]()), 1, 12, 12)
    # 显式验证缺口方向：每个缺口的洞大小应 == 12（若方向反了会得 3）
    pnet = RotNet(SEEDS["patch"]())
    pgaps = ring_gaps(pnet)
    pholes = sorted({h for g in pgaps.values() for (_, _, h) in g})
    patch_dir_ok = (pholes == [12])
    ok_all &= patch_dir_ok
    print(("  ok  " if patch_dir_ok else "  FAIL")
          + f"   patch 缺口洞大小集合 = {pholes}（应为 [12]，方向校正验证）")

    print("-" * 92)
    print("  判据：闭合种子应 洞=0 缺口=0；patch-2 应 洞=1(12边形) 缺口对=12；"
          "恒等式 缺口对==洞顶点 对所有种子成立")
    print("  " + ("PASS" if ok_all else "FAIL"))
    print("=" * 92)
    return ok_all


# ============================================================
# 4. 入口
# ============================================================
def main():
    kv = {}
    for a in sys.argv[1:]:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v

    if kv.get("selftest", "0") == "1":
        selftest()
        return

    seed = kv.get("seed", "patch")
    nframes = int(kv.get("nframes", 0))
    verbose = kv.get("verbose", "0") == "1"
    if seed not in SEEDS:
        raise SystemExit(f"未知种子 {seed}，可选 {sorted(SEEDS)}")

    kw = {"cap": int(kv.get("cap", 64)),
          "dmin": int(kv.get("dmin", 3)),
          "drive": kv.get("drive", "slack"),
          "pairing": kv.get("pairing", "none"),
          "vminus": kv.get("vminus", "dangling"),
          "vplus": kv.get("vplus", "any"),
          "kappa": int(kv.get("kappa", 6))}

    print("=" * 92)
    print(f"[l0_gap 环序缺口诊断] seed={seed} nframes={nframes} "
          f"{' '.join(f'{k}={v}' for k, v in kw.items())}")
    print(_HDR)
    print("-" * 92)

    core = L0Core(RotNet(SEEDS[seed]()), **kw)
    s = gap_summary(core.net)
    print(_fmt_summary(0, s))
    if verbose:
        _print_gaps(core.net, ring_gaps(core.net))

    prev_s = s
    events = []  # [(t, [event_str, ...])]
    for _ in range(nframes):
        core.frame()
        s = gap_summary(core.net)
        print(_fmt_summary(core.t, s))
        if verbose:
            _print_gaps(core.net, ring_gaps(core.net))
        evs = track_events(prev_s, s, core.t)
        if evs:
            events.append((core.t, evs))
        prev_s = s

    print("-" * 92)
    if events:
        print("判据追踪（洞闭合 / 气归零，提案 §2.4）：")
        for t, evs in events:
            for e in evs:
                print(f"  t={t:3d}  {e}")
    else:
        print("判据追踪：nframes 内无转变事件（洞数与缺口对全程不变）。")
    print("说明：缺口对 = 环序相邻邻居对中 adj==False 的总数 = 所有洞顶点数之和；"
          "有缺口节点 = 气未满（环序上暴露洞）的节点。")
    print("=" * 92)


if __name__ == "__main__":
    main()
