# -*- coding: utf-8 -*-
"""E18 拒绝式：先让基底成为曲面

E17 的结论：closure 49 个分量里 46 个不是曲面（32 非流形、9 无面、5 裸边）。
开口要成为数据类型，前提是图先是曲面。所以先把"一条边最多 2 个面"变成硬约束。

做法（拒绝式，不改规则语义）：
  重写 _add：加边 (a,b) 会产生三角 (a,b,c)，c 是 a、b 的公共邻居。
  每条这样的三角会给 (a,b)、(a,c)、(b,c) 各加 1 个面。
  只要其中任何一条边已经吃了 2 个面，这次加边就拒绝。
  —— 于是"3 面边"在构造上不可能出现，不是事后清理。

被拒一次就返回 False，和容量 _fits 的失败是同一路，attach 自然跳过。

同时保留一个未加护栏的对照臂（同种子），量三件事：
  A 拒绝率：护栏有多紧（拒绝次数 / 尝试次数）
  B 曲面化：非流形分量、裸边分量是否清零
  C 代价：E、平均度、闭合数、账总和变成什么

判读纪律：护栏把非流形清零，但若 E 塌到近零，说明这条约束与现有规则冲突过大，
不能算"成功"，只能算"识别出冲突"。
"""

import json
from collections import Counter

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM
from e17_openings import audit_component


class Guarded(SPUM):
    """边最多 2 面。其余行为与父类一致。"""

    def __init__(self, *a, **k):
        # 父类构造里就会调 _add，计数器必须先就位
        self.inc = Counter()
        self.T = set()
        self.refused = 0
        self.tried = 0
        self.ref_multi = 0
        self.ref_face = 0
        super().__init__(*a, **k)
        self._rebuild()

    def _rebuild(self):
        self.inc.clear()
        self.T.clear()
        for v in range(self.n):
            nb = sorted(self.adj[v])
            for i in range(len(nb)):
                for j in range(i + 1, len(nb)):
                    a, b = nb[i], nb[j]
                    if b in self.adj[a]:
                        t = (v, a, b) if v < a else ((a, b, v) if a < b else (b, v, a))
                        t = tuple(sorted((v, a, b)))
                        if t not in self.T:
                            self.T.add(t)
                            e = [(t[0], t[1]), (t[0], t[2]), (t[1], t[2])]
                            for x, y in e:
                                self.inc[(min(x, y), max(x, y))] += 1

    def _add(self, a, b):
        if a == b or b in self.adj[a]:
            return False
        if not self._fits(a, b):
            return False
        self.tried += 1
        common = self.adj[a] & self.adj[b]
        # 公共邻居 ≥3 时，加边会一次造出 3 个以上三角，全都含 (a,b) 自己
        if len(common) > 2:
            self.refused += 1
            self.ref_multi += 1
            return False
        for c in common:
            if (self.inc[(min(a, c), max(a, c))] >= 2
                    or self.inc[(min(b, c), max(b, c))] >= 2):
                self.refused += 1
                self.ref_face += 1
                return False
        self.adj[a].add(b)
        self.adj[b].add(a)
        for c in common:
            t = tuple(sorted((a, b, c)))
            if t in self.T:
                continue
            self.T.add(t)
            for x, y in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])):
                self.inc[(x, y)] += 1
        return True

    def _del(self, a, b):
        if b not in self.adj[a]:
            return False
        for c in self.adj[a] & self.adj[b]:
            t = tuple(sorted((a, b, c)))
            if t in self.T:
                self.T.discard(t)
                for x, y in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])):
                    self.inc[(x, y)] -= 1
                    if self.inc[(x, y)] <= 0:
                        del self.inc[(x, y)]
        self.adj[a].discard(b)
        self.adj[b].discard(a)
        return True


def measure(g, mode, tag):
    tris = triangles(g)
    inc = Counter()
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    E = sum(len(g.adj[v]) for v in range(g.n)) // 2
    over3 = sum(1 for k in inc.values() if k >= 3)
    bare = sum(1 for v in range(g.n) for u in g.adj[v]
               if v < u and inc.get((v, u), 0) == 0)
    kinds = Counter()
    bills = []
    surface = 0
    closed = 0
    for c in components(g):
        cs = set(c)
        ct = [t for t in tris if all(x in cs for x in t)]
        r = audit_component(g, c, ct)
        kinds[r["kind"].split("｜")[0]] += 1
        if r["kind"] == "闭合":
            closed += 1
        if r["bill"] is not None:
            surface += 1
            bills.append(r["bill"])
    row = {"mode": mode, "tag": tag, "V": g.n, "E": E, "F": len(tris),
           "Z": round(2 * E / g.n, 2), "over3": over3, "bare": bare,
           "comps": len(components(g)), "surface": surface,
           "closed": closed, "bill_sum": sum(bills) if bills else 0,
           "kinds": dict(kinds)}
    if isinstance(g, Guarded):
        row["tried"] = g.tried
        row["refused"] = g.refused
        row["ref_multi"] = g.ref_multi
        row["ref_face"] = g.ref_face
        row["refuse_rate"] = round(g.refused / g.tried, 4) if g.tried else None
    return row


def run(cls, mode, steps=7000):
    g = cls(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(steps):
        g.step()
    return measure(g, mode, "护栏" if cls is Guarded else "对照")


def prune_bare(g):
    """删掉 0 面边。裸边不在任何三角里，删它不减少任何三角，所以一遍即可，不会级联。"""
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    bare = [(a, b) for a in range(g.n) for b in g.adj[a]
            if a < b and inc.get((a, b), 0) == 0]
    for a, b in bare:
        g._del(a, b)
    return len(bare)


def main():
    print("=" * 78)
    print("E18 拒绝式护栏：一条边最多 2 个面")
    print("=" * 78)
    rows = []
    for mode in ("closure", "cut", "quantum"):
        print(f"\n  [{mode}]")
        base = run(SPUM, mode)
        guar = run(Guarded, mode)
        for r in (base, guar):
            rows.append(r)
            extra = ""
            if "refuse_rate" in r and r["refuse_rate"] is not None:
                extra = (f"｜拒绝 {r['refused']}/{r['tried']}"
                         f" = {r['refuse_rate']:.1%}"
                         f"（多邻 {r['ref_multi']}｜满面 {r['ref_face']}）")
            print(f"    {r['tag']}：E={r['E']:<4} F={r['F']:<4} Z={r['Z']:<5} "
                  f"3面边={r['over3']:<3} 裸边={r['bare']:<3} "
                  f"分量={r['comps']:<3} 曲面={r['surface']:<3} "
                  f"闭合={r['closed']} 账={r['bill_sum']:+d}{extra}")
        print(f"      对照判定分布 {base['kinds']}")
        print(f"      护栏判定分布 {guar['kinds']}")
        # 第三臂：护栏 + 删裸边
        g = Guarded(n=500, seed=20261208, beta=0.004, mode=mode)
        for _ in range(7000):
            g.step()
        cut_ = prune_bare(g)
        pru = measure(g, mode, "护栏+删裸边")
        pru["pruned"] = cut_
        rows.append(pru)
        print(f"    护栏+删裸边：删掉 {cut_} 条裸边 → E={pru['E']:<4} F={pru['F']:<4} "
              f"3面边={pru['over3']} 裸边={pru['bare']} 分量={pru['comps']} "
              f"曲面={pru['surface']} 闭合={pru['closed']} 账={pru['bill_sum']:+d}")
        print(f"      判定分布 {pru['kinds']}")
    json.dump(rows, open("e18_guard.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e18_guard.json 已写")


if __name__ == "__main__":
    main()