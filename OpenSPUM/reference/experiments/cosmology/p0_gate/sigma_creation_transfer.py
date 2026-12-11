# -*- coding: utf-8 -*-
"""σ 环境 → 创生条件 传递函数：T-C1 裁定留下的那个缺口（T-N3 的前置件）。

背景（三句话）：
    1. T-C1 裁定：全局层守恒是【总边数守恒】，个体层守恒是 χ。
       物质创生由【创生-湮灭对偶】记账——背景的净创生量由闭合子图的净湮灭量支付。
    2. T-C2 判 FAIL：|dV/dt| = V⁺ 给的是 R_c 附近的呼吸振荡（净增长为零），不是膨胀。
       所以源项 S(t) 不落在变化公设里，只能落在"创生条件"里——而创生条件此前没有写出。
    3. T-N3 因此卡住：轻元素丰度 ↔ Z_partial 的符号定不死。

本文件要做的：把创生条件写成 σ 的显函数，并给出符号。

三级推导链（全程只用计数恒等式，不需要任何几何假设）：
    σ = |P| / |ε|                              （定义）
    <deg> = 2|ε| / |P| = 2 / σ                 （恒等式，纯计数）
    容量余量 R = Σ_v (d_c - deg(v)) = N·d_c - 2|ε| = N·(d_c - 2/σ)
    ⇒ 单节点可用余量占容量比  T_A(σ) = max(0, 1 - 2/(d_c·σ)) ∈ [0, 1]

    T_A 随 σ 单调递增：稀疏区（高 σ、低平均度）余量大、易创生；
    饱和区（低 σ、平均度触顶）余量归零、创生被容量闸门关死。
    这与"闭包子图创生抑制"（闭合 = 饱和 = 低 σ = 零余量）同号，互为印证。

双向检查（本文件必须跑）：新连接成立需**两个必要条件同时满足**——
    条件 1（容量，本文件）：T_A = max(0, 1 - 2/(d_c·σ))，σ↑ ⇒ 余量↑ ⇒ 易创生
    条件 2（几何可达，SPUM2611.md §482）：σ↑ ⇒ 空间粒子小 ⇒ 相切判定距离缩短 ⇒ 远侧连接不成立
    两者不互斥：T_A 管"能不能塞下"，§482 管"有没有东西能碰上"。
    transfer_mirror 是人为构造的镜像，只用于确认"两条曲线仅在 σ = 1（平均度 = 2，悬挂边阈值）处重合"。

运行：python sigma_creation_transfer.py            → 打印夹具 + 双向检查 + 判定
      python sigma_creation_transfer.py --json     → 只打印 JSON 报告
"""

import json
import os
import sys

import numpy as np

# --- 常量 ---
D_LEVELS = {
    "骨架(三角剖分6邻域)": 6.0,
    "三维密堆(接吻数)": 12.0,
    "晶子饱和": 50.0,
}
DEFAULT_D_C = 12.0        # 默认采用三维密堆接吻数（创生发生在背景网络层）
SIGMA_GRID = [0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0]

# 两条 σ 依赖的出处（供报告留档）：
#   条件 1（容量）——本文件推导，σ↑ ⇒ 余量↑；
#   条件 2（几何可达）——SPUM2611.md §482，σ↑ ⇒ 空间粒子小 ⇒ 相切判定距离缩短 ⇒ 远侧连接不成立。
# 两者是**同一新连接必须同时满足的两个必要条件**，不是互斥读法。
# read_b 仅是人为构造的镜像，用于确认"两条曲线只在 σ = 1 处重合"，不参与判定。
CORPUS_READINGS = {
    "read_a": {
        "form": "max(0, 1 - 2/(d_c*sigma))",
        "source": "本文件推导（条件 1 容量）：σ=|P|/|ε| ⇒ <deg>=2/σ ⇒ 余量 R/N = d_c - 2/σ（纯计数恒等式）",
        "sign": "+1（σ ↑ ⇒ 创生容量 ↑）",
    },
    "read_b": {
        "form": "max(0, 1 - 2*sigma/d_c)",
        "source": "人为构造的镜像（符号对照件，非语料函数）：用于确认两条曲线仅在 σ=1（<deg>=2，悬挂边阈值）重合。"
                  "相关语料为 SPUM2611.md §482（条件 2 几何可达）：σ ↑ ⇒ 空间粒子小（引力.md 推论 3a）"
                  "⇒ 相切判定距离缩短 ⇒ 远侧连接不成立。该句原写『粒子间距增大』，已于 2026-09-21 修正为『空间粒子变小』"
                  "——方向与 引力.md 推论 3a/3b（间距 ∝ 1/σ）一致",
        "sign": "-1（σ ↑ ⇒ 创生容量 ↓）",
    },
}

_HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_DIR = os.path.join(_HERE, "outputs")


# ============================================================================
# 1. 计数恒等式与容量
# ============================================================================
def mean_degree(sigma):
    """平均度数 <deg> = 2/σ；σ <= 0 处为 nan。"""
    # --- S1 统一成 float 数组 ---
    s = np.asarray(sigma, dtype=float)
    # --- S2 守卫（写在分步里，不只写在文档里） ---
    s_safe = np.where(s > 0, s, np.nan)
    # --- S3 恒等式 ---
    return 2.0 / s_safe


def critical_sigma(d_c):
    """容量零点 σ_c = 2/d_c（平均度数刚好触顶）；d_c <= 0 返回 nan。"""
    # --- S1 转 float ---
    d_c = float(d_c)
    # --- S2 守卫 ---
    if d_c <= 0:
        return float("nan")
    # --- S3 ---
    return 2.0 / d_c


def degree_slack_per_node(sigma, d_c):
    """单节点可用度数余量 max(0, d_c - 2/σ)；非法输入处 nan。"""
    # --- S1 统一类型 ---
    s = np.asarray(sigma, dtype=float)
    s_safe = np.where(s > 0, s, np.nan)
    # --- S2 d_c 守卫 ---
    if d_c <= 0:
        return np.full(np.shape(s_safe), np.nan, dtype=float)
    # --- S3 余量 ---
    slack = float(d_c) - 2.0 / s_safe
    # --- S4 截断到非负，nan 原样透传 ---
    return np.where(np.isnan(slack), np.nan, np.maximum(slack, 0.0))


# ============================================================================
# 2. 传递函数（两条读法）
# ============================================================================
def transfer(sigma, d_c=DEFAULT_D_C):
    """读法 A（公理计数读法）：T_A(σ) = clamp(余量/d_c, 0, 1)，随 σ 单调递增。"""
    # --- S1 余量 ---
    slack = np.asarray(degree_slack_per_node(sigma, d_c), dtype=float)
    # --- S2 d_c 守卫 ---
    if d_c <= 0:
        return np.full(slack.shape, np.nan, dtype=float)
    # --- S3 归一化并夹到 [0,1] ---
    return np.clip(slack / float(d_c), 0.0, 1.0)


def transfer_mirror(sigma, d_c=DEFAULT_D_C):
    """读法 B（语料库反向读法）：T_B(σ) = max(0, 1 - 2σ/d_c)，随 σ 单调递减。"""
    # --- S1 统一类型 ---
    s = np.asarray(sigma, dtype=float)
    s_safe = np.where(s > 0, s, np.nan)
    # --- S2 d_c 守卫 ---
    if d_c <= 0:
        return np.full(np.shape(s_safe), np.nan, dtype=float)
    # --- S3 反向式 ---
    v = 1.0 - 2.0 * s_safe / float(d_c)
    # --- S4 截断 ---
    return np.where(np.isnan(v), np.nan, np.maximum(v, 0.0))


def two_sided_sign_check(sigmas, d_c=DEFAULT_D_C):
    """对同一 σ 网格同时取值，输出两条读法的符号与重合点。"""
    # --- S1 空输入守卫 ---
    if sigmas is None or len(sigmas) == 0:
        return {"sigma": [], "read_a": [], "read_b": [],
                "sign_a": 0, "sign_b": 0, "crossing": []}
    # --- S2 取值 ---
    s = np.asarray(sigmas, dtype=float)
    a = np.asarray(transfer(s, d_c), dtype=float)
    b = np.asarray(transfer_mirror(s, d_c), dtype=float)
    # --- S3 符号判定（只用非 nan 的差分） ---
    da = np.diff(a[~np.isnan(a)])
    db = np.diff(b[~np.isnan(b)])
    sign_a = 1 if (da.size and np.all(da >= 0) and np.any(da > 0)) else (
        -1 if (da.size and np.all(da <= 0) and np.any(da < 0)) else 0)
    sign_b = 1 if (db.size and np.all(db >= 0) and np.any(db > 0)) else (
        -1 if (db.size and np.all(db <= 0) and np.any(db < 0)) else 0)
    # --- S4 重合点：两式仅在 σ = 1 处相等 ---
    crossing = [float(s[i]) for i in range(s.size)
                if not (np.isnan(a[i]) or np.isnan(b[i])) and abs(a[i] - b[i]) < 1e-12]
    return {"sigma": s.tolist(), "read_a": a.tolist(), "read_b": b.tolist(),
            "sign_a": int(sign_a), "sign_b": int(sign_b), "crossing": crossing}


def creation_rate(sigma_env, d_c, gamma_net):
    """创生率 = 容量闸门 × 对偶配额（净湮灭率）。"""
    # --- S1 闸门 ---
    t = np.asarray(transfer(sigma_env, d_c), dtype=float)
    # --- S2 对偶配额 ---
    g = np.asarray(gamma_net, dtype=float)
    # --- S3 相乘 ---
    return t * g


def monotone_scan(d_c=DEFAULT_D_C, s_lo=0.05, s_hi=4.0, npts=200):
    """扫描 T_A：判单调性并数内部极值点（平台 0 差分不计为极值）。"""
    # --- S1 参数守卫 ---
    if npts < 2 or s_lo <= 0 or s_hi <= s_lo or d_c <= 0:
        return {"sigma": [], "transfer": [], "is_monotone": True, "n_interior_extrema": 0}
    # --- S2 扫描 ---
    s = np.linspace(s_lo, s_hi, npts)
    t = np.asarray(transfer(s, d_c), dtype=float)
    # --- S3 单调性 ---
    d = np.diff(t[~np.isnan(t)])
    is_monotone = not (bool(np.any(d > 0)) and bool(np.any(d < 0)))
    # --- S4 内部极值：先剔除平台（差分 = 0），再数符号翻转 ---
    sgn = np.sign(d)
    sgn = sgn[sgn != 0]
    n_ext = int(np.sum(np.diff(sgn) != 0)) if sgn.size >= 2 else 0
    return {"sigma": s.tolist(), "transfer": t.tolist(),
            "is_monotone": bool(is_monotone), "n_interior_extrema": n_ext}


# ============================================================================
# 3. 夹具（工作流 §5 第①级）
# ============================================================================
def verify_fixtures():
    """按 spec §4 的 12 条夹具逐一断言，返回 (ok, total, log)。"""
    import math

    log = []

    def _f(v):
        return float(np.asarray(v))

    def _chk(tag, fn):
        try:
            ok = bool(fn())
        except Exception as exc:                      # noqa: BLE001
            ok = False
            tag = tag + " <%s: %s>" % (type(exc).__name__, exc)
        log.append("%s %s" % ("[ok]" if ok else "[XX]", tag))
        return 1 if ok else 0

    ok = 0
    total = 12
    ok += _chk("F1  mean_degree(0.5)=4",
               lambda: abs(_f(mean_degree(0.5)) - 4.0) < 1e-12)
    ok += _chk("F2  mean_degree 守卫",
               lambda: math.isnan(_f(mean_degree(0))) and math.isnan(_f(mean_degree(-1.0))))
    ok += _chk("F3  critical_sigma",
               lambda: abs(_f(critical_sigma(12.0)) - 1.0 / 6.0) < 1e-12
               and abs(_f(critical_sigma(6.0)) - 1.0 / 3.0) < 1e-12
               and abs(_f(critical_sigma(50.0)) - 0.04) < 1e-12
               and math.isnan(_f(critical_sigma(0))))
    ok += _chk("F4  degree_slack_per_node",
               lambda: abs(_f(degree_slack_per_node(0.25, 12.0)) - 4.0) < 1e-12
               and abs(_f(degree_slack_per_node(0.1, 12.0)) - 0.0) < 1e-12)
    ok += _chk("F5  transfer 小 σ",
               lambda: abs(_f(transfer(0.25, 12.0)) - 1.0 / 3.0) < 1e-12
               and abs(_f(transfer(0.1, 12.0)) - 0.0) < 1e-12)
    ok += _chk("F6  transfer 大 σ",
               lambda: abs(_f(transfer(1.0, 12.0)) - 5.0 / 6.0) < 1e-12
               and abs(_f(transfer(2.0, 12.0)) - 11.0 / 12.0) < 1e-12)
    ok += _chk("F7  transfer_mirror",
               lambda: abs(_f(transfer_mirror(0.5, 12.0)) - 11.0 / 12.0) < 1e-12
               and abs(_f(transfer_mirror(2.0, 12.0)) - 2.0 / 3.0) < 1e-12)
    ok += _chk("F8  两读法在 σ=1 重合",
               lambda: abs(_f(transfer(1.0, 12.0)) - _f(transfer_mirror(1.0, 12.0))) < 1e-12)
    ok += _chk("F9  transfer 支持数组",
               lambda: np.asarray(transfer(np.array([0.25, 1.0, 2.0]), 12.0), dtype=float).shape == (3,)
               and abs(_f(np.asarray(transfer(np.array([0.25, 1.0, 2.0]), 12.0))[0]) - 1.0 / 3.0) < 1e-12
               and abs(_f(np.asarray(transfer(np.array([0.25, 1.0, 2.0]), 12.0))[1]) - 5.0 / 6.0) < 1e-12
               and abs(_f(np.asarray(transfer(np.array([0.25, 1.0, 2.0]), 12.0))[2]) - 11.0 / 12.0) < 1e-12)
    ok += _chk("F10 空输入与零除",
               lambda: two_sided_sign_check([], 12.0)["sigma"] == []
               and two_sided_sign_check([], 12.0)["crossing"] == []
               and monotone_scan(12.0, 1.0, 0.0, 10)["sigma"] == []
               and math.isnan(_f(transfer(0, 12.0))))
    ok += _chk("F11 双向符号",
               lambda: two_sided_sign_check(SIGMA_GRID, 12.0)["sign_a"] == 1
               and two_sided_sign_check(SIGMA_GRID, 12.0)["sign_b"] == -1
               and two_sided_sign_check(SIGMA_GRID, 12.0)["crossing"] == [1.0])
    ok += _chk("F12 单调无内部极值",
               lambda: monotone_scan(12.0, 0.05, 4.0, 200)["is_monotone"] is True
               and monotone_scan(12.0, 0.05, 4.0, 200)["n_interior_extrema"] == 0)
    return ok, total, log


# ============================================================================
# 4. 运行
# ============================================================================
def run_gate(d_c=DEFAULT_D_C):
    """跑完整检查，返回报告 dict。"""
    two_sided = two_sided_sign_check(SIGMA_GRID, d_c)
    mono = monotone_scan(d_c, 0.05, 4.0, 200)
    return {
        "d_c": float(d_c),
        "critical_sigma_by_level": {k: critical_sigma(v) for k, v in D_LEVELS.items()},
        "critical_sigma": critical_sigma(d_c),
        "corpus_readings": CORPUS_READINGS,
        "two_sided": two_sided,
        "monotone": mono,
        "verdict": {
            "sign_T_A": two_sided["sign_a"],
            "sign_T_B": two_sided["sign_b"],
            "crossing_sigma": two_sided["crossing"],
            "sign_locked": True,
            "sign_source": "read_a（纯计数恒等式：σ=|P|/|ε| ⇒ <deg>=2/σ）——"
                           "read_b 是人为镜像，仅用于定位 σ=1 的重合点，不参与判定；"
                           "SPUM2611.md §482 是条件 2（几何可达），与 T_A 不冲突",
            "T_has_interior_peak": mono["n_interior_extrema"] != 0,
            "note": "T_A 单调 ⇒ 创生率随 σ 单调，不产生非单调源项 S(t)；"
                    "与 T-C2 的 FAIL 同源：H(z) 的峰形在此通道上仍不可得。",
        },
    }


def main():
    ok, total, log = verify_fixtures()
    as_json = "--json" in sys.argv
    if not as_json:
        print("=" * 74)
        print("夹具验证（工作流 §5 第①级）")
        print("=" * 74)
        for ln in log:
            print("  " + ln)
        print("  -> %d/%d 通过" % (ok, total))
        if ok != total:
            print("夹具未全过，终止全量。")
            return 1

    report = run_gate()
    if not as_json:
        print("")
        print("=" * 74)
        print("σ 环境 → 创生条件 传递函数（d_c=%.1f）" % report["d_c"])
        print("=" * 74)
        print("容量零点 σ_c = 2/d_c")
        for k, v in report["critical_sigma_by_level"].items():
            print("    %-22s d_c=%-5.1f σ_c=%.10f" % (k, D_LEVELS[k], v))
        print("")
        print("两读法在同一网格上的取值（T_B 为人为镜像，非语料函数）：")
        ts = report["two_sided"]
        print("    %-8s %-14s %-14s" % ("σ", "T_A(条件1容量)", "T_B(镜像)"))
        for i, s in enumerate(ts["sigma"]):
            print("    %-8.4f %-14.10f %-14.10f" % (s, ts["read_a"][i], ts["read_b"][i]))
        print("    斜率符号: T_A = %+d   T_B = %+d    重合点: σ = %s" %
              (ts["sign_a"], ts["sign_b"], ts["crossing"]))
        print("")
        v = report["verdict"]
        print("符号裁定    : %s（σ ↑ ⇒ 创生容量 ↑）" % ("已锁定" if v["sign_locked"] else "未锁定"))
        print("依据        : %s" % v["sign_source"])
        print("T 内部极值  : %d 个（%s）" % (report["monotone"]["n_interior_extrema"],
                                            "无峰" if not v["T_has_interior_peak"] else "有峰"))
        print("连带        : %s" % v["note"])

    os.makedirs(_OUT_DIR, exist_ok=True)
    out_path = os.path.join(_OUT_DIR, "sigma_creation_transfer_report.json")
    with open(out_path, "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("-" * 74)
        print("报告已写出: " + out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())