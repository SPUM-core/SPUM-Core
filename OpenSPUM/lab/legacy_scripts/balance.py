# -*- coding: utf-8 -*-
"""
balance.py —— 找那个卡住的比例

现在手上有两个极端：
    无阻断 + 无重组 → 巨块驻留（391，占 78%），中间空着
    有阻断 + 无重组 → 谱连续但全在流动（390 个谱系，活满窗口 0 个）
    有阻断 + 强重组 → 又是一个巨块（237）

重组管"变大"，阻断管"压制"。两者比例合适的话，可能出现
"长到某个尺寸推不动、但靠断裂回落"的中间态 —— 也就是你要的那个东西。

这一版就扫重组强度 p_rec，其余全不动，看有没有一个值让
（a）尺寸谱出现中间峰，（b）有中间尺寸的块活满窗口。

python balance.py
"""
import json
import random
from collections import Counter, defaultdict, deque

SEED = 20261208
N = 500
CAP = 6
TRIES = 4
SPARK = 0.05
BETA = 0.0030
FRAMES, EVERY, WARM = 200, 50, 4000


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, p_rec=0.0,
                 beta=BETA, block_on=True):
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
        for _ in range(times):
            es = self.edges()
            if len(es) < 2:
                return
            a, b = self.rng.choice(es)
            c, d = self.rng.choice(es)
            if len({a, b, c, d}) < 4:
                continue
            if self.rng.random() < 0.5:
                c, d = d, c
            if self._add(a, c) and self._add(b, d):
                self._del(a, b)
                self._del(c, d)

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
            if self.p_rec >= 1 or self.rng.random() < self.p_rec:
                self.recombine(1)
        self.break_edges()

    def comps(self):
        seen = [False] * self.n
        groups = []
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
            groups.append(frozenset(g))
        return groups


BINS = [(2, 2), (3, 4), (5, 7), (8, 12), (13, 20), (21, 40), (41, 10 ** 9)]


def run(p_rec, seed=SEED):
    net = Net(seed=seed, p_rec=p_rec)
    for _ in range(WARM):
        net.step()

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    size_cnt = Counter()

    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        groups = net.comps()
        for g in groups:
            size_cnt[len(g)] += 1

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

    tot = sum(size_cnt.values()) or 1
    spec = {k: size_cnt[k] / tot for k in size_cnt}

    rows = []
    for lo, hi in BINS:
        ids = [c for c, s in birth.items() if lo <= s <= hi]
        if not ids:
            continue
        spans = sorted((len(hist[c]) - 1) * EVERY for c in ids)
        ends = sum(1 for c in ids if len(hist[c]) == FRAMES)
        rows.append({"lo": lo, "hi": hi, "n": len(ids),
                     "med": spans[len(spans) // 2],
                     "max": max(spans), "end": ends})
    mid_alive = sum(r["end"] for r in rows if r["lo"] >= 5)
    mid_n = sum(r["n"] for r in rows if r["lo"] >= 5)
    peak = max(spec, key=spec.get) if spec else 0
    return {"p_rec": p_rec, "E": len(net.edges()), "lineages": nid,
            "peak_size": peak, "peak_frac": spec.get(peak, 0),
            "sizes_above_4": sum(v for k, v in spec.items() if k >= 5),
            "mid_n": mid_n, "mid_alive": mid_alive, "rows": rows,
            "spec": spec}


print("=" * 78)
print("扫重组强度（阻断加权固定为开）")
print("=" * 78)
print(f"  {'p_rec':>7}{'关系数':>8}{'谱系':>7}{'尺寸谱峰':>10}{'峰占比':>8}"
      f"{'>=5 占比':>10}{'中间块':>8}{'其中活满':>10}")
print("  " + "-" * 68)

out = []
for p_rec in (0.0, 0.02, 0.05, 0.10, 0.30, 1.00):
    r = run(p_rec)
    out.append(r)
    print(f"  {p_rec:>7}{r['E']:>8}{r['lineages']:>7}{r['peak_size']:>10}"
          f"{r['peak_frac']:>7.0%}{r['sizes_above_4']:>10.1%}"
          f"{r['mid_n']:>8}{r['mid_alive']:>10}")

print("""
  ⇒ 三列一起看：
    "尺寸谱峰"从 2 挪开 = 出现特征尺度；
    "其中活满" > 0 = 那个尺度上真的有人长程存续；
    两件同时成立，才叫"波动持存到阈值"。
""")

# ============================================================ 明细
print("=" * 78)
print("明细：中间尺寸的寿命")
print("=" * 78)
for r in out:
    mid = [x for x in r["rows"] if x["lo"] >= 5]
    if not mid:
        print(f"  p_rec={r['p_rec']:<5} 中间尺寸没有样本")
        continue
    s = "  ".join(f"{x['lo']}-{x['hi'] if x['hi'] < 999 else '+'} : n={x['n']} "
                  f"中位={x['med']} 最长={x['max']} 活满={x['end']}"
                  for x in mid)
    print(f"  p_rec={r['p_rec']:<5} {s}")

with open("balance_report.json", "w", encoding="utf-8") as fh:
    json.dump([{"p_rec": r["p_rec"], "E": r["E"], "lineages": r["lineages"],
                "peak_size": r["peak_size"], "peak_frac": r["peak_frac"],
                "mid_n": r["mid_n"], "mid_alive": r["mid_alive"],
                "rows": r["rows"],
                "spec": {str(k): v for k, v in r["spec"].items()}}
               for r in out], fh, ensure_ascii=False, indent=2)
print("报告：balance_report.json")