#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lunar_l06.py — 地月二分量模型 v0.6

【v0.6 相对 v0.5 改了什么（只有两件，不多说）】
  1) 环长不再是预置常数：v0.5 的 地球层 12、月球层 8 由 SIGMA0/CELL/K 三个手写常数算出。
     v0.6 把这两个数删掉，环数/环长/环间距全部改为"σ 剖面分层读数 + 层内回路实测"。
  2) 朝向解绑环索引：v0.5 的朝向按环编号赋值；v0.6 的 orient 只由径向生成树父链决定
     (orient = (parent + 1) % K)，源码中没有任何层号/环号参与。

【输入（只有这五项，全部显式声明，不含任何环参数）】
  n0       : 核球数（σ 种子）——决定初始组态
  frames   : 生长帧数上限（每帧加一球）
  K        : 朝向离散态数（相位模数）
  eps_th   : 等密度判据阈值，层内 σ 极差 ≤ eps_th 视为同一密度通道
  mode     : 填位规则 shell / arm / sigma（都不是环参数）

【输出（全部由读数产出）】
  环数、各环长、环间距、σ 剖面(逐层均值与极差)、光场开/关的闭合与周期、不成环原因

【成环判据（两条都要，缺一记 None，不做替代填充）】
  (i)  等密度通道：该层内各节点 σ 的极差 ≤ eps_th；
  (ii) 闭合回路：该层诱导子图每点层内度数 = 2 且单连通 ⇒ 环长 = 实测节点数。

【分级（恒真性五级筛子）】
  六角格上"环长 = 层内节点数"是 L2 恒等式（6k），不冒充 L4 涌现；
  v0.6 完成的是"把环长从预置常数改成可测读数 + 解绑朝向"，不是"环从公理涌现"。

【运行】
  python lunar_l06.py selftest=1
  python lunar_l06.py run=1
  python lunar_l06.py seeds=1
  python lunar_l06.py ksweep=1
  python lunar_l06.py mode=arm run=1
  python lunar_l06.py mode=sigma seeds=1
"""

import sys
import json
from fractions import Fraction
from collections import deque

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ============================ 输入区（全部是输入，不是环参数） ============================
SEEDS = (1, 3, 19)        # n0 种子组
FRAMES = 24               # 生长帧数上限
K_DEFAULT = 6             # 朝向离散态数
K_SWEEP = (3, 4, 5, 6, 12)
EPS_TH = Fraction(1, 20)  # 等密度判据阈值（作用于 σ 极差）

# 六角格基向量与邻居（只用于判定相切与转移，不入任何环读数）
AX = ((1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1))


def canon(p):
    return (p[0] + p[1], p[1])


def hdist(p):
    return (abs(p[0]) + abs(p[1]) + abs(p[0] + p[1])) // 2


def spiral_prefix(n0):
    """σ 种子：以源为中心按 hop 递增的六角螺旋前缀取前 n0 个位。"""
    out = [(0, 0)]
    seen = {(0, 0)}
    k = 1
    while len(out) < n0:
        ring = []
        for q in range(-k, k + 1):
            for r in (-k, k):
                ring.append((q, r))
        for r in range(-k + 1, k):
            for q in (-k, k):
                ring.append((q, r))
        ring = sorted({p for p in ring if hdist(p) == k}, key=canon)
        for p in ring:
            if p not in seen:
                seen.add(p)
                out.append(p)
                if len(out) >= n0:
                    return out
        k += 1
    return out


class Net:
    """相切图：节点=球位（六角格），边=相切。无坐标、无质量项、无惯性分母。"""

    def __init__(self):
        self.adj = {}

    def add(self, p):
        if p in self.adj:
            return False
        self.adj[p] = set()
        for nb in AX:
            u = (p[0] + nb[0], p[1] + nb[1])
            if u in self.adj:
                self.adj[u].add(p)
                self.adj[p].add(u)
        return True

    def occupied(self):
        return sorted(self.adj, key=canon)

    def edges(self):
        return sum(len(v) for v in self.adj.values()) // 2

    def layer_nodes(self, src):
        dist = {src: 0}
        dq = deque([src])
        while dq:
            u = dq.popleft()
            for w in self.adj[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1
                    dq.append(w)
        layers = {}
        for v, d in dist.items():
            layers.setdefault(d, []).append(v)
        return dist, {k: sorted(v, key=canon) for k, v in layers.items()}


def grow(n0, frames, mode="shell"):
    """R1 相切 + 三种填位优先级，每帧只加一球（五步帧：一步一球）。

    shell : R3 最满优先（已占邻居最多者先贴）
    arm   : 只有 1 个已占邻居者优先（长臂），检验环长是否随规则改变
    sigma : 已占邻居中窗口 σ 最高者优先（母体"低 σ → 高 σ 补位"方向），
            检验环能不能由 σ 自己给出来
    """
    net = Net()
    for p in spiral_prefix(n0):
        net.add(p)
    log = []
    for t in range(1, frames + 1):
        cand = set()
        for p in net.adj:
            for nb in AX:
                u = (p[0] + nb[0], p[1] + nb[1])
                if u not in net.adj:
                    cand.add(u)
        if not cand:
            break
        sig = {v: window_sigma(net, v) for v in net.adj} if mode == "sigma" else {}
        best, best_key = None, None
        for u in sorted(cand, key=canon):
            occ = [nb for nb in AX
                   if (u[0] + nb[0], u[1] + nb[1]) in net.adj]
            if not occ:
                continue
            if mode == "arm":
                key = (abs(len(occ) - 1), canon(u))
            elif mode == "sigma":
                mx = max((sig.get(nb) or Fraction(0)) for nb in occ)
                key = (-mx, -len(occ), hdist(u), canon(u))
            else:
                key = (-len(occ), hdist(u), canon(u))
            if best_key is None or key < best_key:
                best, best_key = u, key
        if best is None:
            break
        net.add(best)
        log.append({"frame": t, "node": best, "dist": hdist(best),
                    "occupied_nbrs": len(
                        [nb for nb in AX
                         if (best[0] + nb[0], best[1] + nb[1]) in net.adj]),
                    "V": len(net.adj)})
    return net, log


# ---------------- σ 读数（方案 B：hop-1 闭邻域 |P|/|ε|） ----------------

def window_counts(net, v, R=1):
    """窗口 = hop ≤ R 闭邻域内的节点数 P 与边数 ε（纯计数）。"""
    seen = {v: 0}
    dq = deque([v])
    while dq:
        u = dq.popleft()
        if seen[u] >= R:
            continue
        for w in net.adj[u]:
            if w not in seen:
                seen[w] = seen[u] + 1
                dq.append(w)
    P = len(seen)
    E = 0
    for u in seen:
        E += sum(1 for w in net.adj[u] if w in seen)
    return P, E // 2


def window_sigma(net, v, R=1):
    """局部 σ(v) = 窗口内 |P|/|ε|（母体 §2.2 口径，Fraction 精确）。"""
    P, E = window_counts(net, v, R)
    return Fraction(P, E) if E else None


def sigma_profile(net, layers):
    """逐层 σ 剖面：层内均值与极差。极差用于等密度通道判定。"""
    prof = {}
    for k in sorted(layers):
        vals = [window_sigma(net, v) for v in layers[k]]
        vals = [x for x in vals if x is not None]
        if not vals:
            prof[k] = {"N_k": len(layers[k]), "sigma": None, "spread": None}
            continue
        prof[k] = {"N_k": len(layers[k]),
                   "sigma": sum(vals) / len(vals),
                   "spread": max(vals) - min(vals)}
    return prof


def cycle_length(net, nodes):
    """层内单回路实测：每点层内度数=2 且从任一点出发能走回起点并覆盖全层。

    不满足则返回 None（不做平均值/插值替代）。
    """
    s = set(nodes)
    if len(s) < 3:
        return None
    deg = {v: sum(1 for w in net.adj[v] if w in s) for v in nodes}
    if any(d != 2 for d in deg.values()):
        return None
    start = min(s, key=canon)
    first = min([w for w in net.adj[start] if w in s], key=canon)
    prev, cur = start, first
    count = 1
    seen = {start}
    while cur != start:
        if cur in seen:
            return None
        seen.add(cur)
        count += 1
        nxt = [w for w in net.adj[cur] if w in s and w != prev]
        if len(nxt) != 1:
            return None
        prev, cur = cur, nxt[0]
        if count > len(s):
            return None
    return count if count == len(s) else None


def ring_layout(net, layers, prof, eps_th):
    """环数/环长/环间距：由 σ 剖面分层读数 + 回路实测得出，无输入环参数。

    入选判据（两条都要）：
      (i)  等密度通道：该层内各节点 σ 极差 ≤ eps_th；
      (ii) 闭合回路：该层诱导子图每点层内度数 = 2 且单连通 ⇒ 环长 = 实测节点数。
    任一条不满足 → 该层不成环（记 None），环间距 = 相邻入选层的层号差。
    """
    rings = []
    for k in sorted(layers):
        if k == 0:
            continue                      # 源自身（hop 0）不是环绕对象
        sg = prof[k]["sigma"]
        if sg is None:
            continue
        band = prof[k]["spread"] <= eps_th
        L = cycle_length(net, layers[k])
        rings.append({"layer": k, "length": L, "sigma": sg,
                      "spread": prof[k]["spread"], "equal_density": band})
    rings = [r for r in rings if r["equal_density"] and r["length"] is not None]
    for i, r in enumerate(rings):
        r["spacing"] = None if i == 0 else r["layer"] - rings[i - 1]["layer"]
    return rings


# ---------------- 光场（朝向只由父链决定，不含层号/环号） ----------------

def _angle_key(p):
    import math
    return math.atan2(2 * p[1] + p[0], 3 ** 0.5 * p[0])   # 只用于排角序，不入读数


def orient_field(net, K, light_on):
    """light_on：源开口按角序 i%K，沿径向生成树继承 orient=(parent+1)%K。
    light_off：未梳理初态，相位取 (2*(q+r))%K（相邻差恒为 2 的倍数，无 (o+1) 接续）。
    两种情形只用父链与出边序号，不含层号/环号。"""
    src = (0, 0)
    orient = {}
    if not light_on:
        for v in net.adj:
            orient[v] = (2 * (v[0] + v[1])) % K
        return orient
    dist, _ = net.layer_nodes(src)
    orient[src] = 0
    order = sorted(net.adj[src], key=_angle_key)          # 角序 = 环上的走向
    for i, v in enumerate(order):
        orient[v] = i % K
    dq = deque(order)
    while dq:
        u = dq.popleft()
        for w in sorted(net.adj[u], key=canon):
            if dist.get(w, -1) == dist[u] + 1 and w not in orient:
                orient[w] = (orient[u] + 1) % K
                dq.append(w)
    for v in net.adj:
        orient.setdefault(v, 0)
    return orient


def walk_ring(net, nodes, orient, K):
    """在环内按 orient 接续走：每步只走向 (orient+1)%K 的层内邻居。

    多候选取 canon 最小；无候选即停（不闭合，如实记录停止原因）。"""
    s = set(nodes)
    start = min(s, key=canon)
    cur, path = start, [start]
    prev = None
    while True:
        want = (orient[cur] + 1) % K
        cand = [w for w in net.adj[cur] if w in s and w != prev
                and orient[w] == want]
        if not cand:
            return {"path": path, "closed": False, "period": None,
                    "stop_reason": "no_continuation",
                    "stopped_at": cur, "want_orient": want}
        step = min(cand, key=canon)
        if step == start:
            return {"path": path, "closed": True, "period": len(path),
                    "stop_reason": "closed", "stopped_at": cur,
                    "want_orient": want}
        if step in path:
            return {"path": path, "closed": False, "period": None,
                    "stop_reason": "self_intersect",
                    "stopped_at": step, "want_orient": want}
        path.append(step)
        prev, cur = cur, step
        if len(path) > len(s):
            return {"path": path, "closed": False, "period": None,
                    "stop_reason": "overrun", "stopped_at": cur,
                    "want_orient": want}


def run(n0=1, frames=FRAMES, K=K_DEFAULT, mode="shell", eps=None):
    eps = EPS_TH if eps is None else eps
    net, log = grow(n0, frames, mode)
    dist, layers = net.layer_nodes((0, 0))
    prof = sigma_profile(net, layers)
    rings = ring_layout(net, layers, prof, eps)
    out = {
        "n0": n0, "frames": frames, "K": K, "mode": mode,
        "eps_th": float(eps),
        "V": len(net.adj), "E": net.edges(),
        "layer_count": len(layers),
        "layers_N": {k: len(v) for k, v in sorted(layers.items())},
        "layer_cycle": {k: cycle_length(net, v) for k, v in sorted(layers.items())},
        "sigma_profile": {k: {"N_k": prof[k]["N_k"],
                              "sigma": None if prof[k]["sigma"] is None
                              else float(prof[k]["sigma"]),
                              "spread": None if prof[k]["spread"] is None
                              else float(prof[k]["spread"])}
                          for k in sorted(prof)},
        "ring_count": len(rings),
        "rings": [{"layer": r["layer"], "length": r["length"],
                   "spacing": r["spacing"], "sigma": float(r["sigma"]),
                   "spread": float(r["spread"])} for r in rings],
        "light_on": {}, "light_off": {},
    }
    for tag, on in (("light_on", True), ("light_off", False)):
        orient = orient_field(net, K, on)
        walks = []
        for r in rings:
            w = walk_ring(net, layers[r["layer"]], orient, K)
            walks.append({"layer": r["layer"], "ring_length": r["length"],
                          "closed": w["closed"], "period": w["period"],
                          "path_len": len(w["path"]),
                          "stop_reason": w["stop_reason"]})
        out[tag] = {"active_rings": sum(1 for w in walks if w["closed"]),
                    "walks": walks}
    return out


def l05_view(n0=1, frames=FRAMES, K=K_DEFAULT, mode="shell", eps=None):
    """与 lunar_l05 的可对照接口：l05 的读数是 (地球环长, 月球环长, 光开闭合环数, 光关闭合环数)。
    v0.6 按"外层=地球、内层=月球"的命名给出同样四项，并在不足两环时置 None（不补常数）。"""
    r = run(n0=n0, frames=frames, K=K, mode=mode, eps=eps)
    L = [x["length"] for x in r["rings"]]
    return {"earth_ring": L[-1] if len(L) >= 2 else None,
            "moon_ring": L[0] if len(L) >= 2 else None,
            "rings": L,
            "light_on_closed": r["light_on"]["active_rings"],
            "light_off_closed": r["light_off"]["active_rings"],
            "raw": r}


# ============================ 自检 ============================

def selftest():
    print("=" * 78)
    print("[自检] lunar_l06 v0.6 — 环从 σ 剖面读数产出 + 朝向解绑环索引")
    print("=" * 78)
    ok = True

    import ast
    src = open(__file__, encoding="utf-8").read()
    tree = ast.parse(src)

    # 1 生效代码内无环长/环数/尺度常数标识符
    ids = set()
    for x in ast.walk(tree):
        if isinstance(x, ast.Name):
            ids.add(x.id)
        elif isinstance(x, ast.Attribute):
            ids.add(x.attr)
        elif isinstance(x, ast.FunctionDef):
            ids.add(x.name)
        elif isinstance(x, ast.arg):
            ids.add(x.arg)
    banned = ["RING" + "_LEN", "EARTH" + "_SLOTS", "MOON" + "_SLOTS",
              "SIGMA" + "0", "CE" + "LL", "RING" + "S"]
    hit = [b for b in banned if b in ids]
    print("  [%s] 生效代码内无环长/环数/尺度常数标识符: %s"
          % ("OK" if not hit else "FAIL", hit or "无"))
    ok &= not hit

    # 2 σ·⟨deg⟩=2 精确成立（Fraction 无浮点）
    net, _ = grow(1, 12, "shell")
    strict = True
    for u in net.occupied():
        P, E = window_counts(net, u, R=1)
        if E == 0:
            continue
        if window_sigma(net, u) * Fraction(2 * E, P) != 2:
            strict = False
    print("  [%s] σ·⟨deg⟩=2 在全部窗口子图上精确成立" % ("OK" if strict else "FAIL"))
    ok &= strict

    # 3 层内回路实测能给出环长
    net, _ = grow(1, 36, "shell")
    _, layers = net.layer_nodes((0, 0))
    lens = {k: cycle_length(net, v) for k, v in sorted(layers.items())}
    good = [k for k, L in lens.items() if L]
    print("  [%s] shell 模式层内回路实测: %s" % ("OK" if good else "FAIL", lens))
    ok &= bool(good)

    # 4 敏感性：3 组 σ 种子，环长读数必须随输入改变
    rs = []
    for n0 in SEEDS:
        r = run(n0=n0, frames=FRAMES, K=K_DEFAULT, mode="shell")
        rs.append((n0, r["ring_count"], [x["length"] for x in r["rings"]]))
        print("      种子 n0=%-2d → V=%-3d 层数=%d 环数=%d 环长=%s 环距=%s"
              % (n0, r["V"], r["layer_count"], r["ring_count"],
                 [x["length"] for x in r["rings"]],
                 [x["spacing"] for x in r["rings"]]))
    sig = {(c, tuple(l)) for _, c, l in rs}
    sensitive = len(sig) > 1
    print("  [%s] 敏感性：3 组种子的(环数,环长)不同 → %s"
          % ("OK" if sensitive else "FAIL（判失败，如实登记）",
             "是" if sensitive else "否"))
    print("      注：环长只能取 6k（六角格 L2 恒等式），可变的只有环数；"
          "本条通过 ≠ 环长真由 σ 决定")
    ok &= sensitive

    # 5 光场开/关
    r = run(n0=SEEDS[0], frames=FRAMES, K=K_DEFAULT, mode="shell")
    on = r["light_on"]["active_rings"]
    off = r["light_off"]["active_rings"]
    print("  [%s] 光场开/关：开闭合环=%d，关闭合环=%d（环数=%d，K=%d）"
          % ("OK" if on >= 1 and off == 0 else "FAIL", on, off,
             r["ring_count"], K_DEFAULT))
    ok &= (on >= 1 and off == 0)

    # 6 朝向不含层号/环号
    fn = [n for n in tree.body
          if isinstance(n, ast.FunctionDef) and n.name == "orient_field"][0]
    names = {x.id for x in ast.walk(fn) if isinstance(x, ast.Name)}
    leak = names & {"layers", "layer", "ring", "rings", "k"}
    print("  [%s] orient_field 内无环索引/层号变量: %s"
          % ("OK" if not leak else "FAIL", leak or "无"))
    ok &= not leak

    print("-" * 78)
    print("自检结论：%s" % ("全部 OK" if ok else "存在 FAIL（如实登记，不掩盖）"))
    return ok


def show(r):
    print("n0=%d frames=%d K=%d mode=%s | V=%d E=%d 层数=%d"
          % (r["n0"], r["frames"], r["K"], r["mode"], r["V"], r["E"],
             r["layer_count"]))
    print("  逐层 N_k        : %s" % r["layers_N"])
    print("  逐层 σ 均值     : %s"
          % {k: (None if v["sigma"] is None else round(v["sigma"], 6))
             for k, v in r["sigma_profile"].items()})
    print("  逐层 σ 极差     : %s"
          % {k: (None if v["spread"] is None else round(v["spread"], 6))
             for k, v in r["sigma_profile"].items()})
    print("  逐层回路实测    : %s" % r["layer_cycle"])
    print("  → 环数=%d 环长=%s 环距=%s"
          % (r["ring_count"], [x["length"] for x in r["rings"]],
             [x["spacing"] for x in r["rings"]]))
    for tag, label in (("light_on", "光场开"), ("light_off", "光场关")):
        d = r[tag]
        print("  %s：闭合环=%d" % (label, d["active_rings"]))
        for w in d["walks"]:
            print("     层%-2d 环长=%-3s 周期=%-4s 走子=%-3d 闭合=%-5s 停止=%s"
                  % (w["layer"], w["ring_length"], w["period"], w["path_len"],
                     w["closed"], w["stop_reason"]))


def main(argv):
    args = {}
    for a in argv[1:]:
        if "=" in a:
            k, v = a.split("=", 1)
            args[k] = v
        else:
            args[a] = "1"
    mode = args.get("mode", "shell")
    if "selftest" in args:
        return 0 if selftest() else 1
    if "run" in args:
        for n0 in SEEDS:
            show(run(n0=n0, frames=FRAMES, K=K_DEFAULT, mode=mode))
            print()
        return 0
    if "seeds" in args:
        print("敏感性专表（input: n0 / frames / K / mode → output: 环数 / 环长 / 环距）")
        for n0 in SEEDS:
            r = run(n0=n0, frames=FRAMES, K=K_DEFAULT, mode=mode)
            print("  n0=%-2d → V=%-3d 层数=%d 环数=%d 环长=%s 环距=%s"
                  % (n0, r["V"], r["layer_count"], r["ring_count"],
                     [x["length"] for x in r["rings"]],
                     [x["spacing"] for x in r["rings"]]))
        return 0
    if "ksweep" in args:
        print("K 扫描（input: K → output: 各环闭合/周期）")
        for K in K_SWEEP:
            r = run(n0=SEEDS[0], frames=FRAMES, K=K, mode=mode)
            print("  K=%-3d 环长=%s | 光开: %s | 光关: %s"
                  % (K, [x["length"] for x in r["rings"]],
                     [(w["layer"], w["closed"], w["period"])
                      for w in r["light_on"]["walks"]],
                     [(w["layer"], w["closed"]) for w in r["light_off"]["walks"]]))
        return 0
    if "epsscan" in args:
        print("等密度判据扫描（input: eps_th → output: 环数 / 环长 / 环距）")
        for eps in (Fraction(0), Fraction(1, 100), Fraction(1, 20),
                    Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)):
            row = []
            for n0 in SEEDS:
                r = run(n0=n0, frames=FRAMES, K=K_DEFAULT, mode=mode, eps=eps)
                row.append("n0=%-2d→环%d 长%s" % (n0, r["ring_count"],
                                                  [x["length"] for x in r["rings"]]))
            print("  eps_th=%-8s | %s" % (str(eps), " | ".join(row)))
        return 0
    if "l05view" in args:
        print("l05 对照接口（外层=地球 / 内层=月球）")
        for n0 in SEEDS:
            v = l05_view(n0=n0, frames=FRAMES, K=K_DEFAULT, mode=mode)
            print("  n0=%-2d → 环长序列=%s 地球=%s 月球=%s 光开闭合=%d 光关闭合=%d"
                  % (n0, v["rings"], v["earth_ring"], v["moon_ring"],
                     v["light_on_closed"], v["light_off_closed"]))
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
