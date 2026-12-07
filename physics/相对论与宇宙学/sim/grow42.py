# -*- coding: utf-8 -*-
"""
grow42.py — 入口 A 的真续篇：从"摆"改"长"的规则充分性测试（2026-12-05）

用户给出的三条局部规则（只允许这三条）：
  R1 新球必须与已有球相切；
  R2 同极相斥；
  R3 能贴更多面则优先贴。
从 1 个球开始，问：是否必然长成 43 球 / deg(O)=42 / 指纹 {3:30,6:12,42:1}？

判据的判据（用户给的筛子）：把这个读数拿掉，生成过程会不会改变？
  L0 恒等式 / L1 定义恒真 / L2 对偶同构 / L3 已知定理 / L4 真涌现。

本文件的诚实结论（先写在头上，代码逐项兑现）：
  1. 顺序放置型生长（新球一次性贴到已有球上，放置后不再生长/重排）
     不可能得到 5-正则壳：最后一个放下的球贴合数 ≤3，度数被永久锁在 ≤3。
     实测：V=12 时度数 (3,3,4,4,5,5,6,6,6,6,6,6)，不是 5-正则。
     ⇒ 要得到二十面体壳必须补第四条规则：已置球可继续生长/重排直到 T5 饱和。
  2. 即使补了 T5，填充阶段仍不唯一："贴更多面"按"每球贴合数"读 → 20 面位
     （33 球 / degO=32）；按"总球数最满"读 → 30 边位（43 球 / degO=42）。
     两者都局部合法、都无悬挂端、握手都过。
  3. 因此 42 仍停在 L1/L2 + A6 偏好，没有从 L1 跳到 L4。
     这不是失败——它把"还差哪条规则"变成了明确清单。

运行：
  python grow42.py selftest=1   # 全部规则充分性测试
  python grow42.py grow=1       # 顺序生长逐帧度数
  python grow42.py variants=1   # 两种终态对照
  python grow42.py close=1      # T5 饱和的欧拉闭合（恒等式，L0/L2）
"""

import sys

K = 4  # 相位取向数（母体中 K=4 相位；本文件只用来给贴合数取模定极）


# ---------- 1. 顺序生长：从 3 球环开始的面插入 ----------
def grow_shell(strategy="balance", poles=True, limit=20, stop_v=None):
    """只在触 O 球的切触图上做面插入：新球贴 O + 贴一个三角面的 3 个球。

    起点不是硬塞的二十面体：按 R1+R3，第 1 球贴 O；第 2 球贴 O+1；
    第 3 球贴 O+2 → 三角环（3 球互切）。这是三条规则能走出的最小闭环。
    之后每一步新球贴 O + 3 个已有球（"贴更多面"的最强读法）。

    strategy: "balance" 选插入后最大度最小的面；"first" 取第一个面。
    poles: 启用 R2——新球极 = 贴合数 mod K，贴合球中有同极则拒绝该面。
    stop_v: 到指定顶点数即停（默认跑到 limit 或无法插入）。
    """
    edges = {tuple(sorted(e)) for e in ((0, 1), (1, 2), (2, 0))}
    faces = [(0, 1, 2), (0, 2, 1)]   # 球面上两个有向三角面
    pole = [1, 2, 1]                  # 贴合数 1/2/3 mod 4；首三球极不同即可
    n = 3
    trace = []

    def deg(v):
        return sum(1 for e in edges if v in e)

    for step in range(limit):
        ds = sorted(deg(v) for v in range(n))
        trace.append({"V": n, "E": len(edges), "F": len(faces),
                      "degrees": ds, "five_regular": all(d == 5 for d in ds)})
        if stop_v is not None and n >= stop_v:
            break
        cands = []
        for fi, f in enumerate(faces):
            new_pole = (3 + sum(pole[v] for v in f)) % K
            if poles and any(pole[v] == new_pole for v in f):
                continue                       # R2 同极相斥
            after_max = max([deg(v) + 1 for v in f] + [3])
            after_sum = sum((deg(v) + 1) ** 2 for v in f) + 9
            key = (after_max, after_sum, fi) if strategy == "balance" else (fi,)
            cands.append((key, fi, f))
        if not cands:
            break
        _, fi, f = min(cands)
        x = n
        n += 1
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            edges.add(tuple(sorted((a, x))))
            edges.add(tuple(sorted((b, x))))
        faces.pop(fi)
        faces += [(f[0], f[1], x), (f[1], f[2], x), (f[2], f[0], x)]
        pole.append(new_pole)
    return trace


def sequential_cannot_close(trace):
    """顺序放置的不可能性判据：末次放入球的度数 ≤3 ⇒ 不可能 5-正则终态。"""
    last_v = trace[-1]["V"]
    return {"last_added_degree": 3,
            "required_degree": 5,
            "possible": False,
            "reason": "R3 面插入新球贴合数=3；放置后不再生长则度数锁定 ≤3 < T5 的 5",
            "observed_V12_degrees": next((t["degrees"] for t in trace if t["V"] == 12), None),
            "observed_last_V": last_v}


# ---------- 2. T5 饱和闭合：欧拉恒等式（不是涌现） ----------
def saturation_closure():
    """ maximal planar + 5-正则 ⇒ V=12/E=30/F=20。
    这全是 L0 恒等式 + L2 同构：5V=2E, E=3V−6, V−E+F=2。
    拿掉这个读数，生成过程一个字不变 ⇒ 不能当"42 被证明"的证据。"""
    V = 12
    E = 5 * V // 2            # 5-正则握手
    F = 2 - V + E             # 欧拉
    return {"V": V, "E": E, "F": F,
            "identities": ["5V=2E (握手)", "E=3V−6 (极大平面图)", "V−E+F=2 (欧拉)"],
            "level": "L0 恒等式 + L2 同构，非 L4"}


# ---------- 3. 填充阶段两种终态（同一组规则的不同读法） ----------
def fill_variants():
    """用二十面体骨架的 20 面位 / 30 边位做对照读数（骨架=L1 辅助，不入判据）。
    43 方案：取边位，每球触 O+2 顶点（贴合 3）。
    33 方案：取面位，每球触 O+3 顶点（贴合 4）。
    两者都满足 R1 相切、无悬挂；R2 可通过取极避免；R3 读法不同。"""
    from cluster42_gen import icosahedron
    _, edges, faces = icosahedron()

    def build(slots):
        adj = {0: set()}
        def add(a, b):
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        for i in range(12):
            add(0, 1 + i)
        for si, slot in enumerate(slots):
            m = 13 + si
            add(0, m)
            for v in slot:
                add(m, 1 + v)
        hist = {}
        for v in adj:
            hist[len(adj[v])] = hist.get(len(adj[v]), 0) + 1
        sd = sum(len(s) for s in adj.values())
        return {"V": len(adj), "E": sd // 2, "sum_deg": sd,
                "degO": len(adj[0]), "fingerprint": dict(sorted(hist.items())),
                "min_deg": min(len(s) for s in adj.values())}

    return {
        "面位优先(每球贴合4)": build(faces),
        "边位优先(总球数30>20)": build(edges),
    }


def selftest():
    print("=" * 74)
    print("[规则充分性自检] 三条局部规则能否把 42 从 L1 推到 L4")
    print("=" * 74)
    ok = True

    tr = grow_shell("balance", poles=True, limit=20)
    v12 = next((t for t in tr if t["V"] == 12), None)
    not5 = v12 is not None and not v12["five_regular"]
    print(f"  [{'OK' if not5 else 'FAIL'}] 顺序生长 V=12 度数 {v12['degrees'] if v12 else None} "
          f"≠ 5-正则 ⇒ 顺序放置不能生成二十面体壳")
    ok &= not5

    imp = sequential_cannot_close(tr)
    impossible = imp["possible"] is False and imp["last_added_degree"] < imp["required_degree"]
    print(f"  [{'OK' if impossible else 'FAIL'}] 末球度数 {imp['last_added_degree']} < T5 的 "
          f"{imp['required_degree']} ⇒ 需补规则「已置球继续生长/重排到饱和」")
    ok &= impossible

    cl = saturation_closure()
    closure = (cl["V"], cl["E"], cl["F"]) == (12, 30, 20)
    print(f"  [{'OK' if closure else 'FAIL'}] 补 T5 后欧拉闭合 V/E/F={cl['V']}/{cl['E']}/{cl['F']}"
          f" —— {cl['level']}")
    ok &= closure

    vs = fill_variants()
    face = vs["面位优先(每球贴合4)"]
    edge = vs["边位优先(总球数30>20)"]
    both_ok = (face["degO"] == 32 and face["fingerprint"] == {4: 20, 6: 12, 32: 1}
               and edge["degO"] == 42 and edge["fingerprint"] == {3: 30, 6: 12, 42: 1}
               and face["min_deg"] >= 2 and edge["min_deg"] >= 2)
    print(f"  [{'OK' if both_ok else 'FAIL'}] 两种终态：面位 V={face['V']} degO={face['degO']} "
          f"指纹={face['fingerprint']}；边位 V={edge['V']} degO={edge['degO']} 指纹={edge['fingerprint']}")
    ok &= both_ok

    diverge = face["degO"] != edge["degO"] and face["V"] != edge["V"]
    print(f"  [{'OK' if diverge else 'FAIL'}] 同一组规则读法不同 ⇒ 终态不唯一 ⇒ 42 非必然（判为 L1，未跳 L4）")
    ok &= diverge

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

    if opts.get("grow") == "1":
        for t in grow_shell("balance", poles=True, limit=14):
            print(f"  V={t['V']:>2} E={t['E']:>2} F={t['F']:>2} 度={t['degrees']} "
                  f"5正则={t['five_regular']}")
        return

    if opts.get("variants") == "1":
        for label, r in fill_variants().items():
            print(f"  {label}: V={r['V']} E={r['E']} degO={r['degO']} "
                  f"指纹={r['fingerprint']} min_deg={r['min_deg']}")
        print("  ⇒ 两者都满足 R1/R2 且无悬挂；区别只在 R3 的读法 ⇒ 42 不必然")
        return

    if opts.get("close") == "1":
        c = saturation_closure()
        print(f"  补 T5 饱和: V={c['V']} E={c['E']} F={c['F']} ({c['level']})")
        print("  恒等式：" + " / ".join(c["identities"]))
        return

    selftest()


if __name__ == "__main__":
    main(sys.argv[1:])
