# -*- coding: utf-8 -*-
"""核物理链接路径枚举与交叉验证收敛（增量 C）

问题：从「几何确定构型 + VSPT」到核物理的链条**完全断裂**——不是缺一个参数，
      是缺整条映射。本脚本按用户要求**穷举**所有候选链接路径（不设可行性门槛），
      再用「命中数 + 零假设显著性 + 与已有正结果自洽性」交叉验证逐步收敛。

判据（三重，缺一不可）：
  ① 命中数 n_hit            —— 该序列在 [2,126] 内命中多少个幻数
  ② 零假设显著性 p_value    —— 在 125 个整数中随机取 k 个的超几何尾概率
     （**只看命中数不看 k 是自我欺骗**：P07 的 3 命中期望高达 1.736，p=0.235）
  ③ 对照基准                —— 谐振子累积（非 SPUM）命中 3/7，是必须越过的线

草稿来源：qwen2.5-coder:14b（夹具 13/13）· spum-coder:32k（11/13，mackay 底值与
          audit 的 p 值传递有实错，且漏模块级 import math）
上游：证明.md 式(5) 整数分解 · 碳元素与碳12结合能推演.md §3.5 · 核素闭锁账本.md
下游结论：核物理链接路径枚举.md
"""
import json
import math
import os
import sys

# ============================================================================
# 0. 常量
# ============================================================================
MAGIC = [2, 8, 20, 28, 50, 82, 126]
INTRUDER_TARGETS = [28, 50, 82, 126]      # 四个侵入壳幻数（自旋-轨道劈裂产物）
RANGE_LO, RANGE_HI = 2, 126
SPAN = RANGE_HI - RANGE_LO + 1              # 可用整数个数 125
MCOUNT = len(MAGIC)

_HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_DIR = os.path.join(_HERE, "outputs")


# ============================================================================
# 1. 基础序列生成（每条路径一个生成函数，出处见 §3 build_pool）
# ============================================================================
def magic_numbers():
    """核幻数标准取值，升序。"""
    return list(MAGIC)


def tetrahedral(n):
    """第 n 个四面体数 T_n = n(n+1)(n+2)/6；n <= 0 返回 0。"""
    if n <= 0:
        return 0
    return n * (n + 1) * (n + 2) // 6


def platonic_solutions(dmin=3):
    """拓扑荷方程 n(6-d)=12 的整数解，返回 (n, d, 面数 2n-4) 三元组。

    dmin 默认 3 —— 引理 1.3.1 要求内部节点 deg >= 3，d=2 的解是退化构型，默认剔除。
    """
    out = []
    for n in range(3, 61):
        for d in range(dmin, 6):
            if n * (6 - d) == 12:
                out.append((n, d, 2 * n - 4))
    return out


def s2n2(nmax):
    """2n² 单壳层容量（VSPT 表面生长层容量，电子壳层语义）。"""
    if nmax <= 0:
        return []
    return [2 * n * n for n in range(1, nmax + 1)]


def cumul_s2n2(nmax):
    """2n² 的累积填充 n(n+1)(2n+1)/3（幻数的正确语义是累积量）。"""
    if nmax <= 0:
        return []
    return [sum(2 * k * k for k in range(1, n + 1)) for n in range(1, nmax + 1)]


def geo_vertex(nmax):
    """测地二十面体第 n 层顶点总数 10n²+2。"""
    if nmax <= 0:
        return []
    return [10 * n * n + 2 for n in range(1, nmax + 1)]


def geo_increment(nmax):
    """测地层顶点增量 20n-10。"""
    if nmax <= 0:
        return []
    return [20 * n - 10 for n in range(1, nmax + 1)]


def geo_cumul(nmax):
    """测地顶点增量的累积 10n²。"""
    if nmax <= 0:
        return []
    return [10 * n * n for n in range(1, nmax + 1)]


def mackay(nmax):
    """Mackay 完整壳团簇累积原子数（首项 13 = 1 + 12）。"""
    if nmax <= 0:
        return []
    s, out = 1, []
    for k in range(1, nmax + 1):
        s += 10 * k * k + 2
        out.append(s)
    return out


def alpha_4n(nmax):
    """α 集团饱和单元序列 4n（每个 α = 4 核子正四面体）。"""
    if nmax <= 0:
        return []
    return [4 * n for n in range(1, nmax + 1)]


def antipodal_cumul(nmax):
    """正二十面体对跖对累积 2k（12 顶点 = 6 对对跖对）。"""
    if nmax <= 0:
        return []
    return [2 * k for k in range(1, nmax + 1)]


def two_T(nmax):
    """两倍四面体数 2T_n —— 与谐振子累积是同一序列的两种写法（数学恒等）。"""
    if nmax <= 0:
        return []
    return [2 * tetrahedral(n) for n in range(1, nmax + 1)]


def twelve_n(nmax):
    """拓扑常数 12 的倍数序列 12n。"""
    if nmax <= 0:
        return []
    return [12 * n for n in range(1, nmax + 1)]


def s144_minus_2k2(nmax):
    """C-12 整数计数 144 = 12² 出发的差序列 144 - 2k²，只保留正值。"""
    if nmax <= 0:
        return []
    return [v for v in (144 - 2 * k * k for k in range(1, nmax + 1)) if v > 0]


def alpha_face(nmax):
    """α 集团闭合壳面数 8n-4（A = 4n 代入 F = 2A-4）。"""
    if nmax <= 0:
        return []
    return [8 * n - 4 for n in range(1, nmax + 1)]


def intruder(nmax):
    """侵入壳候选 2T_n + 2(n+1) —— 本次枚举中唯一覆盖 28/50/82/126 的序列。"""
    if nmax <= 0:
        return []
    return [2 * tetrahedral(n) + 2 * (n + 1) for n in range(1, nmax + 1)]


def shell_shift2(nmax):
    """2n² 脚标偏移变体的累积，即累积 2(k+1)²。"""
    if nmax <= 0:
        return []
    return [sum(2 * (k + 1) ** 2 for k in range(1, n + 1)) for n in range(1, nmax + 1)]


def twelve_plus_faces(nmax):
    """拓扑常数 12 加上面数增量 2k-4 的累积（k 从 3 起）。"""
    if nmax < 3:
        return []
    s, out = 0, []
    for k in range(3, nmax + 1):
        s += 2 * k - 4
        out.append(12 + s)
    return out


def half_geo_increment(nmax):
    """测地层增量的一半 10n-5。"""
    if nmax <= 0:
        return []
    return [10 * n - 5 for n in range(1, nmax + 1)]


def four_T(nmax):
    """四倍四面体数 4T_n。"""
    if nmax <= 0:
        return []
    return [4 * tetrahedral(n) for n in range(1, nmax + 1)]


def osc_cumul(nmax):
    """对照基准（非 SPUM 来源）：三维谐振子累积简并度 Σ(N+1)(N+2)。"""
    if nmax <= 0:
        return []
    return [sum((N + 1) * (N + 2) for N in range(0, n)) for n in range(1, nmax + 1)]


# ============================================================================
# 2. 审计工具
# ============================================================================
def in_range(seq, lo=RANGE_LO, hi=RANGE_HI):
    """取序列中落入闭区间 [lo, hi] 的项，保持原顺序。"""
    return [x for x in seq if lo <= x <= hi]


def hit_list(seq, magic):
    """返回 magic 中出现在 seq 里的项，顺序按 magic 的先后。"""
    s = set(seq)
    return [m for m in magic if m in s]


def null_expected(k, span=SPAN, mcount=MCOUNT):
    """零假设期望命中数 = mcount * k / span。"""
    if span <= 0 or k <= 0:
        return 0.0
    return mcount * k / span


def hyper_p_atleast(h, k, span=SPAN, mcount=MCOUNT):
    """超几何尾概率 P(X >= h)：在 span 个整数中取 k 个，命中 mcount 个目标。

    守卫一律写在正文第一步：k<=0 或 h<=0 返回 1.0；h 超出可达上限返回 0.0；
    下标越界的项跳过而非抛异常。
    """
    k = min(k, span)
    if k <= 0:
        return 1.0
    if h <= 0:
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


def audit(pid, name, source, seq, magic):
    """对单条候选序列做一次完整审计，返回固定键的 dict。"""
    r = in_range(seq)
    h = hit_list(r, magic)
    k = len(r)
    return {
        "pid": pid,
        "name": name,
        "source": source,
        "k": k,
        "hits": h,
        "n_hit": len(h),
        "expected": null_expected(k),
        "p_value": hyper_p_atleast(len(h), k),
        "in_range_seq": r,
    }


# ============================================================================
# 3. 路径池与判定
# ============================================================================
def build_pool():
    """构造全部 20 条候选链接路径（穷举，不设可行性门槛）。"""
    return [
        {"pid": "P01", "name": "2n² 单壳层容量", "source": "证明.md §3 式17", "seq": s2n2(12)},
        {"pid": "P02", "name": "2n² 累积填充", "source": "证明.md §3 式17 累积", "seq": cumul_s2n2(12)},
        {"pid": "P03", "name": "测地顶点数 10n²+2", "source": "证明.md 式14", "seq": geo_vertex(8)},
        {"pid": "P04", "name": "测地层增量 20n-10", "source": "证明.md 式15", "seq": geo_increment(8)},
        {"pid": "P05", "name": "测地增量累积 10n²", "source": "证明.md 式15 累积", "seq": geo_cumul(8)},
        {"pid": "P06", "name": "Mackay 完整壳团簇", "source": "核素闭锁账本 §4.3", "seq": mackay(6)},
        {"pid": "P07", "name": "α 集团 4n", "source": "碳12推演 §3.5", "seq": alpha_4n(32)},
        {"pid": "P08", "name": "n(6-d)=12 解的面数 2n-4",
         "source": "证明.md 式5 整数分解（新）",
         "seq": [f for (_n, _d, f) in platonic_solutions(3)]},
        {"pid": "P09", "name": "12 的约数和 σ(12)=28", "source": "拓扑常数 12（新）", "seq": [28]},
        {"pid": "P10", "name": "对跖对累积 2k", "source": "碳12推演 §1.1", "seq": antipodal_cumul(12)},
        {"pid": "P11", "name": "两倍四面体数 2T_n",
         "source": "谐振子累积的整数形式（半 SPUM）", "seq": two_T(8)},
        {"pid": "P12", "name": "12 的倍数 12n", "source": "拓扑常数 12", "seq": twelve_n(12)},
        {"pid": "P13", "name": "144-2k²", "source": "C-12 整数计数 144=12²（新）",
         "seq": s144_minus_2k2(8)},
        {"pid": "P14", "name": "α 集团闭合壳面数 8n-4", "source": "证明.md 式3 + §3.5（新）",
         "seq": alpha_face(8)},
        {"pid": "P15", "name": "侵入壳 2T_n+2(n+1)", "source": "证明.md 式5 整数分解（新）",
         "seq": intruder(8)},
        {"pid": "P16", "name": "2(n+1)² 累积", "source": "证明.md §3 变体（新）", "seq": shell_shift2(8)},
        {"pid": "P17", "name": "12 + Σ(2k-4)", "source": "拓扑常数 12 + 面数（新）",
         "seq": twelve_plus_faces(14)},
        {"pid": "P18", "name": "10n-5", "source": "证明.md 式15 变体（新）", "seq": half_geo_increment(8)},
        {"pid": "P19", "name": "四倍四面体数 4T_n", "source": "α 集团层（新）", "seq": four_T(8)},
        {"pid": "P20", "name": "谐振子累积（对照基准）", "source": "对照（非 SPUM）", "seq": osc_cumul(8)},
    ]


def audit_all(pool, magic):
    """对池子里每条路径调用 audit，顺序与 pool 一致。"""
    return [audit(p["pid"], p["name"], p["source"], p["seq"], magic) for p in pool]


def rank_by_hits(rows):
    """按命中数降序、p 值升序排序（新列表，不改输入）。"""
    return sorted(rows, key=lambda r: (-r["n_hit"], r["p_value"]))


def grade(row, baseline_n_hit=3):
    """判显著性等级：无命中 / 弱-点数不足 / 强-显著 / 中-未超基准 / 弱。"""
    if row["n_hit"] == 0:
        return "无命中"
    if row["n_hit"] <= 2:
        return "弱-点数不足"
    if row["p_value"] < 0.01 and row["n_hit"] >= 3:
        return "强-显著"
    if row["n_hit"] >= baseline_n_hit:
        return "中-未超基准"
    return "弱"


def coverage(rows, magic):
    """逐幻数报告哪些路径命中了它，键为幻数本身。"""
    out = {m: [] for m in magic}
    for r in rows:
        for m in r["hits"]:
            out[m].append(r["pid"])
    return out


def intruder_report(nmax=8):
    """侵入壳候选 2T_n+2(n+1) 与四个侵入壳幻数的对照。"""
    s = intruder(nmax)
    ht = hit_list(s, INTRUDER_TARGETS)
    hs = set(ht)
    return {
        "seq": s,
        "targets": list(INTRUDER_TARGETS),
        "hit_targets": ht,
        "miss_targets": [x for x in INTRUDER_TARGETS if x not in hs],
        "n_hit": len(ht),
    }


def all_even(values):
    """判断是否全部为偶数；空列表返回 False。"""
    if len(values) == 0:
        return False
    return all(v % 2 == 0 for v in values)


def multiples_of(values, m):
    """返回 values 中能被 m 整除的项，保持顺序；m == 0 返回 []。"""
    if m == 0:
        return []
    return [v for v in values if v % m == 0]


def verdict(pool, magic):
    """收敛判定：三重判据合成。

    ① 最强路径（命中数最多）  ② 唯一覆盖 82 的路径  ③ 每条幻数的覆盖路径数
    """
    rows = audit_all(pool, magic)
    ranked = rank_by_hits(rows)
    cov = coverage(rows, magic)
    top = ranked[0]
    return {
        "rows": ranked,
        "coverage": cov,
        "coverage_count": {m: len(cov[m]) for m in magic},
        "uncovered": [m for m in magic if len(cov[m]) == 0],
        "top_path": {"pid": top["pid"], "name": top["name"],
                     "n_hit": top["n_hit"], "k": top["k"], "p_value": top["p_value"]},
        "intruder": intruder_report(8),
        "all_magic_even": all_even(magic),
        "multiples_of_4": multiples_of(magic, 4),
    }


# ============================================================================
# 4. 夹具（工作流 §5 第①级）
# ============================================================================
def verify_fixtures():
    """按 spec §4 的夹具逐一断言，返回 (ok, total, log)。"""
    log = []

    def _chk(tag, fn):
        try:
            okv = bool(fn())
        except Exception as exc:                      # noqa: BLE001
            okv = False
            tag = tag + " <%s: %s>" % (type(exc).__name__, exc)
        log.append("%s %s" % ("[ok]" if okv else "[XX]", tag))
        return 1 if okv else 0

    magic = magic_numbers()
    ok = 0
    total = 13
    ok += _chk("F1  magic_numbers", lambda: magic == [2, 8, 20, 28, 50, 82, 126])
    ok += _chk("F2  tetrahedral",
               lambda: tetrahedral(1) == 1 and tetrahedral(2) == 4 and tetrahedral(3) == 10
               and tetrahedral(0) == 0 and tetrahedral(-3) == 0)
    ok += _chk("F3  platonic_solutions",
               lambda: platonic_solutions(3) == [(4, 3, 4), (6, 4, 8), (12, 5, 20)]
               and platonic_solutions(2) == [(3, 2, 2), (4, 3, 4), (6, 4, 8), (12, 5, 20)])
    ok += _chk("F4  序列组",
               lambda: s2n2(5) == [2, 8, 18, 32, 50]
               and cumul_s2n2(5) == [2, 10, 28, 60, 110]
               and geo_vertex(3) == [12, 42, 92]
               and geo_increment(5) == [10, 30, 50, 70, 90]
               and geo_cumul(4) == [10, 40, 90, 160]
               and mackay(4) == [13, 55, 147, 309]
               and two_T(6) == [2, 8, 20, 40, 70, 112]
               and intruder(4) == [6, 14, 28, 50]
               and osc_cumul(6) == [2, 8, 20, 40, 70, 112]
               and s144_minus_2k2(3) == [142, 136, 126])
    ok += _chk("F5  in_range / hit_list",
               lambda: in_range([2, 8, 50, 72, 98, 128], 2, 126) == [2, 8, 50, 72, 98]
               and hit_list([2, 8, 50, 72, 98], magic) == [2, 8, 50])
    ok += _chk("F6  null_expected",
               lambda: abs(null_expected(7) - 0.392) < 1e-12
               and abs(null_expected(3) - 0.168) < 1e-12
               and null_expected(0) == 0.0)
    ok += _chk("F7  hyper_p_atleast",
               lambda: abs(hyper_p_atleast(3, 7) - 0.00348721) < 1e-6
               and abs(hyper_p_atleast(2, 3) - 0.00790873) < 1e-6
               and abs(hyper_p_atleast(2, 5) - 0.02494760) < 1e-6
               and abs(hyper_p_atleast(3, 12) - 0.01928173) < 1e-6
               and abs(hyper_p_atleast(3, 31) - 0.23500845) < 1e-6
               and abs(hyper_p_atleast(1, 1) - 0.056) < 1e-9
               and abs(hyper_p_atleast(4, 7) - 0.00011898388) < 1e-9
               and hyper_p_atleast(3, 0) == 1.0)
    ok += _chk("F8  空输入",
               lambda: audit("PX", "空", "src", [], magic)["k"] == 0
               and audit("PX", "空", "src", [], magic)["hits"] == []
               and audit("PX", "空", "src", [], magic)["expected"] == 0.0
               and audit("PX", "空", "src", [], magic)["p_value"] == 1.0
               and coverage([], magic)[2] == [] and in_range([]) == [])
    ok += _chk("F9  build_pool",
               lambda: len(build_pool()) == 20
               and [p for p in build_pool() if p["pid"] == "P08"][0]["seq"] == [4, 8, 20]
               and [p for p in build_pool() if p["pid"] == "P11"][0]["seq"]
               == [p for p in build_pool() if p["pid"] == "P20"][0]["seq"])
    ok += _chk("F10 奇偶性",
               lambda: all_even(magic) is True and multiples_of(magic, 4) == [8, 20, 28]
               and all_even([]) is False and multiples_of([1, 2], 0) == [])
    ok += _chk("F11 intruder_report",
               lambda: intruder_report(8)["n_hit"] == 4
               and intruder_report(8)["hit_targets"] == [28, 50, 82, 126]
               and intruder_report(8)["miss_targets"] == [])
    ok += _chk("F12 grade",
               lambda: grade({"n_hit": 0, "p_value": 1.0}) == "无命中"
               and grade({"n_hit": 2, "p_value": 0.001}) == "弱-点数不足"
               and grade({"n_hit": 3, "p_value": 0.0034}) == "强-显著"
               and grade({"n_hit": 3, "p_value": 0.235}) == "中-未超基准"
               and grade({"n_hit": 4, "p_value": 0.5}) == "中-未超基准")

    def _e2e():
        v = verdict(build_pool(), magic)
        r = {x["pid"]: x for x in v["rows"]}
        return (len(v["rows"]) == 20
                and r["P01"]["hits"] == [2, 8, 50] and abs(r["P01"]["p_value"] - 0.00348721) < 1e-6
                and abs(r["P08"]["expected"] - 0.168) < 1e-12 and r["P08"]["n_hit"] == 2
                and r["P07"]["n_hit"] == 3 and r["P07"]["k"] == 31
                and v["top_path"]["pid"] == "P15" and v["top_path"]["n_hit"] == 4
                and v["uncovered"] == [])
    ok += _chk("F13 端到端全池审计", _e2e)
    return ok, total, log


# ============================================================================
# 5. 运行
# ============================================================================
def run_gate():
    """跑完整枚举与收敛，返回报告 dict。"""
    v = verdict(build_pool(), magic_numbers())
    return {
        "target": magic_numbers(),
        "pool_size": len(v["rows"]),
        "rows": v["rows"],
        "top_path": v["top_path"],
        "coverage": {str(k): vv for k, vv in v["coverage"].items()},
        "coverage_count": {str(k): vv for k, vv in v["coverage_count"].items()},
        "uncovered": v["uncovered"],
        "intruder": v["intruder"],
        "all_magic_even": v["all_magic_even"],
        "multiples_of_4": v["multiples_of_4"],
    }


def main():
    ok, total, log = verify_fixtures()
    as_json = "--json" in sys.argv
    if not as_json:
        print("=" * 88)
        print("夹具验证（工作流 §5 第①级）")
        print("=" * 88)
        for ln in log:
            print("  " + ln)
        print("  -> %d/%d 通过" % (ok, total))
        if ok != total:
            print("夹具未全过，终止全量。")
            return 1

    report = run_gate()
    if not as_json:
        print("")
        print("=" * 88)
        print("候选链接路径审计（穷举 %d 条，域 [2,126]，幻数 7 个）" % report["pool_size"])
        print("=" * 88)
        print("%-5s %-24s %-6s %-6s %-9s %-9s %s" %
              ("ID", "路径", "k", "命中", "期望", "p值", "级别"))
        print("-" * 88)
        for r in report["rows"]:
            print("%-5s %-24s %-6d %-6d %-9.3f %-9.5f %s  %s" %
                  (r["pid"], r["name"], r["k"], r["n_hit"], r["expected"],
                   r["p_value"], grade(r), r["hits"]))
        print("-" * 88)
        print("最强路径  : %s %s  %d/%d 命中  p=%.6f  %s" %
              (report["top_path"]["pid"], report["top_path"]["name"],
               report["top_path"]["n_hit"], report["top_path"]["k"],
               report["top_path"]["p_value"],
               [x for x in report["rows"] if x["pid"] == report["top_path"]["pid"]][0]["hits"]))
        print("")
        print("逐幻数覆盖：")
        for m in report["target"]:
            print("    %-4d 被 %d 条路径命中: %s" %
                  (m, report["coverage_count"][str(m)], report["coverage"][str(m)]))
        print("")
        print("侵入壳候选 2T_n+2(n+1) 全序列: %s" % report["intruder"]["seq"])
        print("    命中侵入壳幻数: %s   （%d/%d）" %
              (report["intruder"]["hit_targets"], report["intruder"]["n_hit"],
               len(report["intruder"]["targets"])))
        print("    未命中        : %s" % report["intruder"]["miss_targets"])
        print("")
        print("幻数全偶 ? %s    4 的倍数: %s（P07 的 3 命中本质）" %
              (report["all_magic_even"], report["multiples_of_4"]))
        print("未被任何路径命中的幻数: %s" % report["uncovered"])

    os.makedirs(_OUT_DIR, exist_ok=True)
    out_path = os.path.join(_OUT_DIR, "nuclear_link_paths_report.json")
    with open(out_path, "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("-" * 88)
        print("报告已写出: " + out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())