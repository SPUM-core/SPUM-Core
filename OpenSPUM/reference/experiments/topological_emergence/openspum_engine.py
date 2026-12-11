# -*- coding: utf-8 -*-
"""
openspum_engine.py —— OpenSPUM 内核 v0.1

到这里为止跑通的规则，收成一个唯一来源。四条，全是局部的：

    R1 单体附着   游离节点长到一个还有位子的成员身上，
                  并顺手连上该成员身边还有位子的邻居（概率 1/2）
    R2 三角闭合   a—b、b—c 存在时，a—c 可生成（只在簇内部加密，永不跨簇）
    R3 断裂       每条关系每步以 β 断开
    R4 见证       一条关系若没有共同邻居撑着，就是悬空的，自动剪掉
                  （只在 mode="witness" 时启用）

两种模式：
    mode="cap"       R1 的"位子"由容量 cap 给（cap 是输入，这是 v0.1 的妥协）
    mode="witness"   没有容量这个参数。R4 接管：关系必须被第三方见证才能存活，
                     所以树状、悬挂、孤立边都活不下来，只有参与三角形的才留存。

为什么试 witness：
    前面量出来"特征尺度"跟着 cap 走（约 1.25×cap），说明尺度是参数给的。
    witness 模式下 cap 不存在，如果尺度还是定得下来，那定它的就不是 cap。

用法：
    python openspum_engine.py --selftest
    python openspum_engine.py --mode witness --steps 8000 --seed 20261208
"""
import argparse
import random
from collections import deque


class SPUM:
    def __init__(self, n=500, seed=20261208, cap=6, beta=0.004,
                 mode="cap", close=3, init_edges=None, init="edges",
                 grace=0, rate=0.002, place="weakest", cut_rule="random"):
        self.n = n
        self.cap = cap if mode == "cap" else None
        self.beta = beta
        self.mode = mode
        self.close = close
        self.grace = grace          # 悬空关系可容忍多少步，0=立刻剪
        # 每步的生长尝试数 = rate * n。定成比例，不然"每步只长一次"会让密度
        # 随容器变大而变稀，那是调度假象，不是动力学。
        self.rate = rate
        self._acc = 0.0
        self.stats = {"cut": 0, "new": 0, "gone": 0, "fail": 0}
        self.place = place          # quantum 模式的落点规则
        self.cut_rule = cut_rule    # 断在哪里：random / densest / loosest
        self.rng = random.Random(seed)
        self.adj = [set() for _ in range(n)]
        self._age = {}
        if init == "triangles":
            # witness 模式必须从"已被见证"的初始态起步：
            # 随机散边在 R4 下第一步就被剪光，那是初始化artifact不是物理
            for _ in range(n // 3):
                a, b, c = self.rng.sample(range(n), 3)
                self._add(a, b)
                self._add(b, c)
                self._add(a, c)
        else:
            m = init_edges if init_edges is not None else n // 4
            for _ in range(m):
                a, b = self.rng.sample(range(n), 2)
                self._add(a, b)

    # ---------------- 基本操作 ----------------
    def _fits(self, a, b):
        if self.cap is None:
            return True
        return len(self.adj[a]) < self.cap and len(self.adj[b]) < self.cap

    def _add(self, a, b):
        if a == b or b in self.adj[a] or not self._fits(a, b):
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

    def free_nodes(self):
        return [v for v in range(self.n) if not self.adj[v]]

    def hosts(self):
        if self.cap is None:
            return [v for v in range(self.n) if self.adj[v]]
        return [v for v in range(self.n) if 0 < len(self.adj[v]) < self.cap]

    # ---------------- 四条规则 ----------------
    def attach(self, share=0.5):
        """R1 单体附着

        cap/witness: 先挂一条，再按 share 补邻居（可能悬空）
        closure   : 关系只在闭合时出生 —— 新节点必须同时连上两个人，
                    所以它进来就是三角形的一部分，不需要事后回收，
                    也没有容量这个输入。"""
        free = self.free_nodes()
        if not free:
            return 0
        if self.mode == "closure":
            hs = [v for v in range(self.n) if self.adj[v]]
            if not hs:
                return 0
            v = self.rng.choice(hs)
            u = self.rng.choice(tuple(self.adj[v]))
            w = self.rng.choice(free)
            made = 0
            if self._add(v, w):
                made += 1
            if self._add(u, w):
                made += 1
            for x in list(self.adj[v]):
                if x != u and self.rng.random() < share and self._add(x, w):
                    made += 1
            return made
        hs = self.hosts()
        if not hs:
            return 0
        v = self.rng.choice(hs)
        w = self.rng.choice(free)
        if not self._add(v, w):
            return 0
        made = 1
        for u in list(self.adj[v]):
            if u == w:
                continue
            if self.cap is not None and (len(self.adj[u]) >= self.cap
                                         or len(self.adj[w]) >= self.cap):
                continue
            if self.rng.random() < share and self._add(u, w):
                made += 1
        return made

    def close_triangles(self, tries=None):
        """R2 三角闭合"""
        for _ in range(self.close if tries is None else tries):
            v = self.rng.randrange(self.n)
            if self.cap is not None and len(self.adj[v]) >= self.cap:
                continue
            cand = set()
            for u in self.adj[v]:
                for w in self.adj[u]:
                    if w != v and w not in self.adj[v]:
                        if self.cap is None or len(self.adj[w]) < self.cap:
                            cand.add(w)
            if cand:
                self._add(v, self.rng.choice(tuple(cand)))

    def break_edges(self):
        """R3 断裂"""
        for a, b in self.edges():
            if self.rng.random() < self.beta:
                self._del(a, b)

    def prune_unsupported(self):
        """R4 见证：没有共同邻居的关系是悬空的。
        grace>0 时给一段宽限期：连着 grace 步没人见证才剪。
        宽限期是"关系需要时间被见证"的工程对应，不然一步之内既生又灭。"""
        removed = 0
        for _ in range(20):
            bad = [(a, b) for a, b in self.edges()
                   if not (self.adj[a] & self.adj[b])]
            if not bad:
                break
            for a, b in bad:
                key = (a, b) if a < b else (b, a)
                if self.grace > 0:
                    self._age[key] = self._age.get(key, 0) + 1
                    if self._age[key] <= self.grace:
                        continue
                if self._del(a, b):
                    removed += 1
                    self._age.pop(key, None)
            # 被见证过的清账
            for key in [k for k in self._age
                        if k[1] in self.adj[k[0]] and (self.adj[k[0]] & self.adj[k[1]])]:
                self._age.pop(key, None)
        return removed

    # ---------------- 截断驱动（mode="cut"） ----------------
    # 这里的本体跟前面几种不一样：边不是"生"出来的，是断裂留下的断口
    # 上被迫长出来的。唯一的驱动是截断，唯一的约束是"每条关系至少要被
    # 一个第三方见证"。没有 β，没有容量，没有附着。
    def cut_step(self, trace=None):
        es = self.edges()
        if not es:
            return
        a, b = es[self.rng.randrange(len(es))]
        self._del(a, b)
        self.stats["cut"] += 1
        before = set(self.components())
        self.repair_after_cut(trace)
        after = set(self.components())
        # 记录劈裂/合并：一次截断把几块变成几块
        if trace is not None:
            trace.append((len(before), len(after)))

    def repair_after_cut(self, trace=None):
        """断口上没有约束的边，必须就近再接一条，直到重新被见证。
        接不上的，就是真断了。"""
        for _ in range(10 * self.n):
            bad = [(x, y) for x, y in self.edges()
                   if not (self.adj[x] & self.adj[y])]
            if not bad:
                return
            x, y = bad[self.rng.randrange(len(bad))]
            piv = [w for w in self.adj[x] if w != y and w not in self.adj[y]]
            if piv:
                w = piv[self.rng.randrange(len(piv))]
                if self._add(y, w):
                    self.stats["new"] += 1
                    continue
            piv = [w for w in self.adj[y] if w != x and w not in self.adj[x]]
            if piv:
                w = piv[self.rng.randrange(len(piv))]
                if self._add(x, w):
                    self.stats["new"] += 1
                    continue
            if self._del(x, y):
                self.stats["gone"] += 1

    # ---------------- 位子守恒（mode="quantum"） ----------------
    # cut 模式失败的原因：补位只在断口同一块内完成，而"每边都有见证"的网
    # 里没有桥，剪不断，于是簇划分成了守恒量。这里把"位子"当成可转让的：
    # 截断释放一个位子，它在网里最松的地方被占用。于是 A 块少一条、B 块多
    # 一条，块的大小不再守恒，才可能有净湮灭。
    def _pivot(self, x, y):
        """给关系 (x,y) 找一个能接的第三方：把 y 连到 x 的某个邻居上，
        使 (x,y) 重新被见证。返回 (u, v, w) 表示能加边 (v,w)，否则 None。"""
        for u in self.adj[x]:
            if u != y and u not in self.adj[y]:
                return (u, y, u)
        for u in self.adj[y]:
            if u != x and u not in self.adj[x]:
                return (u, x, u)
        return None

    def quantum_step(self):
        es = self.edges()
        if not es:
            return
        if self.cut_rule == "densest":
            # 撑断：压最大的那条先断。压 = 两端的关系数之和
            a, b = max(es, key=lambda p: len(self.adj[p[0]]) + len(self.adj[p[1]]))
        elif self.cut_rule == "loosest":
            a, b = min(es, key=lambda p: len(self.adj[p[0]]) + len(self.adj[p[1]]))
        elif self.cut_rule == "press":
            # 抽 8 条，断其中压最大的那条：还是盯着最挤处，但不会一步锁死
            pool = [es[self.rng.randrange(len(es))] for _ in range(8)]
            a, b = max(pool, key=lambda p: len(self.adj[p[0]]) + len(self.adj[p[1]]))
        elif self.cut_rule in ("faces", "faces8"):
            def faces(p):
                return len(self.adj[p[0]] & self.adj[p[1]])
            if self.cut_rule == "faces":
                a, b = max(es, key=faces)
            else:
                pool = [es[self.rng.randrange(len(es))] for _ in range(8)]
                a, b = max(pool, key=faces)
        else:
            a, b = es[self.rng.randrange(len(es))]
        self._del(a, b)
        self.stats["cut"] += 1

        # 位子必须在有落点的地方被占用（否则就是漏边，不是物理）
        cands = []
        for x, y in self.edges():
            p = self._pivot(x, y)
            if p is not None:
                cands.append((len(self.adj[x] & self.adj[y]), x, y, p))
        if not cands:
            self.stats["fail"] += 1
            return
        if self.place == "weakest":
            lo = min(c[0] for c in cands)
            cands = [c for c in cands if c[0] == lo]
        elif self.place == "tightest":
            hi = max(c[0] for c in cands)
            cands = [c for c in cands if c[0] == hi]
        elif self.place == "local":
            # 断口处再生：新关系只挂在被断的两个端点附近，且优先落在
            # "两端还没有共同邻居"的地方——即新关系一开始就不属于任何三角。
            # 严格守恒：断一条，长一条，不引入任何参数。
            side = a if len(self.adj[a]) <= len(self.adj[b]) else b
            near, seen = [], {side}
            frontier = [side]
            for _ in range(2):
                nxt = []
                for x in frontier:
                    for y in self.adj[x]:
                        if y not in seen:
                            seen.add(y)
                            near.append(y)
                            nxt.append(y)
                frontier = nxt
            if near:
                free = [y for y in near if y not in self.adj[side]
                        and not (self.adj[side] & self.adj[y])]
                if not free:
                    free = [y for y in near if y not in self.adj[side]]
                if free:
                    if self._add(side, free[self.rng.randrange(len(free))]):
                        self.stats["new"] += 1
                        return
        _, x, y, (u, v, w) = cands[self.rng.randrange(len(cands))]
        if self.place == "alt" and self.stats["cut"] % 2 == 0:
            # 隔一步换一种：这一次不吃接缝，而是造一条接缝
            # （两端没有共同邻居 = 这条关系不属于任何三角 = 落在新位置上）
            for _ in range(30):
                p = self.rng.randrange(self.n)
                q = self.rng.randrange(self.n)
                if p == q or q in self.adj[p]:
                    continue
                if self.adj[p] & self.adj[q]:
                    continue
                if self._add(p, q):
                    self.stats["new"] += 1
                    return
            # 找不到无共邻的空位就退回吃
        if self._add(v, w):
            self.stats["new"] += 1
        else:
            self.stats["fail"] += 1

    # ---------------- 一步 ----------------
    def step(self):
        if self.mode == "cut":
            self.cut_step()
            return
        if self.mode == "quantum":
            self.quantum_step()
            return
        self._acc += self.rate * self.n
        while self._acc >= 1.0:
            self.attach()
            self.close_triangles()
            self._acc -= 1.0
        self.break_edges()
        if self.mode == "witness":
            self.prune_unsupported()

    # ---------------- 观测 ----------------
    def components(self):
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

    def inner_edges(self, S):
        return sum(1 for u in S for w in self.adj[u] if w in S and u < w)

    def occupancy(self, S):
        if not S or self.cap is None:
            return None
        return 2 * self.inner_edges(S) / (len(S) * self.cap)

    def kcore_parts(self, k):
        deg = {v: len(self.adj[v]) for v in range(self.n) if self.adj[v]}
        alive = set(deg)
        changed = True
        while changed:
            changed = False
            for v in [x for x in alive if deg[x] < k]:
                for w in self.adj[v]:
                    if w in alive:
                        deg[w] -= 1
                alive.discard(v)
                changed = True
        seen, parts = set(), []
        for s in alive:
            if s in seen:
                continue
            g, dq = set(), deque([s])
            seen.add(s)
            while dq:
                v = dq.popleft()
                g.add(v)
                for w in self.adj[v]:
                    if w in alive and w not in seen:
                        seen.add(w)
                        dq.append(w)
            parts.append(frozenset(g))
        return parts

    def invariants(self):
        over = [v for v in range(self.n)
                if self.cap is not None and len(self.adj[v]) > self.cap]
        asym = sum(1 for v in range(self.n) for w in self.adj[v]
                   if v not in self.adj[w])
        loops = sum(1 for v in range(self.n) if v in self.adj[v])
        unwit = 0
        if self.mode == "witness":
            unwit = sum(1 for a, b in self.edges() if not (self.adj[a] & self.adj[b]))
        return {"E": len(self.edges()), "over_cap": len(over),
                "asym": asym, "loops": loops, "unwitnessed": unwit}


# ============================================================ 自检
def selftest():
    print("=" * 74)
    print("OpenSPUM 内核 v0.1 自检")
    print("=" * 74)
    ok = True

    for mode in ("cap", "witness"):
        e = SPUM(seed=7, mode=mode)
        for _ in range(2000):
            e.step()
        inv = e.invariants()
        good = (inv["asym"] == 0 and inv["loops"] == 0
                and inv["over_cap"] == 0 and inv["unwitnessed"] == 0)
        ok &= good
        print(f"  mode={mode:<8} E={inv['E']:<5} 越界={inv['over_cap']} "
              f"不对称={inv['asym']} 自环={inv['loops']} "
              f"悬空={inv['unwitnessed']}  {'PASS' if good else 'FAIL'}")

    # 闭合不跨簇
    e = SPUM(seed=2, beta=0.0, mode="cap")
    e.adj = [set() for _ in range(e.n)]
    e._add(0, 1)
    for _ in range(50):
        e.close_triangles(4)
    still = any(g == frozenset({0, 1}) for g in e.components())
    print(f"  三角闭合不跨簇：孤立对仍是孤立的 {still} "
          f"{'PASS' if still else 'FAIL'}")
    ok &= still

    # witness 模式下孤立对必被剪
    e = SPUM(seed=3, beta=0.0, mode="witness")
    e.adj = [set() for _ in range(e.n)]
    e._add(0, 1)
    e.prune_unsupported()
    print(f"  witness 剪悬空：孤立对被剪掉 {not e.adj[0]} "
          f"{'PASS' if not e.adj[0] else 'FAIL'}")
    ok &= not e.adj[0]

    # 三角形在 witness 下留存
    e = SPUM(seed=4, beta=0.0, mode="witness")
    e.adj = [set() for _ in range(e.n)]
    e._add(0, 1); e._add(1, 2); e._add(0, 2)
    before = len(e.edges())
    e.prune_unsupported()
    print(f"  witness 留三角：3 条边 {before} → {len(e.edges())} "
          f"{'PASS' if len(e.edges()) == 3 else 'FAIL'}")
    ok &= len(e.edges()) == 3

    print(f"\n  总判：{'全部通过' if ok else '有失败项'}")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mode", default="cap",
                    choices=["cap", "witness", "closure", "cut"])
    ap.add_argument("--steps", type=int, default=8000)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--cap", type=int, default=6)
    ap.add_argument("--beta", type=float, default=0.004)
    ap.add_argument("--init", default="edges", choices=["edges", "triangles"])
    ap.add_argument("--grace", type=int, default=0)
    a = ap.parse_args()

    if a.selftest:
        raise SystemExit(0 if selftest() else 1)

    e = SPUM(seed=a.seed, cap=a.cap, beta=a.beta, mode=a.mode,
             init=a.init, grace=a.grace)
    for _ in range(a.steps):
        e.step()
    parts = sorted(e.components(), key=len, reverse=True)
    inv = e.invariants()
    print(f"mode={a.mode} seed={a.seed} steps={a.steps} β={a.beta}")
    print(f"  关系 {inv['E']}，平均度 {2 * inv['E'] / e.n:.2f}，"
          f"块数 {len(parts)}，最大块 {len(parts[0]) if parts else 0}")
    print(f"  尺寸前八：{[len(p) for p in parts[:8]]}")