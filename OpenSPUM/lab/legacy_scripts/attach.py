# -*- coding: utf-8 -*-
"""
attach.py —— 生长改成单体附着，一格一格长

前面所有版本的"长大"都是靠**簇合并**：两个簇一碰，整块并过去。
那必然是全有或全无 —— 一次跳几十个，中间不留样本。
所以谱峰永远在 2，中间永远是空的。

这一版把生长换成**单体附着**：
    从簇的边界上找一个还有空位的成员 v，
    让一个游离节点 w 长到 v 身上，
    并且顺手连上 v 身边还有空位的邻居（概率 1/2）。

于是每步只长一个点，尺寸连续上升。而"停止"从哪来？
    簇越长越密 → 成员的位子被内部占掉 → 边界上没空位了 → 长不动。
    断裂腾出位子 → 又能长。

"到阈值"和"不驻留"如果存在，就该在这里出现，而且谁都不用人去设。

断裂仍是均匀的（不按阻断加权），先只改生长这一件事。

python attach.py
"""
import json
import random
from collections import Counter, defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
BETA = 0.0040
CLOSE = 3


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, beta=BETA):
        self.n, self.cap, self.beta = n, cap, beta
        self.rng = random.Random(seed)
        self.adj = [set() for _ in range(n)]
        for _ in range(n // 4):          # 一点底，不然后面没得附着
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
        """单体附着：一个游离节点长到有关系的节点身上"""
        free = [v for v in range(self.n) if not self.adj[v]]
        if not free:
            return 0
        hosts = [v for v in range(self.n) if 0 < len(self.adj[v]) < self.cap]
        if not hosts:
            return 0
        v = self.rng.choice(hosts)
        w = self.rng.choice(free)
        if not self._add(v, w):
            return 0
        made = 1
        for u in list(self.adj[v]):
            if u != w and len(self.adj[u]) < self.cap and len(self.adj[w]) < self.cap:
                if self.rng.random() < 0.5 and self._add(u, w):
                    made += 1
        return made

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

    def occupancy(self, S):
        """内部占用率：内部关系占掉的位子 / 总位子"""
        inner = sum(1 for u in S for w in self.adj[u] if w in S and u < w)
        return 2 * inner / (self.cap * len(S))


# ============================================================ 自检
print("=" * 78)
print("〇、自检：附着会不会突破容量")
print("=" * 78)
net = Net(seed=1, beta=0.0)
for _ in range(3000):
    net.step()
over = sum(1 for v in range(N) if len(net.adj[v]) > CAP)
print(f"  越界节点 {over} 个 {'PASS' if not over else 'FAIL'}")
_, _ = None, None
E = len(net.edges())
print(f"  关系数 {E}，平均度 {2 * E / N:.2f}")

# ============================================================ 一
print()
print("=" * 78)
print("一、长到多大就长不动了：尺寸谱")
print("=" * 78)

net = Net(seed=SEED)
for _ in range(8000):
    net.step()

cnt = Counter()
occ_by_size = defaultdict(list)
for _ in range(200):
    for _ in range(50):
        net.step()
    for g in net.comps():
        cnt[len(g)] += 1
        occ_by_size[len(g)].append(net.occupancy(g))

tot = sum(cnt.values())
print(f"  {'尺寸':>6}{'占比':>9}{'内部占用率均值':>16}")
print("  " + "-" * 34)
for k in sorted(cnt)[:18]:
    print(f"  {k:>6}{cnt[k] / tot:>8.1%}"
          f"{sum(occ_by_size[k]) / len(occ_by_size[k]):>16.3f}")

peak = max(cnt, key=cnt.get)
print(f"\n  出现最多的尺寸：{peak}（占 {cnt[peak] / tot:.1%}）")
print(f"  超过 {peak} 的占比合计：{sum(v for k, v in cnt.items() if k > peak) / tot:.1%}")

print(f"""
  ⇒ 看两件事：
    峰在 2 还是挪开了 —— 挪开就有特征尺度；
    峰那一档的"内部占用率"是不是接近 1 —— 如果是，停就是"位子占满"给的，
    不是我设的参数。
""")

# ============================================================ 二
print("=" * 78)
print("二、单个簇的成长轨迹：升—顶—降吗")
print("=" * 78)

net = Net(seed=SEED)
for _ in range(8000):
    net.step()

# 挑一个刚出生的 2 元块，跟它的尺寸走
target = None
for _ in range(200):
    for v in range(N):
        if len(net.adj[v]) == 1:
            u = next(iter(net.adj[v]))
            if len(net.adj[u]) == 1:
                target = (v, u)
                break
    if target:
        break
    net.step()

if target:
    a, b = target
    print(f"  盯住一对 ({a}, {b})")
    curves = []
    for rep in range(3):
        net2 = Net(seed=SEED + rep * 17)
        for _ in range(8000):
            net2.step()
        cur = []
        for t in range(300):
            for _ in range(5):
                net2.step()
            # 找 a 在哪个块里
            for g in net2.comps():
                if a in g:
                    cur.append(len(g))
                    break
            else:
                cur.append(0)
        curves.append(cur)
    for i, cur in enumerate(curves):
        print(f"    run{i}: 首 {cur[0]} → 峰 {max(cur)} → 末 {cur[-1]}")
        print(f"          {cur[::15]}")

# ============================================================ 三
print("=" * 78)
print("三、各尺寸活多久")
print("=" * 78)
FRAMES, EVERY = 400, 20
net = Net(seed=SEED)
for _ in range(8000):
    net.step()
prev, nid = [], 0
hist = defaultdict(list)
birth = {}
for f in range(FRAMES):
    for _ in range(EVERY):
        net.step()
    groups = net.comps()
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

bins = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 40), (41, 10 ** 9)]
print(f"  {'出生尺寸':>10}{'谱系':>6}{'寿命中位':>10}{'最长':>8}{'活满窗口':>10}")
print("  " + "-" * 46)
tab = []
for lo, hi in bins:
    ids = [c for c, s in birth.items() if lo <= s <= hi]
    if not ids:
        continue
    spans = sorted((len(hist[c]) - 1) * EVERY for c in ids)
    ends = sum(1 for c in ids if len(hist[c]) == FRAMES)
    tab.append({"lo": lo, "hi": hi, "n": len(ids), "med": spans[len(spans) // 2],
                "max": max(spans), "end": ends})
    print(f"  {(f'{lo}-{hi}' if hi < 10 ** 9 else f'{lo}+'):>10}{len(ids):>6}"
          f"{spans[len(spans) // 2]:>10}{max(spans):>8}{ends:>10}")

mid = [x for x in tab if x["lo"] >= 5]
print(f"\n  中间尺寸（>=5）合计 {sum(x['n'] for x in mid)} 个谱系，"
      f"活满窗口 {sum(x['end'] for x in mid)} 个")

with open("attach_report.json", "w", encoding="utf-8") as fh:
    json.dump({"peak": peak, "spec": {str(k): v / tot for k, v in sorted(cnt.items())},
               "life": tab, "lineages": nid}, fh, ensure_ascii=False, indent=2)
print("报告：attach_report.json")