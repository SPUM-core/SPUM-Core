# -*- coding: utf-8 -*-
"""
relscale.py —— 用关系条数当尺度，而不是节点个数

前面一直用"这个簇有几个节点"当尺寸，量出来的特征尺度跟着容量走（1.25×cap）。
但公理是关系定义存在 —— 那么尺度本来就该数关系，不该数节点。

这一版把每张谱重画一遍：横轴改成"这个簇内部有几条关系"，看众数稳不稳。
如果按关系数数出来的特征尺度不随 cap 变，那之前"尺度依赖参数"的结论就得推翻一半：
依赖参数的是节点数，不是关系数。

顺便量一件事：一个簇的节点数与关系数，是不是一一对应（不同 cap 下关系/节点比）。

python relscale.py
"""
import random
from collections import Counter, deque

SEED = 20261208
N = 500
CLOSE = 3


class Net:
    def __init__(self, n=N, cap=6, seed=SEED, beta=0.004):
        self.n, self.cap, self.beta = n, cap, beta
        self.rng = random.Random(seed)
        self.adj = [set() for _ in range(n)]
        for _ in range(n // 4):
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

    def attach(self):
        free = [v for v in range(self.n) if not self.adj[v]]
        if not free:
            return
        hosts = [v for v in range(self.n) if 0 < len(self.adj[v]) < self.cap]
        if not hosts:
            return
        v = self.rng.choice(hosts)
        w = self.rng.choice(free)
        if not self._add(v, w):
            return
        for u in list(self.adj[v]):
            if u != w and len(self.adj[u]) < self.cap and len(self.adj[w]) < self.cap:
                if self.rng.random() < 0.5:
                    self._add(u, w)

    def grow(self, tries=CLOSE):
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

    def break_edges(self):
        for a, b in self.edges():
            if self.rng.random() < self.beta:
                self._del(a, b)

    def step(self):
        self.attach()
        self.grow(CLOSE)
        self.break_edges()

    def comps(self):
        seen = [False] * self.n
        out = []
        for s in range(self.n):
            if seen[s]:
                continue
            if not self.adj[s]:
                seen[s] = True
                continue
            g = set()
            dq = deque([s])
            seen[s] = True
            while dq:
                v = dq.popleft()
                g.add(v)
                for w in self.adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        dq.append(w)
            out.append(frozenset(g))
        return out

    def inner(self, S):
        return sum(1 for u in S for w in self.adj[u] if w in S and u < w)


def run(cap, beta, seed=SEED):
    net = Net(cap=cap, beta=beta, seed=seed)
    for _ in range(6000):
        net.step()
    node_cnt = Counter()
    edge_cnt = Counter()
    pairs = []
    for _ in range(80):
        for _ in range(50):
            net.step()
        for g in net.comps():
            e = net.inner(g)
            node_cnt[len(g)] += 1
            edge_cnt[e] += 1
            if e >= 4:
                pairs.append((len(g), e))
    return node_cnt, edge_cnt, pairs


print("=" * 78)
print("一、按关系条数画谱")
print("=" * 78)
print(f"  {'cap':>4}{'β':>8}{'节点众数':>10}{'关系众数':>10}"
      f"{'关系众数占比':>14}{'关系/节点':>11}")
print("  " + "-" * 60)

res = []
for cap in (4, 5, 6, 8):
    for beta in (0.002, 0.004):
        nc, ec, pairs = run(cap, beta)
        ntot, etot = sum(nc.values()) or 1, sum(ec.values()) or 1
        ntail = {k: v for k, v in nc.items() if k >= 3}
        nmod = max(ntail, key=ntail.get) if ntail else 2
        etail = {k: v for k, v in ec.items() if k >= 3}
        emod = max(etail, key=etail.get) if etail else 2
        ratio = sum(e for _, e in pairs) / max(1, sum(n for n, _ in pairs))
        res.append({"cap": cap, "beta": beta, "nmod": nmod, "emod": emod,
                    "efrac": etail.get(emod, 0) / etot, "ratio": ratio,
                    "espec": {k: v / etot for k, v in sorted(ec.items())}})
        print(f"  {cap:>4}{beta:>8.3f}{nmod:>10}{emod:>10}"
              f"{etail.get(emod, 0) / etot:>13.1%}{ratio:>11.2f}")

emods = [r["emod"] for r in res]
nmods = [r["nmod"] for r in res]
print(f"\n  节点众数：{nmods}  极差 {max(nmods) - min(nmods)}")
print(f"  关系众数：{emods}  极差 {max(emods) - min(emods)}")

print(f"""
  ⇒ 如果关系众数的极差明显小于节点众数的极差，
    那"尺度依赖参数"这个结论有一半是数错了单位。
""")

# ============================================================ 二
print("=" * 78)
print("二、cap=6 / β=0.004 的两张谱并排")
print("=" * 78)
base = [r for r in res if r["cap"] == 6 and r["beta"] == 0.004][0]
print(f"  {'关系数':>7}{'占比':>8}")
print("  " + "-" * 30)
for k in sorted(base["espec"]):
    if k <= 30 and base["espec"][k] > 0.002:
        print(f"  {k:>7}{base['espec'][k]:>8.1%} {('#' * int(base['espec'][k] * 200))}")

print(f"""
  ⇒ 弦图能不能看出一个"悬崖"？
    如果分布在某条关系数上突然掉下去，那条线就是"再加一条关系就撑不住"的界限。
""")