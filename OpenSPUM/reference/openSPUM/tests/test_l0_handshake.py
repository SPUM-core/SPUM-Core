# -*- coding: utf-8 -*-
"""第零阶段验收测试：L0 帧序列每一帧通过握手引理 + Σ(6−deg)=12 校验。

判据（OpenSPUM 开发计划书 · 第零阶段「现有内核合规化封装」）：
  · L0 帧序列每一帧通过 handshaking.py 的握手引理 + Σ(6−deg)=12 校验
  · 从种子（icosa / patch / tetra）跑出可重复帧序列
  · 验收基准为整数 12 与握手恒等式（不含 π，禁忌 8）
  · 本体层不引入第三方图库（禁忌 11）；机制表述不用"力/驱动/吸引/排斥"（禁忌 12）

口径说明（诚实报告）：
  Σ(6−deg) = 12 ⟺ 闭合纯三角剖分（χ=2 且无洞）。patch 是开放种子
  （12 边形洞，初始 Σ(6−deg)=30 为开放缺口读数）；L0Core.frame() 首帧以
  B 类创生（洞锥化）闭合缺口，故 patch 的种子初始状态不计入"帧序列"，
  演化帧（t≥1）每一帧通过校验。

本机实跑：
  python test_l0_handshake.py          # 无需 pytest
  pytest test_l0_handshake.py          # 兼容 pytest
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
L0_DIR = os.path.join(ROOT, "src", "l0")
SPUM_CORE_SRC = os.path.abspath(os.path.join(HERE, "..", "..", "src"))
for _p in (L0_DIR, SPUM_CORE_SRC):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from l0_handshake import verify_sequence, verify_frame, repeatable  # noqa: E402
from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402

SEEDS_LIST = ("icosa", "patch", "tetra")
NFRAMES = 4


def test_seed_initial_handshaking():
    """种子初始状态：握手引理恒过（含开放种子）。"""
    for seed in SEEDS_LIST:
        core = L0Core(RotNet(SEEDS[seed]()))
        r = verify_frame(core.net, 0)
        assert r["handshake"]["passed"], seed
        assert r["handshake"]["sum_deg"] == r["handshake"]["expected"], seed


def test_closed_seeds_deficit_12_every_frame():
    """icosa / tetra：含种子初始状态在内，每一帧 Σ(6−deg)=12 且闭合。"""
    for seed in ("icosa", "tetra"):
        res = verify_sequence(seed, nframes=NFRAMES, cap=64)
        assert res["seed_closed"], seed
        assert res["frames_pass"], seed
        for r in res["rows"]:
            assert r["passed"], (seed, r["t"])
            assert r["deficit"]["sum_6_minus_deg"] == 12, (seed, r["t"])
            assert r["chi"] == 2, (seed, r["t"])
            assert r["holes"] == [], (seed, r["t"])


def test_patch_open_seed_then_closed_frames():
    """patch：种子初始状态为开放缺口（Σ(6−deg)=30，12 边形洞）；
    首帧闭合缺口后，演化帧（t≥1）每一帧 Σ(6−deg)=12 且闭合。"""
    res = verify_sequence("patch", nframes=NFRAMES, cap=64)
    r0 = res["rows"][0]
    assert r0["handshake"]["passed"]
    assert r0["deficit"]["sum_6_minus_deg"] == 30      # 开放缺口读数
    assert r0["holes"] == [12]
    assert r0["closed_tri"] is False
    assert res["frames_pass"], "patch 演化帧须全部通过"
    for r in res["rows"][1:]:
        assert r["passed"], r["t"]
        assert r["deficit"]["sum_6_minus_deg"] == 12, r["t"]
        assert r["chi"] == 2, r["t"]
        assert r["holes"] == [], r["t"]


def test_repeatability():
    """同一配置跑两遍，逐帧状态键一致（序列可重复）。"""
    for seed in SEEDS_LIST:
        same, (a, b) = repeatable(seed, NFRAMES, cap=64)
        assert same, seed
        assert a == b, seed
        assert len(a) == len(b) == NFRAMES + 1, seed


def test_no_third_party_graph_library():
    """禁忌 11：桥接模块本体层不引入第三方图库。"""
    with open(os.path.join(L0_DIR, "l0_handshake.py"), encoding="utf-8") as f:
        src = f.read()
    assert "networkx" not in src.lower()
    assert "neo4j" not in src.lower()


def test_report_text_free_of_mechanism_terms():
    """禁忌 12：校验报告文本不使用力/驱动/吸引/排斥等机制表述。"""
    forbidden = ("force", "repulsion", "attraction", "charge", "gravity",
                 "驱动", "吸引", "排斥")
    res = verify_sequence("icosa", nframes=2, cap=64)
    for r in res["rows"]:
        txt = repr(r)
        for w in forbidden:
            assert w not in txt, (r["t"], w)


def test_acceptance_basis_integer():
    """禁忌 8：验收基准为整数 12 与握手恒等式，不含 π。"""
    with open(os.path.join(L0_DIR, "l0_handshake.py"), encoding="utf-8") as f:
        src = f.read()
    assert "math.pi" not in src
    assert "np.pi" not in src
    assert "3.14" not in src


if __name__ == "__main__":
    import traceback

    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failed += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    print(f"--- {len(fns) - failed}/{len(fns)} passed ---")
    sys.exit(1 if failed else 0)
