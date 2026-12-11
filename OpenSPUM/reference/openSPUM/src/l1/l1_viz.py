# -*- coding: utf-8 -*-
"""l1_viz.py — 第一阶段「离散快照可视化」一键入口。

用法:
  python l1_viz.py seed=icosa nframes=100 cap=8
      → 渲染 101 张 SVG（t=0..100）到 docs/figures/phase1_icosa/，
        并生成 manifest.json 与 viewer.html
  python l1_viz.py seed=patch nframes=100 cap=8 out=D:\\frames
      → 指定输出目录
  python l1_viz.py selftest=1
      → 全量自检：四模块 selftest + 禁忌 1/2/8/10/11/12 源码扫描
        + 三种子 100 帧冒烟渲染（输出到系统临时目录，路径打印）
  python l1_viz.py seed=icosa nframes=100 cap=8 play=1
      → 渲染后进入交互播放器（离散帧切换）

约束（OpenSPUM 开发计划书 · 12 条禁忌）：
  禁忌 1  ：布局坐标由 deg/betweenness/sigma 直接计算，无物理模拟排布
  禁忌 2  ：离散快照 + 帧编号切换，无过渡动画
  禁忌 8  ：面板读数与验收不含任何几何常数
  禁忌 10 ：基于 l0_core.L0Core / combinatorial_proto.RotNet 扩展
  禁忌 11 ：不引入第三方图库
  禁忌 12 ：机制表述用「事件 / 更新 / 删除 / 创生 / 湮灭」
"""

import os
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
_OPENSPUM = os.path.dirname(_SRC)
for _d in ("l0", "l1"):
    _p = os.path.join(_SRC, _d)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402
from l1_topology_layout import selftest as layout_selftest  # noqa: E402
from l1_topology_panel import selftest as panel_selftest  # noqa: E402
from l1_snapshot import render_sequence  # noqa: E402
from l1_frame_player import play_interactive  # noqa: E402

_SEEDS = ("icosa", "tetra", "patch")
_NEW_FILES = ("l1_topology_layout.py", "l1_topology_panel.py",
              "l1_snapshot.py", "l1_frame_player.py", "l1_viz.py")

# 禁忌扫描词（拼接规避源码自命中；完整词绝不出现在本文件）
_TABOO_LAYOUT = ("f" + "orce", "rep" + "ulsion", "attr" + "action",
                 "ch" + "arge", "gra" + "vity")
_TABOO_PLAYER = ("request" + "Animation" + "Frame",
                 "tween" + "ing", "interp" + "olation", "animat" + "ion")
_TABOO_GEOM = ("math" + ".pi", "3.14" + "159", chr(0x3C0))      # 圆周率字面
_TABOO_NETWORKX = ("import " + "networkx", "networkx" + ".")
_TABOO_DRIVE_ZH = ("驱" + "动力", "引" + "力", "排" + "斥力", "吸" + "引" + "力", "物" + "理力")


def _read_files():
    """读取 5 个新模块源码（绝对路径 → 文本）。"""
    out = {}
    for fn in _NEW_FILES:
        p = os.path.join(_HERE, fn)
        with open(p, encoding="utf-8") as f:
            out[fn] = f.read()
    return out


def taboo_scan():
    """禁忌 1/2/8/11/12 的代码层自检（CI 协议）。返回 True=通过。"""
    ok = True
    srcs = _read_files()
    layout_src = srcs["l1_topology_layout.py"]
    player_src = srcs["l1_frame_player.py"] + srcs["l1_snapshot.py"] \
        + srcs["l1_viz.py"] + srcs["l1_topology_panel.py"]
    hits_l = [w for w in _TABOO_LAYOUT if w in layout_src]
    hits_p = [w for w in _TABOO_PLAYER if w in player_src]
    hits_g = []
    for w in _TABOO_GEOM:
        for fn, s in srcs.items():
            if w in s:
                hits_g.append((fn, w))
    hits_n = [w for w in _TABOO_NETWORKX
              if any(w in s for s in srcs.values())]
    hits_d = [w for w in _TABOO_DRIVE_ZH
              if any(w in s for s in srcs.values())]
    ok &= not (hits_l or hits_p or hits_g or hits_n or hits_d)
    print("  [禁忌1 布局] 命中:", hits_l or "无")
    print("  [禁忌2 播放] 命中:", hits_p or "无")
    print("  [禁忌8 几何] 命中:", hits_g or "无")
    print("  [禁忌11 图库] 命中:", hits_n or "无")
    print("  [禁忌12 表述] 命中:", hits_d or "无")
    return ok


def smoke_seeds(nframes=100, cap=8, out_root=None):
    """三种子各 nframes 帧冒烟渲染到临时目录；返回 True=通过。"""
    if out_root is None:
        out_root = tempfile.mkdtemp(prefix="spum_l1_selftest_")
    print(f"  冒烟输出目录: {out_root}")
    ok = True
    for name in _SEEDS:
        out_dir = os.path.join(out_root, name)
        res = render_sequence(name, nframes=nframes, cap=cap, out_dir=out_dir,
                              viewer=True, quiet=True)
        n_svg = sum(1 for x in os.listdir(out_dir) if x.endswith(".svg"))
        frames = res["frames"]
        t_ok = (len(frames) == nframes + 1 and n_svg == nframes + 1)
        closed = all(os.path.getsize(os.path.join(out_dir, fr["file"])) > 0
                     for fr in frames)
        ok &= t_ok and closed
        print(f"  [{'OK' if t_ok and closed else 'FAIL'}] {name} "
              f"{nframes} 帧 → {n_svg} 张 SVG（含初始态）")
    return ok


def selftest():
    """全量自检：模块自检 + 禁忌扫描 + 三种子 100 帧冒烟。"""
    print("=" * 66)
    print("[自检] 第一阶段「离散快照可视化」")
    print("=" * 66)
    ok = True
    ok &= layout_selftest()
    ok &= panel_selftest()
    print("--- 禁忌代码层扫描 ---")
    ok &= taboo_scan()
    print("--- 三种子 100 帧冒烟 ---")
    ok &= smoke_seeds(nframes=100, cap=8)
    print("=" * 66)
    print(f"[{'ALL OK' if ok else 'FAILED'}] l1_viz.selftest")
    return ok


def main(argv):
    kv = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v
    if kv.get("selftest") == "1":
        return 0 if selftest() else 1
    seed = kv.get("seed", "icosa")
    nframes = int(kv.get("nframes", "100"))
    cap = int(kv.get("cap", "8"))
    out = kv.get("out")
    if seed not in SEEDS:
        print(f"未知种子 {seed}，可选 {sorted(SEEDS)}")
        return 2
    res = render_sequence(seed, nframes=nframes, cap=cap, out_dir=out,
                          dmin=int(kv.get("dmin", "3")),
                          vminus=kv.get("vminus", "dangling"),
                          vplus=kv.get("vplus", "any"),
                          viewer=kv.get("viewer", "1") == "1")
    print(f"已渲染 {len(res['frames'])} 张快照（t=0..{nframes}）到 {res['out_dir']}")
    print(f"manifest: {res['manifest']}")
    if res["viewer"]:
        print(f"HTML 播放器: {res['viewer']}")
    if kv.get("play") == "1":
        play_interactive(seed, nframes, cap, out_dir=res["out_dir"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
