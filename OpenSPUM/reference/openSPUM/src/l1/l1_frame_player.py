# -*- coding: utf-8 -*-
"""l1_frame_player.py — 第一阶段模块③：帧序列播放器（按帧编号切换）。

方法论基准（OpenSPUM 开发计划书 · 第一阶段「离散快照可视化」）：
  · stop-motion：帧与帧之间无中间态；切换时无任何过渡（禁忌 2）。
  · 用户按帧编号前进 / 后退 / 跳转，纯离散动作。
  · 不调用任何连续动画接口（自检见 l1_viz.selftest 的禁忌 2 扫描）。
  · HTML 播放器（viewer.html，由 l1_snapshot.build_html_viewer 生成）同样只
    替换 img.src 与帧号文本，无过渡动画。

用法:
  python l1_frame_player.py seed=icosa nframes=100 cap=8
"""

import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
for _d in ("l0", "l1"):
    _p = os.path.join(_SRC, _d)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from combinatorial_proto import SEEDS  # noqa: E402
from l1_snapshot import render_sequence  # noqa: E402


def _default_out(seed):
    return os.path.abspath(os.path.join(_SRC, "..", "docs", "figures",
                                        f"phase1_{seed}"))


def _load_existing(seed, nframes, cap, out_dir):
    """若 out_dir 已有同参数 manifest 则复用帧列表（不重渲）。"""
    mpath = os.path.join(out_dir, "manifest.json")
    if not os.path.exists(mpath):
        return None
    with open(mpath, encoding="utf-8") as f:
        data = json.load(f)
    if (data.get("seed") == seed and data.get("nframes") == nframes
            and data.get("cap") == cap):
        return data["frames"]
    return None


def play_interactive(seed="icosa", nframes=100, cap=8, out_dir=None,
                     dmin=3, vminus="dangling", vplus="any"):
    """交互播放：n/回车=下一帧  b=上一帧  j N=跳转  q=退出。

    纯 CLI 离散切换，无任何过渡动画。
    """
    if seed not in SEEDS:
        raise ValueError(f"未知种子 {seed}，可选 {sorted(SEEDS)}")
    if out_dir is None:
        out_dir = _default_out(seed)
    frames = _load_existing(seed, nframes, cap, out_dir)
    if frames is None:
        print(f"渲染序列 seed={seed} nframes={nframes} cap={cap} → {out_dir}")
        res = render_sequence(seed, nframes=nframes, cap=cap, out_dir=out_dir,
                              dmin=dmin, vminus=vminus, vplus=vplus,
                              viewer=True)
        frames = res["frames"]
    i, n = 0, len(frames) - 1
    print("帧序列播放器（离散快照，无中间态）")
    while True:
        fr = frames[i]
        print("=" * 64)
        print(f"[Frame #{i}/{n}] {os.path.join(out_dir, fr['file'])}")
        print(f"  V={fr['V']} E={fr['E']} chi={fr['chi']} 洞={fr['holes']} "
              f"Σ(6−deg)={fr['deficit']}")
        print(f"  sigma={fr['sigma']:.4f} delta_k={fr['delta_kappa']:.4f} "
              f"dmu={fr['dmu']} d_topo={fr['d_topo']}")
        cmd = input("n/回车=下一帧  b=上一帧  j N=跳转  q=退出 > ").strip().lower()
        if cmd in ("q", "quit", "exit"):
            break
        if cmd in ("", "n"):
            i = min(i + 1, n)
        elif cmd == "b":
            i = max(i - 1, 0)
        elif cmd.startswith("j"):
            try:
                i = max(0, min(int(cmd[1:].strip()), n))
            except ValueError:
                print("  [j N] 中 N 应为数字")
        else:
            print("  未知命令：", cmd)
    return 0


def main(argv):
    kv = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v
    return play_interactive(
        seed=kv.get("seed", "icosa"),
        nframes=int(kv.get("nframes", "100")),
        cap=int(kv.get("cap", "8")),
        out_dir=kv.get("out"),
        dmin=int(kv.get("dmin", "3")),
        vminus=kv.get("vminus", "dangling"),
        vplus=kv.get("vplus", "any"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
