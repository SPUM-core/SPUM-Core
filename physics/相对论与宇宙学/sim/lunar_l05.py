# -*- coding: utf-8 -*-
"""
lunar_l05.py — 地月二分量模型 v0.5（2026-12-05）

v0.5 相对 v0.4 的一处精简（用户 2026-12-05："光子梳理模型很简单，就是一个从中心向外的发散场"）：
  * 光场传播：v0.4 = 光子沿每一环绕行、逐帧写 (tick mod K) 相位；
    v0.5 = 从中心向外的发散场 —— 源有 K 个开口朝向，光子沿径向生成树向外铺开，
    层1槽 i 获得源的开口朝向 i%K，更深层继承父节点朝向。取消"沿环绕行/tick"机制。
  * 二分量结构不变：σ=动力（定层与环长），纤维丛朝向=方向盘（定切向）。
  * 保留 v0.4 两处优化：σ剖面计数产出环长12/8；K=4态朝向；共心双环无重锚。

  实测（实验 A/B/C）：
    A 纯各向同性径向发散（所有节点同朝向）→ 天体停住，不成轨道；
    B 径向发散 + 源开口朝向（每条射线带 i%K 相位）→ 双环12/8闭合；
    C 旧沿环绕行 tick → 同样闭合。
    故"发散"必须带源的开口朝向分布（§5 光子开口朝向=虚面法线；磁.md N极虚面树向外发散）。

母体依据：
  * SPUM2610 §3.3：运动唯一根源=空间密度差；低σ→高σ；dD/dt=-2V⁻/(πD²) 小直径收缩快。
  * SPUM2610 §5：光子=大开口永恒粒子，开口朝向=虚面法线（VSPT 基础）。
  * SPUM2610 §10.4：光子尾迹沿传播路径后方 V⁺ 增长 → 局部 σ 降低。
  * 磁.md：磁=虚面树方向场统计有序；N极向外发散、S极向内汇聚；
    泡利不相容=方向冲突不能同轨（同极相斥）。
  * 黄帝内经.md §2.6/FS-007：取向场=纤维丛宏观取向（非 σ 梯度），太阳驱动。
  * P1-2/P2-2/P3-3/P3-4/P3-5；两参照系纪律（H-DIR 撤销→H-FRAME）。

纪律：
  * 整数节点/边/邻居/帧/朝向相位；无坐标、无 π、无积分、无连续群。
  * 无质量项、无惯性分母、无加速度 a、无力 F、无光压。环长/周期均为计数。
  * 不拟合观测；输出计数读数供后续比对。

运行：
  python lunar_l05.py selftest=1    # 自检：σ 环长、发散场、双闭合、无禁用项
  python lunar_l05.py run=1         # 主运行：σ 剖面 → 环长 → 地月轨迹 JSON
  python lunar_l05.py contrast=1    # 光开/关对照
  python lunar_l05.py spread=1      # 发散场逐帧铺开过程（第几帧到哪层）
"""
import sys
import json
from collections import deque

# ---------- 参数（整数计数） ----------
SIGMA0 = 300       # 源端 σ 基准（净湮灭最高密度）
CELL = 10          # 每槽所需 σ 份额（尺度基准）
K = 4              # 离散朝向态数（虚面树方向场的角度格点 = 源开口朝向数）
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


# ---------- 光场：从中心向外的发散场（径向生成树铺开） ----------
class LightField:
    """v0.5：源有 K 个开口朝向，光子沿径向从中心向外铺开。
    层1槽 i 获得源的开口朝向 i%K；更深层继承径向父节点朝向。
    取消 v0.4 的"沿环绕行 + tick mod K"机制。"""

    def __init__(self, g):
        self.g = g
        self.parent = {}
        self.build_radial_tree()
        self.seed()

    def build_radial_tree(self):
        """径向生成树：BFS 从源出发，只沿 dist 增加的边，记录每个节点的径向父节点。"""
        g = self.g
        q = deque([g.S])
        self.parent = {g.S: None}
        while q:
            v = q.popleft()
            for u in g.adj[v]:
                if g.dist[u] == g.dist[v] + 1 and u not in self.parent:
                    self.parent[u] = v
                    q.append(u)

    def seed(self):
        self.orient = dict(self.g.orient0)      # 未梳理 = 混乱朝向
        self.count = {v: 0 for v in self.g.adj}
        self.frontier = [self.g.S]
        self.spread_frames = 0

    def step(self):
        """一帧向外扩散一层：子节点继承径向父节点朝向。
        源的第 i 条出边带开口朝向 i%K —— 即从中心向外的发散场。"""
        g = self.g
        nxt = []
        for v in self.frontier:
            for u in g.adj[v]:
                if self.parent.get(u) != v:
                    continue
                if v == g.S:
                    # 源开口朝向：第 i 条径向出边（层1槽 i）带相位 i%K
                    self.orient[u] = g.ring_nodes[1].index(u) % g.k
                else:
                    # 更深层：沿径向继承父节点朝向（不绕环）
                    self.orient[u] = self.orient[v]
                self.count[u] += 1
                nxt.append(u)
        self.frontier = nxt
        if nxt:
            self.spread_frames += 1

    def fill(self):
        """发散场铺满为止（层数-1 帧）。"""
        while self.frontier:
            self.step()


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
        lf.fill()                       # 发散场铺满（spread_frames = 层数-1 = 2）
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
        "light_model": "从中心向外的发散场：源开口朝向 i%K 沿径向生成树铺开（无绕环/tick）",
        "spread_frames": lf.spread_frames,
        "orientation_aligned_nodes": aligned,
        "components": {
            "push": "σ 径向递减（决定层与环长；空间固定系物体向高σ，H-FRAME）",
            "steer": "K 态朝向场（决定切向；发散场从中心铺开源开口朝向；同极相斥排除不接续朝向）",
        },
        "no": {"mass": None, "acceleration": None, "force": None, "coordinate": None,
               "reanchor": None, "along_ring_photon": None},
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
    # 层 r 环长由层 r 自身 σ 决定；源层 σ=300 无环。150//10//4*4=12, 100//10//4*4=4*2=8
    assert g.rings == [12, 8], "环长应=各层σ份额计数产出 (12/8)，非硬编码 8/4"
    assert all(n % K == 0 for n in g.rings), "环长须为 K 倍数（相位整除闭合）"
    assert g.sigma[g.S] > g.sigma[g.ring_nodes[1][0]] > g.sigma[g.ring_nodes[2][0]]

    # 发散场：径向生成树 / 源开口朝向 / 铺开帧数
    lf = LightField(g)
    assert lf.parent[g.S] is None and all(g.dist[lf.parent[v]] == g.dist[v] - 1
                                          for v in g.adj if v != g.S), \
        "径向父节点须满足 dist 递减一层"
    lf.fill()
    assert lf.spread_frames == LEVELS - 1, "发散场应 (层数-1) 帧铺满"
    assert all(lf.orient[v] == (g.ring_nodes[r].index(v)) % g.k
               for r, ring in g.ring_nodes.items() for v in ring), \
        "发散场定向：层1继承源开口朝向 i%K，更深层沿径向继承"

    # 纯各向同性发散（无源开口朝向）→ 不成轨道（实验 A 的反例断言）
    iso = LightField(g)
    for v in iso.orient:
        iso.orient[v] = 0
    assert not orbit_path(g, iso, 1, 8)["closed_orbit"], \
        "纯各向同性发散（同朝向）不应成轨道：发散必须带源开口朝向分布"

    r = run(frames=FRAMES, light_on=True, verbose=False)
    assert r["earth"]["closed_orbit"] and r["earth"]["period_frames"] == 12
    assert r["moon"]["closed_orbit"] and r["moon"]["period_frames"] == 8
    assert r["moon"]["period_frames"] < r["earth"]["period_frames"], \
        "月球周期应短于地球（外环 σ 低→环长短；方向与实际地月一致）"
    r0 = run(frames=FRAMES, light_on=False, verbose=False)
    assert not r0["earth"]["closed_orbit"] and not r0["moon"]["closed_orbit"], \
        "光场关：朝向未梳理 → 同极相斥 → 天体停住"
    assert r0["earth"]["trace"] == [0] and r0["moon"]["trace"] == [0]
    print("selftest OK: σ剖面→环长12/8；发散场2帧铺满(源开口朝向i%K沿径向继承)；"
          "纯各向同性发散不成轨道；光开双闭合12/8、光关双停；无质量/a/F/坐标/绕环tick")
    return True


if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if "selftest=1" in args:
        selftest()
    elif "contrast=1" in args:
        print("===== 光场开：发散场梳理朝向 → 方向盘生效 =====")
        run(frames=FRAMES, light_on=True)
        print("===== 光场关：朝向未梳理 → 方向盘失效 =====")
        run(frames=FRAMES, light_on=False)
    elif "spread=1" in args:
        g = Graph()
        lf = LightField(g)
        print("初态（混乱朝向）:")
        for r, ring in g.ring_nodes.items():
            print(f"  层{r}: {[lf.orient[v] for v in ring]}")
        while lf.frontier:
            lf.step()
            print(f"第{lf.spread_frames}帧发散 → frontier={[str(v) for v in lf.frontier]}")
            for r, ring in g.ring_nodes.items():
                print(f"  层{r}: {[lf.orient[v] for v in ring]}")
    else:
        run()
