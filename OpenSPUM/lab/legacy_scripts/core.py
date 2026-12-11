# -*- coding: utf-8 -*-
"""
core.py —— 两件事一起做

方案一：0.57 那个占用率稳定值，是普适常数还是碰巧？
    扫 容量 cap ∈ {4,5,6,8} × β ∈ {0.002,0.004}，
    看大簇（尺寸>=10）的内部占用率往哪个数上落。

方案二：换划法。
    现在的划法是"连通块"（k=1：每个成员至少背 1 条关系）。
    把 k 抬上去：
        k=1  连通块
        k=2  每个成员至少背 2 条内部关系
        k=3  至少背 3 条
        k=4  至少背 4 条
    k 就是"被几条关系压住才算数"。k 越高，划出来的东西越硬、越小。
    然后比：名单换不换、寿命换不换、活满的还剩几个。

如果 k=3 划出来的东西寿命明显长于 k=1 的整体，那"核"就是比"连通块"
更对的划法。如果全换、寿命还掉下来，那说明连通块虽然粗，但已经是最稳的。

python core.py
"""
import json
import random
from collections import Counter, defaultdict, deque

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


def kcore_parts(adj, k):
    """k-core 分解后再取连通块。k=1 就是普通连通块。"""
    deg = {v: len(adj[v]) for v in range(len(adj)) if adj[v]}
    alive = set(deg)
    changed = True
    while changed:
        changed = False
        dead = [v for v in alive if deg[v] < k]
        for v in dead:
            for w in adj[v]:
                if w in alive:
                    deg[w] -= 1
            alive.discard(v)
            changed = True
    seen, parts = set(), []
    for s in alive:
        if s in seen:
            continue
        g, dq = set(), deque([s])
        seen.add(s)
        while dq:
            v = dq.popleft()
            g.add(v)
            for w in adj[v]:
                if w in alive and w not in seen:
                    seen.add(w)
                    dq.append(w)
        parts.append(frozenset(g))
    return parts


def occ(adj, S):
    inner = sum(1 for u in S for w in adj[u] if w in S and u < w)
    return 2 * inner / (len(S) * CAP_OF(adj)) if S else 0


CAP_OF = None


# ============================================================ 方案一
print("=" * 78)
print("方案一：0.57 是不是普适的")
print("=" * 78)
print(f"  {'cap':>4}{'β':>8}{'关系数':>8}{'平均度':>8}{'大簇占用率':>12}"
      f"{'大簇尺寸中位':>14}")
print("  " + "-" * 56)

capscan = []
for cap in (4, 5, 6, 8):
    CAP_OF = lambda adj, c=cap: c
    for beta in (0.002, 0.004):
        net = Net(cap=cap, beta=beta)
        for _ in range(8000):
            net.step()
        parts = kcore_parts(net.adj, 1)
        big = [g for g in parts if len(g) >= 10]
        if not big:
            big = sorted(parts, key=len, reverse=True)[:1]
        o = sum(occ(net.adj, g) for g in big) / len(big)
        sz = sorted(len(g) for g in big)
        E = len(net.edges())
        capscan.append({"cap": cap, "beta": beta, "occ": o,
                        "nbig": len(big), "smed": sz[len(sz) // 2]})
        print(f"  {cap:>4}{beta:>8.3f}{E:>8}{2 * E / N:>8.2f}{o:>12.3f}"
              f"{sz[len(sz) // 2]:>14}")

print(f"""
  ⇒ 如果占用率随 cap 变，那 0.57 只是 cap=6 的产物；
    如果它在不同 cap 下都落在 ~0.57，那它是一个普适的填充界限。
""")

# ============================================================ 方案二
print("=" * 78)
print("方案二：把划法从连通块换成 k-核")
print("=" * 78)

CAP = 6
CAP_OF = lambda adj: CAP
net = Net(cap=CAP, beta=0.004)
for _ in range(8000):
    net.step()

print(f"  跑稳后：关系 {len(net.edges())}，平均度 {2 * len(net.edges()) / N:.2f}\n")
print(f"  {'k':>3}{'簇数':>6}{'最大':>6}{'尺寸中位':>9}{'合计节点':>9}"
      f"{'平均占用率':>12}")
print("  " + "-" * 48)
snap = {}
for k in (1, 2, 3, 4):
    parts = kcore_parts(net.adj, k)
    snap[k] = parts
    sz = sorted(len(g) for g in parts)
    allnodes = sum(sz)
    o = sum(occ(net.adj, g) for g in parts) / max(1, len(parts))
    print(f"  {k:>3}{len(parts):>6}{max(sz) if sz else 0:>6}"
          f"{(sz[len(sz) // 2] if sz else 0):>9}{allnodes:>9}{o:>12.3f}")

# 名单重叠
print(f"\n  名单重叠（节点级 Jaccard，对 k=1 比）：")
base = set().union(*snap[1]) if snap[1] else set()
for k in (2, 3, 4):
    cur = set().union(*snap[k]) if snap[k] else set()
    j = len(base & cur) / len(base | cur) if base | cur else 0
    print(f"    k={k}：覆盖 {len(cur)}/{len(base)} 个节点，Jaccard {j:.2f}")

# 寿命：每帧重算 k-core，按 50% 重叠接谱系
print(f"\n  各 k 的寿命（同一段演化里各自重算）：")
FRAMES, EVERY = 300, 20
net = Net(cap=CAP, beta=0.004)
for _ in range(8000):
    net.step()

res = {}
for k in (1, 2, 3, 4):
    res[k] = {"prev": [], "nid": 0, "hist": defaultdict(list), "birth": {}}

for f in range(FRAMES):
    for _ in range(EVERY):
        net.step()
    for k in (1, 2, 3, 4):
        r = res[k]
        parts = kcore_parts(net.adj, k)
        matched, used = {}, set()
        for g in parts:
            best, bov = None, 0
            for i, (pg, cid) in enumerate(r["prev"]):
                if i in used:
                    continue
                ov = len(g & pg)
                if ov > bov:
                    best, bov = i, ov
            if best is not None and bov >= 0.5 * min(len(g), len(r["prev"][best][0])):
                cid = r["prev"][best][1]
                used.add(best)
            else:
                cid = r["nid"]
                r["nid"] += 1
                r["birth"][cid] = len(g)
            matched[cid] = g
            r["hist"][cid].append(len(g))
        r["prev"] = [(g, cid) for cid, g in matched.items()]

print(f"  {'k':>3}{'谱系':>7}{'寿命中位':>10}{'寿命均值':>10}{'活满':>7}"
      f"{'活满占比':>10}{'最大簇尺寸中位':>15}")
print("  " + "-" * 62)
for k in (1, 2, 3, 4):
    r = res[k]
    spans = sorted((len(h) - 1) * EVERY for h in r["hist"].values())
    if not spans:
        continue
    ends = sum(1 for h in r["hist"].values() if len(h) == FRAMES)
    big = sorted(r["birth"][c] for c in r["hist"] if len(r["hist"][c]) == FRAMES)
    print(f"  {k:>3}{r['nid']:>7}{spans[len(spans) // 2]:>10}"
          f"{sum(spans) / len(spans):>10.0f}{ends:>7}"
          f"{ends / max(1, r['nid']):>9.0%}"
          f"{(big[len(big) // 2] if big else 0):>15}")

print(f"""
  ⇒ 三件事一起看：
    活满占比有没有升（升 = 核更稳）；
    活满的那些尺寸是多少（是不是落在 7–12 那个带）；
    谱系数有没有爆掉（爆掉 = 名单在乱换，划法不稳）。
""")

with open("core_report.json", "w", encoding="utf-8") as fh:
    json.dump({"capscan": capscan,
               "snap": {str(k): [len(g) for g in snap[k]] for k in snap},
               "life": {str(k): {"nid": res[k]["nid"],
                                 "spans": sorted((len(h) - 1) * EVERY
                                                 for h in res[k]["hist"].values())}
                        for k in res}}, fh, ensure_ascii=False, indent=2)
print("报告：core_report.json")