# -*- coding: utf-8 -*-
"""
mid.py —— 第一次出现中间档的那一档，追它

sat.py 里唯一出现连续尺寸谱的配置是：阻断加权断裂 + 不做重组。
    24 块，最大 23，档位 3,4,5,6,6,8,8,9,9,10,11,12

这是这九个脚本里第一次看到"3 到 23 之间都有"的谱。之前要么是 2 和巨块两极，
要么中间空着。所以这一版就钉在这一档，问三件事：

    1. 尺寸谱长什么样（按对数分档，看有没有峰、峰在哪）
    2. 各尺寸的块能活多久（出生尺寸 → 存活比例；谱系寿命）
    3. 那些活着的块，是在原地抖，还是不断有新的块长出来又死掉

另外把 sat.py 自检第 5 项的判据修掉（错的是判据，不是代码）。

python mid.py
"""
import json
import random
from collections import Counter, defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
TRIES = 4
SPARK = 0.05
BETA = 0.0030


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, p_rec=0.0,
                 beta=BETA, block_on=True):
        self.n, self.cap, self.p_rec = n, cap, p_rec
        self.beta, self.block_on = beta, block_on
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

    def recombine(self, times=1):
        for _ in range(times):
            es = self.edges()
            if len(es) < 2:
                break
            a, b = self.rng.choice(es)
            c, d = self.rng.choice(es)
            if len({a, b, c, d}) < 4:
                continue
            if self.rng.random() < 0.5:
                c, d = d, c
            if self._add(a, c) and self._add(b, d):
                self._del(a, b)
                self._del(c, d)

    def break_edges(self):
        for a, b in self.edges():
            if self.block_on:
                block = len(self.adj[a]) + len(self.adj[b]) - 2
                p = self.beta * (1.0 + block / (2.0 * (self.cap - 1)))
            else:
                p = self.beta
            if self.rng.random() < p:
                self._del(a, b)

    def step(self):
        if self.rng.random() < SPARK:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(TRIES)
        if self.p_rec:
            self.recombine(1)
        self.break_edges()

    def comps(self):
        seen = [False] * self.n
        where = [-1] * self.n
        groups = []
        for s in range(self.n):
            if seen[s]:
                continue
            if not self.adj[s]:
                seen[s] = True
                continue
            cid = len(groups)
            g = set()
            dq = deque([s])
            seen[s] = True
            while dq:
                v = dq.popleft()
                where[v] = cid
                g.add(v)
                for w in self.adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        dq.append(w)
            groups.append(frozenset(g))
        return where, groups


# ============================================================ 修自检
print("=" * 78)
print("〇、自检第 5 项：修判据重测")
print("=" * 78)
net = Net(seed=2, beta=0.0)
net.adj = [set() for _ in range(N)]          # 清空，只留一对
a, b = 0, 1
net._add(a, b)
_, g0 = net.comps()
for _ in range(50):
    net.grow(tries=4)
_, g1 = net.comps()
pair_still = any(g == frozenset({a, b}) for g in g1)
print(f"  清空后只放一条边：块 {[(0, 1)]} → 50 轮闭合后 {[sorted(g) for g in g1]}")
print(f"  那一对是否仍是孤立的 {{a,b}}：{pair_still} "
      f"{'PASS（闭合不跨簇）' if pair_still and len(g1) == 1 else 'FAIL'}")

# ============================================================ 一
print()
print("=" * 78)
print("一、尺寸谱（三个种子）")
print("=" * 78)

def spectrum(seed, steps=20000):
    net = Net(seed=seed)
    for _ in range(8000):
        net.step()
    cnt = Counter()
    for _ in range(steps // 100):
        for _ in range(100):
            net.step()
        _, gs = net.comps()
        for g in gs:
            cnt[len(g)] += 1
    return net, cnt


net0 = None
print(f"  {'尺寸':>6}{'seed0':>10}{'seed1':>10}{'seed2':>10}")
tabs = []
for seed in (SEED, SEED + 1, SEED + 2):
    net, cnt = spectrum(seed)
    if net0 is None:
        net0 = net
    tot = sum(cnt.values()) or 1
    tabs.append({k: v / tot for k, v in cnt.items()})

keys = sorted(set().union(*[set(t) for t in tabs]))
for k in keys[:26]:
    print(f"  {k:>6}" + "".join(f"{t.get(k, 0):>10.3f}" for t in tabs))

peak = max(keys, key=lambda k: sum(t.get(k, 0) for t in tabs))
print(f"\n  出现最多的尺寸：{peak}")
print(f"""
  ⇒ 如果谱有一个峰、峰后面掉下去，那个峰就是"增长阈值"最直接的样子。
    注意这是**尺寸分布**的峰，不是我设的参数。
""")

# ============================================================ 二
print("=" * 78)
print("二、各尺寸的块能活多久")
print("=" * 78)

FRAMES, EVERY = 500, 20
net = Net(seed=SEED)
for _ in range(8000):
    net.step()

prev, nid = [], 0
hist = defaultdict(list)
birth = {}
for f in range(FRAMES):
    for _ in range(EVERY):
        net.step()
    _, groups = net.comps()
    matched, used = {}, set()
    for g in groups:
        best, bov = None, 0
        for i, (pg, cid) in enumerate(prev):
            if i in used:
                continue
            ov = len(g & pg)
            if ov > bov:
                best, bov = i, ov
        if best is not None and bov >= 0.5 * min(len(g), len(prev[best][0])):
            cid = prev[best][1]
            used.add(best)
        else:
            cid = nid
            nid += 1
            birth[cid] = len(g)
        matched[cid] = g
        hist[cid].append(len(g))
    prev = [(g, cid) for cid, g in matched.items()]

bins = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 35)]
print(f"  {'出生尺寸':>10}{'谱系':>6}{'寿命中位':>10}{'寿命均值':>10}{'最长':>8}{'活到最后':>10}")
print("  " + "-" * 56)
tab = []
for lo, hi in bins:
    ids = [c for c, s in birth.items() if lo <= s <= hi]
    if not ids:
        continue
    spans = sorted((len(hist[c]) - 1) * EVERY for c in ids)
    ends = sum(1 for c in ids if len(hist[c]) == FRAMES)
    tab.append({"lo": lo, "hi": hi, "n": len(ids),
                "median": spans[len(spans) // 2],
                "mean": sum(spans) / len(spans), "max": max(spans), "end": ends})
    print(f"  {(f'{lo}-{hi}'):>10}{len(ids):>6}{spans[len(spans) // 2]:>10}"
          f"{sum(spans) / len(spans):>10.0f}{max(spans):>8}{ends:>10}")

print(f"""
  ⇒ 看"活到最后"那一列：如果中间尺寸（5–20）有一批活满窗口，
    那它们就是长程存续的簇；如果全是 0，中间尺寸只是路过。
""")

# ============================================================ 三
print("=" * 78)
print("三、驻留还是流动")
print("=" * 78)
long_lived = [c for c in birth if len(hist[c]) == FRAMES]
print(f"  谱系 {nid} 个，活满窗口的 {len(long_lived)} 个，"
      f"占比 {len(long_lived) / max(1, nid):.1%}")
sizes_now = sorted(hist[c][-1] for c in long_lived)
print(f"  它们现在的尺寸：{sizes_now}")

# 尺寸的时间序列：挑一个中间尺寸的活块
mid_ids = [c for c in long_lived if 4 <= hist[c][-1] <= 20]
if mid_ids:
    c = mid_ids[0]
    seq = hist[c]
    print(f"\n  挑一个中间尺寸的活块（尺寸 {hist[c][-1]}）：")
    print(f"    {seq[::10]}")
else:
    print("\n  没有中间尺寸的活块")

with open("mid_report.json", "w", encoding="utf-8") as fh:
    json.dump({"spectrum": [{str(k): v for k, v in t.items()} for t in tabs],
               "lifetable": tab, "peak": peak,
               "long_lived": len(long_lived), "lineages": nid},
              fh, ensure_ascii=False, indent=2)
print("报告：mid_report.json")