# -*- coding: utf-8 -*-
"""cone.py — 帧 = 注入点的因果锥，不是整张图。

一帧做的事
----------
外部在某处注入扰动（本版：给一个节点开一个新槽，κ+1）
→ 只重算"可能被它影响"的那些边
→ 影响沿优先级向下传，传完即止
→ 波前空 = 帧闭合

为什么锥有界
------------
一条边的判定只依赖它 1-环内更高优先的边（良基）。所以一次改动只能
向下游传播，而优先级是有限全序 ⇒ 传播必然耗尽 ⇒ 帧必然闭合。
终止性不需要阻尼，也不需要截断，是良基性本身给的。

本文件要回答
------------
1. 锥内重算 == 整图重算？ （逐字节）
2. 一帧的代价是 O(|E|) 还是 O(锥)？
3. 有多少次注入被结构完全吸收（什么判定都没改）？
"""

import heapq
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bench_criteria import k_min_deg
from possibility import PossibilityNetwork, hkey, priorities_by, snapshot


class Frame:
    """持有判定状态 A，可以只重算一个锥。"""

    def __init__(self, net: PossibilityNetwork, keyfn):
        self.net = net
        self.order, self.rank = priorities_by(net, keyfn)
        self.A = {e: 0 for e in self.order}
        self.kappa = [net.kappa] * net.n

        inc = {u: [] for u in range(net.n)}
        for e in self.order:          # order 已按 rank 升序
            u, v = e
            inc[u].append(e)
            inc[v].append(e)
        self.inc = inc

    # -- 判定 -------------------------------------------------
    def _higher(self, e):
        r = self.rank[e]
        u, v = e
        return [f for f in self.inc[u] if self.rank[f] < r] + \
               [f for f in self.inc[v] if self.rank[f] < r]

    def _lower(self, e):
        r = self.rank[e]
        u, v = e
        return [f for f in self.inc[u] if self.rank[f] > r] + \
               [f for f in self.inc[v] if self.rank[f] > r]

    def _decide(self, e):
        u, v = e
        r = self.rank[e]
        su = sum(self.A[f] for f in self.inc[u] if self.rank[f] < r)
        sv = sum(self.A[f] for f in self.inc[v] if self.rank[f] < r)
        return int(su < self.kappa[u] and sv < self.kappa[v])

    # -- 整图坍缩（基准）--------------------------------------
    def collapse_all(self):
        for e in self.order:
            self.A[e] = self._decide(e)
        return self.realized()

    def realized(self):
        return {e for e in self.order if self.A[e]}

    # -- 一帧：只走锥 -----------------------------------------
    def frame(self, seeds):
        """从 seeds 出发，按优先级向下传播，直到波前空。

        用堆而不是递归：每次取当前 dirty 里优先级最高的，
        保证弹出时它的上游判定已定 —— 这正是一条串行波前。
        """
        dirty = set(seeds)
        heap = [(self.rank[e], e) for e in dirty]
        heapq.heapify(heap)

        touched = 0
        changed = 0
        peak = len(dirty)

        while heap:
            _, e = heapq.heappop(heap)
            if e not in dirty:
                continue
            dirty.discard(e)
            touched += 1

            new = self._decide(e)
            if new != self.A[e]:
                self.A[e] = new
                changed += 1
                for f in self._lower(e):
                    if f not in dirty:
                        dirty.add(f)
                        heapq.heappush(heap, (self.rank[f], f))
            peak = max(peak, len(dirty))

        return {"touched": touched, "changed": changed, "peak_front": peak}


# ---------------------------------------------------------------- 实验

def random_potential(n, p, seed):
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def fresh_collapse(net, kappa_vec, keyfn):
    f = Frame(net, keyfn)
    f.kappa = list(kappa_vec)
    return f.collapse_all()


def experiment(n=40, p=0.12, kappa=2, seed=1):
    net = PossibilityNetwork(n, random_potential(n, p, seed), kappa=kappa)
    E = len(net.edges_all())

    f = Frame(net, k_min_deg)
    R0 = f.collapse_all()

    print("=" * 72)
    print(f"一帧 = 一个锥（n={n}, p={p}, κ={kappa}, 潜在边 {E}）")
    print("=" * 72)
    print(f"帧 0（整图）：现实化 {len(R0)} 条，快照 {snapshot(R0)}")
    print()

    # --- 单次注入：逐个节点开新槽
    touched, changed, peak, absorbed, mismatch = [], [], [], 0, 0
    for v in range(n):
        f.kappa[v] += 1
        seeds = list(f.inc[v])
        res = f.frame(seeds)
        touched.append(res["touched"])
        changed.append(res["changed"])
        peak.append(res["peak_front"])
        if res["changed"] == 0:
            absorbed += 1
        # 对拍：锥内结果 vs 整图重算
        full = fresh_collapse(net, f.kappa, k_min_deg)
        if f.realized() != full:
            mismatch += 1

    print(f"{n} 次注入（每节点各一次），逐次与整图重算对拍：")
    print(f"  不一致次数：{mismatch}   （必须为 0，否则锥算漏了）")
    print(f"  锥大小：min {min(touched)} / 中位 {statistics.median(touched):.0f} / max {max(touched)}"
          f"   占全图 {min(touched)/E:.1%} ~ {max(touched)/E:.1%}")
    print(f"  真正改变的判定：中位 {statistics.median(changed):.0f}，"
          f"最多 {max(changed)}")
    print(f"  波前峰值：中位 {statistics.median(peak):.0f}，最大 {max(peak)}")
    print(f"  被完全吸收的注入（什么判定都没改）：{absorbed}/{n} = {absorbed/n:.0%}")
    print()

    # --- 连续多帧：注入 12 次，看累积是否仍与整图一致
    f2 = Frame(net, k_min_deg)
    f2.collapse_all()
    rng = random.Random(2026)
    sites = [rng.randrange(n) for _ in range(12)]
    total_touched = 0
    for s in sites:
        f2.kappa[s] += 1
        total_touched += f2.frame(list(f2.inc[s]))["touched"]
    full2 = fresh_collapse(net, f2.kappa, k_min_deg)
    same = f2.realized() == full2
    print(f"连续 12 帧后与整图重算一致：{same}")
    print(f"  12 帧累计触碰 {total_touched} 条边；整图重算一次要碰 {E} 条")
    print(f"  平均每帧 {total_touched/12:.0f} 条 = 全图的 {total_touched/12/E:.1%}")
    print()
    return {
        "E": E,
        "mismatch": mismatch,
        "touched": touched,
        "changed": changed,
        "absorbed": absorbed,
        "multi_frame_same": same,
    }


def main():
    rows = []
    for s in (1, 2, 3):
        rows.append(experiment(seed=s))
        print()

    print("=" * 72)
    print("汇总：三张图")
    print("=" * 72)
    for r in rows:
        ok = "全一致" if r["mismatch"] == 0 else f"{r['mismatch']} 次不一致"
        print(f"  潜在 {r['E']:3d} 边 │ 锥 中位 {statistics.median(r['touched']):3.0f}"
              f" / 最大 {max(r['touched']):3d} │ 吸收率 {r['absorbed']/40:.0%}"
              f" │ 对拍 {ok}")


if __name__ == "__main__":
    main()