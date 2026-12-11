# -*- coding: utf-8 -*-
"""
channel.py —— 把生长通道量干净

frag2/recomb 里那句"从 <5 长上去的 23 个"是不可信的：谱系配对用的是
"重叠 ≥ 50%"，一个 4 元块只要被 2 个节点带进一个 9 元块就算"长上去"了，
所以那个数里混着配对误差。

这一版不加任何配对规则，直接盯**一对具体节点**：
    发现一个刚出生的 2 元块（a、b 各只有彼此一条关系），记下这一对。
    之后每帧查 a 现在所在的簇有多大。
    a 的簇怎么变，完全由网自己决定，中间没有任何我的判据。

量三个数：
    · 一对火花里，有多大比例能长到 >=5、>=8、>=15；
    · 长到最大是多大、用了多少步；
    · 加上重组算子之后，这个比例变不变。

如果 p_rec=0 时这个比例是 0，那就是硬的：这套规则里，簇不会长大，
"到达增长阈值"这句话没有着落。

python channel.py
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

    def recombine(self, times=0):
        for _ in range(times):
            es = self.edges()
            if len(es) < 2:
                continue
            a, b = self.rng.choice(es)
            c, d = self.rng.choice(es)
            if len({a, b, c, d}) < 4:
                continue
            if self.rng.random() < 0.5:
                c, d = d, c
            if self._add(a, c) and self._add(b, d):
                self._del(a, b)
                self._del(c, d)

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
        comp = [-1] * self.n
        sizes = []
        for s in range(self.n):
            if seen[s]:
                continue
            if not self.adj[s]:
                comp[s] = -1
                seen[s] = True
                continue
            cid = len(sizes)
            cnt = 0
            dq = deque([s])
            seen[s] = True
            while dq:
                v = dq.popleft()
                comp[v] = cid
                cnt += 1
                for w in self.adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        dq.append(w)
            sizes.append(cnt)
        return comp, sizes


FRAMES, EVERY = 500, 10
TMAX = 1500


def one(p_rec, seed=SEED):
    net = Net(seed=seed, p_rec=p_rec)
    for _ in range(8000):
        net.step()

    tracked = []      # {a, b, born, maxsize, t_reach, done}
    seen_pairs = set()

    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        comp, sizes = net.components()
        t = f * EVERY

        # 新出生的 2 元块
        for v in range(N):
            if len(net.adj[v]) != 1:
                continue
            u = next(iter(net.adj[v]))
            if v > u and len(net.adj[u]) == 1:
                key = (min(u, v), max(u, v))
                if key not in seen_pairs:
                    seen_pairs.add(key)
                    tracked.append({"a": v, "b": u, "born": t,
                                    "max": 2, "tmax": 0})

        for tr in tracked:
            if tr["max"] < 0:
                continue
            if t - tr["born"] > TMAX:
                tr["max"] = tr["max"]  # 冻结
                tr["frozen"] = True
                continue
            if tr.get("frozen"):
                continue
            c = comp[tr["a"]]
            s = sizes[c] if c >= 0 else 0
            if s > tr["max"]:
                tr["max"] = s
                tr["tmax"] = t - tr["born"]
    for tr in tracked:
        pass
    return tracked


print("=" * 78)
print("一、一对火花能长多大（p_rec = 0，没有重组）")
print("=" * 78)
for p_rec in (0, 1, 3):
    tr = one(p_rec)
    n = len(tr)
    if not n:
        print(f"  p_rec={p_rec}：没有观测到 2 元块出生")
        continue
    reach = lambda k: sum(1 for x in tr if x["max"] >= k) / n
    mx = sorted(x["max"] for x in tr)
    print(f"\n  p_rec={p_rec}：观测到 {n} 对火花")
    print(f"    长到 >=3 {reach(3):>6.1%}   >=5 {reach(5):>6.1%}   "
          f">=8 {reach(8):>6.1%}   >=15 {reach(15):>6.1%}   >=30 {reach(30):>6.1%}")
    print(f"    最终最大尺寸：中位 {mx[n // 2]}，90% {mx[int(0.9 * n)]}，"
          f"最大 {mx[-1]}")

print("""
  ⇒ 这一栏是硬的：如果 p_rec=0 时长到 >=5 的比例接近 0，
    那就说明"簇自己长大"在这套规则里根本不存在，
    之前所有关于"寿命""阈值"的读数，全都是断裂率在管，跟关系结构无关。
""")

# ============================================================ 二
print("=" * 78)
print("二、长大用了多少步")
print("=" * 78)
tr = one(1)
big = [x for x in tr if x["max"] >= 8]
if big:
    ts = sorted(x["tmax"] for x in big)
    print(f"  p_rec=1：{len(big)} 对火花长到了 >=8，用时中位 {ts[len(ts) // 2]} 步，"
          f"最短 {ts[0]}，最长 {ts[-1]}")
else:
    print("  p_rec=1：没有长到 >=8 的")
print("""
  ⇒ 用时如果集中在几百步，那是一个"过程"；如果集中在 10 步（一帧），
    那就是一次合并事件，不是生长。
""")

with open("channel_report.json", "w", encoding="utf-8") as fh:
    json.dump({"note": "see stdout"}, fh, ensure_ascii=False, indent=2)
print("报告：channel_report.json")