# -*- coding: utf-8 -*-
"""l0_handshake.py — L0 帧演化 → FrameGraph → HandshakingVerifier 层间桥接。

方法论基准（OpenSPUM 开发计划书 · 第零阶段「现有内核合规化封装」）：
  验收判据：L0 帧序列每一帧通过 HandshakingVerifier 的握手引理 + Σ(6−deg)=12。
  禁忌 10：基于 l0_core.L0Core / combinatorial_proto.RotNet 扩展，不从零重建。
  禁忌 11：本体层使用 spum_graph.graph.FrameGraph（5 公理原生实现），
           不引入第三方图库。
  禁忌 8 ：验收基准为整数 12 与握手恒等式，不含 π。
  禁忌 12：机制表述只用"事件 / 更新 / 删除 / 创生 / 湮灭"，不用
           "力 / 驱动 / 吸引 / 排斥"描述 SPUM 内部机制。

语义（帧内恒等式与拓扑常数）：
  Σ(6−deg) = 6V − 2E 对任意帧恒成立；其值 = 12 ⟺ 该帧为闭合纯三角剖分
  （χ=2，全部面环为三角面，E = 3V − 6）。开放种子（patch）的初始状态带
  k 边形洞（开放缺口），Σ(6−deg) = 12 + 2d（d = 3V−6−E）即缺口读数；
  L0Core.frame() 首帧以 B 类创生（洞锥化）闭合缺口后，帧进入闭合三角剖分
  轨道，此后每一帧 Σ(6−deg) = 12。握手引理 Σdeg = 2|ε| 对包括开放态在内的
  所有帧恒成立。

用法:
  python l0_handshake.py seed=icosa nframes=4 cap=64
  python l0_handshake.py seed=patch  nframes=4 cap=64
  python l0_handshake.py selftest=1
"""

import os
import sys

from combinatorial_proto import RotNet, SEEDS
from l0_core import L0Core

try:
    from spum_graph.graph import FrameGraph
    from spum_graph.handshaking import HandshakingVerifier
except ImportError:
    # spum_graph 与 openSPUM 同在 engine/ 下的不同分支（2026-10-11 并入后布局）：
    #   engine/core/src/spum_graph   ← 实际位置
    #   engine/openSPUM/src/l0/      ← 本文件
    # 旧代码写死了「上溯三层 + src」，那在并入前成立（spum-core/src/spum_graph），
    # 并入后多了一层 engine/ 前缀 ⇒ 落到 engine/src（不存在）⇒ ImportError。
    # 改为按实际布局逐级探测，不写死层数—— 布局再变也不会失效。
    _HERE = os.path.dirname(os.path.abspath(__file__))
    for _up in range(1, 6):
        for _rel in (("core", "src"), ("src",), ("..", "core", "src")):
            _cand = os.path.abspath(os.path.join(_HERE, *([f".."] * _up + list(_rel))))
            if os.path.isdir(os.path.join(_cand, "spum_graph")):
                if _cand not in sys.path:
                    sys.path.insert(0, _cand)
                break
        else:
            continue
        break
    from spum_graph.graph import FrameGraph
    from spum_graph.handshaking import HandshakingVerifier

VERIFIER = HandshakingVerifier()


def rotnet_to_framegraph(net, frame_id=0):
    """把旋转系统状态（L0 帧）转换为 FrameGraph（spum_graph 5 公理原生实现）。

    边集直接取自 rot 邻接（无向去重：只取 v < w 一次）。FrameGraph.add_edge
    隐式建节点；L0 状态无孤立节点、无自环，转换保 V / E / 度分布。
    """
    g = FrameGraph(frame_id=frame_id)
    for v in net.ids():
        for w in net.rot[v]:
            if v < w:
                g.add_edge(str(v), str(w))
    return g


def _face_cycles(net):
    """面环清单与洞（k≥4 多边形面环）清单。只读、确定性。"""
    cycles, holes = [], []
    for cyc in net.faces():
        vs = net.face_vertices(cyc)
        if len(vs) >= 4 and len(set(vs)) == len(vs):
            holes.append(len(vs))
        cycles.append(vs)
    return cycles, holes


def verify_frame(net, frame_id):
    """对单帧旋转系统状态执行 HandshakingVerifier 双层校验。

    返回逐项校验报告：
      handshake : 握手引理 Σdeg = 2|ε|（恒等式，任意帧成立）
      deficit   : Σ(6−deg) 与逐点度数（=12 ⟺ 闭合纯三角剖分）
      euler     : χ = |V| − |ε| + |F|（F 取旋转系统面环数）
      holes     : k≥4 多边形面环清单（开放缺口）
      closed_tri: χ=2 且无洞（纯三角剖分闭合流形）
      passed    : handshake.passed 且 deficit.sum == 12
    """
    g = rotnet_to_framegraph(net, frame_id)
    hs = VERIFIER.verify_handshaking(g)
    ad = VERIFIER.angle_deficit_sum(g)
    cycles, holes = _face_cycles(net)
    eu = VERIFIER.euler_characteristic(g, faces=len(cycles))
    closed_tri = (eu["chi"] == 2) and (not holes)
    return {
        "t": frame_id,
        "V": net.V(), "E": net.E(), "F": len(cycles), "chi": eu["chi"],
        "handshake": hs,
        "deficit": {"sum_6_minus_deg": ad["sum_6_minus_deg"],
                    "degrees": ad["degrees"]},
        "holes": holes,
        "closed_tri": closed_tri,
        "passed": bool(hs["passed"] and ad["sum_6_minus_deg"] == 12),
        "state_key": tuple((v, tuple(r)) for v, r in sorted(net.rot.items())),
    }


def verify_sequence(seed, nframes, cap=64, dmin=3, drive="slack", pairing="none",
                    vminus="dangling", vplus="any"):
    """从种子跑 N 帧，逐帧输出握手引理 + Σ(6−deg)=12 校验结果。

    rows[0] = 种子初始状态（输入，非帧）；rows[1..N] = L0Core.frame() 产出的
    帧序列。开放种子（patch）的 rows[0] 为开放缺口读数（Σ(6−deg)=30），
    首帧闭合缺口后进入闭合三角剖分轨道，此后每一帧通过校验。

    返回: {"seed", "nframes", "rows", "frames_pass", "seed_closed"}
      frames_pass: 演化帧（rows[1:]）全部通过（握手引理 + Σ(6−deg)=12）
      seed_closed : 种子初始状态是否已是闭合纯三角剖分
    """
    core = L0Core(RotNet(SEEDS[seed]()), cap=cap, dmin=dmin, drive=drive,
                  pairing=pairing, vminus=vminus, vplus=vplus)
    rows = [verify_frame(core.net, core.t)]
    for _ in range(nframes):
        core.frame()
        rows.append(verify_frame(core.net, core.t))
    frames_pass = all(r["passed"] for r in rows[1:])
    return {"seed": seed, "nframes": nframes, "rows": rows,
            "frames_pass": frames_pass, "seed_closed": rows[0]["closed_tri"]}


def state_keys(rows):
    """逐帧规范化状态键（用于可重复性比对）。"""
    return [r["state_key"] for r in rows]


def repeatable(seed, nframes, cap=64, dmin=3):
    """同一配置跑两遍，逐帧状态键比对。

    返回: (一致?, (第一遍键表, 第二遍键表))
    """
    a = state_keys(verify_sequence(seed, nframes, cap=cap, dmin=dmin)["rows"])
    b = state_keys(verify_sequence(seed, nframes, cap=cap, dmin=dmin)["rows"])
    return a == b, (a, b)


def _print_rows(res):
    print(f"  seed={res['seed']}  nframes={res['nframes']}  "
          f"frames_pass={res['frames_pass']}  seed_closed={res['seed_closed']}")
    print("   t      V       E       F   chi  Σdeg=2E   Σ(6−deg)  洞    通过")
    for r in res["rows"]:
        holes = ",".join(str(h) for h in r["holes"]) if r["holes"] else "-"
        print(f"  {r['t']:<4d} {r['V']:6d} {r['E']:7d} {r['F']:6d} {r['chi']:4d} "
              f"{str(r['handshake']['passed']):^8} "
              f"{r['deficit']['sum_6_minus_deg']:7d} {holes:^8} "
              f"{'是' if r['passed'] else '否'}")


def selftest():
    print("=" * 70)
    print("[自检] l0_handshake：握手引理 / Σ(6−deg)=12 / 可重复性")
    print("=" * 70)
    ok = True
    for seed in ("icosa", "tetra", "patch"):
        res = verify_sequence(seed, nframes=4, cap=64)
        hand_ok = all(r["handshake"]["passed"] for r in res["rows"])
        if seed == "patch":
            s12 = all(r["deficit"]["sum_6_minus_deg"] == 12
                      for r in res["rows"][1:])
            seed_open = (res["rows"][0]["deficit"]["sum_6_minus_deg"] == 30
                         and res["rows"][0]["holes"] == [12])
        else:
            s12 = all(r["deficit"]["sum_6_minus_deg"] == 12
                      for r in res["rows"])
            seed_open = True
        rep, _ = repeatable(seed, 4, cap=64)
        flag = hand_ok and s12 and rep and seed_open
        ok &= flag
        print(f"  [{'OK' if flag else 'FAIL'}] {seed:6s} 握手全过={hand_ok} "
              f"Σ(6−deg)=12 全过={s12} 可重复={rep}")
    print(f"  总判定: {'全部通过' if ok else '存在失败'}")
    return ok


def main(argv=None):
    opts = {}
    for a in (argv if argv is not None else sys.argv[1:]):
        if "=" in a:
            k, v = a.split("=", 1)
            opts[k] = v
    if opts.get("selftest") == "1":
        sys.exit(0 if selftest() else 1)
    seed = opts.get("seed", "icosa")
    nframes = int(opts.get("nframes", 4))
    cap = int(opts.get("cap", 64))
    dmin = int(opts.get("dmin", 3))
    if seed not in SEEDS:
        print(f"未知种子 {seed}，可选: {', '.join(sorted(SEEDS))}")
        sys.exit(2)
    _print_rows(verify_sequence(seed, nframes, cap=cap, dmin=dmin))


if __name__ == "__main__":
    main()
