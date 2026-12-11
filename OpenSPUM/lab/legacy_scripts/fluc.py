# -*- coding: utf-8 -*-
"""
fluc.py —— 活得久的那些，是钉住还是抖动

"波动持存"和"驻留在阈值"在寿命表上长得一模一样，都是活得久。
区别只在一件事：尺寸的时间序列是常数，还是在抖。

这一版只看活过 4000 步的簇，算它们的尺寸变异系数 CV = 标准差/均值。
    CV < 0.10  → 钉住（驻留）
    0.10–0.30  → 小幅波动
    > 0.30     → 大幅波动

顺便看它们抖的区间有多宽，以及有没有明显的顶。

python fluc.py
"""
import json
import random
from collections import defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
CLOSE = 3
BETA = 0.004
FRAMES, EVERY, WARM = 500, 20, 8000


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, beta=BETA):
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


net = Net(seed=SEED)
for _ in range(WARM):
    net.step()

prev, nid = [], 0
hist = defaultdict(list)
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
        matched[cid] = g
        hist[cid].append(len(g))
    prev = [(g, cid) for cid, g in matched.items()]

long_ids = [c for c, h in hist.items() if len(h) * EVERY >= 4000]
print("=" * 78)
print(f"活过 4000 步的簇：{len(long_ids)} 个（总谱系 {nid}）")
print("=" * 78)
print(f"  {'id':>6}{'寿命':>8}{'均值':>7}{'最小':>6}{'最大':>6}{'CV':>8}  判读")
print("  " + "-" * 54)

rows = []
for c in long_ids:
    h = hist[c]
    m = sum(h) / len(h)
    sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
    cv = sd / m if m else 0
    tag = "钉住" if cv < 0.10 else ("小幅波动" if cv < 0.30 else "大幅波动")
    rows.append({"id": c, "span": len(h) * EVERY, "mean": m, "min": min(h),
                 "max": max(h), "cv": cv, "tag": tag})

rows.sort(key=lambda r: -r["span"])
for r in rows[:20]:
    print(f"  {r['id']:>6}{r['span']:>8}{r['mean']:>7.1f}{r['min']:>6}"
          f"{r['max']:>6}{r['cv']:>8.2f}  {r['tag']}")

from collections import Counter
tagc = Counter(r["tag"] for r in rows)
print(f"\n  合计：{dict(tagc)}")
cvs = sorted(r["cv"] for r in rows)
print(f"  CV 分布：最小 {cvs[0]:.2f}，中位 {cvs[len(cvs) // 2]:.2f}，"
      f"最大 {cvs[-1]:.2f}")

print(f"""
  ⇒ 如果中位 CV 在 0.1 以上，那这些簇是"抖着活着"，不是钉在一个数上。
    这就是你说的"波动持存，不一直稳在阈值"。
""")

# 拿一个中位的把曲线打出来
mid = rows[len(rows) // 2]
h = hist[mid["id"]]
print(f"  中位那个（id={mid['id']}，均值 {mid['mean']:.1f}，CV {mid['cv']:.2f}）：")
print(f"    {h[::20][:30]}")

with open("fluc_report.json", "w", encoding="utf-8") as fh:
    json.dump({"n_long": len(long_ids), "total": nid, "rows": rows[:50],
               "cv_median": cvs[len(cvs) // 2], "tag": dict(tagc)},
              fh, ensure_ascii=False, indent=2)
print("报告：fluc_report.json")