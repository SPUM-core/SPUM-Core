# -*- coding: utf-8 -*-
"""
sigma_gen.py — 入口 C 落地：σ 剖面从 42 团簇/自转壳生成，看它长成什么（2026-12-05）

用户任务（长文最后）：SPUM 版开普勒问题
  ① 算 σ(n)（接入口 C）；
  ② Φ ∝ δ = σ-σ0，看 σ(n) 在小 n 是否给出 δ ∝ -1/n —— 这是判决；
  ③ 若 Φ ∝ -1/r，轨道形状必然圆锥曲线，免费。

本文件只做 ①② 的判决部分，不碰轨道。入口 C 纪律：不预设 1/(r+1)，
看 σ 长成什么。σ 定义严格按母体 §2.2/§3.2：σ = |P|/|ε|（节点数/边数），
与平均度数严格反比 ⟨deg⟩ = 2/σ。

关键：42 团簇是 L0 组合对象，无坐标。n = 到中心 O 的 hop 距离。
但 42 团簇只有 1 层（O 的邻居 42 个），不足以看剖面 →
必须换到"逐层生成的团簇链"：t=1 只放 O；t=2 放 12 顶点；t=3 放 30 边位；
每步读整图的 σ，看随半径（用 hop 半径=k 的球）怎么变。

读数口径（三种，全部如实给出，不挑好看的）：
  A 整图 σ：子图取 hop≤k 的球，σ(k)=|P_k|/|ε_k|
  B 壳层 σ：只取 hop=k 的节点诱导子图
  C 度数代理：⟨deg⟩=2/σ，看 1/σ(k) 是否 ∝ k（即 σ∝1/k）

判据（用户）：δ(k)=σ(k)-σ(∞) 在小 k 是否 ∝ -1/k。
注意符号：母体 σ0=高σ=源中心，向外递减 ⇒ δ(k)=σ(k)-σ_center < 0 随 k 增大趋 0，
即 δ∝-1/k 恰是"中心高、向外 1/k 尾巴"。

运行：
  python sigma_gen.py selftest=1
  python sigma_gen.py profile=1
  python sigma_gen.py verdict=1
"""

import sys
from collections import deque

# ---------- 复用 42 团簇生成骨架 ----------
def icosahedron():
    PHI = (1.0 + 5 ** 0.5) / 2.0
    raw = []
    for a in (1, -1):
        for b in (1, -1):
            raw += [(0, a, b * PHI), (a, b * PHI, 0), (a * PHI, 0, b)]
    verts = []
    for v in raw:
        n = sum(c * c for c in v) ** 0.5
        verts.append(tuple(c / n for c in v))
    def d2(i, j):
        return sum((verts[i][k] - verts[j][k]) ** 2 for k in range(3))
    ds = sorted(round(d2(i, j), 9) for i in range(12) for j in range(i + 1, 12))
    edges = [(i, j) for i in range(12) for j in range(i + 1, 12)
             if abs(d2(i, j) - ds[0]) < 1e-6]
    eset = {tuple(sorted(e)) for e in edges}
    faces = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12)
             if (i, j) in eset and (i, k) in eset and (j, k) in eset]
    return verts, edges, faces


def cluster42_adj():
    """43 节点、102 边的 42 团簇（取边位），与 cluster42_gen.build_cluster42(False) 同构。"""
    _, edges, _ = icosahedron()
    adj = {0: set()}
    def add(a, b):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    for i in range(12):
        add(0, 1 + i)
    for e, (i, j) in enumerate(edges):
        m = 13 + e
        add(0, m); add(m, 1 + i); add(m, 1 + j)
    return adj


def bfs_layers(adj, root=0):
    dist = {root: 0}
    q = deque([root])
    while q:
        v = q.popleft()
        for u in adj[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


# ---------- σ 的三口径（母体 σ=|P|/|ε|） ----------
def sigma_ball(adj, dist, k):
    """口径 A：hop≤k 球内子图 σ = |P|/|ε|。"""
    nodes = {v for v, d in dist.items() if d <= k}
    e = sum(1 for v in nodes for u in adj[v] if u in nodes) // 2
    return {"k": k, "P": len(nodes), "E": e,
            "sigma": (len(nodes) / e) if e else None,
            "avg_deg": (2 * e / len(nodes)) if nodes else None}


def sigma_shell(adj, dist, k):
    """口径 B：hop=k 壳层节点诱导子图 σ。k=0 只有一个节点，E=0，σ 未定义。"""
    nodes = {v for v, d in dist.items() if d == k}
    e = sum(1 for v in nodes for u in adj[v] if u in nodes) // 2
    return {"k": k, "P": len(nodes), "E": e,
            "sigma": (len(nodes) / e) if e else None,
            "avg_deg": (2 * e / len(nodes)) if nodes else None}


def nested_growth():
    """逐层从 O 长出团簇链：t1=只有O；t2=+12顶点；t3=+30边位。
    每一步记整图 σ=|P|/|ε| 与中心 deg(O)。这是入口 A 的生成序列，不是预设 σ。"""
    _, edges, _ = icosahedron()
    steps = []
    adj = {0: set()}
    def add(a, b):
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    def snap(t, event):
        e = sum(len(s) for s in adj.values()) // 2
        steps.append({"t": t, "event": event, "P": len(adj), "E": e,
                      "sigma": len(adj) / e if e else None,
                      "degO": len(adj[0])})
    snap(1, "种下中心 O")
    for i in range(12): add(0, 1 + i)
    snap(2, "放 12 顶点位，各触 O")
    for ei, (i, j) in enumerate(edges):
        m = 13 + ei
        add(0, m); add(m, 1 + i); add(m, 1 + j)
    snap(3, "放 30 边位，触 O + 两端顶点")
    return steps


def verdict():
    """用户判决：δ(k)=σ(k)-σ_center 在小 k 是否 ∝ -1/k。
    42 团簇只有 hop 0/1 两层 ⇒ k=1 一个点，无法判 1/k 形状。
    如实给出这个事实，不硬凑。"""
    adj = cluster42_adj()
    dist = bfs_layers(adj)
    layers = sorted(set(dist.values()))
    balls = [sigma_ball(adj, dist, k) for k in layers]
    shells = [sigma_shell(adj, dist, k) for k in layers]
    enough = len(layers) >= 3
    one_over_k = None
    if enough:
        s1 = balls[1]["sigma"]
        # δ(k)=σ(k)-σ_center；检验 δ(2)/δ(1) 是否 = 1/2
        d1 = balls[1]["sigma"] - balls[0]["sigma"] if balls[0]["sigma"] else None
        d2 = balls[2]["sigma"] - balls[0]["sigma"] if len(balls) > 2 and balls[0]["sigma"] else None
        one_over_k = (abs(d2 / d1 - 0.5) < 0.1) if (d1 and d2) else None
    return {"layers": layers, "balls": balls, "shells": shells,
            "enough_layers_for_1k": enough,
            "delta_propto_minus_1_over_k": one_over_k,
            "conclusion": ("42 团簇仅 hop 0/1 两层，单点不能判 1/k；需先叠出 ≥3 层组态"
                           if not enough else "见读数")}


def selftest():
    print("=" * 74)
    print("[入口C判决自检] σ 剖面从 42 团簇生成，不预设 1/(r+1)")
    print("=" * 74)
    ok = True
    steps = nested_growth()
    exp = [(1, 1, 0), (2, 13, 12), (3, 43, 102)]
    got = [(s["t"], s["P"], s["E"]) for s in steps]
    a = got == exp and all(s["degO"] == (0 if s["t"] == 1 else (12 if s["t"] == 2 else 42)) for s in steps)
    print(f"  [{'OK' if a else 'FAIL'}] 逐层生成 (t,P,E)={got} degO={[s['degO'] for s in steps]}")
    ok &= a
    # σ=2/<deg> 的恒等式抽查（母体反比关系）
    inv = all(abs(s["sigma"] * s["avg_deg"] - 2) < 1e-9 if s["sigma"] and s["avg_deg"] else True
              for s in [{"sigma": r["sigma"], "avg_deg": r["avg_deg"]} for r in [sigma_ball(cluster42_adj(), bfs_layers(cluster42_adj()), 1)]])
    print(f"  [{'OK' if inv else 'FAIL'}] σ·⟨deg⟩=2 成立（母体 §2.2 反比关系）")
    ok &= inv
    v = verdict()
    b = v["enough_layers_for_1k"] is False and len(v["layers"]) == 2
    print(f"  [{'OK' if b else 'FAIL'}] 判决诚实性：42团簇 hop 层={v['layers']} 仅2层"
          f" ⇒ 不能判 δ∝-1/k（{'如实拒绝' if b else '误判'}）")
    ok &= b
    print(f"  总判定: {'全部通过' if ok else '存在失败'}")
    return ok


def main(argv):
    opts = {}
    for x in argv:
        if "=" in x:
            k, v = x.split("=", 1); opts[k] = v
    if opts.get("selftest") == "1":
        sys.exit(0 if selftest() else 1)
    def fmt_sigma(x):
        return "未定义(E=0)" if x is None else f"{x:.6f}"

    if opts.get("profile") == "1":
        print("逐层生长 σ（入口A序列，σ=|P|/|ε|）：")
        for s in nested_growth():
            print(f"  t={s['t']} {s['event']}: P={s['P']:>2} E={s['E']:>3} "
                  f"σ={fmt_sigma(s['sigma'])} degO={s['degO']}")
        adj = cluster42_adj(); dist = bfs_layers(adj)
        print("42团簇按 hop 分层：")
        for k in sorted(set(dist.values())):
            r = sigma_ball(adj, dist, k)
            sh = sigma_shell(adj, dist, k)
            deg_txt = "未定义" if r["avg_deg"] is None else "%.3f" % r["avg_deg"]
            print(f"  k={k} 球：P={r['P']} E={r['E']} σ={fmt_sigma(r['sigma'])} "
                  f"⟨deg⟩={deg_txt} | 壳：P={sh['P']} E={sh['E']} σ={fmt_sigma(sh['sigma'])}")
        return
    if opts.get("verdict") == "1":
        v = verdict()
        print(f"  hop 层数={v['layers']} 足够判 1/k? {v['enough_layers_for_1k']}")
        print("  球读数:", [(r["k"], r["P"], r["E"],
                           "未定义(E=0)" if r["sigma"] is None else round(r["sigma"], 4))
                          for r in v["balls"]])
        print("  结论:", v["conclusion"])
        return
    selftest()


if __name__ == "__main__":
    main(sys.argv[1:])
