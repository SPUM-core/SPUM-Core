# -*- coding: utf-8 -*-
"""
sigma_verdict.py — 局部 σ(v) 定义裁决 + 叠加体 N_n 判决（2026-12-05）

用户指令（本轮，顺序不可换）：
  ① 裁决局部 σ(v) 定义（A/B/C 三选一）——不裁决入口 C 无法启动，
     因为"σ 剖面递减"这个前提本身可能是反的。
  ② 测叠加体第 n 层节点数 N_n 至少 5 层——N_n 恒定则 1/r² 有结构来源。

母体锚点（逐条读原文，含出处）：
  SPUM2610 §2.2「空间密度」：σ=|P|/|ε|=2/⟨deg⟩；高σ=度数低=连接稀疏；
    原文"对于节点 v，取其邻域子图计算 σ_local(v)" ← 用户方案 B 的出处。
  SPUM2610 §3.4：0 层级 = σ 最大的节点（最密集、温度最高）= 引力中心的晶子。
  SPUM2611 D2：σ = |P|/|ε|（定义恒真 L1）。
  引力.md §2.1 L0.5 核心对象表：空间密度 σ(r) = 粗粒化体积元内 Σdeg(v)/6。
  引力.md 引理 3：σ(r) = σ₀ + σ₁·M̃/r²，σ₁>0，中心 σ 最高。

独立复现结论（不是采信断言）：
  · 用户表格 B「中心最高（可用）」实测不成立：R=1 窗口中心 σ=0.4216 最低，
    边位 0.6364、顶点位 0.8；R=2 时 42 团簇直径=2，所有节点窗口全同。
    数学原因：σ=2/⟨deg⟩ 是恒等式，中心 deg=42 拉高任何含它的窗口的 ⟨deg⟩ ⇒ σ 降。
  · A(1/deg) 与 B 在 42 团簇同向（都中心最低）；用户表格把二者列为反向，有误。
  · 母体自身 σ 语义四处不统一，其中 §2.2 与 §3.4 在同一份文档内即冲突。
    故"向高 σ 流动"在组合定义下 ≠ "向中心流动"（42 团簇上反号）。

裁定（总控主管，三态）：
  采纳：B（窗口邻域 |P|/|ε|）为局部 σ(v) 唯一定义——母体 §2.2 明文指定邻域子图，
        且它是 σ=|P|/|ε| 在子图上的自然延拓，无新参数。
  驳回：B 给出"中心最高"的断言（实测中心最低）；C(deg) 把 σ 变成度数同义词，
        与 σ=2/⟨deg⟩ 冲突，驳回。
  待验证：母体 σ 语义统一（公理层，登记 O-SIGMA-SEMANTIC，总控不改公理）。
  冻结：入口 C 中"σ 剖面递减 ⇒ 引力方向"的前提，直到语义裁定。

N_n 是纯 BFS 结构计数，不依赖 σ 定义；依赖 σ 定义的是"σ ∝ N_n/(4πn²)"这个联系。
故 ② 的测量可独立做，但其解释（是否给 1/r²）依赖 ①。

运行：
  python sigma_verdict.py selftest=1   # 全自检
  python sigma_verdict.py verdict=1    # ① 三方案实测 + 语义冲突 + 裁定
  python sigma_verdict.py nn=1         # ② 叠加体 N_n 判决
"""

import sys
from collections import deque, Counter
from fractions import Fraction

sys.path.insert(0, ".")
from cluster42_gen import icosahedron, build_cluster42


# ---------- BFS 通用 ----------
def bfs_depth(adj, root=0):
    """整数跳深（hop），无连续坐标。"""
    dist = {root: 0}
    q = deque([root])
    while q:
        v = q.popleft()
        for u in adj[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def bfs_layers(adj, root=0):
    """每层节点数 N_n。"""
    d = bfs_depth(adj, root)
    c = Counter(d.values())
    return [c[k] for k in range(max(c) + 1)]


def window_sigma(adj, seed, R):
    """方案 B：以 seed 为心、hop≤R 的诱导子图算 |P|/|ε|。"""
    d = bfs_depth(adj, seed)
    S = {v for v in d if d[v] <= R}
    e = sum(1 for v in S for u in adj[v] if u in S) // 2
    return (Fraction(len(S), e) if e else None, len(S), e)


# ---------- ① 三方案实测 ----------
def local_sigma_by_variant(adj=None):
    """在 42 团簇上实测 A/B/C。代表节点：O / 边位 / 顶点位。"""
    if adj is None:
        adj = build_cluster42(False)[0]
    deg = {v: len(adj[v]) for v in adj}
    reps = {"center": 0, "edge": 13, "vertex": 1}   # 0=O; 1..12 顶点位; 13..42 边位
    rows = {}
    for label, v in reps.items():
        d1, p1, e1 = window_sigma(adj, v, 1)
        d2, p2, e2 = window_sigma(adj, v, 2)
        rows[label] = {
            "deg": deg[v],
            "A_1overdeg": float(Fraction(1, deg[v])),
            "C_deg": deg[v],
            "B_R1": (float(d1) if d1 is not None else None, p1, e1),
            "B_R2": (float(d2) if d2 is not None else None, p2, e2),
        }
    summary = {}
    for key in ("A_1overdeg", "C_deg", "B_R1", "B_R2"):
        if key.startswith("B_"):
            vals = {k: rows[k][key][0] for k in reps}
        else:
            vals = {k: rows[k][key] for k in reps}
        summary[key] = {
            "values": vals,
            "center_is_max": vals["center"] >= max(vals["edge"], vals["vertex"]),
            "center_is_min": vals["center"] <= min(vals["edge"], vals["vertex"]),
        }
    return {"rows": rows, "summary": summary}


# ---------- 母体 σ 语义冲突（原文代码化） ----------
def mother_sigma_semantics():
    items = [
        {"src": "SPUM2610 §2.2", "def": "σ=|P|/|ε|=2/⟨deg⟩",
         "center_42cluster": "最低(deg=42)", "sense": "每边节点数(疏松度)"},
        {"src": "SPUM2610 §3.4", "def": "σ最大=最密集=引力中心晶子",
         "center_42cluster": "应最高", "sense": "密度"},
        {"src": "引力.md §2.1", "def": "σ(r)=Σdeg(v)/6 (粗粒化元)",
         "center_42cluster": "最高(deg=42)", "sense": "度数累积"},
        {"src": "引力.md 引理3", "def": "σ=σ₀+σ₁M̃/r², σ₁>0",
         "center_42cluster": "最高", "sense": "源强分布"},
    ]
    conflict = (items[0]["center_42cluster"].startswith("最低")
                and all("最高" in it["center_42cluster"] for it in items[1:]))
    return {"items": items, "internal_conflict": conflict,
            "same_doc_conflict": "§2.2 vs §3.4 同在 SPUM2610 内即冲突",
            "registry": "O-SIGMA-SEMANTIC（公理层待裁定，总控不改）"}


# ---------- ② 叠加体 N_n ----------
def geodesic_sphere(freq):
    """SPUM2611"每层填上一层缝隙"的候选组合实现：二十面体三角面递归细分。
    纯组合标签，无连续坐标入读数。freq=1 → 12 顶点；freq=2 → 42 顶点。
    这是候选叠加规则（H-ITER 开放），不是唯一正确结构。"""
    _, _, faces = icosahedron()
    tris = [(("v", a), ("v", b), ("v", c)) for (a, b, c) in faces]
    for _ in range(freq - 1):
        cache = {}
        newtris = []

        def m(u, v):
            key = frozenset((u, v))
            if key not in cache:
                cache[key] = ("m",) + tuple(sorted(key, key=repr))
            return cache[key]

        for (a, b, c) in tris:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            newtris += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        tris = newtris
    adj = {}
    for (a, b, c) in tris:
        for u, v in ((a, b), (b, c), (c, a)):
            adj.setdefault(u, set()).add(v)
            adj.setdefault(v, set()).add(u)
    return adj


def nn_report():
    bodies = []
    a42 = build_cluster42(False)[0]
    bodies.append(("42团簇", bfs_layers(a42, 0)))
    for f in (1, 2, 3, 4):
        bodies.append(("测地球 freq=%d" % f, bfs_layers(geodesic_sphere(f), ("v", 0))))
    out = []
    for name, layers in bodies:
        mx = max(layers)
        plateau = max(Counter(layers).values())   # 出现次数最多的层值 = 平台长度
        out.append({"body": name, "layers": layers, "depth": len(layers),
                    "constant": len(set(layers)) == 1,
                    "plateau_value": Counter(layers).most_common(1)[0][0],
                    "plateau_layers": plateau,
                    "delta_N": [n - mx for n in layers]})
    verdict_constant = all(not r["constant"] for r in out)
    has_plateau = any(r["plateau_layers"] >= 3 for r in out)
    return {"bodies": out, "none_constant": verdict_constant, "has_plateau": has_plateau,
            "verdict": "实测结构中 N_n 整体不恒定（先增→平台→对称减，闭合球面）⇒ "
                       "'每层节点数恒定⇒1/r²'前提在 SPUM 结构里不成立；但存在有限赤道平台区，"
                       "偏离 ΔN_n 是可算信号——从平台到星系旋转曲线仍隔粗粒化多尺度，"
                       "目前只定性、不出数值"}


# ---------- 裁定输出 ----------
def verdict():
    v = local_sigma_by_variant()
    m = mother_sigma_semantics()
    return {"variants": v, "semantics": m,
            "adopt": "B（窗口邻域 |P|/|ε|）为局部 σ(v) 唯一定义（母体 §2.2 明文）",
            "reject": ["B 给中心最高的断言（实测中心最低）",
                       "C（deg）把 σ 变成度数同义词，与 σ=2/⟨deg⟩ 冲突"],
            "pending": "母体 σ 语义四处不统一 → O-SIGMA-SEMANTIC（公理层，总控不改）",
            "freeze": "入口 C 的'σ剖面递减⇒引力方向'前提冻结，待语义裁定"}


# ---------- 自检 ----------
def selftest():
    print("=" * 74)
    print("[自检] 局部 σ 定义裁决 + 叠加体 N_n")
    print("=" * 74)
    ok = True
    v = local_sigma_by_variant()
    s = v["summary"]

    b1 = s["B_R1"]
    b1_ok = (b1["center_is_min"] and not b1["center_is_max"])
    print("  [%s] B(R=1) 中心最低: 中心=%.4f 边位=%.4f 顶点位=%.4f (用户表写'中心最高'→否证)"
          % ("OK" if b1_ok else "FAIL",
             b1["values"]["center"], b1["values"]["edge"], b1["values"]["vertex"]))
    ok &= b1_ok

    a_ok = s["A_1overdeg"]["center_is_min"] and s["C_deg"]["center_is_max"]
    print("  [%s] A中心最低/C中心最高: A中心=%.6f C中心=%d (A与B同向，用户表列反向→有误)"
          % ("OK" if a_ok else "FAIL", s["A_1overdeg"]["values"]["center"],
             s["C_deg"]["values"]["center"]))
    ok &= a_ok

    m = mother_sigma_semantics()
    print("  [%s] 母体 σ 语义冲突: %s"
          % ("OK" if m["internal_conflict"] else "FAIL", m["same_doc_conflict"]))
    ok &= m["internal_conflict"]

    nn = nn_report()
    print("  [%s] N_n 判决: 无组态恒定; 42团簇=%s freq3=%s"
          % ("OK" if nn["none_constant"] else "FAIL",
             nn["bodies"][0]["layers"], nn["bodies"][3]["layers"]))
    ok &= nn["none_constant"]
    depth_ok = nn["bodies"][-1]["depth"] >= 5
    print("  [%s] 叠加体达 ≥5 层: freq4 depth=%d"
          % ("OK" if depth_ok else "FAIL", nn["bodies"][-1]["depth"]))
    ok &= depth_ok

    print("  总判定: %s" % ("全部通过" if ok else "存在失败"))
    return ok


def main(argv):
    opts = {}
    for x in argv:
        if "=" in x:
            k, val = x.split("=", 1)
            opts[k] = val
    if opts.get("selftest") == "1":
        sys.exit(0 if selftest() else 1)
    if opts.get("verdict") == "1":
        v = verdict()
        print("=== ① 三方案在 42 团簇的实测 ===")
        for lab, r in v["variants"]["rows"].items():
            print("  %-6s deg=%2d  A=%.6f  C=%2d  B(R1)=%s(P=%d,E=%d)  B(R2)=%s"
                  % (lab, r["deg"], r["A_1overdeg"], r["C_deg"],
                     ("%.6f" % r["B_R1"][0] if r["B_R1"][0] else "NA"),
                     r["B_R1"][1], r["B_R1"][2],
                     ("%.6f" % r["B_R2"][0] if r["B_R2"][0] else "NA")))
        print("=== 母体 σ 语义四处 ===")
        for it in v["semantics"]["items"]:
            print("  %-16s %-28s 中心=%-14s 语义=%s"
                  % (it["src"], it["def"], it["center_42cluster"], it["sense"]))
        print("  冲突:", v["semantics"]["same_doc_conflict"])
        print("=== 裁定 ===")
        print("  采纳:", v["adopt"])
        for r in v["reject"]:
            print("  驳回:", r)
        print("  待验证:", v["pending"])
        print("  冻结:", v["freeze"])
        return
    if opts.get("nn") == "1":
        nn = nn_report()
        print("=== ② 叠加体逐层节点数 N_n ===")
        for r in nn["bodies"]:
            print("  %-14s 深度=%d N_n=%s 恒定=%s 平台=%d层×%d"
                  % (r["body"], r["depth"], r["layers"], r["constant"],
                     r["plateau_layers"], r["plateau_value"]))
        print("  判决:", nn["verdict"])
        return
    selftest()


if __name__ == "__main__":
    main(sys.argv[1:])
