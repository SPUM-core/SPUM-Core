# -*- coding: utf-8 -*-
"""
survive.py —— 同尺寸的子块，有的活得久吗

上一版（persist2）把上限量出来了：|S| 最大 7，而 7 就是容量 6 加自己。
也就是说"到达增长阈值"这件事，是我把 6 写死在代码里给的，不是长出来的。

这一版的问法换了，而且更接近你说的"划定"：

    在一张活着的关系网里，取一个巨块。
    在巨块里随机划出很多个**同样大小**的子块（k = 4 / 8 / 16）。
    让网继续变。看这些子块的寿命。

如果所有同尺寸子块寿命都一样 → 网是同质的，没有"谁"，晶子划不出来。
如果寿命分布有长尾 → 有些子块就是活得久，那它们才是晶子。

然后追问一句：活得久的那些，是不是恰好"内部占比"高？
    能预测 → 内部占比就是划晶子的那把尺子。
    不能预测 → 内部占比这个划法是错的，得换。

python survive.py
"""
import json
import random
from collections import deque

SEED = 20261208
N = 500
CAP = 6
BETA = 0.0020
TRIES = 4
SPARK = 0.05


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0):
        self.n, self.cap = n, cap
        self.rng = random.Random(seed)
        self.adj = [set() for _ in range(n)]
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
        return [(a, b) for a in range(self.n) for b in self.adj[a] if a < b]

    def grow(self, tries=1):
        for _ in range(tries):
            v = self.rng.randrange(self.n)
            if len(self.adj[v]) >= self.cap:
                continue
            cand = set()
            for u in self.adj[v]:
                for w in self.adj[u]:
                    if w != v and w not in self.adj[v] and len(self.adj[w]) < self.cap:
                        cand.add(w)
            if cand:
                self._add(v, self.rng.choice(tuple(cand)))

    def break_edges(self, beta):
        for a, b in self.edges():
            if self.rng.random() < beta:
                self._del(a, b)

    def step(self, tries=TRIES, beta=BETA, spark=SPARK):
        if self.rng.random() < spark:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(tries)
        self.break_edges(beta)

    def components(self):
        seen = [False] * self.n
        out = []
        for s in range(self.n):
            if seen[s] or not self.adj[s]:
                continue
            comp, dq = set(), deque([s])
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

    def inner_edges(self, S):
        S = set(S)
        return sum(1 for u in S for w in self.adj[u] if w in S and u < w)


def blob(net, k, seed_node, rng):
    """从 seed_node 出发，按关系长出一个 k 元的连通子块"""
    S = [seed_node]
    seen = {seed_node}
    frontier = [seed_node]
    while len(S) < k:
        cand = [w for u in S for w in net.adj[u] if w not in seen]
        if not cand:
            return None
        w = rng.choice(cand)
        S.append(w)
        seen.add(w)
    return S


print("=" * 78)
print("〇、先把网跑活")
print("=" * 78)
net = Net(seed=SEED)
for _ in range(8000):
    net.step()
comps = sorted(net.components(), key=len, reverse=True)
G = set(comps[0])
print(f"  关系数 {len(net.edges())}，平均度 {2 * len(net.edges()) / N:.2f}，"
      f"最大块 {len(G)}（{len(G) / N:.0%}）")

# ============================================================ 一
print()
print("=" * 78)
print("一、同尺寸子块的寿命分布")
print("=" * 78)
print("""  取法：在巨块里随机挑起点，按关系往外长，凑够 k 个——这一步是"我们划的"。
  寿命判据：这 k 个点之间的内部关系，剩不到一半时算死。也是"我们划的"。
  每 10 步查一次，最多 2000 步。
""")

rng = random.Random(SEED + 1)
KS = (4, 8, 16)
SAMPLES = 150
blobs = {k: [] for k in KS}
for k in KS:
    for _ in range(SAMPLES):
        s = rng.choice(tuple(G))
        b = blob(net, k, s, rng)
        if b is None:
            continue
        e0 = net.inner_edges(b)
        if e0 == 0:
            continue
        blobs[k].append({"S": b, "e0": e0, "left": e0, "t": 0, "alive": True})

# 演化并记录
TOTAL, EVERY_D = 2000, 10
for t in range(1, TOTAL + 1):
    net.step()
    if t % EVERY_D:
        continue
    for k in KS:
        for b in blobs[k]:
            if not b["alive"]:
                continue
            cur = net.inner_edges(b["S"])
            b["t"] = t
            if cur * 2 < b["e0"]:
                b["alive"] = False

print(f"  {'k':>4}{'样本':>6}{'初始内部边均值':>16}{'死光':>6}"
      f"{'寿命中位':>10}{'寿命均值':>10}{'最长':>8}")
print("  " + "-" * 60)
summary = {}
for k in KS:
    arr = blobs[k]
    if not arr:
        continue
    lifes = [b["t"] for b in arr]
    lifes.sort()
    dead = sum(1 for b in arr if not b["alive"])
    summary[k] = {"n": len(arr), "dead": dead, "median": lifes[len(lifes) // 2],
                  "mean": sum(lifes) / len(lifes), "max": max(lifes),
                  "min": min(lifes),
                  "e0": sum(b["e0"] for b in arr) / len(arr)}
    print(f"  {k:>4}{len(arr):>6}{summary[k]['e0']:>16.2f}{dead:>6}"
          f"{lifes[len(lifes) // 2]:>10}{sum(lifes) / len(lifes):>10.0f}"
          f"{max(lifes):>8}")

# ============================================================ 二
print()
print("=" * 78)
print("二、寿命的长尾：有没有「活得特别久」的")
print("=" * 78)

for k in KS:
    arr = blobs[k]
    if not arr:
        continue
    lifes = sorted(b["t"] for b in arr)
    n = len(lifes)
    q = lambda p: lifes[min(n - 1, int(p * n))]
    print(f"  k={k:<3} 分位：10% {q(.1):>5}  25% {q(.25):>5}  50% {q(.5):>5}"
          f"  75% {q(.75):>5}  90% {q(.9):>5}  100% {lifes[-1]:>5}")
    top = sorted(arr, key=lambda b: -b["t"])[:3]
    print(f"         最久的三个：{[ (b['t'], b['e0']) for b in top ]}"
          f"  （时长, 初始内部边）")

print("""
  ⇒ 关键看：90% 分位和最大值差多少。
    差不多 = 同尺寸就是同寿命，网是同质的，没有"谁"。
    差一个量级 = 有少数子块确实活得更久，那些才是可划的晶子。
""")

# ============================================================ 三
print("=" * 78)
print("三、内部占比能预测寿命吗")
print("=" * 78)
print("""  对每个子块算 c0 = 内部边 / 从它出发能碰到的边。看 c0 高的那些是不是活得久。
""")

for k in KS:
    arr = blobs[k]
    if not arr:
        continue
    arr2 = sorted(arr, key=lambda b: -b["e0"] / k ** 2)
    hi = arr2[: len(arr2) // 3]
    lo = arr2[-len(arr2) // 3:]
    mh = sum(b["t"] for b in hi) / len(hi)
    ml = sum(b["t"] for b in lo) / len(lo)
    print(f"  k={k:<3} 密度高的三分之一：平均寿命 {mh:>6.0f}"
          f"   密度低的三分之一：{ml:>6.0f}   比 {mh / ml if ml else float('inf'):.2f}")

print("""
  ⇒ 比值明显大于 1 = 内部占比能划出寿命差别；接近 1 = 划法无效。
""")

# ============================================================ 四
print("=" * 78)
print("四、换一种更严的判据：整块还是连着的吗")
print("=" * 78)


def still_connected(net, S):
    S = set(S)
    s = next(iter(S))
    seen = {s}
    dq = deque([s])
    while dq:
        v = dq.popleft()
        for w in net.adj[v]:
            if w in S and w not in seen:
                seen.add(w)
                dq.append(w)
    return len(seen) == len(S)


net2 = Net(seed=SEED)
for _ in range(8000):
    net2.step()
rng2 = random.Random(SEED + 2)
G2 = set(sorted(net2.components(), key=len, reverse=True)[0])
strict = []
for _ in range(150):
    b = blob(net2, 8, rng2.choice(tuple(G2)), rng2)
    if b:
        strict.append({"S": b, "t": 0, "alive": True})

for t in range(1, 2001):
    net2.step()
    if t % 10:
        continue
    for b in strict:
        if b["alive"]:
            b["t"] = t
            if not still_connected(net2, b["S"]):
                b["alive"] = False

sl = sorted(b["t"] for b in strict)
print(f"  k=8 严格连通：{len(sl)} 个样本，中位 {sl[len(sl) // 2]}，"
      f"均值 {sum(sl) / len(sl):.0f}，最长 {max(sl)}，最短 {min(sl)}")
print(f"  前 5：{[b['t'] for b in sorted(strict, key=lambda x: -x['t'])[:5]]}")

# ============================================================ 收
print("=" * 78)
print("三个读数合起来说明什么")
print("=" * 78)
print("""
  1. 上限是输入给的：|S| 最大 7 就是容量 6 加自己。这不是"长到阈值"。
  2. 同尺寸子块的寿命如果集中在一个窄区间，"大小"就完全决定了寿命，
     也就是说这块网里没有比"密度"更细的差别，划不出"谁"。
  3. 密度能预测寿命，只能说明"密的地方活得久"，那是背景的性质，不是存在。
""")

rep = {"beta": BETA, "giant": len(G), "E": len(net.edges()),
       "summary": {str(k): v for k, v in summary.items()},
       "strict": {"n": len(sl), "median": sl[len(sl) // 2],
                  "mean": sum(sl) / len(sl), "max": max(sl)}}
with open("survive_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：survive_report.json")