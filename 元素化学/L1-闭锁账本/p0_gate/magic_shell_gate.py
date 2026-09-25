# -*- coding: utf-8 -*-
"""幻数闸门：把 SPUM 能给出的"壳层序列"逐条与核幻数对照，判定是否存在自洽匹配。

本体链条（无一处引入量子力学）：
    壳层容量 2n^2      —— 证明.md §3（12 拓扑扇区 + 球壳面积 + 自抑制修正）
    测地顶点 10n^2+2   —— 证明.md 式(14)（正二十面体测地细分的离散顶点数）
    测地增量 20n-10    —— S(n) - S(n-1)
    Mackay 完整壳       —— 1 + Σ_{k<=n} (10k^2+2)（二十面体团簇的完整壳原子数）
    Σ2k^2 累积          —— 壳层容量的累积和（= 闭合壳的"填充总数"）

对照目标：
    核幻数 2, 8, 20, 28, 50, 82, 126 —— 按定义是"闭合壳的累积填充数"，不是"单壳容量"。

判据（本文件的核心）：
    同一组数字在两种语义下含义不同——
      单壳层语义：第 n 层能装多少个
      累积语义  ：装到第 n 层一共多少个
    核幻数属累积语义。因此只有累积语义序列命中的数字才算**结构匹配**；
    只被单壳层序列命中的数字记作**跨语义巧合**，不计入判定。

运行：python magic_shell_gate.py            → 打印夹具 + 审计 + 判定
      python magic_shell_gate.py --json     → 只打印 JSON 报告
"""

import json
import os
import sys

# --- 常量 ---
MAGIC = [2, 8, 20, 28, 50, 82, 126]   # 核幻数（闭合壳累积填充数）
DEFAULT_NMAX = 8                       # 序列枚举的最大层数

_HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_DIR = os.path.join(_HERE, "outputs")


# ============================================================================
# 1. 对照目标
# ============================================================================
def magic_numbers():
    """核幻数（闭合壳的累积核子数）。"""
    return list(MAGIC)


# ============================================================================
# 2. SPUM 候选序列
# ============================================================================
def seq_shell_2n2(nmax):
    """SPUM 壳层容量 2n^2（单壳层语义）。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 逐层容量 ---
    return [2 * n * n for n in range(1, nmax + 1)]


def seq_cumul_2n2(nmax):
    """SPUM 壳层容量的累积和 Σ_{k<=n} 2k^2 = n(n+1)(2n+1)/3（累积语义）。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 闭式累积 ---
    return [n * (n + 1) * (2 * n + 1) // 3 for n in range(1, nmax + 1)]


def seq_geodesic_vertices(nmax):
    """正二十面体测地细分顶点总数 10n^2+2（单壳层语义）。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 闭式 ---
    return [10 * n * n + 2 for n in range(1, nmax + 1)]


def seq_geodesic_increment(nmax):
    """测地细分逐层增量 S(n) - S(n-1) = 20n - 10（单壳层语义）。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 闭式 ---
    return [20 * n - 10 for n in range(1, nmax + 1)]


def seq_mackay_cluster(nmax):
    """Mackay 二十面体完整壳团簇原子数 1 + Σ_{k<=n}(10k^2+2)（累积语义）。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 带中心球的累积和 ---
    acc = 1
    out = []
    for n in range(1, nmax + 1):
        acc += 10 * n * n + 2
        out.append(acc)
    return out


def seq_oscillator_cumul(nmax):
    """[对照基准] 三维各向同性谐振子（含自旋）累积简并度 Σ_{N<n}(N+1)(N+2)。"""
    # --- S1 空输入守卫 ---
    if nmax <= 0:
        return []
    # --- S2 累积 ---
    acc = 0
    out = []
    for N in range(nmax):
        acc += (N + 1) * (N + 2)
        out.append(acc)
    return out


# ============================================================================
# 3. 交集与审计
# ============================================================================
def intersect_sorted(values, targets):
    """取交集，按 targets 的顺序排列（每个值只出现一次）。"""
    # --- S1 空输入守卫 ---
    if not values or not targets:
        return []
    # --- S2 按 targets 顺序筛选 ---
    pool = set(values)
    return [t for t in targets if t in pool]


def audit(nmax=DEFAULT_NMAX):
    """把 SPUM 候选序列按两种语义分组，逐条与幻数求交。"""
    # --- S1 单壳层语义组（每层容量/每层顶点） ---
    per_shell = {
        "2n^2壳层容量": intersect_sorted(seq_shell_2n2(nmax), magic_numbers()),
        "测地顶点10n^2+2": intersect_sorted(seq_geodesic_vertices(nmax), magic_numbers()),
        "测地增量20n-10": intersect_sorted(seq_geodesic_increment(nmax), magic_numbers()),
    }
    # --- S2 累积语义组（闭合壳填充总数） ---
    cumulative = {
        "Σ2k^2累积": intersect_sorted(seq_cumul_2n2(nmax), magic_numbers()),
        "Mackay完整壳": intersect_sorted(seq_mackay_cluster(nmax), magic_numbers()),
    }
    # --- S3 对照基准（非 SPUM） ---
    control = intersect_sorted(seq_oscillator_cumul(nmax), magic_numbers())
    # --- S4 并集展开（注意：dict.values() 是 list of list，必须先展平再求并） ---
    pool = set()
    for hits in list(per_shell.values()) + list(cumulative.values()):
        pool.update(hits)
    union_hits = [m for m in magic_numbers() if m in pool]
    # --- S5 未命中 ---
    missed = [m for m in magic_numbers() if m not in pool]
    # --- S6 覆盖率 ---
    coverage = len(union_hits) / float(len(magic_numbers()))
    return {
        "per_shell": per_shell,
        "cumulative": cumulative,
        "control": control,
        "union_hits": union_hits,
        "missed": missed,
        "coverage": coverage,
    }


def consistent_reading_hits(nmax=DEFAULT_NMAX):
    """唯一自洽读法（累积语义）下的命中：只有累积序列与幻数可比。"""
    # --- S1 两个累积语义序列各自求交 ---
    hits = set(intersect_sorted(seq_cumul_2n2(nmax), magic_numbers()))
    hits.update(intersect_sorted(seq_mackay_cluster(nmax), magic_numbers()))
    # --- S2 按幻数顺序返回 ---
    return [m for m in magic_numbers() if m in hits]


def cross_semantic_coincidence(nmax=DEFAULT_NMAX):
    """跨语义巧合：只被单壳层序列命中、不被累积序列命中的幻数。"""
    # --- S1 单壳层语义并集 ---
    a = audit(nmax)
    pool = set()
    for hits in a["per_shell"].values():
        pool.update(hits)
    # --- S2 扣掉累积语义命中 ---
    consistent = set(consistent_reading_hits(nmax))
    return [m for m in magic_numbers() if m in pool and m not in consistent]


def gate_verdict(nmax=DEFAULT_NMAX):
    """闸门判定：一致读法下幻数是否被完全命中。"""
    # --- S1 取两份读数 ---
    a = audit(nmax)
    consistent = consistent_reading_hits(nmax)
    # --- S2 缺失清单 ---
    missing = [m for m in magic_numbers() if m not in set(consistent)]
    # --- S3 判定 ---
    verdict = "MATCH" if len(missing) == 0 else "GAP"
    return {
        "verdict": verdict,
        "spum_hits": a["union_hits"],
        "spum_coverage": a["coverage"],
        "consistent_hits": consistent,
        "consistent_coverage": len(consistent) / float(len(magic_numbers())),
        "cross_semantic": cross_semantic_coincidence(nmax),
        "missing": missing,
    }


# ============================================================================
# 4. 夹具（工作流 §5 第①级）
# ============================================================================
def verify_fixtures():
    """按 spec §4 的 12 条夹具逐一断言，返回 (ok, total, log)。"""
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
    total = 12
    ok += _chk("F1  seq_shell_2n2(8)",
               lambda: seq_shell_2n2(8) == [2, 8, 18, 32, 50, 72, 98, 128])
    ok += _chk("F2  seq_cumul_2n2(8)",
               lambda: seq_cumul_2n2(8) == [2, 10, 28, 60, 110, 182, 280, 408])
    ok += _chk("F3  seq_geodesic_vertices(6)",
               lambda: seq_geodesic_vertices(6) == [12, 42, 92, 162, 252, 362])
    ok += _chk("F4  seq_geodesic_increment(5)",
               lambda: seq_geodesic_increment(5) == [10, 30, 50, 70, 90])
    ok += _chk("F5  seq_mackay_cluster(6)",
               lambda: seq_mackay_cluster(6) == [13, 55, 147, 309, 561, 923])
    ok += _chk("F6  seq_oscillator_cumul(6)",
               lambda: seq_oscillator_cumul(6) == [2, 8, 20, 40, 70, 112])
    ok += _chk("F7  intersect 2n^2",
               lambda: intersect_sorted([2, 8, 18, 32, 50], magic_numbers()) == [2, 8, 50])
    ok += _chk("F8  intersect Σ2k^2",
               lambda: intersect_sorted([2, 10, 28, 60, 110], magic_numbers()) == [2, 28])
    ok += _chk("F9  intersect 测地顶点",
               lambda: intersect_sorted([12, 42, 92, 162], magic_numbers()) == [])
    ok += _chk("F10 空输入",
               lambda: seq_shell_2n2(0) == []
               and seq_cumul_2n2(-3) == []
               and seq_mackay_cluster(0) == []
               and seq_geodesic_vertices(0) == []
               and intersect_sorted([], magic_numbers()) == []
               and intersect_sorted([1, 2], []) == [])
    ok += _chk("F11 audit(8)",
               lambda: audit(8)["union_hits"] == [2, 8, 28, 50]
               and audit(8)["missed"] == [20, 82, 126]
               and abs(audit(8)["coverage"] - 4.0 / 7.0) < 1e-9
               and audit(8)["control"] == [2, 8, 20])
    ok += _chk("F12 verdict(8)",
               lambda: consistent_reading_hits(8) == [2, 28]
               and gate_verdict(8)["verdict"] == "GAP"
               and gate_verdict(8)["missing"] == [8, 20, 50, 82, 126]
               and gate_verdict(8)["cross_semantic"] == [8, 50])
    return ok, total, log


# ============================================================================
# 5. 运行
# ============================================================================
def run_gate(nmax=DEFAULT_NMAX):
    """跑完整闸门，返回报告 dict。"""
    return {
        "nmax": nmax,
        "target": magic_numbers(),
        "sequences": {
            "2n^2壳层容量(单壳)": seq_shell_2n2(nmax),
            "Σ2k^2累积(累积)": seq_cumul_2n2(nmax),
            "测地顶点10n^2+2(单壳)": seq_geodesic_vertices(nmax),
            "测地增量20n-10(单壳)": seq_geodesic_increment(nmax),
            "Mackay完整壳(累积)": seq_mackay_cluster(nmax),
            "对照_谐振子累积": seq_oscillator_cumul(nmax),
        },
        "audit": audit(nmax),
        "verdict": gate_verdict(nmax),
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
    v = report["verdict"]
    a = report["audit"]
    if not as_json:
        print("")
        print("=" * 74)
        print("幻数审计（nmax=%d）" % report["nmax"])
        print("=" * 74)
        print("目标幻数              : %s" % report["target"])
        print("单壳层语义序列命中     :")
        for k, hits in a["per_shell"].items():
            print("    %-20s -> %s" % (k, hits))
        print("累积语义序列命中       :")
        for k, hits in a["cumulative"].items():
            print("    %-20s -> %s" % (k, hits))
        print("对照（谐振子累积）     : %s" % a["control"])
        print("")
        print("SPUM 全序列并集命中    : %s   （%d/%d）" % (a["union_hits"], len(a["union_hits"]), len(report["target"])))
        print("未命中                 : %s" % a["missed"])
        print("")
        print("一致读法（累积语义）命中: %s   （%d/%d）" % (v["consistent_hits"], len(v["consistent_hits"]), len(report["target"])))
        print("跨语义巧合（不计入判定）: %s" % v["cross_semantic"])
        print("缺失                   : %s" % v["missing"])
        print("")
        print("判定                   : %s" % v["verdict"])

    os.makedirs(_OUT_DIR, exist_ok=True)
    out_path = os.path.join(_OUT_DIR, "magic_shell_report.json")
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