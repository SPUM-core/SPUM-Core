# -*- coding: utf-8 -*-
"""
lunar_l05.py — 地月二分量模型 v0.4（2026-12-05）

v0.4 相对 v0.3 的两处优化（消解上轮自标的预置）：
  1. 环长不再硬编码（v0.3: EARTH_SLOTS=8 / MOON_SLOTS=4），改由 σ 剖面计数产出：
       σ(r) = SIGMA0 // (r+1)             （净湮灭向心递减，§3.3）
       N(r) = max(K, (σ(r)//CELL//K)*K)   （环长 = σ 份额 / 每槽 σ，量化到 K 倍数）
     全局只剩两个尺度基准 SIGMA0/CELL + 朝向态数 K，不再是每层一个自由环长。
  2. 取向从二态 ±1 升级为 K 态离散朝向（相位 0..K-1）：光沿环传播逐帧把节点朝向
     梳理为 (步数 mod K)，天体沿"朝向标注的下一个节点"hop。同极相斥 = 相邻朝向
     不接续（差 ≠ +1 mod K）时不可通行；未梳理的混乱朝向使天体停在起点。
  3. 月球不再"挂在每个地球槽上重锚"（消 v0.3 的 O-ANCHOR 跳变）：地月改为共心
     双环，层1=地球绕源、层2=月球绕源（外一环），各自匿名闭合，无重锚。

二分量结构（用户 2026-12-05 修正，不变）：
  * σ = 动力：决定层与环长（向高 σ 径向补位，§3.3/P3-4）。
  * 纤维丛朝向 = 方向盘：决定沿环往哪个切向走；由光/电磁梳理；同极相斥排除异向。

母体依据：
  * SPUM2610 §3.3：运动唯一根源=空间密度差；低σ→高σ；dD/dt=-2V⁻/(πD²) 小直径收缩快。
  * SPUM2610 §5：光子=大开口永恒粒子，开口朝向=虚面法线（VSPT 基础）。
  * 磁.md：磁=虚面树方向场统计有序；泡利不相容=方向冲突不能同轨（同极相斥）。
  * 黄帝内经.md §2.6/FS-007：取向场=纤维丛宏观取向（非 σ 梯度），太阳驱动。
  * P1-2/P2-2/P3-3/P3-4/P3-5；两参照系纪律（H-DIR 撤销→H-FRAME）。

纪律：
  * 整数节点/边/邻居/帧/朝向相位；无坐标、无 π、无积分、无连续群。
  * 无质量项、无惯性分母、无加速度 a、无力 F、无光压。环长/周期均为计数。
  * 不拟合观测；输出计数读数供后续比对。

运行：
  python lunar_l05.py selftest=1    # 自检：σ 环长、多态朝向、双闭合、无禁用项
  python lunar_l05.py run=1         # 主运行：σ 剖面 → 环长 → 地月轨迹 JSON
  python lunar_l05.py contrast=1    # 光开/关对照
"""
import sys
import json

# ---------- 参数（整数计数） ----------
SIGMA0 = 300       # 源端 σ 基准（净湮灭最高密度）
CELL = 10          # 每槽所需 σ 份额（尺度基准）
K = 4              # 离散朝向态数（虚面树方向场的角度格点）
LEVELS = 3         # 层数：0=源，1=地球环，2=月球环
FRAMES = 40


def sigma_profile(levels=LEVELS, sigma0=SIGMA0):
    """σ(r) = SIGMA0 // (r+1)：向心湮灭 → 中心最高、逐层递减（§3.3）。"""
    return [sigma0 // (r + 1) for r in range(levels)]


def ring_length(sigma, cell=CELL, k=K):
    """环长由 σ 份额计数产出，量化到 K 倍数（朝向相位才能在环上整除闭合）。"""
    return max(k, (sigma // cell // k) * k)


# ---------- 图：源 + 共心环（层1地球 / 层2月球），层内成环、层间径向连边 ----------
class Graph:
    def __init__(self, levels=LEVELS, sigma0=SIGMA0, cell=CELL, k=K):
        self.S = ('S',)
        self.k = k
        self.sigma_layer = sigma_profile(levels, sigma0)
        self.rings = [max(k, (s // cell // k) * k) for s in self.sigma_layer[1:]]
        self.adj = {self.S: []}
        self.ring_nodes = {}
        for idx, n in enumerate(self.rings):
            r = idx + 1
            ring = [('L', r, i) for i in range(n)]
            self.ring_nodes[r] = ring
            for i, v in enumerate(ring):
                self.adj[v] = [ring[(i + 1) % n], ring[(i - 1) % n]]
                inner = [self.S] if r == 1 else self.ring_nodes[r - 1]
                # 径向连边：同索引内环节点（环长不等时按余数取模）
                self.adj[v].append(inner[i % len(inner)])
                self.adj[inner[i % len(inner)]].append(v)
        for v in self.adj:
            self.adj[v] = sorted(set(self.adj[v]), key=str)
        self.dist = {self.S: 0}
        for r, ring in self.ring_nodes.items():
            for v in ring:
                self.dist[v] = r
        self.sigma = {self.S: self.sigma_layer[0]}
        for r, ring in self.ring_nodes.items():
            for v in ring:
                self.sigma[v] = self.sigma_layer[r]
        # 初态朝向：混乱相位（未梳理 → 相邻不接续 → 同极相斥不可通行）
        self.orient0 = {v: ((i * 2 + r) % k)
                        for r, ring in self.ring_nodes.items()
                        for i, v in enumerate(ring)}


# ---------- 光场：光子沿每层环绕行，把朝向梳理为 (步数 mod K) ----------
class LightField:
    def __init__(self, g):
        self.g = g
        self.orient = dict(g.orient0)
        self.count = {v: 0 for v in g.adj}
        self.photons = {}
        self.prev = {}
        self.seed()

    def seed(self):
        self.orient = dict(self.g.orient0)
        self.count = {v: 0 for v in self.g.adj}
        self.photons = {r: ring[0] for r, ring in self.g.ring_nodes.items()}
        self.prev = {r: None for r in self.g.ring_nodes}
        self.tick = 0

    def step(self):
        """光子每帧在每层沿环前进一槽；先梳理所在节点朝向为 (tick mod K) 再前进，
        使 ring[i] 的朝向恰为 i mod K（从 ring[0] 起、tick 从 0 起）。"""
        for r, ring in self.g.ring_nodes.items():
            v = self.photons[r]
            self.orient[v] = self.tick % self.g.k   # 先设当前节点（ring[0] 也会被梳理）
            self.count[v] += 1
            cand = [u for u in self.g.adj[v] if self.g.dist[u] == r and u != self.prev[r]]
            if not cand:
                cand = [u for u in self.g.adj[v] if self.g.dist[u] == r]
            if not cand:
                continue
            u = cand[0]                            # 手性固定：沿环一个方向绕行
            self.prev[r], self.photons[r] = v, u
        self.tick += 1


# ---------- 方向盘：沿朝向标注的下一节点 hop ----------
def steer(cur, g, lf):
    """朝向相位 target=(orient[cur]+1)%K；只走朝向恰为 target 的同层邻居。
    未梳理时相邻朝向差 2（不接续）→ 无 target 邻居 → 停住（同极相斥）。"""
    layer = g.dist[cur]
    target = (lf.orient[cur] + 1) % g.k
    cand = [u for u in g.adj[cur] if g.dist[u] == layer and lf.orient[u] == target]
    return cand[0] if cand else None


def orbit_path(g, lf, r, frames=FRAMES):
    ring = g.ring_nodes[r]
    v = ring[0]
    path = [v]
    for _ in range(frames):
        nxt = steer(v, g, lf)
        if nxt is None:
            break
        v = nxt
        path.append(v)
    back = next((i for i, x in enumerate(path[1:], 1) if x == path[0]), None)
    return {"trace": [ring.index(x) for x in path],
            "returns_to_start_frame": back,
            "closed_orbit": back is not None,
            "period_frames": back,
            "ring_length": len(ring)}


def run(frames=FRAMES, light_on=True, verbose=True):
    g = Graph()
    lf = LightField(g)
    if light_on:
        for _ in range(frames):
            lf.step()
    earth = orbit_path(g, lf, 1, frames)
    moon = orbit_path(g, lf, 2, frames)
    aligned = {r: sum(1 for v in g.ring_nodes[r]
                      if lf.orient[v] == (g.ring_nodes[r].index(v)) % g.k)
               for r in g.ring_nodes}
    result = {
        "sigma_profile": g.sigma_layer,
        "ring_lengths_from_sigma": g.rings,
        "params": {"SIGMA0": SIGMA0, "CELL": CELL, "K": K},
        "earth": earth,
        "moon": moon,
        "light_on": light_on,
        "orientation_aligned_nodes": aligned,
        "components": {
            "push": "σ 径向递减（决定层与环长；空间固定系物体向高σ，H-FRAME）",
            "steer": "K 态朝向场（决定切向；光梳理相位；同极相斥排除不接续朝向）",
        },
        "no": {"mass": None, "acceleration": None, "force": None, "coordinate": None,
               "reanchor": None},
    }
    if verbose:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


# ---------- 自检 ----------
def selftest():
    src = open(__file__, encoding="utf-8").read()
    import re
    banned = [r"^\s*mass\s*=", r"^\s*acceleration\s*=", r"^\s*F\s*=",
              r"(?:from|import)\s+math"]
    for pat in banned:
        assert not re.search(pat, src, re.M), "禁用项命中: " + pat
    g = Graph()
    assert g.sigma_layer == [300, 150, 100], "σ 剖面应递减"
    # 层 r 环长由层 r 自身 σ 决定；源层 σ=300 无环。150//10//4*4=12, 100//10//4*4=8
    assert g.rings == [12, 8], "环长应=各层σ份额计数产出 (12/8)，非硬编码 8/4"
    assert all(n % K == 0 for n in g.rings), "环长须为 K 倍数（相位整除闭合）"
    assert g.sigma[g.S] > g.sigma[g.ring_nodes[1][0]] > g.sigma[g.ring_nodes[2][0]]
    r = run(frames=FRAMES, light_on=True, verbose=False)
    assert r["earth"]["closed_orbit"] and r["earth"]["period_frames"] == 12
    assert r["moon"]["closed_orbit"] and r["moon"]["period_frames"] == 8
    assert r["moon"]["period_frames"] < r["earth"]["period_frames"], \
        "月球周期应短于地球（外环 σ 低→环长短；方向与实际地月一致）"
    r0 = run(frames=FRAMES, light_on=False, verbose=False)
    assert not r0["earth"]["closed_orbit"] and not r0["moon"]["closed_orbit"], \
        "光场关：朝向未梳理 → 同极相斥 → 天体停住"
    assert r0["earth"]["trace"] == [0] and r0["moon"]["trace"] == [0]
    print("selftest OK: σ剖面(300/150/100)→各层环长12/8（非硬编码）；K=4朝向场；"
          "光开双闭合(12/8)、光关双停；无质量/a/F/坐标/重锚")
    return True


if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if "selftest=1" in args:
        selftest()
    elif "contrast=1" in args:
        print("===== 光场开：朝向被梳理 → 方向盘生效 =====")
        run(frames=FRAMES, light_on=True)
        print("===== 光场关：朝向未梳理 → 方向盘失效 =====")
        run(frames=FRAMES, light_on=False)
    else:
        run()
