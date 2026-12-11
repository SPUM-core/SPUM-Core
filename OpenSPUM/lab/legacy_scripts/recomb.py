# -*- coding: utf-8 -*-
"""
recomb.py —— 补上生长算子：关系重组

frag2 把病根挖出来了：
    三角闭合 a—b + b—c → a—c，用的三条边全在**同一个簇内部**。
    所以它只能让簇内部变密，永远不能让簇变大。
    簇的合并全靠那个随机火花 —— 也就是说，"长大"这件事在之前的代码里
    根本不是关系干的，是一个跟关系无关的随机事件干的。

所以尺寸要么是 2（火花刚生出来的孤立边），要么已经很大（火花恰好缝过的），
中间是空的。不是"长到阈值"，是"出生即定命"。

这一版加一条算子，仍然是纯关系的：

    R4 重组：若 a—b 与 c—d 同时存在，则可以把它们换成 a—c 与 b—d。
            关系总数不变，只是重新配对。这就是"关系的关系"。

它能把两个簇缝起来，而且是守恒的（关系条数一条不多一条不少）。
如果"长大"真是关系干的，加了 R4 之后应当出现：
    · 尺寸谱中间不再空；
    · 有小块长成大块的通道；
    · 阈值不再由出生决定。

python recomb.py
"""
import json
import random
from collections import Counter, defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
BETA = 0.0020
TRIES = 4
SPARK = 0.05
LAW = 2


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, law=LAW, p_rec=0.0):
        self.n, self.cap, self.law, self.p_rec = n, cap, law, p_rec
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
        es = self.edges()
        if not es:
            return self.rng.randrange(self.n)
        a, b = self.rng.choice(es)
        if self.law == 0:
            return self.rng.randrange(self.n)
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

    def recombine(self, times=1):
        """R4：两条关系重新配对，关系条数不变"""
        made = 0
        for _ in range(times):
            es = self.edges()
            if len(es) < 2:
                continue
            (a, b) = self.rng.choice(es)
            (c, d) = self.rng.choice(es)
            if len({a, b, c, d}) < 4:
                continue
            # 两种换法，随机挑一种
            if self.rng.random() < 0.5:
                c, d = d, c
            if b in self.adj[a] and d in self.adj[c]:
                if self._add(a, c) and self._add(b, d):
                    self._del(a, b)
                    self._del(c, d)
                    made += 1
        return made

    def break_edges(self, beta):
        for a, b in self.edges():
            if self.rng.random() < beta:
                self._del(a, b)

    def step(self):
        if self.rng.random() < SPARK:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(TRIES)
        if self.p_rec:
            self.recombine(int(self.p_rec) if self.p_rec >= 1 else
                           (1 if self.rng.random() < self.p_rec else 0))
        self.break_edges(BETA)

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


print("=" * 78)
print("一、加 R4 之后，尺寸谱还空不空")
print("=" * 78)
print(f"  {'重组率':>8}{'关系数':>8}{'块数':>6}{'最大块':>8}"
      f"{'尺寸谱（前 8 档）'}")
print("  " + "-" * 70)

for p_rec in (0, 0.5, 1, 3):
    net = Net(seed=SEED, p_rec=p_rec)
    for _ in range(8000):
        net.step()
    comps = net.components()
    sizes = Counter(len(c) for c in comps)
    show = "  ".join(f"{k}:{sizes[k]}" for k in sorted(sizes)[:8])
    print(f"  {p_rec:>8}{len(net.edges()):>8}{len(comps):>6}"
          f"{max(sizes):>8}  {show}")

print("""
  ⇒ 中间空不空，看有没有 3、4、5、6 这些尺寸同时存在。
""")

# ============================================================ 二
print("=" * 78)
print("二、有没有「从小长到大」的通道")
print("=" * 78)
print("""  追踪 400 帧，看每个谱系的尺寸有没有从 <5 涨到 >=8。
  之前那一版这个数是 0 —— 因为小块根本长不了。
""")

FRAMES, EVERY = 400, 20
result = {}
for p_rec in (0, 1):
    net = Net(seed=SEED, p_rec=p_rec)
    for _ in range(8000):
        net.step()
    prev, nid = [], 0
    hist = defaultdict(list)
    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        comps = net.components()
        matched, used = {}, set()
        for comp in comps:
            best, bov = None, 0
            for i, (pc, cid) in enumerate(prev):
                if i in used:
                    continue
                ov = len(comp & pc)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(comp), len(prev[best][0])):
                cid = prev[best][1]
                used.add(best)
            else:
                cid = nid
                nid += 1
            matched[cid] = comp
            hist[cid].append(len(comp))
        prev = [(c, cid) for c, c in matched.items()]

    up = 0
    big = 0
    for cid, h in hist.items():
        if len(h) < 2:
            continue
        if min(h) < 5 and max(h) >= 8:
            up += 1
        if max(h) >= 8:
            big += 1
    result[p_rec] = {"lineages": nid, "grew_through": up, "big": big}
    print(f"  重组率 {p_rec}：谱系 {nid}，曾到大块(>=8) 的 {big}，"
          f"其中从 <5 长上去的 {up}")

print("""
  ⇒ 这个数字从 0 变成正数，才叫"关系自己把簇长大了"。
""")

# ============================================================ 三
print("=" * 78)
print("三、重组的代价：守恒守住了吗")
print("=" * 78)
net = Net(seed=SEED, p_rec=1)
for _ in range(8000):
    net.step()
e1 = len(net.edges())
for _ in range(2000):
    net.step()
e2 = len(net.edges())
print(f"  t=8000 时 {e1} 条，t=10000 时 {e2} 条（重组不改条数，"
      f"只有生成和断裂改）")
print(f"  三角数：{sum(len(net.adj[u] & net.adj[v]) for u in range(N) for v in net.adj[u] if u < v)}")

with open("recomb_report.json", "w", encoding="utf-8") as fh:
    json.dump({str(k): v for k, v in result.items()}, fh, ensure_ascii=False, indent=2)
print("报告：recomb_report.json")