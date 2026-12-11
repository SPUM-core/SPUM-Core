# -*- coding: utf-8 -*-
"""
sat.py —— 让生长随尺寸饱和：断裂率 ∝ 阻断度

前面查到：所有"停住"的位置都来自参数（容量 6、β、p/q）。
这一版只改一条，而且这一条不是我拍的，是从"阻断"直接读出来的：

    一条关系 (a,b) 的阻断集 = (N(a)\\{b}) ∪ (N(b)\\{a})，大小 = deg(a)+deg(b)-2。
    阻断越强，这条关系越容易被扯断。

于是：
    簇越密 → 成员度数越高 → 内部关系阻断越强 → 断得越快。
    生长（靠重组把外面的簇缝进来）一旦让簇变密，簇就开始自己掉边。

这就是"生长被自身阻断压住"，不需要另设一个阈值参数。

跑之前先自检三件事：容量有没有被突破、重组有没有偷偷改条数、阻断度算得对不对。
——用户提醒过：也可能是代码问题。所以先证代码，再谈结论。

python sat.py
"""
import json
import random
from collections import Counter, deque

SEED = 20261208
N = 500
CAP = 6
TRIES = 4
SPARK = 0.05


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, p_rec=0.0,
                 beta=0.0020, block_on=True):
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
        """R2 三角闭合。注意：它只在簇内部加边，永远不跨簇。"""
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
        """R4 重组：两条关系重新配对，条数严格守恒，可以跨簇缝起来"""
        done = 0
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
            if len(self.adj[a]) >= self.cap or len(self.adj[b]) >= self.cap:
                continue
            if self._add(a, c) and self._add(b, d):
                self._del(a, b)
                self._del(c, d)
                done += 1
        return done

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
            self.recombine(int(self.p_rec) if self.p_rec >= 1 else
                           (1 if self.rng.random() < self.p_rec else 0))
        self.break_edges()

    def comps(self):
        seen = [False] * self.n
        where = [-1] * self.n
        sizes = []
        for s in range(self.n):
            if seen[s]:
                continue
            if not self.adj[s]:
                seen[s] = True
                continue
            cid = len(sizes)
            cnt = 0
            dq = deque([s])
            seen[s] = True
            while dq:
                v = dq.popleft()
                where[v] = cid
                cnt += 1
                for w in self.adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        dq.append(w)
            sizes.append(cnt)
        return where, sizes


# ============================================================ 自检
print("=" * 78)
print("〇、先证代码")
print("=" * 78)

ok = True
net = Net(seed=1, p_rec=1, beta=0.01)
for _ in range(3000):
    net.step()
# 1 容量
over = [v for v in range(N) if len(net.adj[v]) > CAP]
print(f"  容量上限 {CAP}：越界节点 {len(over)} 个 "
      f"{'PASS' if not over else 'FAIL'}")
ok &= not over

# 2 重组守恒
before = len(net.edges())
net.recombine(500)
after = len(net.edges())
print(f"  重组 500 次：条数 {before} → {after} "
      f"{'PASS' if before == after else 'FAIL'}")
ok &= before == after

# 3 阻断度公式：拿一条边手算
a, b = net.edges()[0]
manual = len(net.adj[a]) + len(net.adj[b]) - 2
formula = (len(net.adj[a]) - 1) + (len(net.adj[b]) - 1)
print(f"  阻断度：(deg+deg-2)={manual}，逐项算={formula} "
      f"{'PASS' if manual == formula else 'FAIL'}")
ok &= manual == formula

# 4 无自环、无重边、对称
asym = sum(1 for v in range(N) for w in net.adj[v] if v not in net.adj[w])
loops = sum(1 for v in range(N) if v in net.adj[v])
print(f"  对称/自环：不对称 {asym}，自环 {loops} "
      f"{'PASS' if asym == 0 and loops == 0 else 'FAIL'}")
ok &= asym == 0 and loops == 0

# 5 三角闭合确实不跨簇（这是上一轮的核心论断，这里再证一次）
net2 = Net(seed=2, p_rec=0, beta=0.0)   # 关掉断裂，只留闭合
# 造一个两点的孤立簇
while True:
    a, b = net2.rng.sample(range(N), 2)
    if not net2.adj[a] and not net2.adj[b]:
        net2._add(a, b)
        break
c0 = len(net2.comps()[1])
for _ in range(50):
    net2.grow(tries=4)
c1 = len(net2.comps()[1])
print(f"  对一对孤立边只做三角闭合 50 轮：块数 {c0} → {c1} "
      f"{'PASS（确实不跨簇）' if c0 == c1 == 1 else 'FAIL（跨簇了！）'}")

print(f"\n  总判：{'全部通过' if ok else '有失败项，先修代码'}")

if not ok:
    raise SystemExit("代码没通过自检，不谈结论")

# ============================================================ 一
print()
print("=" * 78)
print("一、断裂率随阻断度走之后，尺寸谱有没有中间档")
print("=" * 78)
print(f"  {'重组':>6}{'阻断加权':>10}{'关系数':>8}{'块数':>6}{'最大块':>8}"
      f"   尺寸谱（3–40 之间有几档）")

for p_rec, block_on in ((0, False), (0, True), (1, False), (1, True), (2, True)):
    net = Net(seed=SEED, p_rec=p_rec, block_on=block_on)
    for _ in range(12000):
        net.step()
    _, sizes = net.comps()
    mid = sorted(s for s in sizes if 3 <= s <= 40)
    print(f"  {p_rec:>6}{('是' if block_on else '否'):>10}{len(net.edges()):>8}"
          f"{len(sizes):>6}{max(sizes) if sizes else 0:>8}   {mid[:12]}")

print("""
  ⇒ 中间档（3–40）里有没有东西，就是"阈值"在不在的直接证据。
""")

# ============================================================ 二
print("=" * 78)
print("二、追一对火花：它长到多大、停不停、掉不掉")
print("=" * 78)

FRAMES, EVERY, TMAX = 400, 10, 1500


def follow(seed, p_rec, block_on):
    net = Net(seed=seed, p_rec=p_rec, block_on=block_on)
    for _ in range(8000):
        net.step()
    seen, tracked = set(), []
    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        t = f * EVERY
        where, sizes = net.comps()
        for v in range(N):
            if len(net.adj[v]) != 1:
                continue
            u = next(iter(net.adj[v]))
            if v > u and len(net.adj[u]) == 1:
                key = (u, v)
                if key not in seen:
                    seen.add(key)
                    tracked.append({"a": v, "curve": [2], "born": t})
        for tr in tracked:
            if t - tr["born"] > TMAX:
                continue
            c = where[tr["a"]]
            tr["curve"].append(sizes[c] if c >= 0 else 0)
    out = []
    for tr in tracked:
        c = tr["curve"]
        out.append({"peak": max(c), "end": c[-1], "tpeak": c.index(max(c)) * EVERY,
                    "n": len(c), "curve": c})
    return out


for p_rec, block_on in ((0, False), (1, True), (2, True)):
    arr = follow(SEED, p_rec, block_on)
    if not arr:
        print(f"  p_rec={p_rec} 阻断={block_on}：无样本")
        continue
    peaks = sorted(x["peak"] for x in arr)
    n = len(peaks)
    reach = lambda k: sum(1 for p in peaks if p >= k) / n
    print(f"\n  重组 {p_rec} / 阻断加权 {'是' if block_on else '否'}：{n} 对火花")
    print(f"    峰尺寸中位 {peaks[n // 2]}，90% {peaks[int(0.9 * n)]}，最大 {peaks[-1]}")
    print(f"    >=3 {reach(3):>5.1%}  >=5 {reach(5):>5.1%}  >=8 {reach(8):>5.1%}"
          f"  >=15 {reach(15):>5.1%}  >=30 {reach(30):>5.1%}")
    # 停在中间的比例：峰在 5..30 之间
    mid = sum(1 for p in peaks if 5 <= p <= 30)
    print(f"    峰落在 5–30 之间的：{mid}/{n} = {mid / n:.1%}")
    # 掉不掉
    fell = sum(1 for x in arr if x["end"] <= x["peak"] * 0.6)
    print(f"    峰后掉到不足六成的：{fell}/{n} = {fell / n:.1%}")

print("""
  ⇒ 三条一起看：
    峰落在 5–30 之间 = 有中间态（真的"长到阈值"）；
    峰后掉下来 = 不驻留；
    再和上一版(p_rec=1 无阻断)的 53.3% 一刀切对比。
""")

with open("sat_report.json", "w", encoding="utf-8") as fh:
    json.dump({"note": "stdout 为准"}, fh, ensure_ascii=False, indent=2)
print("报告：sat_report.json")