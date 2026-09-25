# -*- coding: utf-8 -*-
"""创生率的几何锁定与 H₀ 判定（T-C1 / T-C2）。

T-C1 —— 公设二到底在守什么（裁定）
    【约束公设】的原文（黑暗的拂晓 §4-§8，尤其是 §444-450 的"双重守恒的层级嵌套关系"）已经
    把话说明白了，不需要新增例外条款：

      · 全局层  ：总边数守恒 |ε_t| = const —— 关系容量的总量守恒，边只在局部重分配。
      · 个体层  ：拓扑守恒 ∂χ/∂t = 0 —— 这是**某一个个体的存在性判据**，不是全局计量。
      · 原注    ："χ 守恒是个体的存在性判据……而总边数守恒是宇宙的全局货币守恒。"

    所以 χ 既不是"永恒粒子总数"（那会退化为同义反复），也不是"闭锁结构的全局计数"
    （那会让物质创生直接违反公设二）。χ 是**被定义为个体的那个闭合子图自身的不变量**。

    物质创生（12 永恒粒子锁闭成核子、12 核子锁闭成碳-12）不违反公设二：
    闭锁诞生的那一刻，新个体取得 χ = 2 并从此守恒；被"花掉"的是全局边预算，
    由【创生-湮灭对偶】记账（演化规则 §3.3）。

    代价（必须写进文档）：**公设二从此不能当全局守恒律用于"挡住"任何创生**。
    凡是靠它挡枪的论证，都得改由【总边数守恒 + 创生-湮灭对偶】接管。

T-C2 —— 创生率能不能被几何锁死（判定）
    链条：变化公设 |dV/dt| = V⁺ → 时元 τ = V_max/V⁺（V_max = (4/3)π(2κ)³）
          → 相对体积率 a/τ（a=1 在饱和半径 R_c，a=8 在最小半径 κ）
          → 哈勃率 H = a/(3τ)
          → 内部唯一的光速通道 c = 4κ/τ

    两条自洽性检查同时做，方向相反：
      方向一：由 H₀ 定 τ，再定 κ —— 得到的 κ 是否还是"微小体积单元"？
      方向二：由核子尺度反推的 κ 定 τ，再定 H —— 得到的 H 与 H₀ 差多少？

运行：python tc1_tc2_creation_rate.py           → 夹具 + 双向检查 + 重子创生预算 + 判定
      python tc1_tc2_creation_rate.py --json    → 只打印 JSON 报告
"""

import json
import os
import sys

import numpy as np

# --- 物理常量 ---
C_LIGHT = 2.99792458e8
MPC_M = 3.0856775814913673e22
YR_S = 3.15576e7
GYR_S = 1e9 * YR_S
G_NEWTON = 6.67430e-11
MSUN_KG = 1.98892e30

H0_70 = 70.0 * 1e3 / MPC_M        # 70 km/s/Mpc → s^-1
OMEGA_B = 0.049                   # 重子密度参数（Planck Ω_b h² = 0.0224, h = 0.674）
OMEGA_M = 0.315
SFR_DENSITY = 0.015               # 宇宙恒星形成率密度（M⊙/yr/Mpc³）


# ============================================================================
# T-C2 计算内核
# ============================================================================
def frame_period_from_H(H, a=8.0):
    """由体积通道反解帧周期。tau = a/(3H)；a=1（饱和半径）…a=8（最小半径 κ）为账本括号。"""
    H = np.asarray(H, dtype=np.float64)
    H_safe = np.where(H > 0.0, H, np.nan)
    tau_s = a / (3.0 * H_safe)
    return {"tau_s": tau_s,
            "tau_Gyr": tau_s / GYR_S,
            "invH_Gyr": 1.0 / H_safe / GYR_S,
            "Htau_volume": H_safe * tau_s,
            "tau_s_alt": 1.0 / H_safe}


def kappa_from_c(tau_s, c=C_LIGHT):
    """内部唯一的光速通道：c = 4κ/τ ⇒ κ = c·τ/4。"""
    tau_s = np.asarray(tau_s, dtype=np.float64)
    kappa_m = c * tau_s / 4.0
    return {"kappa_m": kappa_m, "kappa_fm": kappa_m * 1e15, "kappa_Mpc": kappa_m / MPC_M}


def nucleon_scale_kappa(r_nucleon_fm=0.84, n_eternal=12.0, n_kappa_per_nucleon=468.0):
    """由核子尺度反推 κ：核子 = 12 永恒粒子的正二十面体锁闭，每永恒粒子含 39 个 κ。"""
    R_n_m = r_nucleon_fm * 1e-15
    r_e_m = 0.5257311 * R_n_m          # 2·r_e = 正二十面体棱长 = 0.5257311·R_n
    n_each = n_kappa_per_nucleon / n_eternal
    kappa_m = r_e_m / n_each ** (1.0 / 3.0)
    return {"R_n_m": R_n_m, "r_e_m": r_e_m, "n_kappa_each": n_each,
            "kappa_m": kappa_m, "kappa_fm": kappa_m * 1e15}


def two_sided_check(H, kappa_m, a=8.0):
    """双向一致性检验：方向一由 H 定 κ；方向二由 κ 定 H。"""
    H = float(H)
    kappa_m = float(kappa_m)
    tau_from_H_s = a / (3.0 * H)
    kappa_implied_m = C_LIGHT * tau_from_H_s / 4.0
    tau_from_kappa_s = 4.0 * kappa_m / C_LIGHT
    H_implied_s = a / (3.0 * tau_from_kappa_s)
    H_ratio = H_implied_s / H if H > 0.0 else np.nan
    log10_mismatch = float(abs(np.log10(H_ratio))) if np.isfinite(H_ratio) else np.nan
    return {"H_target_s": H,
            "tau_from_H_s": tau_from_H_s,
            "kappa_implied_m": kappa_implied_m,
            "kappa_implied_Mpc": kappa_implied_m / MPC_M,
            "tau_from_kappa_s": tau_from_kappa_s,
            "H_implied_s": H_implied_s,
            "H_ratio": H_ratio,
            "log10_mismatch": log10_mismatch}


def baryon_creation_budget(H, omega_b=OMEGA_B, sfr_density=SFR_DENSITY, omega_m=OMEGA_M):
    """用"持续创生重子"维持膨胀所需的年创生率密度，与观测 SFR 对比。"""
    H = float(H)
    rho_c = 3.0 * H * H / (8.0 * np.pi * G_NEWTON)
    rho_b = omega_b * rho_c
    rate_si = 3.0 * H * rho_b            # kg m^-3 s^-1
    per_Mpc3_yr = rate_si * YR_S * MPC_M ** 3 / MSUN_KG
    return {"rho_c_kg_m3": rho_c, "rho_b_kg_m3": rho_b, "creation_kg_m3_s": rate_si,
            "creation_Msun_yr_Mpc3": per_Mpc3_yr,
            "ratio_to_SFR": per_Mpc3_yr / sfr_density, "omega_m": omega_m}


def frame_volume_doubling(H, a=8.0):
    """体积通道的每帧相对量：Δv/v = a，线度因子 a^(1/3)，自洽性检查 H_from_volume。"""
    H = np.asarray(H, dtype=np.float64)
    H_safe = np.where(H > 0.0, H, np.nan)
    tau_s = a / (3.0 * H_safe)
    return {"tau_s": tau_s, "dv_over_v": float(a),
            "linear_factor": float(a ** (1.0 / 3.0)),
            "H_from_volume": (1.0 / 3.0) * a / tau_s}


# ============================================================================
# 夹具验证（工作流 §5 第①级）
# ============================================================================
def verify_fixtures():
    ok = total = 0
    log = []

    def chk(tag, got, want, tol):
        nonlocal ok, total
        total += 1
        d = abs(float(got) - float(want))
        good = d <= tol * max(1.0, abs(float(want)))
        ok += int(good)
        log.append("%-38s %s  |Δ|=%.3e" % (tag, "PASS" if good else "FAIL", d))

    # C1 帧周期
    r = frame_period_from_H(H0_70)
    chk("C1 invH_Gyr", r["invH_Gyr"], 13.9685, 1e-4)
    chk("C1 tau_Gyr", r["tau_Gyr"], 37.2492, 1e-4)
    chk("C1 Htau_volume", r["Htau_volume"], 8.0 / 3.0, 1e-12)
    # C2 κ 换算
    k = kappa_from_c(r["tau_s"])
    chk("C2 kappa_m", k["kappa_m"], 8.810123e25, 1e-4)
    chk("C2 kappa_Mpc", k["kappa_Mpc"], 2855.17, 1e-4)
    # C3 核子尺度 κ
    kn = nucleon_scale_kappa()
    chk("C3 R_n_m", kn["R_n_m"], 8.4e-16, 1e-12)
    chk("C3 r_e_m", kn["r_e_m"], 4.416141e-16, 1e-6)
    chk("C3 n_kappa_each", kn["n_kappa_each"], 39.0, 1e-12)
    chk("C3 kappa_fm", kn["kappa_fm"], 0.130223, 1e-4)
    # C4 双向不一致
    c4 = two_sided_check(H0_70, kn["kappa_m"])
    chk("C4 tau_from_kappa_s", c4["tau_from_kappa_s"], 1.737510e-24, 1e-4)
    chk("C4 H_implied_s", c4["H_implied_s"], 1.534763e24, 1e-3)
    chk("C4 log10_mismatch", c4["log10_mismatch"], 41.830, 1e-3)
    # C5 重子创生预算
    b = baryon_creation_budget(H0_70)
    chk("C5 rho_c_kg_m3", b["rho_c_kg_m3"], 9.2039e-27, 1e-3)
    chk("C5 rho_b_kg_m3", b["rho_b_kg_m3"], 4.5099e-28, 1e-3)
    total += 1
    good = 1.2 <= b["creation_Msun_yr_Mpc3"] <= 1.6
    ok += int(good)
    log.append("%-38s %s  val=%.4f" % ("C5 creation in [1.2,1.6]",
                                       "PASS" if good else "FAIL", b["creation_Msun_yr_Mpc3"]))
    total += 1
    good = 80.0 <= b["ratio_to_SFR"] <= 100.0
    ok += int(good)
    log.append("%-38s %s  val=%.2f" % ("C5 ratio_to_SFR in [80,100]",
                                       "PASS" if good else "FAIL", b["ratio_to_SFR"]))
    # C6 帧体积相对量
    f6 = frame_volume_doubling(H0_70)
    chk("C6 dv_over_v", f6["dv_over_v"], 8.0, 1e-12)
    chk("C6 linear_factor", f6["linear_factor"], 2.0, 1e-12)
    chk("C6 H_from_volume", f6["H_from_volume"], H0_70, 1e-12)
    # 守卫：H <= 0
    total += 1
    try:
        g = frame_period_from_H(0.0)
        good = bool(np.isnan(g["tau_s"]))
    except Exception:
        good = False
    ok += int(good)
    log.append("%-38s %s" % ("guard H<=0 -> nan", "PASS" if good else "FAIL"))
    return ok, total, log


# ============================================================================
# 主判定
# ============================================================================
def run_check():
    kn = nucleon_scale_kappa()
    res = {}
    for a, tag in ((8.0, "a=8 (最小半径 κ)"), (1.0, "a=1 (饱和半径 R_c)")):
        c4 = two_sided_check(H0_70, kn["kappa_m"], a=a)
        fr = frame_period_from_H(H0_70, a=a)
        kk = kappa_from_c(fr["tau_s"])
        res[tag] = {
            "a": a,
            "tau_Gyr": float(fr["tau_Gyr"]),
            "kappa_implied_Mpc": float(kk["kappa_Mpc"]),
            "kappa_implied_fm": float(kk["kappa_fm"]),
            "H_implied_s": c4["H_implied_s"],
            "H_ratio": float(c4["H_ratio"]),
            "log10_mismatch": float(c4["log10_mismatch"])}
    b = baryon_creation_budget(H0_70)
    kappa_ok = all(v["kappa_implied_fm"] < 1e6 for v in res.values())   # 微小体积单元判据
    closed = all(v["log10_mismatch"] < 1.0 for v in res.values())
    report = {
        "T_C1_ruling": {
            "chi_counts": "被定义为'个体'的那个闭合子图自身的不变量（不是粒子计数，也不是闭锁结构全局计数）",
            "global_law": "总边数守恒 |ε_t| = const（宇宙的全局货币守恒）",
            "individual_law": "∂χ/∂t = 0（个体的存在性判据）",
            "matter_creation_violates": False,
            "exception_clause_needed": False,
            "cost": "公设二不能再用作全局守恒律去'挡住'创生；此类论证改由【总边数守恒 + 创生-湮灭对偶】接管",
            "source": "docs/spum_dark/黑暗的拂晓.md §4-§8 约束公设（§444-450 双重守恒层级嵌套）"},
        "T_C2_ledger": {
            "chain": "|dV/dt| = V⁺ → τ = V_max/V⁺ → 相对体积率 a/τ → H = a/(3τ) → c = 4κ/τ",
            "a_bracket": "a ∈ [1 (饱和半径 R_c), 8 (最小半径 κ)]",
            "kappa_from_nucleon_scale_fm": float(kn["kappa_fm"]),
            "H0_used_s": H0_70,
            "H0_used_kmsMpc": 70.0,
            "brackets": res},
        "T_C2_baryon_budget": {kk: float(v) if np.isscalar(v) or np.ndim(v) == 0 else v
                               for kk, v in b.items()},
        "T_C2_verdict": {
            "kappa_implied_still_microscopic": bool(kappa_ok),
            "two_sided_closed": bool(closed),
            "H0_parameter_free": bool(kappa_ok and closed),
            "verdict": "FAIL" if not (kappa_ok and closed) else "PASS",
            "reason": ("由 H₀ 反解的 κ ≈ 2.9×10³ Mpc，与'κ 是微小体积单元'直接冲突；"
                       "由核子尺度反推的 κ ≈ 0.13 fm 给出的 H 比 H₀ 大 10^41.8 倍。"
                       "两条方向都无法闭合，H₀ 在 SPUM 内仍是自由参数。"),
            "dimensionless_content": "H·τ = a/3 成立（无维度量，a∈[1,8]）；缺的是 τ 的绝对锚点。"},
    }
    return report


def main():
    as_json = "--json" in sys.argv
    ok, total, log = verify_fixtures()
    if not as_json:
        print("=" * 78)
        print("夹具验证（工作流 §5 第①级）")
        print("=" * 78)
        for ln in log:
            print("  " + ln)
        print("  -> %d/%d 通过" % (ok, total))
        if ok != total:
            print("夹具未全过，按工作流规定不跑全量。")
            return 1
    report = run_check()
    report["fixtures"] = {"passed": ok, "total": total}
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    print()
    print("=" * 78)
    print("T-C1 裁定 : χ = 个体子图自身的不变量；全局守恒是 |ε| = const")
    print("            物质创生不违反公设二，无需例外条款")
    print("            代价：公设二不能再当全局守恒律'挡枪'")
    print("-" * 78)
    for tag, v in report["T_C2_ledger"]["brackets"].items():
        print("T-C2 %-22s τ=%7.3f Gyr  反解 κ=%9.1f Mpc   H_implied/H₀=%.3e"
              % (tag, v["tau_Gyr"], v["kappa_implied_Mpc"], v["H_ratio"]))
    print("     κ 从核子尺度反推      = %.4f fm" % report["T_C2_ledger"]["kappa_from_nucleon_scale_fm"])
    b = report["T_C2_baryon_budget"]
    print("     重子创生预算           = %.3f M⊙/yr/Mpc³  = %.1f × SFR(0.015)"
          % (b["creation_Msun_yr_Mpc³" if "creation_Msun_yr_Mpc³" in b else "creation_Msun_yr_Mpc3"],
             b["ratio_to_SFR"]))
    v = report["T_C2_verdict"]
    print("-" * 78)
    print("T-C2 判定 : %s  （κ 仍属微观=%s，双向闭合=%s）"
          % (v["verdict"], v["kappa_implied_still_microscopic"], v["two_sided_closed"]))
    print("            无维度量成立: " + v["dimensionless_content"])
    print("=" * 78)

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "tc1_tc2_report.json")
    with open(out_path, "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    print("报告已写出: " + out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())