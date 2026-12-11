# -*- coding: utf-8 -*-
"""
persist.py —— 晶子不是结构，是持存

前面几轮我把晶子定义成"闭合体"（χ=2、每边两个共邻）。这一轮改掉：

    晶子不是网络里本来就有的对象，是我们从关系网里**划出来**的。
    划的依据不是它长什么样，是它**活得比背景久**。

所以这一轮做的不是一个判据，是一个**观察器**：
在一条持续变动的关系网上，把簇的谱系拉出来，看谁长程存续、活多久、
有没有"长大到某个尺度就回落"这件事。

规则只有三条，全是局部的，没有坐标、没有模板、没有 12：
    R1  容量 6：一个 id 最多同时挂 6 条关系
    R2  三角闭合：a—b、b—c 存在且 a、c 都有空位，则 a—c 可生成
        （邻居的邻居之间会自己连上 —— 这是唯一的生成律）
    R3  断裂：每条关系每步以 β 断开（扰动）

python persist.py
"""
import json
import random
from collections import defaultdict, deque

SEED = 20261208
N = 500
CAP = 6


# ============================================================ 网络

class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0):
        self.n = n
        self.cap = cap
        self.rng = random.Random(seed)
        self.adj = [set() for _ in range(n)]
        # 初始：随机三度。必须要有 2 跳路径，三角闭合才点得着火。
        for _ in range(int(n * init_deg / 2)):
            a, b = self.rng.sample(range(n), 2)
            self._add(a, b)

    def _add(self, a, b):
        if a == b or b in self.adj[a]:
            return False
        if len(self.adj[a]) >= self.cap or len(self.adj[b]) >= self.cap:
            return False
        self.adj[a].add(b)
        self.adj[b].add(a)
        return True

    def _del(self, a, b):
        if b in self.adj[a]:
            self.adj[a].discard(b)
            self.adj[b].discard(a)
            return True
        return False

    def edges(self):
        out = []
        for a in range(self.n):
            for b in self.adj[a]:
                if a < b:
                    out.append((a, b))
        return out

    def grow(self, tries=1):
        """R2：三角闭合。只走 2 跳邻居，纯局部。"""
        made = 0
        for _ in range(tries):
            v = self.rng.randrange(self.n)
            if len(self.adj[v]) >= self.cap:
                continue
            cand = set()
            for u in self.adj[v]:
                for w in self.adj[u]:
                    if w != v and w not in self.adj[v] and len(self.adj[w]) < self.cap:
                        cand.add(w)
            if not cand:
                continue
            w = self.rng.choice(tuple(cand))
            if self._add(v, w):
                made += 1
        return made

    def break_edges(self, beta):
        """R3：每条关系每步以 β 断开"""
        for a, b in self.edges():
            if self.rng.random() < beta:
                self._del(a, b)

    def components(self):
        seen = [False] * self.n
        out = []
        for s in range(self.n):
            if seen[s] or not self.adj[s]:
                continue
            comp = set()
            dq = deque([s])
            seen[s] = True
            while dq:
                v = dq.popleft()
                comp.add(v)
                for w in self.adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        dq.append(w)
            out.append(frozenset(comp))
        return out

    def step(self, tries, beta, spark=0.05):
        # 外来火花：极少量随机关系冒出来，只是防止整网冻死，不是主律
        if self.rng.random() < spark:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(tries)
        self.break_edges(beta)


# ============================================================ 一、相图

print("=" * 78)
print("一、先看这条网上有没有'簇'这回事")
print("=" * 78)
print(f"""
  {N} 个 id，容量 {CAP}，每步 4 次三角闭合尝试，每条关系每步以 β 断开。
  稳态关系数应当满足 生成率 ≈ β × E，所以 E* 由 β 定。
""")

print(f"  {'β':>8}{'关系数':>8}{'平均度':>8}{'簇数':>8}{'最大簇':>8}{'最大簇占比':>12}"
      f"{'第二大':>8}")
print("  " + "-" * 62)

phases = []
for beta in (0.0200, 0.0100, 0.0050, 0.0025):
    net = Net(seed=SEED)
    for _ in range(8000):
        net.step(tries=4, beta=beta)
    comps = sorted((len(c) for c in net.components()), reverse=True)
    E = len(net.edges())
    row = {"beta": beta, "E": E, "avg_deg": 2 * E / N,
           "ncomp": len(comps), "smax": comps[0] if comps else 0,
           "smax_frac": (comps[0] / N) if comps else 0,
           "s2": comps[1] if len(comps) > 1 else 0}
    phases.append(row)
    print(f"  {beta:>8.4f}{E:>8}{row['avg_deg']:>8.2f}{len(comps):>8}"
          f"{row['smax']:>8}{row['smax_frac']:>11.0%}{row['s2']:>8}")

print("""
  ⇒ β 从大到小，网络从"全是碎片"走到"一个巨块吃掉大半"。
    中间那一段，最大簇是"比较大的、但不是全部" —— 只有那一段里
    "从网里划出一个簇"这件事才有意义。巨块那段划不出来（它就是背景）。
""")


# ============================================================ 二、观察器

print("=" * 78)
print("二、把簇的谱系拉出来：谁长程存续")
print("=" * 78)
print("""
  追踪规则是**我们定的**，不是网络给的：
    相邻两帧的两个簇，重叠数 ≥ 较小者的 50%，就算同一个簇延续下去。
  换一条阈值，谱系就换一套。这一步必须明说 —— 晶子在这里是我们划的。
""")

BETA = 0.005
net = Net(seed=SEED)
for _ in range(8000):
    net.step(tries=4, beta=BETA)

BIRTH = 8000
FRAMES = 3000
EVERY = 5

prev = []                       # [(frozenset, cid)]
next_id = 0
history = defaultdict(list)     # cid -> [(t, size)]
alive_since = {}

smax_trace = []
for f in range(FRAMES):
    t = BIRTH + f * EVERY
    net.step(tries=4 * EVERY, beta=BETA)

    comps = net.components()
    matched = {}
    used = set()
    for comp in comps:
        best, best_ov = None, 0
        for idx, (pc, cid) in enumerate(prev):
            if idx in used:
                continue
            ov = len(comp & pc)
            if ov > best_ov:
                best, best_ov = idx, ov
        if best is not None and best_ov >= 0.5 * min(len(comp), len(prev[best][0])):
            cid = prev[best][1]
            used.add(best)
        else:
            cid = next_id
            next_id += 1
            alive_since[cid] = t
        matched[cid] = comp
        history[cid].append((t, len(comp)))

    prev = [(c, cid) for cid, c in matched.items()]
    smax_trace.append((t, max((len(c) for c in comps), default=0)))

# 寿命 = 谱系持续时长
lifes = []
for cid, hist in history.items():
    if len(hist) < 2:
        continue
    span = hist[-1][0] - hist[0][0] + EVERY
    peak = max(s for _, s in hist)
    lifes.append({"cid": cid, "span": span, "peak": peak,
                  "n": len(hist), "alive_at_end": hist[-1][0] == smax_trace[-1][0]})

print(f"  跑了 {FRAMES} 帧（每 {EVERY} 步一帧），共出现 {next_id} 个簇谱系")
print(f"  存活到最后一帧的谱系：{sum(1 for x in lifes if x['alive_at_end'])} 个")

spans = sorted(x["span"] for x in lifes)
if spans:
    print(f"  谱系时长：中位 {spans[len(spans) // 2]}，最长 {max(spans)}，"
          f"平均 {sum(spans) / len(spans):.0f}")

print(f"""
  ⇒ 如果"长程存续"存在，最长的那几个应该明显长于中位数，而不是跟大家一样。
""")


# ============================================================ 三、尺寸 vs 寿命

print("=" * 78)
print("三、尺寸与寿命：大的活得久吗")
print("=" * 78)

bins = [(1, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 64), (65, 10 ** 9)]
print(f"  {'峰值尺寸':>14}{'谱系数':>8}{'中位时长':>10}{'平均时长':>10}{'最长':>8}")
print("  " + "-" * 54)
tab = []
for lo, hi in bins:
    grp = [x["span"] for x in lifes if lo <= x["peak"] <= hi]
    if not grp:
        print(f"  {f'{lo}–{hi}' if hi < 10 ** 9 else f'{lo}+':>14}{0:>8}"
              f"{'-':>10}{'-':>10}{'-':>8}")
        continue
    grp.sort()
    tab.append({"lo": lo, "hi": hi, "n": len(grp),
                "median": grp[len(grp) // 2],
                "mean": sum(grp) / len(grp), "max": max(grp)})
    print(f"  {f'{lo}–{hi}' if hi < 10 ** 9 else f'{lo}+':>14}{len(grp):>8}"
          f"{grp[len(grp) // 2]:>10}{sum(grp) / len(grp):>10.0f}{max(grp):>8}")

print("""
  ⇒ 这一栏是本轮最要紧的读数：
    如果"大的活得久"，就有晶子；如果各尺寸寿命差不多，那"大小"不构成存在。
""")


# ============================================================ 四、有没有"驻留"

print("=" * 78)
print("四、会不会一直停在阈值上")
print("=" * 78)

tail = [s for _, s in smax_trace[-200:]]
head = [s for _, s in smax_trace[-2000:-1800]]
print(f"  最大簇尺寸：最早 200 帧均值 {sum(head) / len(head):.0f}，"
      f"最后 200 帧均值 {sum(tail) / len(tail):.0f}")
print(f"  最后 200 帧的波动：最小 {min(tail)}，最大 {max(tail)}，"
      f"标准差 {(sum((x - sum(tail) / len(tail)) ** 2 for x in tail) / len(tail)) ** 0.5:.1f}")

# 单个大簇的尺寸时间序列（挑活得最久、峰值最大的那个）
big = max(lifes, key=lambda x: (x["peak"], x["span"])) if lifes else None
if big:
    hist = history[big["cid"]]
    step = max(1, len(hist) // 16)
    seq = [s for _, s in hist[::step]][:16]
    print(f"\n  活得最久那个簇（峰值 {big['peak']}，时长 {big['span']}）的尺寸序列：")
    print(f"    {seq}")
    print(f"    首 {seq[0]} → 峰 {max(seq)} → 末 {seq[-1]}")

print(f"""
  ⇒ 看它是不是"升—顶—降"：
    如果是，就是你说的那种波动持存；如果是一条平线，那就是驻留，不是波动。
""")


# ============================================================ 五、节点持存

print("=" * 78)
print("五、单个 id 的持存：哪个节点长程存续")
print("=" * 78)

net2 = Net(seed=SEED)
for _ in range(8000):
    net2.step(tries=4, beta=BETA)

span = [0] * N
run = [0] * N
hist_deg = [[] for _ in range(N)]
for t in range(2000):
    net2.step(tries=4, beta=BETA)
    for v in range(N):
        if net2.adj[v]:
            run[v] += 1
            span[v] = max(span[v], run[v])
        else:
            run[v] = 0
        hist_deg[v].append(len(net2.adj[v]))

ranked = sorted(range(N), key=lambda v: span[v], reverse=True)
print("  2000 步里，最长连续挂着关系的时长：")
print(f"    最长 {span[ranked[0]]} 步，最短 {min(span)} 步，中位 "
      f"{sorted(span)[N // 2]} 步")
print(f"    前 5 名：{[(v, span[v]) for v in ranked[:5]]}")
print(f"    后 5 名：{[(v, span[v]) for v in ranked[-5:]]}")

avg_deg = [sum(hist_deg[v]) / len(hist_deg[v]) for v in range(N)]
top = ranked[:5]
print(f"    前 5 名的平均度：{[round(avg_deg[v], 2) for v in top]}")
print(f"    全体平均度：{sum(avg_deg) / N:.2f}")

print(f"""
  ⇒ 如果长程存续的节点和普通节点没有区别，那"哪个节点长程存续"就只是噪声，
    不是存在。这一栏要看的正是：它是不是只由度数决定。
""")


# ============================================================ 收

print("=" * 78)
print("这一轮改了什么")
print("=" * 78)
print("""
  判据换掉了：
    以前：晶子 = 闭合体（χ=2、每边两个共邻）。那是结构。
    现在：晶子 = 从关系网里划出来的、活得比背景久的簇。这是持存。

  意义不一样：
    · 结构判据是"是不是"，只有是 / 不是两档，而且一旦成立就永远成立。
    · 持存判据是"活多久"，连续的，而且必然有生有灭 —— 不存在"永远成立"。

  代价也要说清：
    · 谱系追踪用的是我定的重叠阈值（50%）。换阈值，簇就换一套。
      所以"晶子"这个对象是观察者造出来的，不是网络自带的。
    · 这一版仍是均匀混合，没有局域性。谁和谁能长到一起，靠的是 2 跳邻居，
      这已经比上一版（完全随机配对）进了一步，但还谈不上"空间"。
""")

rep = {"phases": phases,
       "analyse": {"beta": BETA, "frames": FRAMES, "lineages": next_id,
                   "alive_at_end": sum(1 for x in lifes if x["alive_at_end"]),
                   "span_median": spans[len(spans) // 2] if spans else None,
                   "span_max": max(spans) if spans else None},
       "size_vs_life": tab,
       "smax_tail": {"mean": sum(tail) / len(tail), "min": min(tail),
                     "max": max(tail)},
       "biggest": {"peak": big["peak"], "span": big["span"]} if big else None}
with open("persist_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：persist_report.json")