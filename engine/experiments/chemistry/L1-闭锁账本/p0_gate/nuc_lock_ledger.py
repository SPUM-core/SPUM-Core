# -*- coding: utf-8 -*-
"""核素闭锁账本：把核物理结合能数据映射到 SPUM 的"融合界面"账本上（T-N1 / T-N2）。

本体链条（无一处引入"核力"）：
    核子 = 12 永恒粒子的正二十面体锁闭（外侧一层）
    核素 = A 个核子的密堆组合（外侧再一层）
    结合能 = 融合界面封闭实面后，对外湮灭通量转入内部闭合循环所产生的通量亏损

两个账本项：
    (1) 界面项  eps * lam * (E/A)      —— E = 融合界面数（构造律给出），eps = MeV/κ 定标，lam = 每界面 κ 亏损
    (2) 虚面项  gamma * Z(Z-1)/A^(4/3) —— 质子正电荷虚面两两排斥，按球面稀释后再按核子摊

构造律（T-N2，纯拓扑，来自 证明.md 式(3)）：
    A <= 3：开放链，E = A - 1
    A >= 4：闭合三角剖分壳，E = 3A - 6   （A=12 时 E=30，正是正二十面体）

运行：python nuc_lock_ledger.py            → 打印夹具 + 全量账本 + 判定
      python nuc_lock_ledger.py --json     → 只打印 JSON 报告
"""

import json
import os
import sys

import numpy as np

# --- 常量 ---
NUCLEON_MEV = 938.27          # 核子静能（MeV）
EPS_MEV_PER_KAPPA = 2.0       # κ ↔ MeV 定标（SPUM-VSPT §1.4：468 κ ↔ 938.27 MeV）
LAM_C12 = 92.162 / 30.0 / EPS_MEV_PER_KAPPA   # C-12 单核锚点：92.162 MeV / 30 界面 / 2.0
GAMMA_DEFAULT = 0.2264        # 虚面排斥系数（拟合值，见 --json 输出）
LAM_DEFAULT = 1.536           # 每界面 κ 亏损（C-12 锚点值）

_HERE = os.path.dirname(os.path.abspath(__file__))
_MEASURED_CSV = os.path.normpath(
    os.path.join(_HERE, "..", "..", "..", "宇宙学", "p0_gate", "outputs", "t02_measured.csv")
)


# ============================================================================
# T-N2 构造律
# ============================================================================
def closure_edges(A):
    """融合界面数构造律 E(A)。"""
    # --- S1 统一成 float64 一维数组 ---
    A = np.asarray(A, dtype=np.float64)
    # --- S2 开放链分支：每相邻一对共享 1 个界面 ---
    E_chain = np.maximum(A - 1.0, 0.0)
    # --- S3 闭环壳分支：欧拉公式 + 三角剖分 ⇒ E = 3A - 6 ---
    E_shell = np.maximum(3.0 * A - 6.0, 0.0)
    # --- S4 分段合流 ---
    return np.where(A <= 3.0, E_chain, E_shell)


def closure_depth(A):
    """闭锁深度 d(A) = E(A)/A，即"每核子平均承载的融合界面数"。"""
    A = np.asarray(A, dtype=np.float64)
    E = closure_edges(A)
    A_safe = np.where(A > 0.0, A, 1.0)
    return np.where(A > 0.0, E / A_safe, 0.0)


def virtual_face_term(A, Z):
    """虚面（质子正电荷面）两两排斥项，已按核子摊：Z(Z-1)/A^(4/3)。"""
    A = np.asarray(A, dtype=np.float64)
    Z = np.asarray(Z, dtype=np.float64)
    A_safe = np.where(A > 0.0, A, 1.0)
    out = Z * (Z - 1.0) / (A_safe ** (4.0 / 3.0))
    return np.where(A > 0.0, out, 0.0)


def ledger_ba(A, Z, eps=EPS_MEV_PER_KAPPA, lam=LAM_DEFAULT, gamma=GAMMA_DEFAULT):
    """每核子结合能账本 B/A = eps*lam*d(A) - gamma*Z(Z-1)/A^(4/3)。"""
    d = closure_depth(A)
    coul = virtual_face_term(A, Z)
    out = eps * lam * d - gamma * coul
    A = np.asarray(A, dtype=np.float64)
    return np.where(A > 0.0, out, 0.0)


# ============================================================================
# 拟合与判定
# ============================================================================
def _slopes(A, pred):
    """左段（A<=56）与右段（A>=56）的一次斜率；子集不足 2 点返回 0。"""
    sl = sr = 0.0
    mask = A <= 56.0
    if int(np.sum(mask)) >= 2:
        sl = float(np.polyfit(A[mask], pred[mask], 1)[0])
    mask = A >= 56.0
    if int(np.sum(mask)) >= 2:
        sr = float(np.polyfit(A[mask], pred[mask], 1)[0])
    return sl, sr


def peak_and_slopes(A, pred):
    """峰位与左右斜率（空输入返回全 0）。"""
    A = np.asarray(A, dtype=np.float64)
    pred = np.asarray(pred, dtype=np.float64)
    if A.size == 0:
        return {"peak_A": 0.0, "slope_left": 0.0, "slope_right": 0.0}
    sl, sr = _slopes(A, pred)
    return {"peak_A": float(A[int(np.argmax(pred))]),
            "slope_left": sl, "slope_right": sr}


def fit_two_param(A, Z, ba):
    """两参数最小二乘：ba ≈ lam*[eps0*d] - gamma*[Z(Z-1)/A^(4/3)]。"""
    A = np.asarray(A, dtype=np.float64)
    Z = np.asarray(Z, dtype=np.float64)
    ba = np.asarray(ba, dtype=np.float64)
    if A.size == 0:
        return {"lam": 0.0, "gamma": 0.0, "r2": 0.0, "pred": np.zeros(0),
                "peak_A": 0.0, "slope_left": 0.0, "slope_right": 0.0, "rms": 0.0}
    # --- S1 设计矩阵 ---
    d = closure_depth(A)
    M = np.stack([EPS_MEV_PER_KAPPA * d, virtual_face_term(A, Z)], axis=1)
    # --- S2 求解 ---
    c = np.linalg.lstsq(M, ba, rcond=None)[0]
    pred = M @ c
    lam, gamma = float(c[0]), float(-c[1])
    # --- S3 拟合优度 ---
    ss_res = float(np.sum((ba - pred) ** 2))
    ss_tot = float(np.sum((ba - ba.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0.0 else 0.0
    rms = float(np.sqrt(np.mean((pred - ba) ** 2)))
    # --- S4 峰与斜率 ---
    ps = peak_and_slopes(A, pred)
    return {"lam": lam, "gamma": gamma, "r2": r2, "pred": pred,
            "rms": rms, **ps}


def fit_fixed_lambda(A, Z, ba, lam=LAM_DEFAULT):
    """单参数：lam 钉死为 C-12 锚点，只拟合 gamma。"""
    A = np.asarray(A, dtype=np.float64)
    Z = np.asarray(Z, dtype=np.float64)
    ba = np.asarray(ba, dtype=np.float64)
    if A.size == 0:
        return {"lam": lam, "gamma": 0.0, "r2": 0.0, "pred": np.zeros(0),
                "peak_A": 0.0, "slope_left": 0.0, "slope_right": 0.0, "rms": 0.0}
    base = EPS_MEV_PER_KAPPA * lam * closure_depth(A)
    coul = virtual_face_term(A, Z).reshape(-1, 1)
    c, *_ = np.linalg.lstsq(coul, ba - base, rcond=None)
    pred = base + coul.ravel() * float(c[0])
    ss_res = float(np.sum((ba - pred) ** 2))
    ss_tot = float(np.sum((ba - ba.mean()) ** 2))
    ps = peak_and_slopes(A, pred)
    return {"lam": lam, "gamma": float(-c[0]),
            "r2": 1.0 - ss_res / ss_tot if ss_tot > 0.0 else 0.0,
            "pred": pred, "rms": float(np.sqrt(np.mean((pred - ba) ** 2))), **ps}


def ledger_diagnostic(A, Z, ba, eps=EPS_MEV_PER_KAPPA, lam=LAM_DEFAULT):
    """旧账本（按核子数摊 κ）与正确账本（按界面数摊 κ）的逐点对照。"""
    A = np.asarray(A, dtype=np.float64)
    ba = np.asarray(ba, dtype=np.float64)
    ba_frac = ba / NUCLEON_MEV * 100.0
    naive = np.full(ba.shape, 100.0 / 24.0)
    ratio = np.where(ba_frac > 0.0, naive / np.where(ba_frac > 0.0, ba_frac, 1.0), 0.0)
    iface = eps * lam * closure_depth(A) / NUCLEON_MEV * 100.0
    return {"ba_frac_meas": ba_frac, "naive_frac": naive,
            "ratio": ratio, "interface_frac": iface}


# ============================================================================
# 数据装载
# ============================================================================
def load_measured(csv_path=_MEASURED_CSV):
    """读入 42+ 核素实测表（A, Z, 名称, B/A）。"""
    A, Z, ba, name = [], [], [], []
    with open(csv_path, "r", encoding="utf-8") as f:
        next(f)
        for ln in f:
            p = ln.strip().split(",")
            if len(p) < 4 or not p[0]:
                continue
            A.append(float(p[0])); Z.append(float(p[1]))
            name.append(p[2]); ba.append(float(p[3]))
    return (np.array(A), np.array(Z), np.array(ba), np.array(name))


# ============================================================================
# 夹具验证（工作流 §5 第①级，必须先跑通）
# ============================================================================
def verify_fixtures():
    """规范 §4 的手工夹具。返回 (通过数, 总数, 详情列表)。"""
    ok = 0
    total = 0
    log = []

    def chk(tag, got, want, tol=1e-9):
        nonlocal ok, total
        total += 1
        d = float(np.max(np.abs(np.asarray(got, dtype=float) - np.asarray(want, dtype=float)))) \
            if np.size(got) else 0.0
        good = d <= tol
        ok += int(good)
        log.append("%-34s %s  maxdiff=%.3e" % (tag, "PASS" if good else "FAIL", d))

    # F1 开放链段
    A = np.array([1.0, 2.0, 3.0])
    chk("F1 closure_edges(chain)", closure_edges(A), [0, 1, 2])
    chk("F1 closure_depth(chain)", closure_depth(A), [0.0, 0.5, 2.0 / 3.0])
    # F2 闭环壳段（A=12 正二十面体 30 边；A=13 = 壳 + 1 外部附着 = 33 边）
    A = np.array([4.0, 12.0, 13.0])
    chk("F2 closure_edges(shell)", closure_edges(A), [6, 30, 33])
    chk("F2 closure_depth(shell)", closure_depth(A), [1.5, 2.5, 33.0 / 13.0])
    # F3 单点数值核对（A=12, Z=6）
    d12 = 2.5
    coul12 = 6.0 * 5.0 / 12.0 ** (4.0 / 3.0)
    chk("F3 ledger_ba(12C)", ledger_ba([12.0], [6.0]),
        2.0 * LAM_DEFAULT * d12 - GAMMA_DEFAULT * coul12)
    chk("F3 virtual_face(12C)", virtual_face_term([12.0], [6.0]), coul12)
    # F4 自洽数据上还原参数
    A = np.array([4.0, 12.0, 16.0, 40.0, 56.0, 120.0, 238.0])
    Z = np.array([2.0, 6.0, 8.0, 20.0, 26.0, 50.0, 92.0])
    ba = ledger_ba(A, Z, lam=1.572, gamma=0.2264)
    r = fit_two_param(A, Z, ba)
    chk("F4 lam 还原", r["lam"], 1.572, 1e-6)
    chk("F4 gamma 还原", r["gamma"], 0.2264, 1e-6)
    chk("F4 r2 = 1", r["r2"], 1.0, 1e-9)
    # F5 玩具数据的峰与斜率
    A5 = np.array([4.0, 12.0, 40.0, 56.0, 120.0, 238.0])
    p5 = np.array([3.0, 7.0, 8.6, 8.8, 8.0, 7.0])
    ps = peak_and_slopes(A5, p5)
    chk("F5 peak_A", ps["peak_A"], 56.0)
    total += 1; good = ps["slope_left"] > 0.0; ok += int(good)
    log.append("%-34s %s  slope_left=%+.4f" % ("F5 slope_left > 0", "PASS" if good else "FAIL", ps["slope_left"]))
    total += 1; good = ps["slope_right"] < 0.0; ok += int(good)
    log.append("%-34s %s  slope_right=%+.4f" % ("F5 slope_right < 0", "PASS" if good else "FAIL", ps["slope_right"]))
    # 空输入守卫
    for fn, arg in ((closure_edges, np.array([])), (closure_depth, np.array([]))):
        total += 1
        try:
            v = fn(arg); good = v.size == 0
        except Exception:
            good = False
        ok += int(good)
        log.append("%-34s %s" % ("guard empty: " + fn.__name__, "PASS" if good else "FAIL"))
    total += 1
    try:
        v = peak_and_slopes(np.array([]), np.array([])); good = v["peak_A"] == 0.0
    except Exception:
        good = False
    ok += int(good)
    log.append("%-34s %s" % ("guard empty: peak_and_slopes", "PASS" if good else "FAIL"))
    return ok, total, log


# ============================================================================
# 主账本
# ============================================================================
def run_ledger(csv_path=_MEASURED_CSV):
    """跑全量账本，返回可序列化的报告 dict。"""
    A, Z, ba, name = load_measured(csv_path)

    free = fit_two_param(A, Z, ba)                       # 双参自由
    fixed = fit_fixed_lambda(A, Z, ba, lam=LAM_C12)      # 单参（lam 钉死在 C-12 锚点）
    # 对照：纯拓扑项（gamma 强制为 0，无虚面排斥）
    d = closure_depth(A)
    pred_topo = EPS_MEV_PER_KAPPA * LAM_C12 * d
    ss_res = float(np.sum((ba - pred_topo) ** 2))
    ss_tot = float(np.sum((ba - ba.mean()) ** 2))
    ps_topo = peak_and_slopes(A, pred_topo)
    topo_only = {"lam": LAM_C12, "gamma": 0.0,
                 "r2": 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0,
                 "pred": pred_topo, "rms": float(np.sqrt(np.mean((pred_topo - ba) ** 2))),
                 **ps_topo,
                 "peak_A_measured": float(A[int(np.argmax(ba))])}

    # 实测基准
    meas = {"peak_A": float(A[int(np.argmax(ba))]),
            "slope_left": _slopes(A, ba)[0],
            "slope_right": _slopes(A, ba)[1],
            "rms": 0.0}
    meas["slope_left"] = float(meas["slope_left"]); meas["slope_right"] = float(meas["slope_right"])

    def verdictOf(m):
        peak_ok = 40.0 <= m["peak_A"] <= 80.0
        return {"peak_near_iron(40-80)": bool(peak_ok),
                "left_sign_match": bool(m["slope_left"] > 0.0),
                "right_sign_match": bool(m["slope_right"] < 0.0),
                "r2_ge_0.85": bool(m["r2"] >= 0.85),
                "T_N1_pass": bool(peak_ok and m["slope_left"] > 0.0
                                  and m["slope_right"] < 0.0 and m["r2"] >= 0.85)}

    diag = ledger_diagnostic(A, Z, ba)
    anchor_dev = abs(free["lam"] - LAM_C12) / LAM_C12

    report = {
        "n_nuclides": int(A.size),
        "measured": meas,
        "topology_only_control": {
            "lam": LAM_C12, "gamma": 0.0,
            "r2": topo_only["r2"], "peak_A": topo_only["peak_A"],
            "slope_left": topo_only["slope_left"], "slope_right": topo_only["slope_right"],
            "rms": topo_only["rms"], "verdict": verdictOf(topo_only)},
        "two_param_free": {
            "lam": free["lam"], "gamma": free["gamma"], "r2": free["r2"],
            "peak_A": free["peak_A"], "slope_left": free["slope_left"],
            "slope_right": free["slope_right"], "rms": free["rms"],
            "verdict": verdictOf(free)},
        "one_param_lambda_anchored": {
            "lam": LAM_C12, "anchor_source": "C-12: 92.162 MeV / 30 界面 / 2.0 MeV/κ",
            "gamma": fixed["gamma"], "r2": fixed["r2"], "peak_A": fixed["peak_A"],
            "slope_left": fixed["slope_left"], "slope_right": fixed["slope_right"],
            "rms": fixed["rms"], "verdict": verdictOf(fixed)},
        "lambda_anchor_check": {
            "lam_C12_anchor": LAM_C12,
            "lam_global_fit": free["lam"],
            "relative_deviation": float(anchor_dev),
            "within_10pct": bool(anchor_dev <= 0.10)},
        "gamma_vs_semf": {
            "gamma_fit": free["gamma"], "gamma_semf_aC": 0.711,
            "ratio_semf_over_fit": float(0.711 / free["gamma"]) if free["gamma"] else 0.0},
        "old_ledger_diagnostic": {
            "naive_frac_pct": 100.0 / 24.0,
            "ratio_min": float(np.min(diag["ratio"])),
            "ratio_max": float(np.max(diag["ratio"])),
            "ratio_at_2H": float(diag["ratio"][0]),
            "ratio_at_238U": float(diag["ratio"][-1])},
        "table": [
            {"A": float(A[i]), "Z": float(Z[i]), "nuclide": str(name[i]),
             "BA_meas": float(ba[i]), "BA_2param": float(free["pred"][i]),
             "d_closure": float(d[i])}
            for i in range(A.size)],
    }
    return report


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
            print("夹具未全过，按工作流规定不跑全量。")
            return 1
    report = run_ledger()
    report["fixtures"] = {"passed": ok, "total": total}
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    f = report["two_param_free"]; o = report["one_param_lambda_anchored"]
    t = report["topology_only_control"]; m = report["measured"]
    print()
    print("=" * 74)
    print("实测基准   : peakA=%3d  slL=%+.4f  slR=%+.4f" %
          (m["peak_A"], m["slope_left"], m["slope_right"]))
    print("=" * 74)
    print("对照·纯拓扑（无虚面排斥）: R2=%.4f peakA=%3d slL=%+.4f slR=%+.4f  T-N1=%s"
          % (t["r2"], t["peak_A"], t["slope_left"], t["slope_right"],
             t["verdict"]["T_N1_pass"]))
    print("单参·λ锚定C-12(γ自由)   : R2=%.4f peakA=%3d slL=%+.4f slR=%+.4f  T-N1=%s"
          % (o["r2"], o["peak_A"], o["slope_left"], o["slope_right"],
             o["verdict"]["T_N1_pass"]))
    print("双参自由 (λ,γ)          : R2=%.4f peakA=%3d slL=%+.4f slR=%+.4f  T-N1=%s"
          % (f["r2"], f["peak_A"], f["slope_left"], f["slope_right"],
             f["verdict"]["T_N1_pass"]))
    print("-" * 74)
    la = report["lambda_anchor_check"]
    print("λ 独立核验: 全局拟合 %.4f κ/界面  vs  C-12 锚点 %.4f κ/界面  偏差 %.2f%%"
          % (la["lam_global_fit"], la["lam_C12_anchor"], la["relative_deviation"] * 100))
    gv = report["gamma_vs_semf"]
    print("γ 对照    : 拟合 %.4f MeV  vs  传统库仑 a_C=0.711 MeV  →  比值 %.2f（未被 SPUM 独立推出）"
          % (gv["gamma_fit"], gv["ratio_semf_over_fit"]))
    od = report["old_ledger_diagnostic"]
    print("旧账本诊断: 按核子摊 κ 给出 %.2f%%，实测跨度对应倍数 %.1f ~ %.1f"
          % (od["naive_frac_pct"], od["ratio_min"], od["ratio_max"]))

    out_dir = os.path.join(_HERE, "outputs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "tn1_tn2_report.json")
    with open(out_path, "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    print("-" * 74)
    print("报告已写出: " + out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())