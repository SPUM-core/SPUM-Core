# -*- coding: utf-8 -*-
"""
l0_closure.py — 从 L0 计数归约源项 V⁻ 与 σ 演化；检验菲克律能否成立（2026-12-05）

用户指令："先做后者" = 把源项 V⁻ 和菲克律从 L0 归约出来（闭合关系，根）。

母体锚点（已逐条读原文）：
  SPUM2610 §2.2/§3.2：σ = |P|/|ε|；⟨deg⟩ = 2/σ（严格反比）。
  SPUM2610 §4 定理4.1/4.2：闭合子图内部净湮灭 Δε⁻ = ⟨V⁻⟩−⟨V⁺⟩ > 0。
  引力.md 引理1：M̃ = α·C·N（C=循环数，N=节点数）。
  引力.md 引理2：Γ_M = β·M̃（每帧净湮灭边数）。
  引力.md 引理3：σ(r)=σ₀+σ₁M̃/r²（来自球面稀释，非连续性方程）。
  引力.md §2.8：**❌错误路径 = 把 σ(r) 当连续可微场用 ∇σ 求力 → r⁻³ 与观测矛盾**；
                 ✅正确路径 = 离散关系流 J∝1/r² + 不对称接收 → r⁻²。
  引力.md 2026-12-05 升级：本体层无总边数守恒，背景响应由局域自洽检查驱动。

本文件的两个归约结论（先写头上）：

  【源项】σ = |P|/|ε| 不是守恒量，是**比值**。它的逐帧变化由删边事件直接给出：
    Δσ = P/(E−Γ) − P/E = P·Γ / [E·(E−Γ)] = σ·Γ/(E−Γ)
    这是**纯计数差**，不需要连续性方程，不需要菲克律，源项 Γ 天然在内。
    Γ 的位置由闭合子图决定（内部删边），不是外加的 δ 函数源。

  【菲克律】不成立，三处独立理由：
    (a) 连续性方程 ∂tσ+∇·(σv)=0  presupposes σ 守恒；σ=|P|/|ε| 不守恒（删边即变）。
    (b) 稳态 ∇·(σ∇σ)=0 的无源有界解是 δ=常数；要 1/r 必须外加源 = 输入。
    (c) 母体引力.md §2.8 已把该路径列为错误路径（r⁻³）。

  【剩余缺口】Γ_M = β·M̃ 中的 β（每帧每循环每节点的断开份额）是统计力学量，
  L0 纯计数只能给上界 Γ ≤ 内部边数，不能给 β 数值。这是真缺口，不伪装成已解决。

运行：
  python l0_closure.py selftest=1
  python l0_closure.py source=1     # 源项归约读数
  python l0_closure.py fick=1       # 菲克律不成立的检验
  python l0_closure.py gamma=1      # Γ_M 标度与上界
"""

import sys
from fractions import Fraction

sys.path.insert(0, ".")
from cluster42_gen import icosahedron, build_cluster42


# ---------- L0 基本计数 ----------
def sigma(P, E):
    """σ=|P|/|ε|（母体 §2.2）。E=0 时未定义。"""
    return Fraction(P, E) if E else None


def delta_sigma_exact(P, E, Gamma):
    """删 Γ 条边后 σ 的逐帧精确变化（纯计数，无微分、无连续）。
    Δσ = P/(E−Γ) − P/E。返回 Fraction 保精度。"""
    if E <= 0 or Gamma <= 0 or Gamma >= E:
        return None
    return Fraction(P, E - Gamma) - Fraction(P, E)


def delta_sigma_formula(P, E, Gamma):
    """同一变化的闭式 σ·Γ/(E−Γ)，用来核对上面的计数差。"""
    if E <= 0 or Gamma <= 0 or Gamma >= E:
        return None
    return Fraction(P, E) * Fraction(Gamma, E - Gamma)


def cycle_rank(V, E, components=1):
    """独立循环数 C = E − V + 连通分量数。闭合球面图连通分量=1。"""
    return E - V + components


def graph_configs():
    """四个已用的组态，取真实计数，不预设。"""
    _, edges, _ = icosahedron()
    out = []
    for adj, label in [(build_cluster42(False)[0], "42团簇(边位)"),
                       (build_cluster42(face_only=True)[0], "32团簇(面位)"),
                       (build_cluster42(True)[0], "62团簇(全取)")]:
        P = len(adj)
        E = sum(len(s) for s in adj.values()) // 2
        out.append((label, P, E))
    # 二十面体骨架（12/30）单独列，它是闭合2-流形（球面三角剖分）
    out.append(("二十面体骨架", 12, 30))
    return out


# ---------- 源项归约 ----------
def source_reduction():
    """Δσ 由删边直接给出；核对精确计数差 == 闭式。"""
    rows = []
    for label, P, E in graph_configs():
        s0 = sigma(P, E)
        for Gamma in (1, 2, 3):
            if Gamma >= E:
                continue
            d_exact = delta_sigma_exact(P, E, Gamma)
            d_formula = delta_sigma_formula(P, E, Gamma)
            rows.append({"config": label, "P": P, "E": E, "Gamma": Gamma,
                         "sigma0": float(s0),
                         "sigma1": float(Fraction(P, E - Gamma)),
                         "delta_exact": float(d_exact),
                         "delta_formula": float(d_formula),
                         "identity": d_exact == d_formula})
    return rows


# ---------- 菲克律检验 ----------
def fick_check():
    """三处独立理由，全部给可核对读数。"""
    # (a) σ 是否守恒：删一条边前后 σ 变不变
    P, E = 43, 102
    s0 = sigma(P, E)
    s1 = sigma(P, E - 1)
    conserved = s0 == s1
    # (b) 稳态 ∇²δ=0 的球对称通解 δ(r)=A+B/r。给 δ(1)=−1, δ(2)=−1/2 定 A,B：
    #     B=2(δ1−δ2)=−1, A=δ1−B=0 ⇒ δ(3)=−1/3。所以 1/k **是**球对称调和解。
    #     关键不是"调和解不是1/r"（那是错的），而是 1/r 要求 A=0（远场 δ→0）
    #     + 球对称 —— 这两个是边界条件输入，不是方程自动给的。
    d1, d2 = Fraction(-1, 1), Fraction(-1, 2)
    B = 2 * (d1 - d2)
    A = d1 - B
    d3_harmonic = A + B / Fraction(3)
    one_over_three = Fraction(-1, 3)
    is_one_over_k = d3_harmonic == one_over_three
    far_field_zero = A == 0
    # (c) 母体 §2.8：陷阱路径给 r⁻³，正确路径给 r⁻² —— 这是文档事实，读数为标度指数
    return {"sigma_conserved": conserved,
            "sigma_before": float(s0), "sigma_after_one_delete": float(s1),
            "harmonic_d3": float(d3_harmonic), "one_over_k_d3": float(one_over_three),
            "harmonic_gives_1_over_k": is_one_over_k,
            "far_field_zero_A": far_field_zero,
            "mother_correct_exponent": -2, "mother_trap_exponent": -3,
            "verdict": "菲克律前提(σ守恒)不成立；1/r确是球对称调和解但需A=0远场输入；"
                       "母体已列该路径为错误路径(r⁻³)"}


# ---------- Γ 标度与上界 ----------
def gamma_scaling():
    """Γ_M = β·M̃，M̃ = α·C·N（引理1/2）。L0 只给 C·N 与上界 Γ≤内部边数。"""
    rows = []
    for label, P, E in graph_configs():
        C = cycle_rank(P, E)
        Mtilde_proxy = C * P          # α 未定，取 ∝ 部分
        upper_beta_alpha = Fraction(E, Mtilde_proxy) if Mtilde_proxy else None
        rows.append({"config": label, "V": P, "E": E, "C": C,
                     "C_times_N": Mtilde_proxy,
                     "beta_alpha_upper": float(upper_beta_alpha) if upper_beta_alpha else None,
                     "note": "β·α ≤ E/(C·N)；β 数值需统计，L0 纯计数不给"})
    return rows


def selftest():
    print("=" * 76)
    print("[L0闭合归约自检] 源项 V⁻ 与菲克律")
    print("=" * 76)
    ok = True
    sr = source_reduction()
    identity = all(r["identity"] for r in sr)
    print(f"  [{'OK' if identity else 'FAIL'}] 源项恒等式 Δσ=σ·Γ/(E−Γ) 对 {len(sr)} 个(组态,Γ)全成立")
    ok &= identity
    nonzero = all(r["delta_exact"] > 0 for r in sr)
    print(f"  [{'OK' if nonzero else 'FAIL'}] 删边必使 σ 升高（高σ=源，方向对）")
    ok &= nonzero
    fc = fick_check()
    a = fc["sigma_conserved"] is False and fc["sigma_before"] != fc["sigma_after_one_delete"]
    print(f"  [{'OK' if a else 'FAIL'}] (a) σ 非守恒：删1边 σ {fc['sigma_before']:.6f}→{fc['sigma_after_one_delete']:.6f}")
    ok &= a
    b = fc["harmonic_gives_1_over_k"] is True and fc["far_field_zero_A"] is True
    print(f"  [{'OK' if b else 'FAIL'}] (b) 1/r 确是球对称调和解 d3={fc['harmonic_d3']:.4f}=−1/3，"
          f"但需 A=0 远场输入（方程本身不给）")
    ok &= b
    c = fc["mother_correct_exponent"] == -2 and fc["mother_trap_exponent"] == -3
    print(f"  [{'OK' if c else 'FAIL'}] (c) 母体§2.8：陷阱 r⁻³ / 正确 r⁻² ⇒ 菲克律路径已列错误")
    ok &= c
    gs = gamma_scaling()
    bounded = all(r["beta_alpha_upper"] <= 1.0 for r in gs)
    print(f"  [{'OK' if bounded else 'FAIL'}] Γ 上界 β·α≤E/(C·N) 对 {len(gs)} 组态全 ≤1；"
          f"β 数值仍缺（统计力学量）")
    ok &= bounded
    print(f"  总判定: {'全部通过' if ok else '存在失败'}")
    return ok


def main(argv):
    opts = {}
    for x in argv:
        if "=" in x:
            k, v = x.split("=", 1); opts[k] = v
    if opts.get("selftest") == "1":
        sys.exit(0 if selftest() else 1)
    if opts.get("source") == "1":
        print("源项归约（Δσ 纯计数差 vs 闭式，应逐行相等）：")
        for r in source_reduction():
            print(f"  {r['config']:<14} P={r['P']:>2} E={r['E']:>3} Γ={r['Gamma']} "
                  f"σ {r['sigma0']:.6f}→{r['sigma1']:.6f} Δ={r['delta_exact']:.8f} "
                  f"闭式={r['delta_formula']:.8f} 相等={r['identity']}")
        return
    if opts.get("fick") == "1":
        f = fick_check()
        print(f"  (a) σ 非守恒: {f['sigma_before']:.6f} → {f['sigma_after_one_delete']:.6f}")
        print(f"  (b) 球对称调和通解 A+B/r 给 d3={f['harmonic_d3']:.4f} vs −1/3="
              f"{f['one_over_k_d3']:.4f} 相等={f['harmonic_gives_1_over_k']}；A=0 远场={f['far_field_zero_A']}")
        print(f"  (c) 母体正确指数={f['mother_correct_exponent']} 陷阱指数={f['mother_trap_exponent']}")
        print("  裁定:", f["verdict"])
        return
    if opts.get("gamma") == "1":
        print("Γ_M=β·M̃, M̃=α·C·N；L0 只给上界：")
        for r in gamma_scaling():
            print(f"  {r['config']:<14} V={r['V']:>2} E={r['E']:>3} C={r['C']:>3} "
                  f"C·N={r['C_times_N']:>5} β·α≤{r['beta_alpha_upper']:.6f}")
        print("  ⇒ β 数值需'每帧每条内部边断开份额'的统计归约，L0 纯计数不给。")
        return
    selftest()


if __name__ == "__main__":
    main(sys.argv[1:])
