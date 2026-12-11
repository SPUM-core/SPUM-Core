# -*- coding: utf-8 -*-
"""
frag.py —— 碎片化的网里，哪些块长程存续

grow2 撞出来一件没预料到的事：
    把"已有关系更容易再长关系"这条偏好加进去（law-2），
    整张网从"一个巨块 391 占 78%"碎成"最大块只剩 60"。

也就是说：偏好生长不会让网更连成一片，反而会把它切成许多各自为政的小团。
大团内部先把自己填满，然后不再往外连；外面的散点没人管，就一直散着。

那么这些小块，是不是就是"可划的晶子"？
这一版就量这个：把块当对象，拉它们的谱系，看谁活多久。

python frag.py
"""
import json
import random
from collections import defaultdict, deque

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
        a, b = self.rng.choice(es)
        if self.law == 1:
            return a if self.rng.random() < 0.5 else b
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

    def step(self):
        if self.rng.random() < SPARK:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(TRIES)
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


def run(law):
    net = Net(seed=SEED, law=law)
    for _ in range(8000):
        net.step()

    comps = net.components()
    print(f"  预热后：{len(comps)} 块，尺寸前五 "
          f"{sorted((len(c) for c in comps), reverse=True)[:5]}")

    prev, nid = [], 0
    hist = defaultdict(list)

    FRAMES, EVERY = 400, 10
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
            hist[cid].append((f * EVERY, len(comp)))
        prev = [(c, cid) for cid, c in matched.items()]

    lifes = []
    for cid, h in hist.items():
        if len(h) < 2:
            continue
        lifes.append({"span": h[-1][0] - h[0][0] + EVERY,
                      "peak": max(s for _, s in h),
                      "end": h[-1][0] == (FRAMES - 1) * EVERY})

    print(f"  谱系 {nid} 个，其中存活到最后的 "
          f"{sum(1 for x in lifes if x['end'])} 个")
    if not lifes:
        return None
    spans = sorted(x["span"] for x in lifes)
    print(f"  寿命：中位 {spans[len(spans) // 2]}，均值 "
          f"{sum(spans) / len(spans):.0f}，最长 {spans[-1]}")

    bins = [(1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 10 ** 9)]
    print(f"  {'峰尺寸':>10}{'谱系':>6}{'寿命中位':>10}{'寿命均值':>10}{'最长':>8}")
    print("  " + "-" * 44)
    tab = []
    for lo, hi in bins:
        g = [x["span"] for x in lifes if lo <= x["peak"] <= hi]
        if not g:
            continue
        g.sort()
        tab.append({"lo": lo, "hi": hi, "n": len(g),
                    "median": g[len(g) // 2], "mean": sum(g) / len(g),
                    "max": max(g)})
        print(f"  {(f'{lo}-{hi}' if hi < 10 ** 9 else f'{lo}+'):>10}{len(g):>6}"
              f"{g[len(g) // 2]:>10}{sum(g) / len(g):>10.0f}{max(g):>8}")
    return {"lineages": nid, "alive_end": sum(1 for x in lifes if x["end"]),
            "span_median": spans[len(spans) // 2], "span_max": spans[-1],
            "tab": tab}


print("=" * 78)
print("law-0（均匀挑）")
print("=" * 78)
r0 = run(0)

print()
print("=" * 78)
print("law-2（偏好生长）")
print("=" * 78)
r2 = run(2)

print()
print("=" * 78)
print("两栏并排")
print("=" * 78)
print(f"""
  law-0：谱系 {r0['lineages']} 个，活到最后 {r0['alive_end']} 个，
         寿命中位 {r0['span_median']}，最长 {r0['span_max']}
  law-2：谱系 {r2['lineages']} 个，活到最后 {r2['alive_end']} 个，
         寿命中位 {r2['span_median']}，最长 {r2['span_max']}

  看两件事：
    · 谱系数量：碎片网应当多得多 —— 因为块多，块各自生灭。
    · 寿命 / 尺寸：如果大块的寿命明显长于小块，那"大小"还是个尺度；
      如果各尺寸差不多，那"块"只是噪声的临时拼凑。
""")

with open("frag_report.json", "w", encoding="utf-8") as fh:
    json.dump({"law0": r0, "law2": r2}, fh, ensure_ascii=False, indent=2)
print("报告：frag_report.json")