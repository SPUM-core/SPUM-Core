# -*- coding: utf-8 -*-
"""
mode.py —— 特征尺度到底随不随条件变

core.py 里有一栏我差点当成宝贝：不同 cap、不同 β 下，"大簇尺寸中位"全是 12。
但那是我筛了"尺寸 >= 10"之后再取中位得到的 —— 中位当然贴着 10 上面。
筛选偏置，作废。

这一版不筛任何东西，直接算尺寸分布本身：
    · 众数（去掉尺寸 2，因为 2 是核，天然最多）
    · 谱峰位置
    · 最大簇
看它们在 cap ∈ {4,5,6,8} × β ∈ {0.002,0.004} 下变不变。

如果众数稳在 7–8 附近不随 cap 变，那"特征尺度"就不依赖容量，是结构给的；
如果跟着 cap 走，那就是容量的倍数，还是参数。

python mode.py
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


def run(cap, beta, seed=SEED):
    net = Net(cap=cap, beta=beta, seed=seed)
    for _ in range(6000):
        net.step()
    cnt = Counter()
    mx = 0
    for _ in range(80):
        for _ in range(50):
            net.step()
        for g in net.comps():
            cnt[len(g)] += 1
            mx = max(mx, len(g))
    tot = sum(cnt.values()) or 1
    tail = {k: v for k, v in cnt.items() if k >= 3}
    mode = max(tail, key=tail.get) if tail else 2
    return {"cap": cap, "beta": beta, "mode": mode,
            "mode_frac": tail.get(mode, 0) / tot,
            "max": mx, "E": len(net.edges()),
            "spec": {k: v / tot for k, v in sorted(cnt.items())}}


print("=" * 78)
print("特征尺度：不筛任何东西，直接看谱的众数")
print("=" * 78)
print(f"  {'cap':>4}{'β':>8}{'关系数':>8}{'谱众数':>8}{'众数占比':>10}"
      f"{'最大簇':>8}{'最接近':>10}")
print("  " + "-" * 56)

rows = []
for cap in (4, 5, 6, 8):
    for beta in (0.002, 0.004):
        r = run(cap, beta)
        rows.append(r)
        # 最接近的整数表达
        nearest = f"{r['mode']}/{cap}={r['mode'] / cap:.2f}"
        print(f"  {cap:>4}{beta:>8.3f}{r['E']:>8}{r['mode']:>8}"
              f"{r['mode_frac']:>9.1%}{r['max']:>8}{nearest:>12}")

modes = [r["mode"] for r in rows]
print(f"\n  众数集合：{modes}")
print(f"  众数极差：{max(modes) - min(modes)}")

print(f"""
  ⇒ 众数几乎不动 = 特征尺度不依赖容量，是结构给的。
    众数跟着 cap 涨 = 就是 cap 的某个倍数，还是参数。
""")

# 打印 cap=6 / β=0.004 的完整谱，供对照
base = [r for r in rows if r["cap"] == 6 and r["beta"] == 0.004][0]
print("  cap=6, β=0.004 的完整谱：")
for k in sorted(base["spec"]):
    if k <= 24:
        bar = "#" * int(base["spec"][k] * 200)
        print(f"    {k:>3}  {base['spec'][k]:>6.1%} {bar}")