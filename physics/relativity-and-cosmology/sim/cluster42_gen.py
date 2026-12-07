# -*- coding: utf-8 -*-
"""
cluster42_gen.py — 入口 A：42 团簇的生成过程（2026-12-05，v0.2）

问题（用户）：T5 给出 deg(O)=42 这个数，但没给"从 12/30/20 如何叠出 42"
的生成步骤。做到这一步才拥有第一个"可以再叠一层的完整单元"。
判据（用户）：跑出来的 42 团簇 Σdeg=204=2×102 握手自洽是否自动成立；
若不成立，说明 T5 的互斥规则有问题。

恒真性五级（用户给的筛子，2026-12-05 追加）：
  L0 恒等式（Σdeg=2|ε|、欧拉）｜L1 定义恒真（度数指纹）｜L2 对偶/同构
  （20 面位边邻接=十二面体）｜L3 已知定理（十二面体哈密顿）｜L4 真涌现（待建）
  判据的判据：把这个读数拿掉，生成过程会不会改变？不会 → L0–L2，是事后描述。

入口 A 的诚实边界（必须随结论一起引用）：
  本文件验证的是「给定最满原则，42 自洽」，不是「42 必然」。
  T5 的"取边位不取面位"由 A6 给出，A6 目前只是偏好——互斥只排除共存，
  没有排除"只取 32"。补跑 face_only=1 证明 32 方案同样无悬挂、指纹自洽。
  因此 42 的唯一性只能靠最满原则（30>20），不能靠结构。

母体锚点：
  SPUM2611 定理 T5：deg(O)=42 = 12 顶点位 + 30 边位；面位 20 与边位 30
    在 O 表面互斥（60/60 对重叠，平均 1.68%）→ 二选一取边位（最满）。
  图论/spum-计数关系.md C3/C5/C10：V=12,E=30,F=20；43 球构造
    "重叠 0 对、相切 102 对、中心相切 42 球"。
  白皮书 B.4：42 = 12+30，依赖 A6（排序假设，非公理）。

生成规则（纯图论，无坐标/无 π/无几何）：
  t0 种下中心 O。
  t1 沿二十面体 12 顶点位放 12 球，各触 O。
  t2 沿每条边（E=30）放 1 个边位球，触 O + 该边两端顶点。
  t3 面位（F=20）候选：与边位互斥 → 拒绝，deg(O) 停在 42。
  邻接来自"相切"：O–顶点 12 + O–边位 30 + 边位–端点 60 = 102 边。

关键发现（判据的正确读法）：
  握手引理 Σdeg=2|ε| 是恒等式——任何图都成立（本文件 selftest 里
  故意构造错误邻接 E=18 时仍 36=2×18）。因此"204=2×102"的成立
  不检验互斥规则。有内容的判据是"中心 deg=42 且无悬挂端"这一度数
  指纹，以及互斥前后 42 vs 62 的边位/面位二选一是否改变中心度数。
  换句话说：握手自洽是必要条件且平凡；真正被生成过程验证的是
  T5 的度数指纹 {3:30, 6:12, 42:1} 能否由规则叠出。

运行：
  python cluster42_gen.py selftest=1   # 自检：骨架/握手/指纹/互斥/32反事实/环长裁定
  python cluster42_gen.py gen=1        # 逐帧打印生成序列与度数直方图
  python cluster42_gen.py compare=1    # 42(边位) vs 32(面位) vs 62(全取) 三方对照
  python cluster42_gen.py faceonly=1   # 只取面位的 32 方案
  python cluster42_gen.py ring=1       # 自转壳（原"对偶环"）路径
  python cluster42_gen.py rule=1       # 环长 12/20/30 的裁定读数
"""

import sys

PHI = (1.0 + 5 ** 0.5) / 2.0


# ---------- C3 骨架：二十面体图（纯组合，坐标只用于判定邻接，不入读数） ----------
def icosahedron():
    """返回 (verts, edges, faces)。verts 为归一化单位向量（L1 辅助）；
    edges/faces 为二十面体图的边与三角面（C3 计数对象：12/30/20）。"""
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
    nearest = ds[0]
    edges = [(i, j) for i in range(12) for j in range(i + 1, 12)
             if abs(d2(i, j) - nearest) < 1e-6]
    eset = {tuple(sorted(e)) for e in edges}
    faces = [(i, j, k) for i in range(12) for j in range(i + 1, 12)
             for k in range(j + 1, 12)
             if (i, j) in eset and (i, k) in eset and (j, k) in eset]
    return verts, edges, faces


# ---------- 生成过程：从骨架叠出 42 团簇 ----------
def build_cluster42(include_face=False, face_only=False):
    """增量生成团簇邻接表。mode 由两个开关组合：
      (False, False) → 43 节点 / degO=42（T5 取边位）
      (False, True)  → 33 节点 / degO=32（反事实：只取面位）
      (True,  False) → 63 节点 / degO=62（反事实：两者全取）

    返回 (adj, meta)。adj[v] = 该节点相切邻居集合。
    """
    verts, edges, faces = icosahedron()
    adj = {0: set()}                      # t0: 中心 O
    meta = {"V_skeleton": 12, "E_skeleton": len(edges), "F_skeleton": len(faces)}

    def add(a, b):
        adj.setdefault(a, set())
        adj.setdefault(b, set())
        adj[a].add(b)
        adj[b].add(a)

    for i in range(12):                   # t1: 12 顶点位，各触 O
        add(0, 1 + i)
    meta["degO_after_vertex"] = len(adj[0])

    if not face_only:                     # t2: 30 边位，触 O + 两端顶点
        for e, (i, j) in enumerate(edges):
            m = 13 + e
            add(0, m)
            add(m, 1 + i)
            add(m, 1 + j)
    meta["degO_after_edge"] = len(adj[0])

    if include_face or face_only:         # t3: 面位触 O + 三角面 3 顶点
        for f, (i, j, k) in enumerate(faces):
            m = 43 + f
            add(0, m)
            add(m, 1 + i)
            add(m, 1 + j)
            add(m, 1 + k)
    meta["degO_final"] = len(adj[0])
    meta["include_face"] = include_face
    meta["face_only"] = face_only
    return adj, meta


# ---------- 审计量 ----------
def handshake(adj):
    """握手引理 Σdeg = 2|ε|（恒等式，任何图成立）。"""
    sdeg = sum(len(s) for s in adj.values())
    nedges = sdeg // 2
    return {"sum_deg": sdeg, "edges": nedges, "two_edges": 2 * nedges,
            "passed": sdeg == 2 * nedges}


def degree_fingerprint(adj):
    """度数指纹：按度数分组计数。这是有内容的判据。"""
    hist = {}
    for v in adj:
        d = len(adj[v])
        hist[d] = hist.get(d, 0) + 1
    dangling = sum(1 for v in adj if len(adj[v]) < 2)
    return {"hist": dict(sorted(hist.items())),
            "min_deg": min(len(adj[v]) for v in adj),
            "max_deg": max(len(adj[v]) for v in adj),
            "dangling": dangling}


def report(adj, label):
    hs = handshake(adj)
    fp = degree_fingerprint(adj)
    return {"label": label, "V": len(adj), "edges": hs["edges"],
            "sum_deg": hs["sum_deg"], "handshake_passed": hs["passed"],
            "fingerprint": fp["hist"], "min_deg": fp["min_deg"],
            "max_deg": fp["max_deg"], "dangling": fp["dangling"]}


def gen_sequence():
    """逐帧生成序列（t0→t3），每帧给 O 度数与累计边数。"""
    verts, edges, faces = icosahedron()
    adj = {0: set()}
    steps = []

    def snap(t, event):
        hs = handshake(adj)
        steps.append({"t": t, "event": event, "V": len(adj),
                      "edges": hs["edges"], "sum_deg": hs["sum_deg"],
                      "degO": len(adj[0]), "degO_ok": len(adj[0]) == 42})

    snap(0, "种下中心 O")
    for i in range(12):
        adj.setdefault(1 + i, set()).add(0)
        adj[0].add(1 + i)
    snap(1, "放 12 顶点位（C4 实面），各触 O")
    for e, (i, j) in enumerate(edges):
        m = 13 + e
        for a, b in ((0, m), (m, 1 + i), (m, 1 + j)):
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
    snap(2, "放 30 边位（C5 边虚面），触 O + 两端顶点 → degO=42")
    snap(3, "面位 20（C6）候选：与边位互斥 → 拒绝 → degO 保持 42")
    return steps


# ---------- 入口 B：面位缝隙 → 自转壳（不是公转） ----------
def face_gap_dual_ring():
    """42 团簇的 20 个面位缝隙，按"共享一条边"邻接（对偶图），
    自发成闭合壳：V=20 / E=30 / 3-正则；存在哈密顿环绕中心 O 一圈。

    命名更正（用户 2026-12-05）：这是「自转壳」，不是「公转环」。
    按 P3-4，绕自身中心 O 的闭合路径 = 天体内部节点绕质心 hop = 自转；
    公转必须绕另一个组态，本入口只有一个 42。公转需要两个 42 及其耦合。

    母体依据：SPUM2611「分形约束生长」——每层粒子填充上一层缝隙；
    42 团簇（取边位）留下 20 个面位空位，即下一层的锚点。
    """
    verts, edges, faces = icosahedron()
    face_of_edge = {}
    for fi, f in enumerate(faces):
        for i in range(3):
            e = tuple(sorted((f[i], f[(i + 1) % 3])))
            face_of_edge.setdefault(e, []).append(fi)
    dual = {fi: set() for fi in range(len(faces))}
    for e, fl in face_of_edge.items():
        a, b = fl                      # 每条边恰属两个面
        dual[a].add(b)
        dual[b].add(a)

    def hamilton(start=0):
        path, used = [start], {start}
        n = len(dual)
        def dfs(v):
            if len(path) == n:
                return start in dual[v]
            for u in sorted(dual[v]):
                if u not in used:
                    used.add(u)
                    path.append(u)
                    if dfs(u):
                        return True
                    path.pop()
                    used.remove(u)
            return False
        return path if dfs(start) else None

    H = hamilton()
    # 面心方向重心（绕中心 O 对称性）
    fc = []
    for f in faces:
        v = tuple(sum(verts[i][k] for i in f) / 3 for k in range(3))
        nn = sum(c * c for c in v) ** 0.5
        fc.append(tuple(c / nn for c in v))
    centroid = tuple(sum(fc[i][k] for i in range(len(faces))) / len(faces)
                     for k in range(3))

    return {
        "V": len(dual),
        "E": sum(len(s) for s in dual.values()) // 2,
        "degree_set": sorted(set(len(dual[f]) for f in dual)),
        "hamilton_exists": H is not None,
        "ring_length": len(H) if H else None,
        "ring_path": H,
        "ring_source_count": "F=20（面位数，骨架计数给出，非预设）",
        "centroid": tuple(round(c, 6) for c in centroid),
        "centered_on_O": all(abs(c) < 1e-6 for c in centroid),
        "motion_class": "自转（绕自身中心 O，P3-4）；非公转",
        "level": "L2/L3（十二面体对偶 + 古典哈密顿结果）+ 用户给的结构对应",
    }


self_rotation_shell = face_gap_dual_ring   # 新名；旧名保留兼容


# ---------- 环长裁定：12 / 20 / 30 ----------
def ring_length_ruling():
    """用户指出的冲突：层1 环长 12(=V)、自转壳 20(=F)、E=30 都能当"环长"。
    裁定：
      · 30 出局——它是对偶图的边数，不是简单回路上经过的节点数（L2 恒等式误用）。
      · 12 与 20 不是竞争：分别是顶点层与缝隙层两张骨架上的闭合回路长度。
      · 两者都是[一个 42 组态内部]的自转周期，不是两个组态的公转周期；
        拿它们与地月公转周期比大小是层级错配（L0.5 内部读数 vs L2 轨道读数）。
      · 径向核算（相切球实现，中心 R=1）：边缝隙球触 O 半径 0.1656、
        面缝隙球 0.2427、顶点球 1.1085——缝隙层在顶点壳之内，
        故"外层周期长于内层"这个前提本身也不成立。
    """
    verts, edges, faces = icosahedron()
    shell = face_gap_dual_ring()
    ratio = (10 + 2 * 5 ** 0.5) ** 0.5 / 4          # 二十面体外接半径/边长
    rv = 1 / (2 * ratio - 1)                        # 顶点球半径（中心 R=1）
    av = 2 * rv
    C = rv - 1
    mid = av * (1 + 5 ** 0.5) / 4
    inr = 3 ** 0.5 * (3 + 5 ** 0.5) / 12 * av
    def hole(perp, dist):
        return (perp ** 2 + dist ** 2 - C ** 2) / (2 * (C + dist)) - 1
    re, rf = hole(av / 2, mid), hole(av / 3 ** 0.5, inr)
    return {
        "vertex_cycle": len(verts),              # 12
        "shell_cycle": shell["ring_length"],     # 20
        "dual_edge_count": shell["E"],           # 30（不是环长）
        "cycle_from_30": False,
        "shell_radial_dists": {"edge_gap": round(1 + re, 6),
                               "face_gap": round(1 + rf, 6),
                               "vertex": round(1 + rv, 6)},
        "shell_inside_vertex": (1 + rf) < (1 + rv),
        "verdict": "12/20 是同一组态两张骨架的各自自转周期；30 是边数不是环长；"
                   "地月公转周期不可由二者比较，须等两个 42 耦合后从耦合图另读",
    }


# ---------- 自检 ----------
def selftest():
    print("=" * 72)
    print("[自检] 入口 A：42 团簇生成 / 握手 / 度数指纹 / 互斥")
    print("=" * 72)
    ok = True

    verts, edges, faces = icosahedron()
    c3 = (len(verts), len(edges), len(faces)) == (12, 30, 20)
    print(f"  [{'OK' if c3 else 'FAIL'}] C3 骨架 V/E/F = {len(verts)}/{len(edges)}/{len(faces)} (期望 12/30/20)")
    ok &= c3

    adj, meta = build_cluster42(False)
    r42 = report(adj, "42团簇(取边位)")
    exp_fp = {3: 30, 6: 12, 42: 1}
    fp_ok = r42["fingerprint"] == exp_fp
    hs_ok = r42["handshake_passed"] and r42["sum_deg"] == 204 and r42["edges"] == 102
    no_dang = r42["dangling"] == 0 and r42["min_deg"] == 3
    print(f"  [{'OK' if hs_ok else 'FAIL'}] 握手 Σdeg={r42['sum_deg']} = 2×{r42['edges']} = {r42['two_edges' if 'two_edges' in r42 else 'sum_deg']} (期望 204=2×102)")
    print(f"  [{'OK' if fp_ok else 'FAIL'}] 度数指纹 {r42['fingerprint']} (期望 {exp_fp})")
    print(f"  [{'OK' if no_dang else 'FAIL'}] 无悬挂端 dangling={r42['dangling']} min_deg={r42['min_deg']} (期望 0/3)")
    ok &= fp_ok and hs_ok and no_dang

    # 握手恒等式的平凡性证明：故意构造错误邻接，握手仍成立
    bogus = {0: {1}, 1: {0}}
    bh = handshake(bogus)
    trivial = bh["passed"] and bh["sum_deg"] == 2
    print(f"  [{'OK' if trivial else 'FAIL'}] 握手平凡性：错误邻接 E={bh['edges']} 仍 Σdeg=2E=2 ⇒ 握手不检验互斥")
    ok &= trivial

    adj32, meta32 = build_cluster42(face_only=True)
    r32 = report(adj32, "32团簇(反事实只取面位)")
    fp32 = {4: 20, 6: 12, 32: 1}
    self32 = (r32["fingerprint"] == fp32 and r32["dangling"] == 0
              and r32["min_deg"] == 4 and r32["edges"] == 92)
    print(f"  [{'OK' if self32 else 'FAIL'}] 只取面位 32 方案也自洽：V={r32['V']} E={r32['edges']} "
          f"degO={r32['degO' if 'degO' in r32 else 'max_deg']} 指纹={r32['fingerprint']} 悬挂=0")
    ok &= self32

    nonunique = (r42["fingerprint"] != r32["fingerprint"] and
                 r42["handshake_passed"] and r32["handshake_passed"])
    print(f"  [{'OK' if nonunique else 'FAIL'}] 32 与 42 握手都过 ⇒ 42 唯一性只能靠最满原则(30>20)，不能靠结构")
    ok &= nonunique

    adj62, meta62 = build_cluster42(True)
    r62 = report(adj62, "62团簇(反事实含面位)")
    contrast = (meta["degO_final"] == 42 and meta62["degO_final"] == 62
                and r62["edges"] == 182)
    print(f"  [{'OK' if contrast else 'FAIL'}] 互斥对照：取边位 degO=42/E=102；含面位 degO=62/E=182")
    ok &= contrast

    steps = gen_sequence()
    seq_ok = steps[-1]["degO"] == 42 and all(s["degO_ok"] or s["t"] < 2 for s in steps)
    print(f"  [{'OK' if seq_ok else 'FAIL'}] 生成序列 degO: {[s['degO'] for s in steps]}")
    ok &= seq_ok

    r = face_gap_dual_ring()
    ring_ok = (r["V"] == 20 and r["E"] == 30 and r["degree_set"] == [3]
               and r["hamilton_exists"] and r["ring_length"] == 20
               and r["centered_on_O"])
    print(f"  [{'OK' if ring_ok else 'FAIL'}] 入口B自转壳: V={r['V']} E={r['E']} "
          f"度={r['degree_set']} 环长={r['ring_length']} 重心={r['centroid']} ({r['motion_class']})")
    ok &= ring_ok

    lr = ring_length_ruling()
    ruling_ok = (lr["vertex_cycle"] == 12 and lr["shell_cycle"] == 20
                 and lr["dual_edge_count"] == 30 and not lr["cycle_from_30"]
                 and lr["shell_inside_vertex"])
    print(f"  [{'OK' if ruling_ok else 'FAIL'}] 环长裁定: 顶点12 / 缝隙20 / 对偶边30(非环长)；"
          f"半径 边缝={lr['shell_radial_dists']['edge_gap']} "
          f"面缝={lr['shell_radial_dists']['face_gap']} 顶点={lr['shell_radial_dists']['vertex']}")
    ok &= ruling_ok

    print(f"  总判定: {'全部通过' if ok else '存在失败'}")
    return ok


def main(argv):
    opts = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            opts[k] = v
    if opts.get("selftest") == "1":
        sys.exit(0 if selftest() else 1)

    if opts.get("gen") == "1":
        print("生成序列（入口 A：从 12/30/20 叠出 42）")
        for s in gen_sequence():
            print(f"  t={s['t']} V={s['V']:>2} 边={s['edges']:>3} Σdeg={s['sum_deg']:>3} "
                  f"degO={s['degO']:>2} {s['event']}")
        return

    if opts.get("compare") == "1":
        variants = [(build_cluster42(False)[0], "取边位(T5)"),
                    (build_cluster42(face_only=True)[0], "只取面位(反事实32)"),
                    (build_cluster42(True)[0], "两者全取(反事实62)")]
        for adj, label in variants:
            r = report(adj, label)
            print(f"  {r['label']}: V={r['V']} E={r['edges']} Σdeg={r['sum_deg']} "
                  f"握手={'过' if r['handshake_passed'] else '败'} "
                  f"指纹={r['fingerprint']} 悬挂={r['dangling']} min_deg={r['min_deg']}")
        print("  ⇒ 三种握手都过（恒等式）；三者都无悬挂 ⇒ 42 唯一性只能靠最满原则 A6 偏好。")
        return

    if opts.get("faceonly") == "1":
        r = report(build_cluster42(face_only=True)[0], "只取面位 32 方案")
        print(f"  V={r['V']} E={r['edges']} Σdeg={r['sum_deg']} 指纹={r['fingerprint']} "
              f"悬挂={r['dangling']} min_deg={r['min_deg']}")
        print("  ⇒ 32 方案也自洽：互斥只排除了共存，没排除只取面位 ⇒ 42 不是结构必然。")
        return

    if opts.get("ring") == "1":
        r = face_gap_dual_ring()
        print(f"  自转壳（原面位缝隙对偶环）：V={r['V']} E={r['E']} 度={r['degree_set']}")
        print(f"  哈密顿环存在={r['hamilton_exists']} 环长={r['ring_length']} "
              f"来源={r['ring_source_count']}")
        print(f"  重心={r['centroid']} 绕中心O对称={r['centered_on_O']}")
        print(f"  运动分类={r['motion_class']} 层级={r['level']}")
        print("  环路径(面位号):", r["ring_path"])
        return

    if opts.get("rule") == "1":
        lr = ring_length_ruling()
        print(f"  顶点层环长={lr['vertex_cycle']}  缝隙层环长={lr['shell_cycle']}  "
              f"对偶边数={lr['dual_edge_count']}(非环长)")
        print(f"  相切球径向: {lr['shell_radial_dists']}  缝隙层在顶点壳内={lr['shell_inside_vertex']}")
        print("  裁定:", lr["verdict"])
        return

    selftest()


if __name__ == "__main__":
    main(sys.argv[1:])
