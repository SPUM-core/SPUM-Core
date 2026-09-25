# -*- coding: utf-8 -*-
"""test_l1_viz.py — 第一阶段「离散快照可视化」验收测试。

运行（无需 pytest）:
  python tests/test_l1_viz.py [outdir]
  （outdir 缺省 → 系统临时目录；本机实跑可传入会话中间产物目录）

覆盖：
  ① 拓扑布局器：deg 主轴 / sigma 严格单调 / 确定性 / 禁词（禁忌 1）
  ② 帧快照渲染器：三种子 100 帧，每帧输出可独立检查 SVG（含 Frame # 明示、
    闭合标签、面板读数），manifest.json + viewer.html 齐备
  ③ 帧序列播放器：manifest 复用、帧列表长度、无过渡动画词（禁忌 2）
  ④ 拓扑量面板：δ_κ / Δμ / d_topo / σ 读数（L3 口径），deficit=6V−2E 恒等
  ⑤ 全局：禁忌 8（无几何常数）/ 禁忌 11（无第三方图库）源码扫描
"""

import os
import sys
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # openSPUM/
for _d in (os.path.join(_ROOT, "src"), os.path.join(_ROOT, "src", "l0"),
           os.path.join(_ROOT, "src", "l1")):
    if _d not in sys.path:
        sys.path.insert(0, _d)

from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402
from l1_topology_layout import layout, betweenness, selftest as layout_selftest  # noqa: E402
from l1_topology_panel import frame_metrics, selftest as panel_selftest  # noqa: E402
import l1_projection as L1  # noqa: E402
from l1_snapshot import render_sequence  # noqa: E402
from l1_frame_player import _load_existing, _default_out  # noqa: E402

_SEEDS = ("icosa", "tetra", "patch")
_NEW_FILES = ("l1_topology_layout.py", "l1_topology_panel.py",
              "l1_snapshot.py", "l1_frame_player.py", "l1_viz.py")

# 禁词（拼接规避源码自命中）
_FORCE_WORDS = ("f" + "orce", "rep" + "ulsion", "attr" + "action",
                "ch" + "arge", "gra" + "vity")
_PLAYER_WORDS = ("request" + "Animation" + "Frame", "tween" + "ing",
                 "interp" + "olation", "animat" + "ion")
_GEOM_WORDS = ("math" + ".pi", "3.14159", chr(0x3C0))
_NETWORKX_WORDS = ("import " + "networkx", "networkx" + ".")


def test_layout(seed="icosa"):
    core = L0Core(RotNet(SEEDS[seed]()))
    coords = layout(core.net)
    ids = core.net.ids()
    degs = {v: core.net.deg(v) for v in ids}
    rows = {}
    for v, c in coords.items():
        rows.setdefault(c["depth"], []).append(v)
    # ① 同一行内按坐标 x 升序检查 deg 降序（主轴 = 行内座次）
    for r, vs in rows.items():
        vs = sorted(vs, key=lambda v: coords[v]["x"])
        ds = [degs[v] for v in vs]
        if ds != sorted(ds, reverse=True):
            return False, f"行内 deg 未降序: row={r} {list(zip(vs, ds))}"
    # ② 不同行间 deg 降序
    keys = sorted(rows)
    ds = [max(degs[v] for v in rows[r]) for r in keys]
    if ds != sorted(ds, reverse=True):
        return False, f"行间 deg 未降序: {ds}"
    # ③ sigma 严格随 deg 单调（σ_v=2/deg，L1 sigma_of）
    sd = {d: L1.sigma_of(d) for d in range(2, 9)}
    for d in range(2, 8):
        if not (sd[d + 1] < sd[d]):
            return False, f"sigma 未随 deg 单调: {sd}"
    # ④ betweenness 实现：对任意 v 非负且种子 icosa 对称 ⇒ 全相等
    bv = betweenness(core.net)
    if any(b < 0 for b in bv.values()):
        return False, "betweenness 出现负值"
    if seed == "icosa" and len(set(round(b, 9) for b in bv.values())) != 1:
        return False, "icosa 的 betweenness 应全对称相等"
    # ⑤ 确定性：两次布局逐坐标一致
    coords2 = layout(core.net)
    if {v: (c["x"], c["y"]) for v, c in coords.items()} != \
       {v: (c["x"], c["y"]) for v, c in coords2.items()}:
        return False, "布局不确定"
    return True, "OK"


def test_panel():
    core = L0Core(RotNet(SEEDS["icosa"]()), cap=8)
    prev = None
    for _ in range(4):
        m = frame_metrics(prev, core.net)
        V, E = m["V"], m["E"]
        if abs(m["deficit"] - (6 * V - 2 * E)) > 1e-9:
            return False, f"deficit 恒等破坏: {m}"
        if abs(m["sigma"] - V / E) > 1e-12:
            return False, f"sigma 口径破坏: {m}"
        if m["delta_kappa"] < 0 or m["delta_kappa"] > 1:
            return False, f"delta_kappa 越界: {m['delta_kappa']}"
        if prev is not None:
            if m["dmu"] is None or m["d_topo"] is None:
                return False, "帧间量缺失"
        prev = core.net
        core.frame()
    return True, "OK"


def test_render_seed(seed, nframes=100, cap=12, out_root=None):
    out_dir = os.path.join(out_root, seed)
    res = render_sequence(seed, nframes=nframes, cap=cap, out_dir=out_dir,
                          viewer=True, quiet=True)
    frames = res["frames"]
    n_svg = sum(1 for x in os.listdir(out_dir) if x.endswith(".svg"))
    if len(frames) != nframes + 1 or n_svg != nframes + 1:
        return False, f"帧数不符: frames={len(frames)} svg={n_svg}"
    if not os.path.exists(os.path.join(out_dir, "manifest.json")):
        return False, "缺 manifest.json"
    if not os.path.exists(os.path.join(out_dir, "viewer.html")):
        return False, "缺 viewer.html"
    for fr in frames:
        p = os.path.join(out_dir, fr["file"])
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            return False, f"SVG 缺失或空: {p}"
        with open(p, encoding="utf-8") as f:
            s = f.read()
        if f"Frame #{fr['t']}" not in s:
            return False, f"SVG 未明示帧号: {p}"
        if not s.rstrip().endswith("</svg>"):
            return False, f"SVG 未闭合（不可独立检查）: {p}"
        for key in ("sigma", "delta_kappa", "dmu", "d_topo", "deficit"):
            if key not in s:
                return False, f"SVG 面板缺读数 {key}: {p}"
    # 帧间离散性：d_topo / dmu 为整数或 None（无中间态读数）
    for fr in frames[1:]:
        if fr["d_topo"] is None or fr["dmu"] is None:
            return False, f"t={fr['t']} 帧间量缺失"
    # 播放器复用：manifest 可被 _load_existing 读回
    got = _load_existing(seed, nframes, cap, out_dir)
    if got is None or len(got) != nframes + 1:
        return False, "播放器 manifest 复用失败"
    return True, "OK"


def taboo_scan():
    ok = True
    srcs = {}
    for fn in _NEW_FILES:
        with open(os.path.join(_ROOT, "src", "l1", fn), encoding="utf-8") as f:
            srcs[fn] = f.read()
    layout_src = srcs["l1_topology_layout.py"]
    player_src = "".join(srcs.values())
    ok &= not any(w in layout_src for w in _FORCE_WORDS)
    ok &= not any(w in player_src for w in _PLAYER_WORDS)
    ok &= not any(w in s for s in srcs.values() for w in _GEOM_WORDS)
    ok &= not any(w in s for s in srcs.values() for w in _NETWORKX_WORDS)
    return ok


def main(argv):
    out_root = argv[1] if len(argv) > 1 else tempfile.mkdtemp(prefix="spum_l1_test_")
    print(f"[验收] 第一阶段离散快照可视化 → {out_root}")
    ok = True

    print("--- ① 拓扑布局器 ---")
    for s in _SEEDS:
        flag, msg = test_layout(s)
        ok &= flag
        print(f"  [{'OK' if flag else 'FAIL'}] {s}: {msg}")

    print("--- ④ 拓扑量面板 ---")
    flag, msg = test_panel()
    ok &= flag
    print(f"  [{'OK' if flag else 'FAIL'}] {msg}")

    print("--- 模块 selftest ---")
    ok &= layout_selftest()
    ok &= panel_selftest()

    print("--- ②③ 三种子 100 帧快照 + 播放器 ---")
    for s in _SEEDS:
        flag, msg = test_render_seed(s, nframes=100, cap=8, out_root=out_root)
        ok &= flag
        print(f"  [{'OK' if flag else 'FAIL'}] {s}: {msg}")

    print("--- ⑤ 禁忌代码层扫描 ---")
    ok &= taboo_scan()
    print(f"  [{'OK' if taboo_scan() else 'FAIL'}] 禁忌 1/2/8/11 无命中")

    print("=" * 66)
    print(f"[{'ALL OK' if ok else 'FAILED'}] test_l1_viz")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
