# -*- coding: utf-8 -*-
"""E20 可区分性：不用流形判据，改用量"能不能自己撑住"

E19 的结论：
  实测面数分布 {0:135,1:353,2:297,3:139,4:32,5:4}，最大面扇正是 5，
  与几何上限 5 完全一致 ⇒ "≥3 面边"不是矛盾，是三维面扇。
  "每条边最多 2 面"不是物理约束，是"这是一张曲面"的定义。

所以可区分性不能靠流形定（基底是体，不是面）。本题改问四件事：

  A 分量三档：net = E−(3V−6)。<0 柔性（靠自由距离）｜=0 恰好｜>0 过约束
  B k-core 分层：剥到第 k 层，剩下的 (V,E,net) 怎么变
     —— 内核靠自己撑住，外壳靠外界撑住，这一条能不能量出来
  C 点双连通块：哪些砖自己就 net≥0（自己定形），哪些靠别人
  D 面扇的共邻之间有没有额外的边（扇能不能被组合地"锁住"）
     —— 表里没有扇序（没有角度），所以"围住没围住"不能从表上读

不改表，不删边，只做读数。
"""

import json
from collections import Counter, defaultdict

from observe import components, triangles
from legacy_scripts.openspum_engine import SPUM

import sys
sys.setrecursionlimit(100000)


def edge_faces(g):
    inc = Counter()
    for t in triangles(g):
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            inc[(min(a, b), max(a, b))] += 1
    return inc


def common_neighbors(g, a, b):
    return g.adj[a] & g.adj[b]


def net_of(V, E):
    return E - (3 * V - 6) if V >= 3 else None


# ---------- A 分量三档 ----------
def part_a(g, all_e):
    comps = components(g)
    rows = []
    for c in comps:
        cs = set(c)
        es = [(a, b) for a in cs for b in g.adj[a] if a < b and b in cs]
        rows.append({"V": len(cs), "E": len(es), "net": net_of(len(cs), len(es))})
    flex = [r for r in rows if r["net"] is not None and r["net"] < 0]
    exact = [r for r in rows if r["net"] == 0]
    over = [r for r in rows if r["net"] is not None and r["net"] > 0]
    print(f"\n  [A] 分量 {len(rows)} 个")
    print(f"      柔性 net<0  {len(flex):>3} 个｜合计 {sum(r['net'] for r in flex):+d}"
          f"｜最大单块 {min((r['net'] for r in flex), default=0):+d}")
    print(f"      恰好 net=0  {len(exact):>3} 个｜{[(r['V'], r['E']) for r in exact]}")
    print(f"      过约束 net>0 {len(over):>3} 个｜合计 {sum(r['net'] for r in over):+d}"
          f"｜最大单块 {max((r['net'] for r in over), default=0):+d}")
    return {"n": len(rows), "flex": len(flex), "exact": len(exact),
            "over": len(over), "flex_net": sum(r["net"] for r in flex),
            "over_net": sum(r["net"] for r in over)}


# ---------- B k-core 分层 ----------
def kcore_layers(g):
    nodes = [v for v in range(g.n) if g.adj[v]]
    deg = {v: len(g.adj[v]) for v in nodes}
    core = {}
    order = sorted(nodes, key=lambda v: deg[v])
    cur = 0
    # 标准退化序
    import heapq
    heap = [(deg[v], v) for v in nodes]
    heapq.heapify(heap)
    removed = set()
    while heap:
        d, v = heapq.heappop(heap)
        if v in removed:
            continue
        removed.add(v)
        core[v] = d
        for w in g.adj[v]:
            if w in removed:
                continue
            nd = len([x for x in g.adj[w] if x not in removed])
            if nd < deg[w]:
                deg[w] = nd
                heapq.heappush(heap, (nd, w))
    maxk = max(core.values()) if core else 0
    layers = []
    for k in range(1, maxk + 1):
        vs = {v for v, c in core.items() if c >= k}
        es = [(a, b) for a in vs for b in g.adj[a] if a < b and b in vs]
        layers.append({"k": k, "V": len(vs), "E": len(es),
                       "net": net_of(len(vs), len(es))})
    return layers, core


# ---------- C 点双连通块 ----------
def biconnected(g, nodes):
    nodes = set(nodes)
    idx, low, out = {}, {}, []
    stack = []
    timer = [0]

    def dfs(root):
        idx[root] = low[root] = timer[0]
        timer[0] += 1
        for w in g.adj[root]:
            if w not in nodes:
                continue
            e = (min(root, w), max(root, w))
            if w not in idx:
                stack.append(e)
                dfs(w)
                low[root] = min(low[root], low[w])
                if low[w] >= idx[root]:
                    blk = []
                    while True:
                        x = stack.pop()
                        blk.append(x)
                        if x == e:
                            break
                    if blk:
                        out.append(blk)
            elif idx[w] < idx[root]:
                stack.append(e)
                low[root] = min(low[root], idx[w])

    for v in nodes:
        if v not in idx:
            dfs(v)
            if stack:
                out.append(stack[:])
                stack.clear()
    return out


def max_clique(g, nodes=None):
    """最大团。三维里球能两两相触的上限是 4（K4），K5 及以上装不进三维。"""
    nodes = list(nodes) if nodes is not None else [v for v in range(g.n) if g.adj[v]]
    best = [0]

    def bk(R, P):
        if not P:
            best[0] = max(best[0], len(R))
            return
        if len(R) + len(P) <= best[0]:
            return
        for v in list(P):
            bk(R | {v}, P & g.adj[v])
            P = P - {v}
            if len(R) + len(P) <= best[0]:
                return

    bk(set(), set(nodes))
    return best[0]


def part_c(g, comps):
    blocks = []
    for c in comps:
        for blk in biconnected(g, c):
            vs = {v for e in blk for v in e}
            blocks.append({"V": len(vs), "E": len(blk),
                           "net": net_of(len(vs), len(blk)), "edges": blk})
    goods = [b for b in blocks if b["net"] is not None and b["net"] >= 0]
    ex = [b for b in goods if b["net"] == 0]
    ov = [b for b in goods if b["net"] > 0]
    print(f"\n  [C] 点双连通块 {len(blocks)} 个")
    print(f"      net≥0：{len(goods)} 个｜覆盖节点 {sum(b['V'] for b in goods)}"
          f"｜最大一块 V={max((b['V'] for b in goods), default=0)}")
    print(f"        其中 恰好 net=0（自己定形定死）：{len(ex)} 个，覆盖 {sum(b['V'] for b in ex)} 节点")
    print(f"             过约束 net>0（装不进三维）：{len(ov)} 个，覆盖 {sum(b['V'] for b in ov)} 节点")
    hist = Counter(b["V"] for b in blocks)
    srt = dict(sorted(hist.items()))
    head = dict(list(srt.items())[:12])
    print(f"      块大小分布 {head}")
    for b in sorted(goods, key=lambda x: -x["V"])[:6]:
        print(f"        V={b['V']:<3} E={b['E']:<3} net={b['net']:+d}")
    return {"n": len(blocks), "good": len(goods),
            "good_V": sum(b["V"] for b in goods),
            "maxV": max((b["V"] for b in goods), default=0)}


# ---------- D 面扇共邻的组合锁 ----------
def part_d(g, inc, all_e):
    fans = [(e, k) for e, k in inc.items() if k >= 3]
    rows = []
    for (a, b), k in fans:
        C = common_neighbors(g, a, b)
        inside = sum(1 for x in C for y in C if x < y and y in g.adj[x])
        full = k * (k - 1) // 2
        rows.append({"k": k, "inside": inside, "full": full,
                     "complete": inside == full})
    print(f"\n  [D] 面扇（≥3 面边）{len(rows)} 条")
    by_k = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        by_k[r["k"]][0] += 1
        by_k[r["k"]][1] += r["inside"]
        by_k[r["k"]][2] += 1 if r["complete"] else 0
    print(f"      k  条数   共邻内部边合计   完全互邻的条数")
    for k in sorted(by_k):
        n, ins, comp = by_k[k]
        print(f"      {k}  {n:>4}   {ins:>10}          {comp:>4}")
    print(f"      完全互邻（共邻两两都认识）总 {sum(r['complete'] for r in rows)}/{len(rows)}")
    print(f"      ⇒ 表里没有扇序（没有角度）。一条边被 5 个面共用时，")
    print(f"        这 5 个共邻在表上只是都认识 a 和 b，谁挨着谁没有记录。")
    print(f"        所以轴有没有被围住，不能从表上读 —— 环要靠额外结构补。")
    return {"n": len(rows), "complete": sum(r["complete"] for r in rows),
            "by_k": {str(k): v[0] for k, v in by_k.items()}}


def run(mode):
    g = SPUM(n=500, seed=20261208, beta=0.004, mode=mode)
    for _ in range(7000):
        g.step()
    inc = edge_faces(g)
    all_e = g.edges()
    comps = components(g)
    print(f"\n{'=' * 70}\n  [{mode}] V={sum(1 for v in range(g.n) if g.adj[v])} "
          f"E={len(all_e)} 分量={len(comps)}\n{'=' * 70}")
    A = part_a(g, all_e)
    layers, core = kcore_layers(g)
    print(f"\n  [B] k-core 分层（剥到第 k 层，剩下的自己撑不撑得住）")
    print(f"      k    V     E    net=E−(3V−6)")
    for r in layers:
        flag = ""
        if r["net"] is not None:
            flag = "  ← 内核过约束（是体）" if r["net"] > 0 else (
                "  ← 恰好" if r["net"] == 0 else "  ← 还是柔性（靠自由距离）")
        print(f"      {r['k']:<2} {r['V']:>4} {r['E']:>5}   "
              f"{('' if r['net'] is None else format(r['net'], '+d')):>6}{flag}")
    C = part_c(g, comps)
    D = part_d(g, inc, all_e)
    mc = max_clique(g)
    print(f"\n  [E] 最大团 K{mc}（三维里球两两相触的上限是 K4）"
          f"{'｜合规' if mc <= 4 else f'｜K{mc} 装不进三维 = 硬矛盾'}")
    return {"mode": mode, "A": A, "B": layers, "C": C, "D": D,
            "max_clique": mc}


def main():
    print("=" * 78)
    print("E20 可区分性：不看是不是流形，看能不能自己撑住")
    print("=" * 78)
    rows = [run(m) for m in ("closure", "cut", "quantum")]
    json.dump(rows, open("e20_distinguish.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e20_distinguish.json 已写")


if __name__ == "__main__":
    main()