# -*- coding: utf-8 -*-
"""
robust.py —— 两件事

一、涨落：固定一班子块，看它们**内部关系数**的时间曲线。
   如果先涨到某个值、再跌下来，那就是"到达增长阈值、但不会一直停在阈值"。
   这条曲线是这一轮唯一能直接对上你那句话的读数。

二、稳不稳：同一个子块，用四种"死"的判据各算一次寿命。
   如果四种判据下"谁活得久"的排名几乎一样，说明"谁"是客观的；
   如果换个判据名单就全换，那晶子纯粹是观察者造的，不能说它存在。

python robust.py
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

    def inner(self, S):
        return sum(1 for u in S for w in self.adj[u] if w in S and u < w)

    def connected(self, S):
        s = next(iter(S))
        seen = {s}
        dq = deque([s])
        while dq:
            v = dq.popleft()
            for w in self.adj[v]:
                if w in S and w not in seen:
                    seen.add(w)
                    dq.append(w)
        return len(seen) == len(S)


def blob(net, k, start, rng):
    S, seen = [start], {start}
    while len(S) < k:
        cand = [w for u in S for w in net.adj[u] if w not in seen]
        if not cand:
            return None
        w = rng.choice(cand)
        S.append(w)
        seen.add(w)
    return S


def spearman(a, b):
    n = len(a)
    ra = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: a[i]))}
    rb = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: b[i]))}
    da = [ra[i] for i in range(n)]
    db = [rb[i] for i in range(n)]
    ma, mb = sum(da) / n, sum(db) / n
    num = sum((da[i] - ma) * (db[i] - mb) for i in range(n))
    den = (sum((x - ma) ** 2 for x in da) * sum((x - mb) ** 2 for x in db)) ** 0.5
    return num / den if den else 0.0


print("=" * 78)
print("〇、建网")
print("=" * 78)
net = Net(seed=SEED)
for _ in range(8000):
    net.step()
comps = sorted(net.components(), key=len, reverse=True)
G = set(comps[0])
print(f"  关系 {len(net.edges())}，最大块 {len(G)}（{len(G) / N:.0%}）")

K = 8
SAMPLES = 200
rng = random.Random(SEED + 7)
blocks = []
for _ in range(SAMPLES):
    b = blob(net, K, rng.choice(tuple(G)), rng)
    if b:
        blocks.append({"S": b, "e0": net.inner(b), "curves": [],
                       "t50": None, "t80": None, "tconn": None, "tthird": None})
blocks = [b for b in blocks if b["e0"] > 0]
print(f"  k={K} 的子块 {len(blocks)} 个，初始内部关系均值 "
      f"{sum(b['e0'] for b in blocks) / len(blocks):.2f}")

# ============================================================ 一
print()
print("=" * 78)
print("一、内部关系的时间曲线：先涨后跌吗")
print("=" * 78)

TOTAL, EVERY = 2000, 20
for t in range(1, TOTAL + 1):
    net.step()
    if t % EVERY:
        continue
    for b in blocks:
        e = net.inner(b["S"])
        b["curves"].append((t, e))
        if b["t50"] is None and e * 2 < b["e0"]:
            b["t50"] = t
        if b["t80"] is None and e * 5 < b["e0"] * 4:
            b["t80"] = t
        if b["tthird"] is None and e * 3 < b["e0"]:
            b["tthird"] = t
        if b["tconn"] is None and not net.connected(b["S"]):
            b["tconn"] = t

for b in blocks:
    b["t50"] = b["t50"] or TOTAL
    b["t80"] = b["t80"] or TOTAL
    b["tthird"] = b["tthird"] or TOTAL
    b["tconn"] = b["tconn"] or TOTAL
    es = [e for _, e in b["curves"]]
    b["e_peak"] = max(es) if es else b["e0"]
    b["t_peak"] = b["curves"][es.index(b["e_peak"])][0] if es else 0
    b["e_end"] = es[-1] if es else b["e0"]

grew = [b for b in blocks if b["e_peak"] > b["e0"]]
fell = [b for b in blocks if b["e_end"] < b["e_peak"]]
print(f"  峰高于初始的子块：{len(grew)}/{len(blocks)}")
print(f"  （先涨过的里面）峰后又跌的：{len(fell)}/{max(1, len(grew))}")

peaks = sorted(b["e_peak"] for b in blocks)
e0s = sorted(b["e0"] for b in blocks)
print(f"\n  初始内部关系：中位 {e0s[len(e0s) // 2]}，范围 [{e0s[0]}, {e0s[-1]}]")
print(f"  峰值内部关系：中位 {peaks[len(peaks) // 2]}，范围 [{peaks[0]}, {peaks[-1]}]")
print(f"  峰值分布：上四分位 {peaks[3 * len(peaks) // 4]}，"
      f"上十分位 {peaks[int(0.9 * len(peaks))]}")

tps = sorted(b["t_peak"] for b in blocks)
print(f"  到峰时间：中位 {tps[len(tps) // 2]}，范围 [{tps[0]}, {tps[-1]}]"
      f"（总步数 {TOTAL}）")

# 挑三个代表，把曲线打出来
show = sorted(blocks, key=lambda b: -b["e_peak"])[:1] + \
       sorted(blocks, key=lambda b: b["e_peak"])[:1]
print(f"\n  两条代表曲线（每 {EVERY} 步一个点）：")
for b in show:
    print(f"    e0={b['e0']:>2} 峰={b['e_peak']:>2} 末={b['e_end']:>2}  "
          f"{[e for _, e in b['curves']][::5]}")

print(f"""
  ⇒ 这一栏就是"到达增长阈值、但不会一直停在阈值"的直接读数：
    峰在哪、峰有多宽、峰后落回多少。如果峰普遍集中在同一个数上，
    那个数就是这套规则给出的"增长阈值"。
""")

# ============================================================ 二
print("=" * 78)
print("二、换判据，晶子名单会不会全换")
print("=" * 78)
print("""  四种"死"的定义：
    A 内部关系剩不到 50%
    B 剩不到 80%
    C 剩不到 33%
    D 整块不再连通
""")

a = [b["t50"] for b in blocks]
bb = [b["t80"] for b in blocks]
c = [b["tthird"] for b in blocks]
d = [b["tconn"] for b in blocks]

print(f"  {'判据':>6}{'寿命中位':>10}{'均值':>8}{'最长':>8}")
print("  " + "-" * 34)
for name, arr in (("A 50%", a), ("B 80%", bb), ("C 33%", c), ("D 连通", d)):
    s = sorted(arr)
    print(f"  {name:>6}{s[len(s) // 2]:>10}{sum(s) / len(s):>8.0f}{max(s):>8}")

print(f"\n  排名相关（Spearman）：")
print(f"    A vs B  {spearman(a, bb):+.3f}")
print(f"    A vs C  {spearman(a, c):+.3f}")
print(f"    A vs D  {spearman(a, d):+.3f}")
print(f"    B vs D  {spearman(bb, d):+.3f}")

topA = set(sorted(range(len(a)), key=lambda i: -a[i])[:20])
topD = set(sorted(range(len(d)), key=lambda i: -d[i])[:20])
print(f"\n  前 20 名重叠：A∩B {len(topA & set(sorted(range(len(bb)), key=lambda i: -bb[i])[:20]))}"
      f" / A∩D {len(topA & topD)} / 共 20")

print(f"""
  ⇒ 排名相关接近 1 = 谁活得久是客观的，换个尺子还是那批；
    接近 0 甚至负 = 名单随尺子换，晶子是我们造出来的。
""")

# ============================================================ 三
print("=" * 78)
print("三、活得久的，是不是就是峰高的")
print("=" * 78)
ep = [b["e_peak"] for b in blocks]
print(f"  峰高 vs 寿命A  Spearman {spearman(ep, a):+.3f}")
print(f"  峰高 vs 寿命D  Spearman {spearman(ep, d):+.3f}")
e0l = [b["e0"] for b in blocks]
print(f"  初始密度 vs 寿命A  Spearman {spearman(e0l, a):+.3f}")
print(f"""
  ⇒ 如果峰高能预测寿命，那"长到多高"就是存在的前提；
    如果只有初始密度能预测，那存在从一开始就被决定了，跟生长无关。
""")

rep = {"k": K, "n": len(blocks),
       "grew": len(grew), "fell": len(fell),
       "e0_median": e0s[len(e0s) // 2],
       "peak_median": peaks[len(peaks) // 2],
       "peak_max": peaks[-1],
       "spearman": {"A_B": spearman(a, bb), "A_C": spearman(a, c),
                    "A_D": spearman(a, d), "B_D": spearman(bb, d),
                    "peak_A": spearman(ep, a), "peak_D": spearman(ep, d),
                    "e0_A": spearman(e0l, a)},
       "overlap_top20": {"A_B": len(topA & set(sorted(range(len(bb)), key=lambda i: -bb[i])[:20])),
                         "A_D": len(topA & topD)}}
with open("robust_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：robust_report.json")