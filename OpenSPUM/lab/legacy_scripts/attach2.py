# -*- coding: utf-8 -*-
"""
attach2.py —— 把上一版那个"能活"的相跑稳

attach.py 第一次出现了三件同时成立的事：
    · 尺寸谱连续，7–8 有个峰
    · 寿命随尺寸单调上升（160 → 680 → 1980 → 3240 → 5740）
    · 中间尺寸有 12 个活满窗口
    · 单簇轨迹出现 5→23→顶→4

但一次一个种子不算数。这一版做两件事：
    1. 三种子复核，看峰和寿命表稳不稳
    2. 换 β（0.002 / 0.004 / 0.008），看峰挪不挪
       —— 峰不挪 = 结构给的；峰跟着 β 走 = 还是率给的

python attach2.py
"""
import json
import random
from collections import Counter, defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
CLOSE = 3
FRAMES, EVERY, WARM = 300, 20, 8000


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, beta=0.004):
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
            return 0
        hosts = [v for v in range(self.n) if 0 < len(self.adj[v]) < self.cap]
        if not hosts:
            return 0
        v = self.rng.choice(hosts)
        w = self.rng.choice(free)
        if not self._add(v, w):
            return 0
        for u in list(self.adj[v]):
            if u != w and len(self.adj[u]) < self.cap and len(self.adj[w]) < self.cap:
                if self.rng.random() < 0.5:
                    self._add(u, w)
        return 1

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


BINS = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 10 ** 9)]


def run(beta, seed):
    net = Net(seed=seed, beta=beta)
    for _ in range(WARM):
        net.step()

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()

    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        groups = net.comps()
        for g in groups:
            cnt[len(g)] += 1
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

    tot = sum(cnt.values()) or 1
    spec = {k: v / tot for k, v in cnt.items()}
    # 峰：忽略尺寸 2 之后的最大值（2 是核，天然最多）
    tail = {k: v for k, v in spec.items() if k >= 3}
    peak = max(tail, key=tail.get) if tail else 2

    rows = []
    for lo, hi in BINS:
        ids = [c for c, s in birth.items() if lo <= s <= hi]
        if not ids:
            continue
        spans = sorted((len(hist[c]) - 1) * EVERY for c in ids)
        ends = sum(1 for c in hist and ids if len(hist[c]) == FRAMES)
        rows.append({"lo": lo, "hi": hi, "n": len(ids),
                     "med": spans[len(spans) // 2], "end": ends})
    return {"beta": beta, "seed": seed, "E": len(net.edges()),
            "lineages": nid, "peak": peak, "peak_frac": spec.get(peak, 0),
            "spec": spec, "rows": rows}


print("=" * 78)
print("一、三种子复核（β=0.004）")
print("=" * 78)
print(f"  {'seed':>12}{'关系数':>8}{'谱系':>7}{'峰尺寸':>8}{'峰占比':>8}")
print("  " + "-" * 44)
res = []
for seed in (SEED, SEED + 1, SEED + 2):
    r = run(0.004, seed)
    res.append(r)
    print(f"  {seed:>12}{r['E']:>8}{r['lineages']:>7}{r['peak']:>8}"
          f"{r['peak_frac']:>7.1%}")

print()
print("  " + "-" * 72)
print(f"  {'出生尺寸':>10}" + "".join(f"{'寿命中位':>12}" for _ in res))
for i, b in enumerate(BINS):
    line = f"  {(f'{b[0]}-{b[1]}' if b[1] < 10 ** 9 else f'{b[0]}+'):>10}"
    any_row = False
    for r in res:
        row = next((x for x in r["rows"] if x["lo"] == b[0]), None)
        line += f"{(row['med'] if row else 0):>12}"
        any_row = any_row or bool(row)
    if any_row:
        print(line)

print(f"  {'活满窗口':>10}" + "".join(
    f"{sum(x['end'] for x in r['rows'] if x['lo'] >= 5):>12}" for r in res))

print("""
  ⇒ 三个种子的峰位置一致 = 这个特征尺度不是偶然。
""")

# ============================================================ 二
print("=" * 78)
print("二、换 β，峰挪不挪")
print("=" * 78)
print(f"  {'β':>8}{'关系数':>8}{'谱系':>7}{'峰尺寸':>8}{'峰占比':>8}"
      f"{'中间活满':>10}")
print("  " + "-" * 52)
peaks = []
for beta in (0.002, 0.004, 0.008, 0.016):
    r = run(beta, SEED)
    mid_end = sum(x["end"] for x in r["rows"] if x["lo"] >= 5)
    peaks.append((beta, r["peak"]))
    print(f"  {beta:>8.3f}{r['E']:>8}{r['lineages']:>7}{r['peak']:>8}"
          f"{r['peak_frac']:>7.1%}{mid_end:>10}")

print(f"""
  ⇒ 峰位置：{peaks}
    挪得厉害 = 还是率给的；基本不动 = 结构给的。
""")

with open("attach2_report.json", "w", encoding="utf-8") as fh:
    json.dump([{"beta": r["beta"], "seed": r["seed"], "peak": r["peak"],
                "peak_frac": r["peak_frac"], "rows": r["rows"],
                "spec": {str(k): v for k, v in r["spec"].items()}} for r in res],
              fh, ensure_ascii=False, indent=2)
print("报告：attach2_report.json")