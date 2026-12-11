# -*- coding: utf-8 -*-
"""
frag2.py —— 把那条尺寸分界跑稳

frag.py 在 law-2 下看到一条很陡的分界：
    峰尺寸 2 → 寿命中位 310
    峰尺寸 3–4 → 1090
    峰尺寸 5–8 → 2400
    峰尺寸 9+ → 4000（全部活满窗口）

如果这条分界是真的，那它就是"增长阈值"最直接的样子：跨过去就不再死。
但单次读数不算数，这一版做三件事：

  1. 三个种子，窗口拉到 12000 步，看分界还在不在原位。
  2. 换判据：不用"峰尺寸"，用**出生尺寸**，算各尺寸在 t=2000/4000/8000/12000
     时的存活比例，画生存曲线。
  3. 反问：活下来的那些，是"同一批块一直在"（驻留），
     还是"不断有新的块跨过阈值、旧的死掉"（流动）？

第 3 点是关键：驻留和流动在统计上长得像，但意思是相反的。

python frag2.py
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
LAW = 2


class Net:
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0, law=LAW):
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


FRAMES, EVERY, WARM = 600, 20, 8000
CHECK = [2000, 4000, 8000, 12000]
SIZEBINS = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 6), (7, 9), (10, 14), (15, 999)]


def one(seed):
    net = Net(seed=seed)
    for _ in range(WARM):
        net.step()

    prev, nid = [], 0
    birth = {}      # cid -> 出生尺寸
    birth_t = {}
    alive_until = {}  # cid -> 最后出现帧序号
    first_seen = {}

    for f in range(FRAMES):
        for _ in range(EVERY):
            net.step()
        comps = net.components()
        tid = f * EVERY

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
                birth[cid] = len(comp)
                birth_t[cid] = tid
            matched[cid] = comp
            alive_until[cid] = tid
            first_seen.setdefault(cid, tid)
        prev = [(c, cid) for cid, c in matched.items()]

    # 存活比例：出生尺寸 bin × 观测时刻
    rows = []
    for lo, hi in SIZEBINS:
        ids = [c for c, s in birth.items() if lo <= s <= hi and birth_t[c] <= 0 + 12000]
        if not ids:
            continue
        r = {"lo": lo, "hi": hi, "n": len(ids)}
        for T in CHECK:
            # 只看在 T 之前就已经出生的，问它到 T 时还在不在
            pool = [c for c in ids if birth_t[c] + T <= (FRAMES - 1) * EVERY]
            if not pool:
                r[T] = None
                continue
            surv = sum(1 for c in pool if alive_until[c] >= birth_t[c] + T)
            r[T] = surv / len(pool)
        rows.append(r)
    total_lineages = nid
    return rows, total_lineages


print("=" * 78)
print("一、出生尺寸 → 存活比例（三个种子）")
print("=" * 78)
print("  读法：某一尺寸的块，出生之后 T 步还存在的比例。")

allrows = []
for seed in (SEED, SEED + 1, SEED + 2):
    rows, nl = one(seed)
    print(f"\n  seed={seed}（谱系 {nl} 个）")
    print(f"    {'尺寸':>8}{'样本':>6}" + "".join(f"{'t=' + str(T):>9}" for T in CHECK))
    for r in rows:
        lab = f"{r['lo']}-{r['hi']}" if r['hi'] < 999 else f"{r['lo']}+"
        line = f"    {lab:>8}{r['n']:>6}"
        for T in CHECK:
            line += f"{('-' if r[T] is None else f'{r[T]:.0%}'):>9}"
        print(line)
    allrows.append(rows)

# ============================================================ 二
print()
print("=" * 78)
print("二、驻留还是流动")
print("=" * 78)
print("""  如果活下来的永远是同一批块，那是驻留（一块占住不放）。
  如果不断有新块跨过阈值、老块退场，那是流动（阈值一直在被跨过）。
""")

net = Net(seed=SEED)
for _ in range(WARM):
    net.step()
prev, nid = [], 0
big_ids = set()
entry = []      # 每个时刻新跨过尺寸 5 的谱系数
exit_ = []
FIRST = {}
LAST = {}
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
        FIRST.setdefault(cid, f)
        LAST[cid] = f
    prev = [(c, cid) for cid, c in matched.items()]

long_lived = [c for c in FIRST if LAST[c] - FIRST[c] >= FRAMES - 2]
print(f"  谱系 {nid} 个；从头到尾都在的 {len(long_lived)} 个")
print(f"  中途出生又死掉的 {sum(1 for c in FIRST if LAST[c] - FIRST[c] < FRAMES - 2)} 个")
print(f"""
  ⇒ 如果"从头到尾都在"的占多数，那这个网里只有驻留，没有流动，
    也就没有"不断有新东西长到阈值"这回事。
""")

with open("frag2_report.json", "w", encoding="utf-8") as fh:
    json.dump({"rows": [[{str(k): v for k, v in r.items()} for r in rows] for rows in allrows],
               "long_lived": len(long_lived), "total": nid}, fh,
              ensure_ascii=False, indent=2)
print("报告：frag2_report.json")