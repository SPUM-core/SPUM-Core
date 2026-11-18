# -*- coding: utf-8 -*-
"""l1_kissing.py — L1 几何投影算子 Π_g：同一中心球的三层接触读数（NT-T6 落地件）。

定位（blockade-side narrative / 阻断侧叙事）
------------------------------------------------
接吻数 12 不写成"中心球最多连 12 个球"——那是连接侧的读法，且**数值上就是错的**。
正确读法：**排他性张力把中心球面切到不能再切——每一层的"封顶"是该层被阻断到
特定深度后剩下的确定路径数**（MATH-026：存在 = 阻断不可达后的确定路径）。

三层读数（GT-022，同一中心球，禁止混列）
------------------------------------------------
  L1 等大接吻数 = 12   二十面体 12 个顶点球，同尺度最大球数（"最大球的最大数"）
                       张角判据 60°：正二十面体最小张角 63.43° 合法；14 点 54.74° 非法
  L1 全接触数   = 42   12 顶点 + 30 边位球（比顶点小一号的球），中心相切 42 球
  L2 容量       = 50   30 边位 + 20 面位（面位与边位互斥二选一），N_max≈50.3
                       —— "一个中心球最多建立 50 条存在路径"

12 ≠ 接吻数全貌：12 只是**等大球子集**的上限。数学术语"接吻数 12"专指等大球，保留；
42 命名"全接触数"，50 命名"容量"。三者是同一球被阻断到不同深度后的路径数。

本体纪律（与 l0_count.py 的 Π_c 一致）
------------------------------------------------
  · 预设显式入参，读数返回值；**预设不成立 ⇒ value=None、kind="undefined"**（不是 0）。
  · 越界（几何投影）项：本算子输出的 12/42/50 全是 L1/L2 投影读数，**不是 L0 本体**；
    L0 内只有组合恒等 Σ(6−deg)=12。禁止把本算子读数写回 L0 当本体常数。
  · 反向控制：放宽 min_angle 到 54° ⇒ 14 点构型由非法转合法——证明 60° 判据有区分力。

用法
----
  python l1_kissing.py selftest=1
  python l1_kissing.py config=icosa12            # 默认等大构型 → 三层读数
  python l1_kissing.py config=cubic14 angle=54   # 放宽张角的反向控制

纯标准库实现（math），无 numpy 依赖；与 l0_count.py 风格对齐。
"""
from __future__ import annotations

import math
import sys

# 三层读数的冻结常量（来自 knowledge.md / 图论 C9-C10 / GEO-004 / NUC-012）
EQUAL_KISSING = 12      # 等大接吻数（最大等大球数）
FULL_CONTACT = 42       # 全接触数（12 顶点 + 30 边位）
CAPACITY = 50           # 容量（30 边位 + 20 面位）
THETA_MIN = 60.0        # 等大球张角判据（K3 等边内角，计数事实）

# 越界登记：本算子读数的层级归属（不得写回 L0 当本体）
BOUNDARY = [
    ("12 等大接吻数", "L1 几何投影", "GEO-004 D_max=4κ→k0≤12；L0 内只有 Σ(6−deg)=12 组合读数"),
    ("42 全接触数", "L1 几何投影", "C10 几何层中心相切 42 球；30 边位不可数动作=接缝标注"),
    ("50 容量", "L2 投影读数", "C10 面位 E+F；N_max≈50.3；16π≈50.27 认知压缩"),
]


# ============================================================
# §1 几何基元（纯 math）
# ============================================================
def _norm(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def angle_deg(a, b):
    """两单位向量的中心角（度）。数值仅用于判据，不作为本体常数。"""
    c = max(-1.0, min(1.0, _dot(_norm(a), _norm(b))))
    return math.degrees(math.acos(c))


def min_angle(points):
    """点集的最小两两中心角（度）——排他性张力的读数。"""
    if len(points) < 2:
        return 180.0
    return min(angle_deg(a, b) for i, a in enumerate(points)
               for b in points[i + 1:])


# ============================================================
# §2 构型（显式坐标，可复算）
# ============================================================
def icosa12():
    """正二十面体 12 顶点（单位球）——等大球最大构型。最小张角 ≈ 63.43°。"""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
           (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
           (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
    return [_norm(tuple(float(x) for x in v)) for v in raw]


def cubic14():
    """立方体 8 角 + 6 面心（单位球）——14 点等大球反例。最小张角 ≈ 54.74°。"""
    s = 1.0 / math.sqrt(3.0)
    corners = [(x * s, y * s, z * s)
               for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    faces = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0),
             (0, 0, 1), (0, 0, -1)]
    return [_norm(v) for v in corners + faces]


def icosa13():
    """icosa12 + 一个面心方向（13 点）——必有点对 < 60° 的反例。"""
    pts = icosa12()
    # 取三个相邻顶点之和方向（面心），归一化
    a, b, c = pts[0], pts[1], pts[4]
    face = _norm(tuple(a[i] + b[i] + c[i] for i in range(3)))
    return pts + [face]


CONFIGS = {
    "icosa12": icosa12,
    "cubic14": cubic14,
    "icosa13": icosa13,
}


# ============================================================
# §3 预设门控（与 l0_count._undef 同风格）
# ============================================================
def _undefined(preset):
    return {"value": None, "preset": preset, "preset_ok": False,
            "kind": "undefined", "layers": None}


def _gated(points, min_angle):
    """张角预设：所有点对中心角 >= min_angle 才算合法（排他分割不穿透）。"""
    if min_angle <= 0 or min_angle > 180:
        return False, f"min_angle={min_angle}", None
    ma = min_angle_of_points(points)
    if ma + 1e-9 < min_angle:
        return False, f"min_angle={min_angle}° (实测 {ma:.2f}°)", ma
    return True, None, ma


def min_angle_of_points(points):
    return min_angle(points)


# ============================================================
# §4 Π_g —— 三层读数算子（对外唯一入口）
# ============================================================
def probe(config="icosa12", min_angle=THETA_MIN, **kwargs):
    """几何投影算子 Π_g：对构型做张角判决，一次返回三层读数。

    Π_g(config, min_angle) → {value, layers, min_angle_measured, preset, preset_ok, kind}

    · 预设成立：`kind="readout"`，`value` = 等大球数（点数），
      `layers` = {equal_kissing, full_contact, capacity} 三层；
    · 预设不成立：`kind="undefined"`，`value=None`，`layers=None`。
    """
    if isinstance(config, str):
        if config not in CONFIGS:
            raise ValueError(f"config 须 ∈ {list(CONFIGS)}，收到 {config!r}")
        points = CONFIGS[config]()
    else:
        points = [_norm(tuple(float(x) for x in v)) for v in config]

    ma = min_angle_of_points(points)
    ok, blocked, _ = _gated(points, min_angle)
    if not ok:
        return {"value": None, "layers": None, "min_angle_measured": round(ma, 4),
                "preset": blocked, "preset_ok": False, "kind": "undefined"}

    n = len(points)
    # 三层读数：等大构型按点数；全接触/容量按冻结的二十面体骨架计数。
    # 等大接吻数只在"点数 = 12 且张角 >= 60"时成立（最大等大球数）。
    layers = {
        "equal_kissing": EQUAL_KISSING if n == 12 else n,
        "full_contact": FULL_CONTACT,
        "capacity": CAPACITY,
    }
    return {"value": n, "layers": layers, "min_angle_measured": round(ma, 4),
            "preset": f"min_angle={min_angle}°", "preset_ok": True,
            "kind": "readout"}


def layers_of_icosa():
    """冻结的三层读数表（与 knowledge.md GT-022 表一致），供文档/审计引用。"""
    return [
        {"layer": "等大球", "value": EQUAL_KISSING, "name": "等大接吻数",
         "count": "二十面体 12 顶点（同尺度最大球）", "root": "GEO-004 / MATH-021"},
        {"layer": "全接触", "value": FULL_CONTACT, "name": "全接触数",
         "count": "12 顶点 + 30 边位球", "root": "C10 几何层 / NUC-012"},
        {"layer": "容量", "value": CAPACITY, "name": "容量",
         "count": "30 边位 + 20 面位（互斥二选一）", "root": "C10 面位 / N_max≈50.3"},
    ]


# ============================================================
# §5 verify + selftest
# ============================================================
def verify():
    checks = []

    # ① 正例：icosa12 在 60° 下合法，最小张角 ≈ 63.43°
    r = probe("icosa12", 60.0)
    checks.append(("icosa12 60° 合法", r["kind"] == "readout"
                   and r["value"] == 12 and r["min_angle_measured"] > 60.0))
    checks.append(("icosa12 最小张角≈63.43°", 63.0 < r["min_angle_measured"] < 64.0))

    # ② 等大接吻数读数 = 12，三层齐备
    checks.append(("三层读数 12/42/50", r["layers"]["equal_kissing"] == 12
                   and r["layers"]["full_contact"] == 42
                   and r["layers"]["capacity"] == 50))

    # ③ 反例：cubic14 在 60° 下非法（54.74° < 60°）
    r14 = probe("cubic14", 60.0)
    checks.append(("cubic14 60° 非法", r14["kind"] == "undefined"
                   and r14["value"] is None))
    checks.append(("cubic14 最小张角≈54.74°", 54.0 < r14["min_angle_measured"] < 55.5))

    # ④ 反向控制：放宽到 54° ⇒ cubic14 转合法（证明 60° 判据有区分力）
    r14r = probe("cubic14", 54.0)
    checks.append(("放宽54° cubic14转合法", r14r["kind"] == "readout"
                   and r14r["value"] == 14))

    # ⑤ 13 点反例
    r13 = probe("icosa13", 60.0)
    checks.append(("icosa13 60° 非法", r13["kind"] == "undefined"
                   and r13["min_angle_measured"] < 60.0))

    # ⑥ 越界登记：三层读数全部标注为 L1/L2 投影，非 L0 本体
    checks.append(("越界登记齐备", len(BOUNDARY) == 3
                   and all("投影" in b[1] for b in BOUNDARY)))

    # ⑦ 与 l0_count 一致性：组合层 Σ(6−deg)=12 是 L0 恒等式，与等大接吻数 12 同现不同层
    #    (l0_count 的 forced_N(5)=12 已在自身 selftest 验证；此处只断言层级登记分离)
    checks.append(("层级分离登记", "L1" in BOUNDARY[0][1]
                   and "L2" in BOUNDARY[2][1]))

    for name, ok in checks:
        print(f"  [{'OK' if ok else 'FAIL'}] {name}")
    if not all(ok for _, ok in checks):
        raise AssertionError("l1_kissing.verify 未全通过")


def selftest():
    print("=" * 78)
    print("[l1_kissing] Π_g 三层读数投影算子（阻断侧叙事）selftest")
    print("=" * 78)
    verify()
    r = probe("icosa12", 60.0)
    print("-" * 78)
    print("  正例 icosa12：最小张角 %.2f° ≥ 60° ⇒ 等大接吻数 12 / 全接触 42 / 容量 50"
          % r["min_angle_measured"])
    print("  反例 cubic14：最小张角 %.2f° < 60° ⇒ undefined（预设不成立 ≠ 0）"
          % probe("cubic14", 60.0)["min_angle_measured"])
    print("  反向控制：放宽 54° ⇒ cubic14 由非法转合法 ⇒ 60° 判据有区分力")
    print("  越界：12/42/50 全是 L1/L2 投影读数，L0 内只有 Σ(6−deg)=12 组合恒等式")
    print("[l1_kissing selftest] 全部通过")
    return True


# ============================================================
# §6 CLI
# ============================================================
def _kv(argv):
    d = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            d[k] = v
    return d


def main(argv):
    kv = _kv(argv)
    if "selftest" in kv:
        selftest()
        return
    cfg = kv.get("config", "icosa12")
    ang = float(kv.get("angle", THETA_MIN))
    r = probe(cfg, ang)
    print(f"config={cfg}  min_angle={ang}°")
    print(f"  kind={r['kind']}  value={r['value']}  measured={r['min_angle_measured']}°"
          f"  preset={r['preset']}")
    if r["layers"]:
        L = r["layers"]
        print(f"  等大接吻数={L['equal_kissing']}  全接触数={L['full_contact']}"
              f"  容量={L['capacity']}")
        print("  ⚠ 12 只是等大球子集上限，不是中心球全部接触数（42）/容量（50）")


if __name__ == "__main__":
    main(sys.argv[1:])
