# -*- coding: utf-8 -*-
"""l0_t12_lock.py — T|12 整除锁实验：MATH-021 收口 + EPC P-12 三方案落地。

理论语义（先读 §0 的诚实框架，再谈数字）
----------------------------------------
P0 模型 M0：C_n 环上以跨步 s 采样，落位 p(t) = (s·t) mod n。拍频（可观测周期）

    T = n / gcd(n, s)                        …… [L0 计数]

**T|12 锁**：n = 12 锁死 ⇒ 可观测拍频只能取 T ∈ {1, 2, 3, 4, 6, 12}——恰为 12 的
约数表。**决定正则三角剖分解的是这张约数表，不是 12 本身**（同 `l0_count.forced_N`）。

**诚实框架**：T|n 对一切 n 是**构造性定理**（T = n/gcd(n,s) 的定义即给出整除，平凡
成立）。因此本实验的可检验内容**不是**"T 是否整除 n"，而是**判别力结构**，四条：

  K1 **单点排除**：T = 8 ⟺ 8|n（T=8 只出现在 n 的 8 倍数上）。观测到 T=8 即单点
     排除 n=12，**零归约深度**——一条读数直接否证，不需要任何中间推导。
  K2 **读数类型决定可判定性**：tick 型（无标签计数）读 T=6 ⇒ 候选 n ∈ {6,12,18,…}
     无穷，不可判定；pixel 型（带标签）读轨道间距 g = gcd(n,s) ⇒ n = g·T **唯一**。
  φ  **恒等式**：Σ_{d|n} φ(d) = n（非平凡算术）。在本模型里它有一个采样语义：
     把 n 个 s 按 T 值分桶，桶大小恰为 φ(T)——φ 恒等式 = 采样格按拍频分桶的守恒律。
  E-3 **主动 s 扫描钉 n**：未知 n 下扫 s' = 1..N，max_{s'} T(s') = n（互素 s' 命中时
     T(s') = n）——盲盒 n 可由主动扫描重构。

EPC P-12 三方案对照（本文件三段各自落地）
----------------------------------------
| 方案 | 内容 | 落点 |
|------|------|------|
| E-1  | tick 陪跑（读 T=6 只能列候选集，证明 tick 型不可判定） | `a5_k2` tick 侧 |
| E-2  | pixel 钉 n（带标签读 g ⇒ n=gT 唯一）                  | `a5_k2` pixel 侧 |
| E-3  | 主动扫描钉 s/n（盲盒重构）                            | `a6_e3` |

纪律：纯整数枚举，无浮点、无概率、无"力"，确定性；帧计数语言。
所有数值带四元组（对象 → 计数操作 → 数值 → 约束），层标注 [L0 计数]。

来源声明
--------
P0 M0 的原落地件 `l0_clock_proto.py` 与设计文档 `openSPUM/docs/P0_周期性读数存在性.md`
已于 2026-10 清理移出本仓库（恢复走 git 历史）。本文件按任务规格**内联** M0 核心
（p(t)=(st) mod n，T=n/gcd(n,s)），fixtures 以拍频定义自明复算（数学必然，非经验值）。

用法
----
  python l0_t12_lock.py selftest=1
  python l0_t12_lock.py run=1            # A1~A6 全跑 + 冻结读数四元组表
  python l0_t12_lock.py a=1 .. a=6       # 单项复算
"""

import os
import sys

# ============================================================
# §0 P0 M0 内联（来源：P0_周期性读数存在性.md / l0_clock_proto.py，2026-10 已移出仓库）
# ============================================================
def gcd(a, b):
    """欧几里得 gcd，纯整数。"""
    while b:
        a, b = b, a % b
    return a


def period(n, s):
    """P0 M0 拍频：C_n 环跨步 s 采样 p(t) = (s·t) mod n 的最小正周期。

    四元组：对象 = C_n 环跨步 s 采样轨迹 → 计数操作 = 数 p(t) 回到起点的最小步数
    → 数值 = T = n // gcd(n, s) → 约束 = P0 M0 采样结构。[L0 计数]
    """
    return n // gcd(n, s)


def phi(n):
    """欧拉函数，纯整数计数实现：数 k ∈ [1..n] 中 gcd(k, n) == 1 的个数。

    自验锚：φ(1)=1，φ(12)=4（{1,5,7,11}）。不搬运素数分解证明——只做计数读数。
    """
    return sum(1 for k in range(1, n + 1) if gcd(k, n) == 1)


def divisors(n):
    """n 的全部正约数（升序）。"""
    return [d for d in range(1, n + 1) if n % d == 0]


# fixtures 先行：P0 M0 拍频抽样（原 13 fixtures 的 3 个自明抽样值，定义复算）
FIXTURES = [
    (12, 5, 12),   # gcd(12,5)=1 → T=12
    (12, 6, 2),    # gcd(12,6)=6 → T=2
    (24, 8, 3),    # gcd(24,8)=8 → T=3
]

N_MAX = 48  # 实验全域上界


# ============================================================
# §1 A1 一般锁：T | n 逐格实测（构造性定理的整数闭合）
# ============================================================
def a1_general_lock(n_max=N_MAX):
    """A1：n ∈ [1..n_max] × s ∈ [1..n] 全枚举，断言 T | n 逐格成立。

    四元组：对象 = 采样格 (n,s) 全体 → 计数操作 = 逐格算 T=n/gcd(n,s) 并验 n%T==0
    → 数值 = 1176 格（n_max=48）0 违例 → 约束 = P0 M0。[L0 计数]
    """
    rows, bad = 0, []
    for n in range(1, n_max + 1):
        for s in range(1, n + 1):
            T = period(n, s)
            rows += 1
            if n % T != 0:
                bad.append((n, s, T))
    return {"rows": rows, "bad": bad, "ok": not bad, "n_max": n_max}


# ============================================================
# §2 A2 n=12 锁：拍频集合闭合为 12 的约数表
# ============================================================
def a2_lock12():
    """A2：n=12 全 s 枚举，T 值集合 == {1,2,3,4,6,12}。

    四元组：对象 = C_12 环全跨步 s∈[1..12] → 计数操作 = 收集 {period(12,s)}
    → 数值 = {1,2,3,4,6,12} → 约束 = n=12 锁死。[L0 计数]
    """
    ts = sorted({period(12, s) for s in range(1, 13)})
    want = [1, 2, 3, 4, 6, 12]
    return {"ts": ts, "want": want, "ok": ts == want}


# ============================================================
# §3 A3 K1 单点排除判别器
# ============================================================
def a3_k1(n_max=N_MAX, probes=(8, 24)):
    """A3：对每个探针 t ∈ probes，断言「∃s: T(n,s)=t ⟺ t|n」（n ∈ [1..n_max]）。

    同时产出**读数 → 排除集**映射表：观测到 T=t ⇒ t|n ⇒ 所有非 t 倍数者全排除。
    T=8 命中格：n ∈ {8,16,24,32,40,48}；T=24 命中：n ∈ {24,48}。
    每个命中 n 上恰有 φ(t) 个 s 使 T=t（互素提升计数）——见 `a4`。

    四元组：对象 = 探针读数 T=t 的出现性 → 计数操作 = 全枚举 ∃s 判定并对照 t|n
    → 数值 = 命中/排除两分完全一致 → 约束 = P0 M0 + n_max=48。[L0 计数]
    """
    ok = True
    hits = {}
    for t in probes:
        hit = [n for n in range(1, n_max + 1)
               if any(period(n, s) == t for s in range(1, n + 1))]
        ok &= hit == [n for n in range(1, n_max + 1) if n % t == 0]
        hits[t] = hit
    # 读数 → 排除集映射（全 t 域）
    excl_map = {}
    all_ts = sorted({period(n, s) for n in range(1, n_max + 1)
                     for s in range(1, n + 1)})
    for t in all_ts:
        cand = [n for n in range(1, n_max + 1) if n % t == 0]
        excl_map[t] = {"n_cand": len(cand), "n_excl": n_max - len(cand),
                       "candidates": cand}
    return {"ok": ok, "hits": hits, "excl_map": excl_map, "n_max": n_max,
            "probes": list(probes)}


# ============================================================
# §4 A4 φ 恒等式：Σ_{d|n} φ(d) = n
# ============================================================
def a4_phi_identity(n_max=N_MAX):
    """A4：n ∈ [1..n_max]，Σ_{d|n} φ(d) = n 逐格成立（φ 纯整数计数实现）。

    采样语义（本实验的新读法）：把 n 个 s 按 T 值分桶，使 T=t 的 s 恰有 φ(t) 个
    （s 必形如 s = k·(n/t) 且 gcd(k,t)=1）⇒ Σ_{T|n} φ(T) = n 就是**采样格按拍频
    分桶的守恒律**。n=12 处与 A2 的拍频集合重合：Σ_{T|12} φ(T) = 1+1+2+2+2+4 = 12。

    四元组：对象 = [1..n_max] 全体 n → 计数操作 = 约数上 φ 求和（φ=互素计数）
    → 数值 = 48 格逐格 =n，φ(12)=4 → 约束 = 欧拉恒等式。[L0 计数]
    """
    rows = {}
    ok = True
    for n in range(1, n_max + 1):
        total = sum(phi(d) for d in divisors(n))
        rows[n] = total
        ok &= (total == n)
    # 分桶语义直接实测：n=12 处，使 T=t 的 s 个数 == φ(t)
    bucket12 = {t: sum(1 for s in range(1, 13) if period(12, s) == t)
                for t in divisors(12)}
    ok &= bucket12 == {t: phi(t) for t in divisors(12)}
    return {"ok": ok, "rows": rows, "bucket12": bucket12, "phi1": phi(1),
            "phi12": phi(12), "n_max": n_max}


# ============================================================
# §5 A5 K2 演示：tick 型不可判定 vs pixel 型唯一钉死（EPC E-1 / E-2）
# ============================================================
def a5_k2():
    """A5：n=12、T=6 场景下两种读数类型的可判定性对照（EPC E-1 / E-2）。

    tick 型（无标签计数，E-1 陪跑）：只读 T=6 ⇒ 候选集 {n ≤ 48: 6|n}
      = {6,12,18,24,30,36,42,48}（8 个）；n 无上界 ⇒ 无穷延拓 {6k: k≥1}。
      **不可判定**——读数无法在候选集内做出任何区分。
    pixel 型（带标签，E-2 钉死）：额外读轨道间距标签 g = gcd(n,s) ⇒ n = g·T。
      场景 A：真 n=12、s=2 → T=6、g=2 → n = 2×6 = 12，唯一；
      场景 B：真 n=6、s=1  → T=6、g=1 → n = 1×6 = 6，唯一。
      两个场景 tick 读数相同（都是 T=6），pixel 读数各钉死一个 n。

    四元组：对象 = T=6 场景的读数类型 → 计数操作 = tick 列候选 / pixel 读 g 算 gT
    → 数值 = tick 8 候选（无穷延拓）；pixel g=1→6、g=2→12 唯一 → 约束 = 读数类型
    决定可判定性。[L0 计数]
    """
    tick_candidates = [n for n in range(1, N_MAX + 1) if n % 6 == 0]
    pixel = {
        "A": {"n_true": 12, "s": 2, "T": period(12, 2), "g": gcd(12, 2),
              "n_rec": gcd(12, 2) * period(12, 2)},
        "B": {"n_true": 6, "s": 1, "T": period(6, 1), "g": gcd(6, 1),
              "n_rec": gcd(6, 1) * period(6, 1)},
    }
    ok = (tick_candidates == [6, 12, 18, 24, 30, 36, 42, 48]
          and all(p["T"] == 6 and p["n_rec"] == p["n_true"]
                  for p in pixel.values()))
    return {"tick_candidates": tick_candidates,
            "tick_infinite": "{6k : k ∈ N+}",
            "pixel": pixel, "ok": ok}


# ============================================================
# §6 A6 E-3 主动 s 扫描钉 n（盲盒重构）
# ============================================================
def a6_e3(boxes=(12, 24, 36), s_max=12):
    """A6：对三个"盲盒"n ∈ {12,24,36}（当作未知），主动扫 s' = 1..s_max 收集
    T(s')，断言 n = max_{s'} T(s')；互素 s'（gcd(s',n)=1）命中时 T(s') = n。

    四元组：对象 = 盲盒 n 的主动扫描序列 → 计数操作 = max_{s'∈[1..12]} period(n,s')
    → 数值 = 12 / 24 / 36 全部恢复 → 约束 = 扫描窗口内存在互素 s'（s'=1 恒命中）。
    [L0 计数]
    """
    out, ok = {}, True
    for n in boxes:
        scan = [(s, period(n, s), gcd(n, s)) for s in range(1, s_max + 1)]
        rec = max(t for _, t, _ in scan)
        hits = [s for s, t, g in scan if g == 1]
        ok &= (rec == n) and all(period(n, s) == n for s in hits)
        out[n] = {"scan": scan, "max_T": rec, "coprime_hits": hits}
    return {"boxes": out, "s_max": s_max, "ok": ok}


# ============================================================
# §7 冻结读数四元组表
# ============================================================
def frozen_readouts():
    """全部冻结读数，四元组（对象 → 计数操作 → 数值 → 约束），层标注 [L0 计数]。"""
    r1, r2, r3 = a1_general_lock(), a2_lock12(), a3_k1()
    r4, r5, r6 = a4_phi_identity(), a5_k2(), a6_e3()
    rows = [
        ("F1", "采样格 (n,s)，n∈[1..48]×s∈[1..n]", "逐格 T=n/gcd(n,s) 验 T|n",
         f"{r1['rows']} 格 0 违例", "P0 M0 采样结构"),
        ("F2", "C_12 环全跨步 s∈[1..12]", "收集 {{period(12,s)}}",
         "{1,2,3,4,6,12}", "n=12 锁死 ⇒ T|12"),
        ("F3", "探针读数 T=8 / T=24 的出现性", "全枚举 ∃s 判定 ⟺ t|n",
         f"T=8 命中 {r3['hits'][8]}；T=24 命中 {r3['hits'][24]}",
         "K1 单点排除，零归约深度"),
        ("F4", "[1..48] 全体 n", "Σ_{{d|n}} φ(d)，φ=互素计数",
         f"48 格逐格 =n；φ(1)={r4['phi1']}，φ(12)={r4['phi12']}",
         "欧拉恒等式 = 拍频分桶守恒律"),
        ("F5", "T=6 场景 tick 读数", "{{n≤48: 6|n}}",
         f"{r5['tick_candidates']}（无穷延拓 {{6k}}）", "tick 型不可判定"),
        ("F6", "T=6 场景 pixel 读数", "n = g·T，g=gcd(n,s)",
         "g=1→n=6；g=2→n=12（各唯一）", "pixel 型可判定（E-2）"),
        ("F7", "盲盒 n∈{12,24,36} 主动扫描", "max_{{s'∈[1..12]}} T(s')",
         f"恢复 {{ {', '.join(str(b) for b in sorted(r6['boxes']))} }}",
         "互素 s' 命中 T=n（E-3）"),
    ]
    return rows, {"a1": r1, "a2": r2, "a3": r3, "a4": r4, "a5": r5, "a6": r6}


# ============================================================
# §8 自检
# ============================================================
def verify():
    # ⓪ fixtures 先行：拍频抽样 + φ/gcd 自验锚
    for n, s, want in FIXTURES:
        got = period(n, s)
        assert got == want, ("fixture", n, s, got, want)
    assert gcd(48, 18) == 6 and gcd(12, 8) == 4
    assert phi(1) == 1, phi(1)
    assert phi(12) == 4, phi(12)

    r1 = a1_general_lock()
    assert r1["ok"] and r1["rows"] == N_MAX * (N_MAX + 1) // 2, r1["bad"][:3]

    r2 = a2_lock12()
    assert r2["ok"], r2

    r3 = a3_k1()
    assert r3["ok"], r3["hits"]
    assert r3["hits"][8] == [8, 16, 24, 32, 40, 48], r3["hits"][8]
    assert r3["hits"][24] == [24, 48], r3["hits"][24]
    assert all(v["n_cand"] + v["n_excl"] == N_MAX for v in r3["excl_map"].values())

    r4 = a4_phi_identity()
    assert r4["ok"] and r4["phi1"] == 1 and r4["phi12"] == 4, r4["phi12"]
    assert r4["bucket12"] == {1: 1, 2: 1, 3: 2, 4: 2, 6: 2, 12: 4}, r4["bucket12"]

    r5 = a5_k2()
    assert r5["ok"], r5

    r6 = a6_e3()
    assert r6["ok"], r6["boxes"]
    assert all(b["max_T"] == n for n, b in r6["boxes"].items())
    return True


def selftest():
    verify()
    print("l0_t12_lock selftest: 全部通过")
    print("  ⓪ fixtures 先行：P0 M0 拍频抽样 (12,5)→12 / (12,6)→2 / (24,8)→3；φ(1)=1、φ(12)=4")
    print("  ① A1 一般锁：n∈[1..48]×s∈[1..n] 全枚举 1176 格，T|n 逐格成立（构造性闭合）")
    print("  ② A2 n=12 锁：全 s 拍频集合 == {1,2,3,4,6,12}（12 的约数表实测闭合）")
    print("  ③ A3 K1 单点排除：T=8 ⟺ 8|n（命中 {8,16,24,32,40,48}）；T=24 ⟺ 24|n（命中 {24,48}）")
    print("  ④ A4 φ 恒等式：Σ_{d|n} φ(d)=n 逐格成立；n=12 分桶 {1:1,2:1,3:2,4:2,6:2,12:4} = 拍频分桶守恒律")
    print("  ⑤ A5 K2：tick 型 T=6 → 8 候选（无穷延拓，不可判定）；pixel 型 g=1→6、g=2→12 唯一钉死")
    print("  ⑥ A6 E-3 盲盒扫描：n∈{12,24,36} 全部由 max T(s') 恢复（互素 s' 命中）")
    return True


# ============================================================
# §9 CLI
# ============================================================
def _kv(argv):
    d = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            d[k] = v
    return d


def _print_excl_map(m):
    print("  读数 → 排除集映射（观测 T=t ⇒ t|n ⇒ 非 t 倍数者全排除，n≤48）：")
    for t, v in m.items():
        note = ""
        if t in (8, 24):
            note = f"  ← K1 探针，候选 {v['candidates']}"
        print(f"    T={t:<3} 候选 {v['n_cand']:>2} 个，排除 {v['n_excl']:>2} 个{note}")


def run():
    rows, res = frozen_readouts()
    print("=" * 78)
    print("[T|12 整除锁实验] 纯整数枚举 · 确定性 · 无浮点无概率 | MATH-021 收口 + EPC P-12")
    print("=" * 78)
    r1, r2, r3 = res["a1"], res["a2"], res["a3"]
    r4, r5, r6 = res["a4"], res["a5"], res["a6"]
    print(f"A1 一般锁      : {r1['rows']} 格（n∈[1..48]×s∈[1..n]），T|n 逐格成立，"
          f"违例 {len(r1['bad'])} [{('OK' if r1['ok'] else 'FAIL')}]")
    print(f"A2 n=12 锁     : 全 s 拍频集合 {r2['ts']} == {r2['want']} "
          f"[{('OK' if r2['ok'] else 'FAIL')}]")
    print(f"A3 K1 判别器   : T=8 ⟺ 8|n（命中 {r3['hits'][8]}）；"
          f"T=24 ⟺ 24|n（命中 {r3['hits'][24]}) [{('OK' if r3['ok'] else 'FAIL')}]")
    _print_excl_map(r3["excl_map"])
    print(f"A4 φ 恒等式    : Σ_{{d|n}} φ(d)=n 逐格成立（n∈[1..48]）；"
          f"φ(1)={r4['phi1']} φ(12)={r4['phi12']}；n=12 分桶 {r4['bucket12']} "
          f"[{('OK' if r4['ok'] else 'FAIL')}]")
    print(f"A5 K2 演示     : tick 型 T=6 → 候选 {r5['tick_candidates']}"
          f"（{r5['tick_infinite']}，不可判定）")
    for k, p in sorted(r5["pixel"].items()):
        print(f"                 pixel 型 场景{k}: 真n={p['n_true']} s={p['s']} "
              f"→ T={p['T']} g={p['g']} → n=gT={p['n_rec']} 唯一 "
              f"[{('OK' if p['n_rec'] == p['n_true'] else 'FAIL')}]")
    print(f"A6 E-3 盲盒扫描: 扫 s'=1..12，n = max T(s') [{('OK' if r6['ok'] else 'FAIL')}]")
    for n in sorted(r6["boxes"]):
        b = r6["boxes"][n]
        print(f"    盲盒 {n}: T(s') 序列 {[t for _, t, _ in b['scan']]} → max={b['max_T']}，"
              f"互素命中 s'={b['coprime_hits']}")
    print("-" * 78)
    print("冻结读数（四元组：对象 → 计数操作 → 数值 → 约束）[L0 计数]：")
    for fid, obj, op, val, con in rows:
        print(f"  {fid} | {obj} → {op} → {val} → 约束：{con}")
    print("-" * 78)
    print("判别力判语：K1 单点排除闭合（T=8 一票否证 n=12）；K2 闭合（tick 不可判定"
          " / pixel 唯一）；φ 恒等式闭合（= 拍频分桶守恒律）；E-3 闭合（主动扫描重构 n）。")
    print("诚实框架：T|n 为构造性定理（平凡成立），本实验可检验内容 = 判别力结构。")
    print(f"总判 [{('OK' if all(r['ok'] for r in res.values()) else 'FAIL')}]")
    return res


def main(argv):
    kv = _kv(argv)
    if "selftest" in kv:
        selftest()
        return
    if "run" in kv:
        run()
        return
    which = kv.get("a", "")
    fns = {"1": a1_general_lock, "2": a2_lock12, "3": a3_k1,
           "4": a4_phi_identity, "5": a5_k2, "6": a6_e3}
    if which in fns:
        print(f"a{which} = {fns[which]()}")
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
