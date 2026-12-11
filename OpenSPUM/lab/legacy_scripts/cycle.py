# -*- coding: utf-8 -*-
"""cycle.py — 帧间扰动：遮断一条关系，看网络怎么绕道。

为什么改扰动方式
----------------
上一版"注入 = 开一个新槽"太弱：槽开了也没东西可连，中位只改 1 个判定，
一半的注入什么都没发生。原因不是实现，是容量只减不增 —— 满了就是满了。

本版把扰动改成：**暂时遮断一条已现实化的关系**，本帧内它不可用。
于是两个端点各空出一格，被阻断的可能性有机会接上，而接上的边又可能
挤掉别处 —— 这才是"扰动在网里走"。

遮断只在这一帧有效（帧结束后解除），但绕道的结果留着。
所以一次扰动可以造成永久的结构改变，而扰动本身是瞬时的。
"""

import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from bench_criteria import k_min_deg
from cone import Frame
from possibility import PossibilityNetwork, snapshot


class Universe:
    def __init__(self, net: PossibilityNetwork, keyfn=k_min_deg):
        self.net = net
        self.f = Frame(net, keyfn)
        self.f.collapse_all()
        self.lock = set()      # 本帧被遮断的边

    # -- 判定（含遮断）--------------------------------------
    def _decide(self, e):
        if e in self.lock:
            return 0
        return self.f._decide(e)

    def _propagate(self, seeds):
        import heapq
        dirty = set(seeds)
        heap = [(self.f.rank[e], e) for e in dirty]
        heapq.heapify(heap)
        touched = changed = 0
        while heap:
            _, e = heapq.heappop(heap)
            if e not in dirty:
                continue
            dirty.discard(e)
            touched += 1
            new = self._decide(e)
            if new != self.f.A[e]:
                self.f.A[e] = new
                changed += 1
                for f in self.f._lower(e):
                    if f not in dirty:
                        dirty.add(f)
                        heapq.heappush(heap, (self.f.rank[f], f))
        return touched, changed

    # -- 一帧 -------------------------------------------------
    def step(self, v):
        """在 v 处遮断它最弱的一条关系，然后让网自己绕。"""
        cand = [e for e in self.f.inc[v] if self.f.A[e] and e not in self.lock]
        if not cand:
            return {"changed": 0, "touched": 0, "masked": None, "restored": False}
        e = max(cand, key=lambda x: self.f.rank[x])   # 最弱 = 优先级最低
        self.f.A[e] = 0
        self.lock.add(e)

        seeds = self.f.inc[e[0]] + self.f.inc[e[1]]
        touched, changed = self._propagate(seeds)

        # 解除遮断，让它重新参与竞争：
        # 若两个端点已被绕道填满，它就永久出局（扰动被结构吸收）；
        # 若还有空位，它就复原（扰动被吸收但没留下痕迹）。
        self.lock.discard(e)
        t2, c2 = self._propagate([e])
        restored = self.f.A[e] == 1
        return {"changed": changed + c2, "touched": touched + t2,
                "masked": e, "restored": restored}

    def edges(self):
        return {e for e in self.f.order if self.f.A[e]}

    def state_hash(self):
        return snapshot(self.edges())


def random_potential(n, p, seed=1):
    rng = random.Random(seed)
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


# ---------------------------------------------------------------- 实验

def dynamics(n=40, p=0.12, kappa=2, steps=2000, seed=1):
    net = PossibilityNetwork(n, random_potential(n, p, seed), kappa=kappa)
    U = Universe(net)
    E0 = len(U.edges())

    rng = random.Random(2026)
    changed, restored_cnt, noop = [], 0, 0
    sizes = [E0]
    seen = {}

    for t in range(steps):
        v = rng.randrange(n)
        r = U.step(v)
        changed.append(r["changed"])
        if r["masked"] is None:
            noop += 1
        elif r["restored"]:
            restored_cnt += 1
        sizes.append(len(U.edges()))
        h = U.state_hash()
        if h in seen:
            period = t - seen[h]
            break
        seen[h] = t

    print("=" * 70)
    print(f"帧间扰动（n={n}, p={p}, κ={kappa}, {steps} 步）")
    print("=" * 70)
    print(f"  初始边数 {E0} → 结束 {sizes[-1]}（区间 {min(sizes)}~{max(sizes)}）")
    print(f"  每步改变判定：中位 {statistics.median(changed):.0f}，"
          f"均值 {statistics.mean(changed):.1f}，最大 {max(changed)}")
    print(f"  改变为 0 的步数：{sum(1 for c in changed if c == 0)}/{len(changed)}"
          f" = {sum(1 for c in changed if c == 0)/len(changed):.0%}")
    print(f"  遮断后自动复原（扰动被吸收）：{restored_cnt}/{len(changed)}"
          f" = {restored_cnt/max(1,len(changed)):.0%}")
    if len(seen) < steps:
        print(f"  状态出现重复：周期 {period} 步（在 t={seen[h]} 与 t={len(changed)-1} 之间）")
    else:
        print(f"  {steps} 步内未出现重复状态（无短周期）")
    print()
    return {"changed": changed, "sizes": sizes, "period": None if len(seen) >= steps else period}


def commute(n=24, p=0.2, kappa=2, seed=3):
    """两个扰动交换顺序，结果一样吗？"""
    net = PossibilityNetwork(n, random_potential(n, p, seed), kappa=kappa)
    U0 = Universe(net)
    base = U0.state_hash()

    bad = 0
    total = 0
    for v in range(n):
        for u in range(v + 1, n):
            A = Universe(net)
            A.step(v)
            A.step(u)
            B = Universe(net)
            B.step(u)
            B.step(v)
            total += 1
            if A.state_hash() != B.state_hash():
                bad += 1
    print("=" * 70)
    print(f"两扰动交换性（n={n}, {total} 对）")
    print("=" * 70)
    print(f"  顺序相关：{bad}/{total} = {bad/total:.0%}")
    print("  0% 表示帧间扰动也可交换 —— 多帧叠加与调度无关。")
    print("  不为 0 表示帧间没有合流性，多帧历史必须被记住。")
    print()
    return bad, total


if __name__ == "__main__":
    for s in (1, 2, 3):
        dynamics(seed=s)
    commute()