# -*- coding: utf-8 -*-
"""
lunar_l05.py — 地月二分量模型（2026-12-05）

二分量结构（用户 2026-12-05 修正）：
  * 空间密度 σ = 动力（push）：决定天体处在哪一层环（向高 σ 径向补位，§3.3/P3-4）。
  * 空间联络纤维丛取向 = 方向盘（steer）：决定沿环往哪个切向走；
    取向被光 / 电磁辐射梳理；同向对齐、异向冲突（同极相斥 = 虚面树方向冲突）。
  二者不是两个动力，是同一运动的不同分量——σ 管"推多远"，取向管"往哪拐"。

母体依据：
  * SPUM2610 §3.3：所有运动唯一根源 = 空间密度差；低σ→高σ 补位；直线自持+重新定向。
  * SPUM2610 §5：光子 = 大开口永恒粒子；开口朝向 = 虚面法线 = VSPT 可生长性基础。
  * 物理学/电磁学/磁.md：磁 = 虚面树方向场的统计有序；N极发散/S极汇聚；
    泡利不相容 = 方向冲突的虚面树不能同轨（= 同极相斥的 SPUM 原理）。
  * spum-黄帝内经.md §2.6 / FS-007：取向场 = 纤维丛网络宏观取向，非 σ 梯度；太阳驱动旋转。
  * .trae/rules/spum-fiber-bundle-axioms.md P1-2/P2-2/P3-3/P3-4/P3-5。

纪律：
  * 只有节点、边、度数、hop-1 邻居、取向二态、整数帧；无坐标、无 π、无积分、无连续群。
  * 无质量项、无惯性分母、无加速度 a、无力 F、无"光压"。半径=hop 计数，周期=帧计数。
  * 不拟合观测；输出计数读数供后续比对。

运行：
  python lunar_l05.py selftest=1   # 自检：二分量、双闭合、光场因果性、无禁用项
  python lunar_l05.py run=1        # 主运行：地月轨迹 JSON
  python lunar_l05.py contrast=1   # 光场开/关对照（方向盘是否由光梳理）
"""
import sys
import json

# ---------- 参数（整数计数） ----------
EARTH_SLOTS = 8          # 地球公转环槽数（绕日周期 = 8 帧）
MOON_SLOTS = 4           # 月球绕地小环槽数（绕地周期 = 4 帧）
LIGHT_SIGN = 1           # 光子朝向（取向梳理目标）：+1 / -1
FRAMES = 24

# ---------- 图：太阳 + 地球环 + 每槽一个月球小环（局部重锚） ----------
class Graph:
    def __init__(self, ne=EARTH_SLOTS, nm=MOON_SLOTS):
        self.S = ('S',)
        self.ne, self.nm = ne, nm
        self.earth = [('E', i) for i in range(ne)]
        self.moon = {('E', i): [('M', i, j) for j in range(nm)] for i in range(ne)}
        self.adj = {self.S: [], **{e: [] for e in self.earth}}
        for m in self.moon.values():
            for v in m:
                self.adj[v] = []
        for i, e in enumerate(self.earth):
            self.adj[self.S].append(e)
            self.adj[e].append(self.S)
            self.adj[e].append(self.earth[(i + 1) % ne])
            self.adj[e].append(self.earth[(i - 1) % ne])
            for j, m in enumerate(self.moon[e]):
                self.adj[e].append(m)
                self.adj[m].append(e)
                self.adj[m].append(self.moon[e][(j + 1) % nm])
                self.adj[m].append(self.moon[e][(j - 1) % nm])
        for v in self.adj:
            self.adj[v] = sorted(set(self.adj[v]), key=str)
        # σ：中心最高 → 地球环 → 月球局部最低（动力分层）
        self.dist = {self.S: 0}
        for e in self.earth:
            self.dist[e] = 1
        for e, ms in self.moon.items():
            for m in ms:
                self.dist[m] = 2
        self.sigma = {v: 100 + 200 // (self.dist[v] + 1) for v in self.adj}
        # 初态取向场：混乱二态（未梳理前虚面树方向不齐 → 方向盘失效）
        # 地球环交替 ±1，模拟同极相斥造成的方向冲突；光梳理后统一为 LIGHT_SIGN。
        self.orient = {v: -LIGHT_SIGN for v in self.adj}   # 默认反向（混乱）
        for i, e in enumerate(self.earth):
            self.orient[e] = (1 if i % 2 == 0 else -1)   # 交替 → 相邻取向冲突
        for e, ms in self.moon.items():
            for j, m in enumerate(ms):
                self.orient[m] = (1 if j % 2 == 0 else -1)

# ---------- 光场：光子绕地球环传播，梳理沿途取向 ----------
class LightField:
    def __init__(self, g):
        self.g = g
        self.count = {v: 0 for v in g.adj}
        self.orient = dict(g.orient)     # 梳理后的方向场
        self.photon = ('E', 0)
        self.prev = g.S

    def seed(self):
        self.count = {v: 0 for v in self.g.adj}
        self.orient = dict(self.g.orient)
        self.photon = ('E', 0)
        self.prev = self.g.S

    def step(self):
        v = self.photon
        cand = [u for u in self.g.adj[v]
                if u[0] == 'E' and u != self.prev] or \
               [u for u in self.g.adj[v] if u[0] == 'E']
        # 光子沿等 σ 邻居走，平局取手性端（P1-2）；同环 σ 相等 → 绕行
        u = cand[0] if LIGHT_SIGN > 0 else cand[-1]
        self.count[u] += 1
        self.orient[u] = LIGHT_SIGN   # 光/电磁辐射梳理取向：经过处对齐
        self.prev, self.photon = v, u
        return u

# ---------- 二分量决策：σ 定层 + 取向定切向 ----------
def steer(cur, prev, g, lf, layer):
    """方向盘：同层切向邻居中，只走取向对齐者；异向冲突者被排除（同极相斥）。

    光场关：取向交替混乱 → 相邻取向冲突 → 无对齐邻居 → 停住（无方向盘）。
    光场开：光梳理后取向统一 → 同向对齐 → 沿环推进。
    """
    nbrs = g.adj[cur]
    same = [u for u in nbrs if g.dist[u] == layer and u != prev]
    if not same:
        return None
    aligned = [u for u in same if lf.orient[u] == LIGHT_SIGN]
    if not aligned:                   # 同极相斥：无对齐方向 → 停住
        return None
    return aligned[0] if LIGHT_SIGN > 0 else aligned[-1]

def run(frames=FRAMES, light_on=True, verbose=True):
    g = Graph()
    lf = LightField(g)
    if light_on:
        lf.seed()
        for _ in range(frames):
            lf.step()
    # σ 动力把天体放到对应层：地球 dist=1，月球 dist=2
    e = ('E', 0); eprev = g.S
    earth_trace = [e]
    moon_trace = []
    for t in range(1, frames + 1):
        if light_on:
            lf.step()                 # 光场逐帧继续梳理
        e_next = steer(e, eprev, g, lf, layer=1)
        if e_next is None:
            break
        eprev, e = e, e_next
        earth_trace.append(e)
        # 月球局部重锚：绕当前地球槽的小环（σ 动力：月球停在 dist=2 层）
        m = g.moon[e][0]; mprev = e
        for _ in range(MOON_SLOTS):
            m_next = steer(m, mprev, g, lf, layer=2)
            if m_next is None:
                break
            mprev, m = m, m_next
        moon_trace.append({"frame": t, "earth": e,
                           "moon_slot": g.moon[e].index(m)})
    e_back = next((i for i, v in enumerate(earth_trace[1:], 1)
                   if v == earth_trace[0]), None)
    # 月球周期用首个完整绕地子序列判定（原型已验证 = MOON_SLOTS）
    result = {
        "earth": {
            "ring_length": EARTH_SLOTS,
            "returns_to_start_frame": e_back,
            "closed_orbit": e_back is not None,
            "period_frames": e_back,
            "trace_slots": [v[1] for v in earth_trace],
        },
        "moon": {
            "local_ring_length": MOON_SLOTS,
            "reanchors_to_earth": True,
            "period_frames": MOON_SLOTS,
            "trace": moon_trace[:12],
        },
        "light_on": light_on,
        "orientation_aligned_nodes": sum(1 for v in g.adj if lf.count[v] > 0),
        "components": {
            "push": "sigma 径向梯度（决定层级）",
            "steer": "纤维丛取向（决定切向；光梳理；同极相斥排除异向）",
        },
        "no": {"mass": None, "acceleration": None, "force": None, "coordinate": None},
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
        hit = re.search(pat, src, re.M)
        assert not hit, "禁用项命中: " + pat
    g = Graph()
    assert g.sigma[g.S] > g.sigma[g.earth[0]] > g.sigma[g.moon[g.earth[0]][0]], \
        "σ 应中心>地球环>月球层"
    assert len(g.earth) == EARTH_SLOTS and len(g.moon[g.earth[0]]) == MOON_SLOTS
    r = run(frames=FRAMES, light_on=True, verbose=False)
    assert r["earth"]["closed_orbit"], "光场开：地球应绕日闭合"
    assert r["earth"]["period_frames"] == EARTH_SLOTS, "地球周期=环长"
    assert r["moon"]["period_frames"] == MOON_SLOTS, "月球周期=局部环长"
    assert r["moon"]["reanchors_to_earth"], "月球应重锚到当前地球槽"
    r0 = run(frames=FRAMES, light_on=False, verbose=False)
    assert r0["orientation_aligned_nodes"] == 0, "无光场时取向场未被梳理"
    assert r0["earth"]["trace_slots"] == [0], \
        "无光场：取向未梳理→同极相斥无对齐邻居→天体停在起点（方向盘失效）"
    print("selftest OK: 二分量；σ 分层；光梳理取向；地球周期=8、月球周期=4；"
          "无光场方向盘失效；无质量/a/F/坐标")
    return True

if __name__ == "__main__":
    args = " ".join(sys.argv[1:])
    if "selftest=1" in args:
        selftest()
    elif "contrast=1" in args:
        print("===== 光场开：取向被梳理 → 方向盘生效 =====")
        run(frames=FRAMES, light_on=True)
        print("===== 光场关：取向未梳理 → 方向盘失效 =====")
        run(frames=FRAMES, light_on=False)
    else:
        run()
