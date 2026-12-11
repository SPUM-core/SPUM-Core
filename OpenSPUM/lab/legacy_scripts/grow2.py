# -*- coding: utf-8 -*-
"""
grow2.py —— 生长是不是被选择律堵住了

上一版量出来：77/200 的子块内部关系涨过，但**到峰时间中位只有 20 步**，
而那已经是最小可分辨的一格。换句话说，没有"长"的过程，只有噪声抖一下。

原因很直白：现在每步是先随机挑一个 v，再随机挑一个 2 跳邻居。
500 个节点里挑中某个子块的概率是 8/500，噪声当然压过生长。

所以这一轮只改一件事：**挑 v 的方式**。其余全不动。
    law-0  均匀挑 v            （基线）
    law-1  按度挑 v            （随机取一条关系的一端 —— 有关系的更容易再长关系）
    law-2  按度平方挑 v        （更极端：富者愈富）

如果 law-1 / law-2 下"到峰时间"明显变长、"峰"明显高于初始，
那就说明生长过程是存在的，只是被均匀选择律压掉了。
如果三种律下到峰时间都还是 20 步，那问题不在选择律，在规则本身。

python grow2.py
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
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, law=0):
        self.n, self.cap, self.law = n, cap, law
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

    def _pick(self):
        if self.law == 0:
            return self.rng.randrange(self.n)
        es = self.edges()
        if not es:
            return self.rng.randrange(self.n)
        if self.law == 1:
            a, b = self.rng.choice(es)
            return a if self.rng.random() < 0.5 else b
        # law 2：按度加权（取两个端点里度大的那个，偏向更猛）
        a, b = self.rng.choice(es)
        return a if len(self.adj[a]) >= len(self.adj[b]) else b

    def grow(self, tries=1):
        for _ in range(tries):
            v = self._pick()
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

    def triangles(self):
        t = 0
        for u in range(self.n):
            nu = self.adj[u]
            for v in nu:
                if v > u:
                    t += len(nu & self.adj[v])
        return t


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


K = 8
SAMPLES = 200

print("=" * 78)
print("〇、三种选择律下，网自身长什么样")
print("=" * 78)
print(f"  {'律':>8}{'关系数':>8}{'平均度':>8}{'三角形':>8}{'最大块':>8}{'候选池均':>10}")
print("  " + "-" * 52)

nets = {}
for law in (0, 1, 2):
    net = Net(seed=SEED, law=law)
    for _ in range(8000):
        net.step()
    es = net.edges()
    comps = sorted((len(c) for c in net.components()), reverse=True)
    # 候选池
    tot = cnt = 0
    for v in range(N):
        if len(net.adj[v]) >= CAP:
            continue
        cand = set()
        for u in net.adj[v]:
            for w in net.adj[u]:
                if w != v and w not in net.adj[v] and len(net.adj[w]) < CAP:
                    cand.add(w)
        tot += len(cand)
        cnt += 1
    nets[law] = net
    print(f"  {('law-' + str(law)):>8}{len(es):>8}{2 * len(es) / N:>8.2f}"
          f"{net.triangles():>8}{comps[0]:>8}{tot / cnt if cnt else 0:>10.1f}")

# ============================================================ 一
print()
print("=" * 78)
print("一、同一批子块，三种律下的内部关系曲线")
print("=" * 78)

TOTAL, EVERY = 2000, 20
report = {}

for law in (0, 1, 2):
    net = nets[law]
    comps = sorted(net.components(), key=len, reverse=True)
    G = set(comps[0])
    rng = random.Random(SEED + 11)
    blocks = []
    for _ in range(SAMPLES):
        b = blob(net, K, rng.choice(tuple(G)), rng)
        if b:
            e0 = net.inner(b)
            if e0:
                blocks.append({"S": b, "e0": e0, "curve": [e0], "tpeaks": None})

    for t in range(1, TOTAL + 1):
        net.step()
        if t % EVERY:
            continue
        for b in blocks:
            b["curve"].append(net.inner(b["S"]))

    for b in blocks:
        c = b["curve"]
        b["peak"] = max(c)
        b["tpeak"] = c.index(b["peak"]) * EVERY
        b["end"] = c[-1]

    grew = [b for b in blocks if b["peak"] > b["e0"]]
    tps = sorted(b["tpeak"] for b in grew) if grew else [0]
    peaks = sorted(b["peak"] for b in blocks)
    e0s = sorted(b["e0"] for b in blocks)
    report[law] = {"e0_median": e0s[len(e0s) // 2],
                   "peak_median": peaks[len(peaks) // 2],
                   "peak_p90": peaks[int(0.9 * len(peaks))],
                   "grew": len(grew), "n": len(blocks),
                   "tpeak_median": tps[len(tps) // 2],
                   "tpeak_p90": tps[int(0.9 * len(tps)) - 1] if tps else 0}

print(f"  {'律':>8}{'子块数':>8}{'e0中位':>8}{'峰中位':>8}{'峰P90':>8}"
      f"{'涨过':>6}{'到峰中位':>10}{'到峰P90':>10}")
print("  " + "-" * 68)
for law in (0, 1, 2):
    r = report[law]
    print(f"  {('law-' + str(law)):>8}{r['n']:>8}{r['e0_median']:>8}"
          f"{r['peak_median']:>8}{r['peak_p90']:>8}{r['grew']:>6}"
          f"{r['tpeak_median']:>10}{r['tpeak_p90']:>10}")

print(f"""
  ⇒ 三栏对比只看两件事：
    到峰中位是不是明显大于 20（有过程）；
    峰中位是不是明显高于 e0 中位（真长高）。
""")

# ============================================================ 二
print("=" * 78)
print("二、law-2 下挑一个子块，把曲线摊开")
print("=" * 78)
net = nets[2]
comps = sorted(net.components(), key=len, reverse=True)
G = set(comps[0])
rng = random.Random(SEED + 21)
best = None
for _ in range(40):
    b = blob(net, K, rng.choice(tuple(G)), rng)
    if not b:
        continue
    e0 = net.inner(b)
    cur = [e0]
    sub = Net(seed=SEED, law=2)
    for _ in range(8000):
        sub.step()
    # 用同一张网：直接在主网上跑会串味，这里只取一个子块看趋势
    for _ in range(600):
        net.step()
        cur.append(net.inner(b))
    if best is None or max(cur) - e0 > best[1]:
        best = (b, max(cur) - e0, e0, max(cur), cur[-1], cur)

if best:
    b, gain, e0, pk, end, cur = best
    print(f"  e0={e0} 峰={pk} 末={end} 增益=+{gain}")
    print(f"  曲线（每步一点，抽稀）：{[cur[i] for i in range(0, len(cur), 30)]}")

# ============================================================ 三
print("=" * 78)
print("三、饱和了吗：子块内部关系离上限还有多远")
print("=" * 78)
print(f"  k={K} 时内部关系上限 = k*{CAP}/2 = {K * CAP // 2}（每点都满位）")
print(f"  law-2 峰 P90 = {report[2]['peak_p90']}，占上限 "
      f"{report[2]['peak_p90'] / (K * CAP / 2):.0%}")
print(f"  law-0 峰 P90 = {report[0]['peak_p90']}，占上限 "
      f"{report[0]['peak_p90'] / (K * CAP / 2):.0%}")
print("""
  ⇒ 如果峰值离上限还很远，那"停"不是因为满了，是因为生成被断裂抵掉了 ——
    那是率的现象，不是阈值。
""")

with open("grow2_report.json", "w", encoding="utf-8") as fh:
    json.dump({str(k): v for k, v in report.items()}, fh, ensure_ascii=False, indent=2)
print("报告：grow2_report.json")