# -*- coding: utf-8 -*-
"""
solar_l05.py — 太阳系 L0.5 最小起点内核（2026-12-05）

v0.1：仅用 σ 差与光子尾迹，行星沿低密度通道 hop（P3-3）。
v0.2 增量：内禀高密度方向 + 光场外部重定向（P3-5）——用户推理方向落地。
  * 行星带内禀高密度方向 d_int（质量分布不均 → 朝源的 hop-1 邻居方向）。
  * 光场记录"光从哪个邻居到达" incoming[v]（外部信息）。
  * 无光场：沿 d_int 直线运动（§3.3 直线自持），撞中心/卡住，不闭合。
  * 有光场：光从外部改写高密度方向为切向 → 闭合环（P3-5 非对称→切向→闭环）。

纪律：
  * 只有节点、边、度数、hop-1 邻居、整数帧；无坐标、无 π、无积分、无连续群。
  * 无质量项、无惯性质量分母、无加速度 a、无力 F。半径 = 到源的 hop 距离；
    周期 = 绕环一圈的 hop 数。二者都是计数。
  * 仅两条输入：空间密度差（σ 由 hop 距离给出）与光场（光子尾迹 W(v)）。
  * 不拟合观测。输出供后续与观测比对。

依据：.trae/rules/spum-fiber-bundle-axioms.md P1-2 / P1-4 / P2-1~3 / P3-2~3 / P3-5
      SPUM2610.md §3.1（净湮灭源）/ §3.3（σ 不对称→定向位移、直线自持、重新定向）

运行：
  python solar_l05.py run=1          # v0.1 低密度通道模式，24 帧轨迹
  python solar_l05.py redirect=1     # v0.2 方向重定向对照（光场开/关）
  python solar_l05.py selftest=1     # 自检：无质量/a/F、环候选、两模式对照
"""
import sys
import json
from collections import deque

# ---------- 参数（整数；hop 计数口径）----------
RINGS = 4                 # 环层数（不含中心源）
BASE_SLOTS = 6            # 第 1 环槽数
SLOT_STEP = 2             # 每外环增加的槽数 → 环长不同 → 周期不同
SIGMA0 = 10               # σ 基底
SIGMA1 = 100              # σ 源强（整数）
TRAIL_WIN = 12            # 每节点尾迹记录窗口（帧）
EPS_SCALED = 20           # Δσ_avg 阈值，放大 1000 倍后比较（即 0.020）
MIN_TRAIL = 1             # 节点至少被光子经过几次才算有光场读数
FRAMES = 24

# ---------- 图构造：嵌套环 + 径向边（纯组合，无坐标）----------
class Graph:
    def __init__(self, rings=RINGS, base=BASE_SLOTS, step=SLOT_STEP):
        self.src = 0
        self.ring_nodes = {}      # ring index (1..rings) -> [node ids]
        self.node_ring = {0: 0}
        self.adj = {0: []}
        nxt = 1
        for k in range(1, rings + 1):
            nslots = base + step * (k - 1)
            nodes = list(range(nxt, nxt + nslots))
            nxt += nslots
            self.ring_nodes[k] = nodes
            for v in nodes:
                self.node_ring[v] = k
                self.adj[v] = []
        # 中心 → 第 1 环
        self.adj[0] = list(self.ring_nodes[1])
        for v in self.ring_nodes[1]:
            self.adj[v].append(0)
        # 环内边（cycle）
        for k, nodes in self.ring_nodes.items():
            n = len(nodes)
            for i, v in enumerate(nodes):
                self.adj[v].append(nodes[(i + 1) % n])
                self.adj[v].append(nodes[(i - 1) % n])
        # 径向边：内层槽 i ↔ 外层槽 i；外层多出的槽回接内层 (i mod 内环长)
        for k in range(1, rings):
            inner, outer = self.ring_nodes[k], self.ring_nodes[k + 1]
            for i, v in enumerate(inner):
                self.adj[v].append(outer[i % len(outer)])
                self.adj[outer[i % len(outer)]].append(v)
            for i in range(len(inner), len(outer)):
                v, u = outer[i], inner[i % len(inner)]
                self.adj[v].append(u)
                self.adj[u].append(v)
        for v in self.adj:
            self.adj[v] = sorted(set(self.adj[v]))
        # σ 由到源的 hop 距离给出（BFS，整数）
        self.sigma = {}
        dist = {0: 0}
        q = deque([0])
        while q:
            v = q.popleft()
            for u in self.adj[v]:
                if u not in dist:
                    dist[u] = dist[v] + 1
                    q.append(u)
        for v, d in dist.items():
            self.sigma[v] = SIGMA0 + SIGMA1 // (d + 1)
        self.dist = dist

# ---------- 光场：光子尾迹 ----------
class LightField:
    def __init__(self, g):
        self.g = g
        self.w = {v: deque(maxlen=TRAIL_WIN) for v in g.adj}
        # v0.2：光从哪个邻居到达（外部方向信息）。incoming[u] 存来源节点序列。
        self.incoming = {v: deque(maxlen=TRAIL_WIN) for v in g.adj}
        self.photons = []          # [node, sigma_photon, chirality, last_node]

    def seed(self, chirality=1):
        # 每环一个光子，初值 σ_photon = 所在节点 σ（从该处出发的光）
        self.photons = []
        for k, nodes in self.g.ring_nodes.items():
            v = nodes[0]
            self.photons.append([v, self.g.sigma[v], chirality, None])

    def hop(self):
        for p in self.photons:
            v, sp, chi, last = p
            # P1-2：只看 hop-1 邻居，选 σ 与 σ_photon 差值最小者；平局按手性定向
            # 追加局域防折返：同环邻居 σ 全相等时会 A→B→A 振荡，
            # 需要记住上一节点（纯 hop-1 记忆，非法则候选为空时回退允许折返）
            nbrs = [u for u in self.g.adj[v] if u != last] or list(self.g.adj[v])
            best = min(abs(self.g.sigma[u] - sp) for u in nbrs)
            cand = [u for u in nbrs if abs(self.g.sigma[u] - sp) == best]
            # 在同环候选内按手性取端，保证沿环绕行而非来回跳
            same_ring = [u for u in cand if self.g.node_ring[u] == self.g.node_ring[v]]
            pool = same_ring or cand
            u = pool[0] if chi > 0 else pool[-1]
            delta = self.g.sigma[u] - self.g.sigma[v]
            self.w[u].append(delta)          # P1-4 / P2-3：尾迹记录在到达节点
            self.incoming[u].append(v)       # v0.2：记录光从 v 到达 u（外部方向）
            p[0], p[1], p[3] = u, self.g.sigma[u], v

    def avg_scaled(self, v):
        rec = self.w[v]
        if not rec:
            return None
        return int(round(sum(rec) / len(rec) * 1000))

    def count(self, v):
        return len(self.w[v])

# ---------- 轨道候选：P3-3 闭合环 ----------
def orbit_candidates(g, lf):
    out = []
    for k, nodes in g.ring_nodes.items():
        ok = True
        for v in nodes:
            a = lf.avg_scaled(v)
            if a is None or lf.count(v) < MIN_TRAIL or abs(a) > EPS_SCALED:
                ok = False
                break
        if ok:
            out.append(k)
    return out

# ---------- 行星：标记节点，沿低密度通道 hop ----------
class Planet:
    def __init__(self, ring, slot=0, chirality=1):
        self.ring, self.slot, self.chi = ring, slot, chirality
        self.prev = None

    def step(self, g, lf):
        nodes = g.ring_nodes[self.ring]
        cur = nodes[self.slot]
        nbrs = g.adj[cur]
        # 局域规则：邻居必须在同一环（径向邻居 σ 差大，不在低密度通道上）、
        # 且有光场读数、Δσ_avg 落在阈值内、不是刚来的节点
        cand = []
        for u in nbrs:
            if g.node_ring[u] != self.ring:
                continue
            a = lf.avg_scaled(u)
            if a is None or lf.count(u) < MIN_TRAIL or abs(a) > EPS_SCALED:
                continue
            if u == self.prev:
                continue
            cand.append(u)
        if not cand:
            return False                  # 无合法通道 → 停住（可证伪）
        nxt = cand[0] if self.chi > 0 else cand[-1]
        self.prev = cur
        self.slot = nodes.index(nxt)
        return True

# ---------- v0.2：内禀高密度方向 + 光场外部重定向 ----------
def run_redirect(frames=24, light_on=True, ring=2, verbose=True):
    """对照实验：验证用户推理方向——质量不均给内禀高密度方向，光场从外部改写它。

    * 无光场：行星沿内禀方向（朝源，dist 最小邻居）直线自持 → 撞中心/卡住，不成环。
    * 有光场：光从外部到达的切向邻居改写高密度方向 → 沿环闭合，周期 = 环长。
    """
    g = Graph()
    lf = LightField(g)
    if light_on:
        lf.seed(chirality=1)
        for _ in range(frames):        # 先铺满光场（光从外部抵达）
            lf.hop()
    nodes = g.ring_nodes[ring]
    v = nodes[0]
    # 内禀高密度方向：朝源的 hop-1 邻居（σ 最高、dist 最小）= 质量不均的图论标记
    d_int = min(g.adj[v], key=lambda u: g.dist[u])
    prev = None
    path = [v]
    for t in range(frames):
        cand = list(g.adj[v])
        if not light_on:
            # §3.3 直线自持：沿内禀高密度方向（dist 更小）；到源后无更小邻居则停
            inward = [u for u in cand if g.dist[u] < g.dist[v]]
            if inward:
                nxt = min(inward, key=lambda u: g.dist[u])
            else:
                break                       # 撞源/无内禀方向 → 停住（不闭合）
        else:
            # P3-5：光场从外部改写高密度方向 —— 优先选同环、被光到达的切向邻居
            lit = [u for u in cand
                   if g.node_ring[u] == ring and len(lf.incoming[u]) > 0]
            if lit:
                cand = lit                  # 外部光场改写方向：径向 → 切向
            nxt = max(cand, key=lambda u: len(lf.incoming.get(u, ())))
        if nxt == prev:                     # 防折返（hop-1 局域记忆）
            alt = [u for u in cand if u != prev]
            if alt:
                nxt = alt[0]
            else:
                break
        prev, v = v, nxt
        path.append(v)
    back = next((i for i in range(1, len(path)) if path[i] == path[0]), None)
    result = {
        "mode": "redirect", "light_on": light_on, "ring": ring,
        "ring_length": len(nodes), "intrinsic_dir_node": d_int,
        "steps": len(path) - 1, "unique_nodes": len(set(path)),
        "returns_to_start_frame": back,
        "closed_orbit": back is not None,
        "period_frames": back,
        "trace": path,
    }
    if verbose:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return result

# ---------- 主运行 ----------
def run(frames=FRAMES, light_on=True, verbose=True):
    g = Graph()
    lf = LightField(g)
    if light_on:
        lf.seed(chirality=1)
    cand = orbit_candidates(g, lf)
    planets = [Planet(k) for k in cand]
    trace = []
    for t in range(1, frames + 1):
        if light_on:
            lf.hop()
        # 每帧重算候选并同步行星：光场逐渐铺满，环会陆续成为通道（涌现）
        cand = orbit_candidates(g, lf)
        existing = {p.ring for p in planets}
        if existing != set(cand):
            carry = {p.ring: p.slot for p in planets}
            planets = [Planet(k, slot=carry.get(k, 0)) for k in cand]
        moved = [p.step(g, lf) for p in planets]
        row = {
            "frame": t,
            "orbit_rings": cand,
            "planets": [
                {"ring": p.ring, "slot": p.slot,
                 "sigma": g.sigma[g.ring_nodes[p.ring][p.slot]],
                 "delta_avg_x1000": lf.avg_scaled(g.ring_nodes[p.ring][p.slot]),
                 "moved": moved[i]}
                for i, p in enumerate(planets)
            ],
        }
        trace.append(row)
    result = {
        "graph": {
            "rings": RINGS,
            "ring_lengths": {str(k): len(v) for k, v in g.ring_nodes.items()},
            "sigma_by_ring": {str(k): g.sigma[v[0]] for k, v in g.ring_nodes.items()},
            "sigma_source": g.sigma[0],
        },
        "light_on": light_on,
        "orbit_candidates": cand,
        "trace": trace,
        "compare_interface": {
            "radius_measure": "hop 距离（计数，非长度）",
            "period_measure": "绕环一圈的 hop 数 = 环长（帧）",
            "periods": {str(k): len(g.ring_nodes[k]) for k in cand},
            "mass_term": None,
            "acceleration_term": None,
        },
    }
    if verbose:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return result

# ---------- 自检 ----------
def selftest():
    src = open(__file__, encoding="utf-8").read()
    import re
    banned = [r"^\s*mass\s*=", r"^\s*acceleration\s*=", r"^\s*F\s*=", r"(?:from|import)\s+math"]
    for pat in banned:
        hit = re.search(pat, src, re.M)
        assert not hit, "禁用项命中: " + pat + " @ " + str(hit.group(0) if hit else "")
    g = Graph()
    assert g.sigma[0] > g.sigma[g.ring_nodes[1][0]] > g.sigma[g.ring_nodes[2][0]]
    assert all(len(set(g.adj[v])) == len(g.adj[v]) for v in g.adj)
    r = run(frames=FRAMES, light_on=True, verbose=False)
    assert r["orbit_candidates"] == [1, 2, 3, 4], "光场开启后四环应涌现为轨道候选"
    assert any(p["moved"] for p in r["trace"][-1]["planets"]), "行星应沿通道移动"
    r0 = run(frames=FRAMES, light_on=False, verbose=False)
    assert r0["orbit_candidates"] == [], "光场关闭时不应有低密度通道"
    assert all(not p["moved"] for row in r0["trace"] for p in row["planets"]), \
        "光场关闭时行星应停住（因果性）"
    # v0.2 方向重定向对照
    rd_off = run_redirect(frames=24, light_on=False, ring=2, verbose=False)
    assert not rd_off["closed_orbit"], "无光场：沿内禀高密度方向直线，不应闭合"
    rd_on = run_redirect(frames=24, light_on=True, ring=2, verbose=False)
    assert rd_on["closed_orbit"], "有光场：光场改写方向后应闭合成环"
    assert rd_on["period_frames"] == rd_on["ring_length"], \
        "闭合周期应等于环长（P3-5 切向分量→闭环）"
    print("selftest OK: 无质量/a/F；σ 递减；环候选涌现；光场开→动/关→停；"
          "redirect 对照：无光场不闭合、有光场周期=环长")
    return True

if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if "selftest=1" in args:
        selftest()
    elif "redirect=1" in args:
        print("===== v0.2 方向重定向对照：光场关闭 =====")
        run_redirect(frames=24, light_on=False, ring=2)
        print("===== v0.2 方向重定向对照：光场开启 =====")
        run_redirect(frames=24, light_on=True, ring=2)
    else:
        run()
