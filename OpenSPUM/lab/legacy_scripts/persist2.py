# -*- coding: utf-8 -*-
"""
persist2.py —— 换一种划法：不看连通块，看"内部关系占比"

上一版（persist.py）的结论是硬的：连通分量只有两种命 —— 点火成一片巨块，
或者整网熄灭。没有"长大了停在某个尺度"的那一档。所以拿"连通块"当晶子划不出来。

这一版换一个划法，仍然是纯关系、仍然不预设结构：

    对任意一个节点 v，取它的闭邻域 S = {v} ∪ N(v)。
    定义这团关系的"内部占比"
        c(v) = 内部关系数 / 从 S 出发能碰到的关系数
    也就是：这团东西有多"只跟自己玩"。
    c 接近 1 = 划出来的这团几乎不往外连；c 低 = 它只是背景的一部分。

于是"晶子"变成一个可测的东西：
    能不能在网里找到一个 v，使得 c(v) 长程保持在某个水平，
    并且它的尺度（|S| 或内部关系数）长到某个值附近就上下波动、不钉死。

注意：c(v) 不是网络自带的量，是**我们选的一个划法**。换划法，晶子就换一批 ——
这正是你说的"认知去划定"。所以下面每一节都会把划法写在读数前面。

python persist2.py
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
    def __init__(self, n=N, cap=CAP, seed=SEED, init_deg=3.0):
        self.n = n
        self.cap = cap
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
        out = []
        for a in range(self.n):
            for b in self.adj[a]:
                if a < b:
                    out.append((a, b))
        return out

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
            if not cand:
                continue
            self._add(v, self.rng.choice(tuple(cand)))

    def break_edges(self, beta):
        for a, b in self.edges():
            if self.rng.random() < beta:
                self._del(a, b)

    def step(self, tries=TRIES, beta=BETA, spark=SPARK):
        if self.rng.random() < spark:
            a, b = self.rng.sample(range(self.n), 2)
            self._add(a, b)
        self.grow(tries)
        self.break_edges(beta)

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

    # ---------- 这一轮的核心：以 v 为中心的划法 ----------
    def cohesion(self, v):
        """S = {v} ∪ N(v)。返回 (|S|, 内部关系数, 内部占比 c)"""
        S = set(self.adj[v]) | {v}
        inner = 0
        cut = 0
        for u in S:
            for w in self.adj[u]:
                if w in S:
                    if u < w:
                        inner += 1
                elif u < w or True:
                    cut += 1
        # inner 是 S 内部边数；cut 是 S→外 的边数（有向计数，除以 2 即为无向）
        total = inner + cut / 2.0
        c = inner / total if total > 0 else 0.0
        return len(S), inner, c


print("=" * 78)
print("〇、先确认这条网处在「活」的那一档")
print("=" * 78)
net = Net(seed=SEED)
for _ in range(8000):
    net.step()
E0 = len(net.edges())
for _ in range(3000):
    net.step()
E1 = len(net.edges())
print(f"  β={BETA} 下：t=8000 时 {E0} 条关系，t=11000 时 {E1} 条关系"
      f"（平均度 {2 * E1 / N:.2f}）")
print()

# ============================================================ 一
print("=" * 78)
print("一、划法一：闭邻域的内部占比 c(v)，全体长相")
print("=" * 78)
print("""  划法：晶子 = v 的闭邻域 S={v}∪N(v)。判它"有多独立"用 c=内部边/(内部+外连)。
""")

cs = []
sizes = []
for v in range(N):
    s, inner, c = net.cohesion(v)
    cs.append(c)
    sizes.append(s)
cs.sort()
sizes.sort()
print(f"  c(v)：最小 {cs[0]:.3f}，25% {cs[N // 4]:.3f}，中位 {cs[N // 2]:.3f}，"
      f"75% {cs[3 * N // 4]:.3f}，最大 {cs[-1]:.3f}")
print(f"  |S|：最小 {sizes[0]}，中位 {sizes[N // 2]}，最大 {sizes[-1]}")

top = sorted(range(N), key=lambda v: -net.cohesion(v)[2])[:8]
print(f"\n  c 最高的 8 个节点：")
print(f"    {'id':>6}{'|S|':>6}{'内部边':>8}{'c':>8}{'度':>6}")
for v in top:
    s, inner, c = net.cohesion(v)
    print(f"    {v:>6}{s:>6}{inner:>8}{c:>8.3f}{len(net.adj[v]):>6}")

print(f"""
  ⇒ 若 c 普遍偏高且彼此接近，说明整张网是同质的，划不出谁；
    若 c 有明显的几个尖，说明网上已经有"只跟自己玩"的团 —— 那才是可划的对象。
""")

# ============================================================ 二
print("=" * 78)
print("二、跟踪：c 最高的那批节点，能不能长程保持高位")
print("=" * 78)
print("""  跟踪 1000 帧（每 20 步一帧），看每个节点的 c 与 |S| 的轨迹。
""")

WARM = 8000
net = Net(seed=SEED)
for _ in range(WARM):
    net.step()

FRAMES, EVERY = 1000, 20
trace_c = defaultdict(list)
trace_s = defaultdict(list)
smax = []
for f in range(FRAMES):
    for _ in range(EVERY):
        net.step()
    for v in range(N):
        s, inner, c = net.cohesion(v)
        trace_c[v].append(c)
        trace_s[v].append(s)
    smax.append(max((len(x) for x in net.components()), default=0))

# 每个节点的 c 均值 / 标准差 / 有多少帧 c>=0.8
stat = []
for v in range(N):
    arr = trace_c[v]
    m = sum(arr) / len(arr)
    sd = (sum((x - m) ** 2 for x in arr) / len(arr)) ** 0.5
    frac_hi = sum(1 for x in arr if x >= 0.8) / len(arr)
    stat.append({"v": v, "cm": m, "csd": sd, "hi": frac_hi,
                 "smean": sum(trace_s[v]) / len(trace_s[v])})

stat.sort(key=lambda x: -x["cm"])
print(f"  {'id':>6}{'c均值':>9}{'c标准差':>9}{'c≥0.8帧占比':>13}{'|S|均值':>9}")
print("  " + "-" * 46)
for r in stat[:10]:
    print(f"  {r['v']:>6}{r['cm']:>9.3f}{r['csd']:>9.3f}"
          f"{r['hi']:>12.0%}{r['smean']:>9.1f}")
print("  ...")
for r in stat[-3:]:
    print(f"  {r['v']:>6}{r['cm']:>9.3f}{r['csd']:>9.3f}"
          f"{r['hi']:>12.0%}{r['smean']:>9.1f}")

allcm = [r["cm"] for r in stat]
print(f"\n  全体 c 均值：中位 {sorted(allcm)[N // 2]:.3f}，"
      f"最高 {max(allcm):.3f}，最低 {min(allcm):.3f}")

# 长程保持：连续 c>=0.8 的最长帧数
def longest_run(arr, thr=0.8):
    best = cur = 0
    for x in arr:
        cur = cur + 1 if x >= thr else 0
        best = max(best, cur)
    return best

runs = [(v, longest_run(trace_c[v])) for v in range(N)]
runs.sort(key=lambda x: -x[1])
print(f"  连续 c≥0.8 的最长帧数：前 5 {runs[:5]}，中位 {sorted(r[1] for r in runs)[N // 2]}")
print(f"""
  ⇒ 这是"长程存续"能不能落地的关键读数：
    如果最长的那几个也就几十帧，和普通节点差不多，那就没有"谁"存在，
    只有一个一直在抖动的背景。
""")

# ============================================================ 三
print("=" * 78)
print("三、尺寸有没有「阈值」：|S| 长到多少就上不去了")
print("=" * 78)
allsizes = []
for v in range(N):
    allsizes.extend(trace_s[v])
from collections import Counter
cnt = Counter(allsizes)
tot = sum(cnt.values())
print(f"  {'|S|':>6}{'出现次数':>10}{'占比':>8}")
print("  " + "-" * 26)
for k in sorted(cnt):
    print(f"  {k:>6}{cnt[k]:>10}{cnt[k] / tot:>7.1%}")

print(f"""
  ⇒ 看尾巴在哪个尺寸断掉。断掉的那个尺寸，就是"到达增长阈值"最直接的样子。
""")

# ============================================================ 四
print("=" * 78)
print("四、它到底会不会「停在阈值上」")
print("=" * 78)
best = stat[0]
seq = trace_s[best["v"]]
step = max(1, len(seq) // 20)
print(f"  c 最高的节点 {best['v']}（c 均值 {best['cm']:.3f}）的 |S| 序列：")
print(f"    {seq[::step][:20]}")
print(f"    首 {seq[0]} → 峰 {max(seq)} → 末 {seq[-1]}，"
      f"标准差 {(sum((x - sum(seq) / len(seq)) ** 2 for x in seq) / len(seq)) ** 0.5:.2f}")

seqc = trace_c[best["v"]]
print(f"\n  同一节点的 c 序列：")
print(f"    {[round(x, 2) for x in seqc[::step][:20]]}")

big = smax
print(f"\n  同期最大连通块尺寸：最早 50 帧均值 "
      f"{sum(big[:50]) / 50:.0f}，最后 50 帧均值 {sum(big[-50:]) / 50:.0f}，"
      f"区间 [{min(big)}, {max(big)}]")

print(f"""
  ⇒ 判断标准很简单：
    · |S| 上下抖但没有趋势 = 波动持存 ✔
    · |S| 一路涨到某个值钉住 = 驻留在阈值 ✘
    · |S| 一路涨到顶又掉回去 = 长大然后回落，也就是你说的那种
""")

# ============================================================ 收
print("=" * 78)
print("这一版和上一版的差别")
print("=" * 78)
print("""
  上一版：晶子 = 连通分量，靠寿命划。
    结果：只有"点火成片"和"整网熄灭"两档，中间没有东西。划法失败。

  这一版：晶子 = 一个节点周围的关系团，靠"内部占比 c"划。
    c 不是网络自带的属性，是"我们决定用内部/外部比来看它"。
    这是第一次把"认知划定"写进代码：换 c 的阈值，晶子的名单就换。

  还没做到的：
    · c 仍然是用度数算的，本质上还是局部密度。它测的是"独立"，不是"持存"。
    · 没有任何"生长"过程 —— 团不会自己长大，只会跟着关系随机变。
      所以"到达增长阈值"这件事，很可能在这里根本不会出现。
""")

rep = {
    "beta": BETA, "E_warm": E0, "E_after": E1,
    "c_stats": {"min": cs[0], "median": cs[N // 2], "max": cs[-1]},
    "size_stats": {"min": sizes[0], "median": sizes[N // 2], "max": sizes[-1]},
    "top_nodes": [{"v": r["v"], "cm": r["cm"], "csd": r["csd"],
                   "hi": r["hi"], "smean": r["smean"]} for r in stat[:10]],
    "longest_high_run": runs[:10],
    "size_hist": {int(k): int(v) for k, v in sorted(cnt.items())},
    "smax_range": [min(big), max(big)],
}
with open("persist2_report.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)
print("报告：persist2_report.json")