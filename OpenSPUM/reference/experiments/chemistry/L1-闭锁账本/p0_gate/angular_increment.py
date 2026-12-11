# -*- coding: utf-8 -*-
"""角向增量 2(n+1) 的拓扑定义枚举（增量 D）

本体链条（全程不使用球谐函数 / SO(3) / 量子数 l —— 证明.md §5 明令禁止）：
    第 m 层测地三角面 —— 证明.md 式(14) 的构造：每条边 m 等分 → 边上恰好 m+1 个格点
    面内行规模        —— 1, 2, ..., m+1（行数 = m+1，最长行 = m+1）
    面格点总数        —— Δ(m+1) = (m+1)(m+2)/2
    体态数            —— 2 · Δ(M) = M(M+1)   （因子 2 = 手性 L/D 两重覆盖）
    边态数            —— 2 · (m+1)            （因子 2 = 手性 L/D）

统一读法：
    base(n)     = Σ_{M=1..n} bulk_term(M) = 2T_n
    intruder(n) = edge_term(n) = 2(n+1)
    p15(n)      = base(n) + intruder(n)

判定与判据全文见 角向增量拓扑定义.md。
运行：python angular_increment.py          → 打印夹具 + 候选审计 + 判定
      python angular_increment.py --json   → 只打印 JSON 报告
"""

import json
import math
import os
import sys

MAGIC = [2, 8, 20, 28, 50, 82, 126]          # 核幻数（闭合壳累积填充数）
INTRUDER = [28, 50, 82, 126]                 # 四个侵入壳幻数
RANGE_LO, RANGE_HI = 2, 126
SPAN = RANGE_HI - RANGE_LO + 1               # 可用整数个数 125
MCOUNT = len(MAGIC)
DEFAULT_NMAX = 8

_HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_DIR = os.path.join(_HERE, "outputs")


# ============================================================================
# 1. 目标常量
# ============================================================================
def magic_numbers():
    """核幻数（闭合壳的累积核子数）。"""
    return list(MAGIC)


def intruder_targets():
    """四个侵入壳幻数。"""
    return list(INTRUDER)


# ============================================================================
# 2. 面格点计数（SPUM 原生：测地三角面的格点阵列）
# ============================================================================
def face_rows(m):
    """第 m 层三角面的格点行规模（从 1 递增到 m+1）。"""
    # --- S1 空输入守卫 ---
    if m <= 0:
        return []
    # --- S2 行规模 ---
    return [i + 1 for i in range(m + 1)]


def face_points(m):
    """第 m 层单个三角面的格点总数 = Δ(m+1) = (m+1)(m+2)/2。"""
    if m <= 0:
        return 0
    return (m + 1) * (m + 2) // 2


def edge_points(m):
    """第 m 层一条测地边上的格点数 = m+1（每边 m 等分）。"""
    if m <= 0:
        return 0
    return m + 1


def face_row_count(m):
    """第 m 层面内平行行数 = m+1。"""
    return edge_points(m)


def longest_row_points(m):
    """第 m 层面内最长行的格点数 = m+1。"""
    return edge_points(m)


def radial_layers(m):
    """[非角向对照] 第 m 层的径向层数 = m+1（层号 0..m）。"""
    return edge_points(m)


def geo_increment_column(m):
    """[候选·剔除] 测地增量 20m-10 的单一角向列格点数 = 2m-1。"""
    if m <= 0:
        return 0
    return 2 * m - 1


def defect_units(m):
    """[候选·剔除] 单个节点的度亏损单位数，恒 1（与层号无关）。"""
    if m <= 0:
        return 0
    return 1


# ============================================================================
# 3. 统一读法：体项（累积）+ 边项（侵入）
# ============================================================================
def bulk_term(M):
    """第 M 层的体态数 = 2 · Δ(M) = M(M+1)。"""
    if M <= 0:
        return 0
    return M * (M + 1)


def edge_term(n):
    """第 n 层的边态数 = 2 · (n+1)。"""
    if n <= 0:
        return 0
    return 2 * (n + 1)


def base_sum(n):
    """第 1..n 层体态数的累积。"""
    if n <= 0:
        return 0
    return sum(bulk_term(M) for M in range(1, n + 1))


def two_tetrahedral(n):
    """两倍四面体数 n(n+1)(n+2)/3。"""
    if n <= 0:
        return 0
    return n * (n + 1) * (n + 2) // 3


def p15(n):
    """统一读法的核物理链接序列项 = base_sum(n) + edge_term(n)。"""
    if n <= 0:
        return 0
    return base_sum(n) + edge_term(n)


def p15_seq(nmax):
    """p15 在 1..nmax 上的列表。"""
    if nmax <= 0:
        return []
    return [p15(n) for n in range(1, nmax + 1)]


def oscillator_cumul(nmax):
    """[对照基准·非 SPUM] 三维谐振子累积简并度 Σ_{N<n}(N+1)(N+2)。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 逐项累积 ---
    acc = 0
    out = []
    for N in range(nmax):
        acc += (N + 1) * (N + 2)
        out.append(acc)
    return out


def base_vs_oscillator(nmax):
    """base_sum 逐项是否与对照基准恒等。"""
    # --- S1 空输入守卫（优先于空列表相等的数学事实） ---
    if nmax <= 0:
        return False
    # --- S2 逐项比对 ---
    return [base_sum(k) for k in range(1, nmax + 1)] == oscillator_cumul(nmax)


# ============================================================================
# 4. 审计工具
# ============================================================================
def in_range(seq, lo=RANGE_LO, hi=RANGE_HI):
    """取序列中落入闭区间 [lo, hi] 的项，保持原顺序。"""
    if not seq:
        return []
    return [x for x in seq if lo <= x <= hi]


def hit_list(seq, targets):
    """返回 targets 中出现在 seq 里的项，顺序按 targets 的先后。"""
    if not seq or not targets:
        return []
    pool = set(seq)
    return [t for t in targets if t in pool]


def null_expected(k, span=SPAN, mcount=MCOUNT):
    """零假设下的期望命中数 = mcount * k / span。"""
    if span <= 0 or k <= 0:
        return 0.0
    return mcount * k / span


def hyper_p_atleast(h, k, span=SPAN, mcount=MCOUNT):
    """超几何分布尾概率 P(X >= h)。"""
    k = min(k, span)
    if k <= 0 or h <= 0:
        return 1.0
    if h > min(mcount, k):
        return 0.0
    tot = math.comb(span, k)
    p = 0.0
    for x in range(h, min(mcount, k) + 1):
        rb = k - x
        if rb < 0 or rb > span - mcount:
            continue
        p += math.comb(mcount, x) * math.comb(span - mcount, rb) / tot
    return p


def audit_p15(nmax=DEFAULT_NMAX):
    """统一读法序列的完整审计。"""
    # --- S1 截取 ---
    seq = in_range(p15_seq(nmax))
    # --- S2 命中 ---
    hits = hit_list(seq, magic_numbers())
    k = len(seq)
    # --- S3 三重读数 ---
    return {
        "seq_in_range": seq,
        "hits": hits,
        "k": k,
        "n_hit": len(hits),
        "expected": null_expected(k),
        "p_value": hyper_p_atleast(len(hits), k),
    }


# ============================================================================
# 5. 候选枚举与判定
# ============================================================================
def candidate_table(nmax=DEFAULT_NMAX):
    """候选角向计数表：逐条判它是否天然等于 n+1。"""
    pool = [
        ("测地边格点数", edge_points, True),
        ("面内行数", face_row_count, True),
        ("面内最长行格点数", longest_row_points, True),
        ("径向层数", radial_layers, False),
        ("测地增量单列格点数", geo_increment_column, True),
        ("度亏损单位数", defect_units, False),
    ]
    rows = []
    for (tag, fn, is_ang) in pool:
        rows.append({
            "tag": tag,
            "f": fn,
            "is_angular": is_ang,
            "match": match_target(fn, nmax),
        })
    return rows


def match_target(f, nmax=DEFAULT_NMAX):
    """f(n) 是否对 n = 1..nmax 全部等于 n+1。"""
    if nmax <= 0:
        return False
    return all(f(n) == n + 1 for n in range(1, nmax + 1))


def angular_source_verdict(nmax=DEFAULT_NMAX):
    """角向出处判定。"""
    rows = candidate_table(nmax)
    matched = [r["tag"] for r in rows if r["match"]]
    rejected = [r["tag"] for r in rows if not r["match"]]
    nonzero = len([r for r in rows if r["match"] and r["is_angular"]])
    return {
        "matched_tags": matched,
        "rejected": rejected,
        "nonzero_matches": nonzero,
        "all_match": nonzero >= 1,
        "verdict": "有原生角向出处" if nonzero >= 1 else "无原生角向出处",
    }


def growth_orders(nmax=DEFAULT_NMAX):
    """体项与边项的增长阶对比。"""
    if nmax <= 0:
        return {"bulk": [], "edge": [], "note": "体项二次增长、边项线性增长"}
    return {
        "bulk": [bulk_term(M) for M in range(1, nmax + 1)],
        "edge": [edge_term(n) for n in range(1, nmax + 1)],
        "note": "体项二次增长、边项线性增长",
    }


def verdict_summary(nmax=DEFAULT_NMAX):
    """判定汇总。"""
    a = audit_p15(nmax)
    return {
        "nmax": nmax,
        "p15": p15_seq(nmax),
        "p15_in_range": a["seq_in_range"],
        "hits": a["hits"],
        "k": a["k"],
        "n_hit": a["n_hit"],
        "expected": a["expected"],
        "p_value": a["p_value"],
        "base_equals_oscillator": base_vs_oscillator(nmax),
        "angular": angular_source_verdict(nmax),
        "growth": growth_orders(nmax),
    }


# ============================================================================
# 6. 夹具（工作流 §5 第①级）
# ============================================================================
def verify_fixtures():
    """按 spec §4 的 19 条夹具逐一断言，返回 (ok, total, log)。"""
    log = []

    def _chk(tag, fn):
        try:
            ok = bool(fn())
        except Exception as exc:                      # noqa: BLE001
            ok = False
            tag = tag + " <%s: %s>" % (type(exc).__name__, exc)
        log.append("%s %s" % ("[ok]" if ok else "[XX]", tag))
        return 1 if ok else 0

    ok = 0
    total = 19
    ok += _chk("F1  face_rows(3)",
               lambda: face_rows(3) == [1, 2, 3, 4])
    ok += _chk("F2  face_rows(0)",
               lambda: face_rows(0) == [])
    ok += _chk("F3  face_points",
               lambda: face_points(4) == 15 and face_points(0) == 0)
    ok += _chk("F4  edge_points",
               lambda: edge_points(5) == 6 and edge_points(-1) == 0)
    ok += _chk("F5  bulk_term",
               lambda: bulk_term(6) == 42 and bulk_term(0) == 0)
    ok += _chk("F6  edge_term(5)",
               lambda: edge_term(5) == 12)
    ok += _chk("F7  base_sum",
               lambda: base_sum(6) == 112 and base_sum(0) == 0
               and two_tetrahedral(6) == 112)
    ok += _chk("F8  p15_seq(8)",
               lambda: p15_seq(8) == [6, 14, 28, 50, 82, 126, 184, 258]
               and p15_seq(0) == [])
    ok += _chk("F9  oscillator_cumul(6)",
               lambda: oscillator_cumul(6) == [2, 8, 20, 40, 70, 112])
    ok += _chk("F10 base_vs_oscillator",
               lambda: base_vs_oscillator(8) is True and base_vs_oscillator(0) is False)
    ok += _chk("F11 in_range / hit_list",
               lambda: in_range([6, 14, 28, 50, 82, 126, 184]) == [6, 14, 28, 50, 82, 126]
               and hit_list([6, 14, 28, 50, 82, 126], intruder_targets()) == [28, 50, 82, 126])
    ok += _chk("F12 null_expected",
               lambda: abs(null_expected(6) - 0.336) < 1e-12 and null_expected(0) == 0.0)
    ok += _chk("F13 hyper_p_atleast",
               lambda: abs(hyper_p_atleast(4, 6) - 0.0000520378) < 1e-9
               and hyper_p_atleast(0, 6) == 1.0 and hyper_p_atleast(4, 0) == 1.0)
    ok += _chk("F14 audit_p15(8)",
               lambda: audit_p15(8)["k"] == 6 and audit_p15(8)["n_hit"] == 4
               and audit_p15(8)["hits"] == [28, 50, 82, 126])
    ok += _chk("F15 match_target",
               lambda: match_target(lambda m: m + 1, 6) is True
               and match_target(lambda m: 2 * m - 1, 6) is False)
    ok += _chk("F16 candidate_table(6)",
               lambda: len(candidate_table(6)) == 6
               and len([r for r in candidate_table(6) if r["match"]]) == 4)
    ok += _chk("F17 angular_source_verdict(6)",
               lambda: angular_source_verdict(6)["nonzero_matches"] == 3
               and angular_source_verdict(6)["all_match"] is True
               and angular_source_verdict(6)["verdict"] == "有原生角向出处")
    ok += _chk("F18 growth_orders(3)",
               lambda: growth_orders(3)["bulk"] == [2, 6, 12]
               and growth_orders(3)["edge"] == [4, 6, 8])
    ok += _chk("F19 verdict_summary(8)",
               lambda: verdict_summary(8)["p15"] == [6, 14, 28, 50, 82, 126, 184, 258]
               and verdict_summary(8)["n_hit"] == 4
               and verdict_summary(8)["base_equals_oscillator"] is True)
    return ok, total, log


# ============================================================================
# 7. 运行
# ============================================================================
def run_gate(nmax=DEFAULT_NMAX):
    """跑完整闸门，返回报告 dict。"""
    return {
        "nmax": nmax,
        "target_magic": magic_numbers(),
        "intruder_targets": intruder_targets(),
        "face_structure": {
            "face_rows": {str(m): face_rows(m) for m in range(1, 7)},
            "face_points": {str(m): face_points(m) for m in range(1, 7)},
            "edge_points": {str(m): edge_points(m) for m in range(1, 7)},
        },
        "unified_reading": {
            "bulk_term": {str(M): bulk_term(M) for M in range(1, 9)},
            "edge_term": {str(n): edge_term(n) for n in range(1, 9)},
            "base_sum": {str(n): base_sum(n) for n in range(1, 9)},
        },
        "summary": verdict_summary(nmax),
    }


def main():
    nmax = DEFAULT_NMAX
    if "--json" in sys.argv:
        print(json.dumps(run_gate(nmax), ensure_ascii=False, indent=2))
        return
    print("=" * 88)
    print("夹具验证（工作流 §5 第①级）")
    print("=" * 88)
    ok, total, log = verify_fixtures()
    for line in log:
        print("  " + line)
    print("  -> %d/%d 通过" % (ok, total))
    print()

    s = verdict_summary(nmax)
    print("=" * 88)
    print("一、候选角向计数（目标：天然等于 n+1）")
    print("=" * 88)
    for r in candidate_table(nmax):
        vals = [r["f"](n) for n in range(1, 7)]
        print("  %-14s n=1..6 %-22s 角向=%-5s match=%s"
              % (r["tag"], str(vals), r["is_angular"], r["match"]))
    print()
    a = s["angular"]
    print("  命中（数值等于 n+1）: %s" % a["matched_tags"])
    print("  其中角向计数            : %d 条  →  判定: %s"
          % (a["nonzero_matches"], a["verdict"]))
    print("  被剔除                  : %s" % a["rejected"])
    print()

    print("=" * 88)
    print("二、统一读法（体项累积 + 边项）")
    print("=" * 88)
    print("  层 M     体态数 M(M+1)     层 n     边态数 2(n+1)")
    for M in range(1, 7):
        print("   %2d          %3d            %2d          %3d"
              % (M, bulk_term(M), M, edge_term(M)))
    print()
    print("  n   base=2T_n   侵入=2(n+1)   p15(n)   幻数?")
    for n in range(1, nmax + 1):
        v = p15(n)
        print("  %d     %4d       %3d         %4d      %s"
              % (n, base_sum(n), edge_term(n), v,
                 "命中" if v in MAGIC else "-"))
    print()

    print("=" * 88)
    print("三、判定")
    print("=" * 88)
    print("  P15 域内序列 : %s" % s["p15_in_range"])
    print("  命中         : %s  (%d/%d)" % (s["hits"], s["n_hit"], s["k"]))
    print("  期望 / p     : %.4f / %.8f" % (s["expected"], s["p_value"]))
    print("  base 与谐振子累积恒等 : %s" % s["base_equals_oscillator"])
    print()
    print("=" * 88)
    print("报告已写出: %s" % os.path.join(_OUT_DIR, "angular_increment_report.json"))


if __name__ == "__main__":
    if not os.path.isdir(_OUT_DIR):
        os.makedirs(_OUT_DIR)
    report = run_gate(DEFAULT_NMAX)
    with open(os.path.join(_OUT_DIR, "angular_increment_report.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    main()