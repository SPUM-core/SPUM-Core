# -*- coding: utf-8 -*-
"""
piece_run.py —— 截断切下一块，那块接到别处

前几种都冻住或凝聚，卡在同一个地方：没有入口，总约束守恒，动力学会热化或凝固。
这里换成本体的另一面：截断不只留下断口，它同时切下一块。

    截断一条桥 → 网被分成两侧，较小的一侧就是"被切下的那块"
    那块必须接上（必然）→ 接到某个落点 → 那一侧的断口闭合，原处留下新断口
    边数守恒、节点数守恒，没有外来节点，入口就是截断

桥在哪里？在稀疏的地方（悬挂枝、树状部分）。所以这条动力学天然是
"从稀疏处取、往落点放"，跟闭合规则自带的"富者愈富"方向相反。

三种落点律各跑一遍。
"""
import json
from collections import Counter, defaultdict, deque
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 12000


def bridges(adj, n):
    disc = [-1] * n
    low = [0] * n
    timer = [0]
    out = []
    for s in range(n):
        if not adj[s] or disc[s] != -1:
            continue
        disc[s] = low[s] = timer[0]
        timer[0] += 1
        stack = [[s, -1, iter(list(adj[s]))]]
        while stack:
            top = stack[-1]
            v, p, it = top
            nxt = None
            for w in it:
                if w == p:
                    continue
                if disc[w] == -1:
                    nxt = w
                    break
                if disc[w] < low[v]:
                    low[v] = disc[w]
            if nxt is not None:
                disc[nxt] = low[nxt] = timer[0]
                timer[0] += 1
                stack.append([nxt, v, iter(list(adj[nxt]))])
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                if low[v] < low[u]:
                    low[u] = low[v]
                if low[v] > disc[u]:
                    out.append((u, v))
    return out


def side(adj, start, n, block=200000):
    seen = {start}
    dq = deque([start])
    while dq:
        v = dq.popleft()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                dq.append(w)
                if len(seen) > block:
                    return None
    return seen


def piece_step(e, place):
    adj = e.adj
    br = bridges(adj, e.n)
    if not br:
        return False
    u, v = br[e.rng.randrange(len(br))]
    adj[u].discard(v)
    adj[v].discard(u)
    e.stats["cut"] += 1

    # 较小的一侧 = 被切下的那块
    su = side(adj, u, e.n)
    sv = side(adj, v, e.n)
    if su is None or sv is None:
        piece = s_head = None
    else:
        piece, s_head = (su, u) if len(su) <= len(sv) else (sv, v)
    if piece is None and sv is not None:
        piece = sv
    if piece is None and su is not None:
        piece = su

    # 那块接上：只能接到块外
    outer = [x for x in range(e.n) if x not in piece]
    cands = [x for x in outer if adj[x]]
    if not cands:
        free = [x for x in outer if not adj[x]]
        if not free:
            return False
        w = free[e.rng.randrange(len(free))]
    elif place == "loosest":
        w = min(cands, key=lambda x: len(adj[x]))
    elif place == "densest":
        w = max(cands, key=lambda x: len(adj[x]))
    else:
        w = cands[e.rng.randrange(len(cands))]

    # 从块里挑一个接点（优先块内度数小的，让它接在最外侧）
    inside = [x for x in piece if adj[x]]
    if not inside:
        inside = list(piece)
    a = min(inside, key=lambda x: len(adj[x]))
    adj[a].add(w)
    adj[w].add(a)
    e.stats["new"] += 1
    return True


def run(place):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()
    E0 = len(e.edges())

    prev, nid = [], 0
    hist = defaultdict(list)
    birth = {}
    cnt = Counter()
    Btr, Etr = [], []

    for f in range(STEPS):
        ok = piece_step(e, place)
        parts = e.components()
        for g in parts:
            cnt[len(g)] += 1
        Btr.append(len(parts))
        Etr.append(len(e.edges()))
        matched, used = {}, set()
        for g in parts:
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

    sizes = sorted(k for k, v in cnt.items() for _ in range(v))
    tot = len(sizes) or 1
    q = lambda p: sizes[min(tot - 1, int(p * tot))]
    long_ids = [c for c, h in hist.items() if len(h) >= STEPS // 3]
    cvs = []
    for c in long_ids:
        h = hist[c]
        m = sum(h) / len(h)
        sd = (sum((x - m) ** 2 for x in h) / len(h)) ** 0.5
        cvs.append((sd / m if m else 0, c, m, max(h), h))
    cvs.sort()

    W = 100
    bw, dw = Counter(), Counter()
    for c, bf in birth.items():
        bw[bf // W] += 1
    for c, h in hist.items():
        if len(h) - 1 < STEPS - 1:
            dw[(len(h) - 1) // W] += 1
    nw = STEPS // W
    net = [bw[i] - dw[i] for i in range(nw)]

    st = e.stats
    print("=" * 76)
    print(f"落点 {place}  （N={N}, {STEPS} 步，截断 {st['cut']} 接上 {st['new']}）")
    print("=" * 76)
    print(f"  边数 {E0} → {Etr[-1]}（守恒检查：{E0 - st['cut'] + st['new']}）")
    print(f"  块数：{' → '.join(str(x) for x in Btr[::STEPS // 8])}")
    print(f"  末态谱：p50 {q(0.5)} p90 {q(0.9)} p99 {q(0.99)} "
          f"max {sizes[-1]} 种类 {len(cnt)}")
    print(f"  谱系 {nid}；长存 {len(cvs)}；CV 中位 {cvs[len(cvs) // 2][0]:.2f} "
          f"高 {cvs[-1][0]:.2f} 钉住 {sum(1 for c in cvs if c[0] < 0.05)}/{len(cvs)}")
    for tag, idx in (("最静", 0), ("中位", len(cvs) // 2), ("最动", -1)):
        cvv, c, m, mx, h = cvs[idx]
        print(f"    {tag}：均值 {m:.1f} 峰 {mx} CV {cvv:.2f}  "
              f"轨迹 {h[::max(1, len(h) // 14)][:14]}")
    print(f"  净湮灭：{sum(1 for x in net if x < 0)}/{nw} 窗净减少"
          f"（{100 * sum(1 for x in net if x < 0) / nw:.0f}%），"
          f"最负 {min(net)} 最正 {max(net)}")
    return {"place": place, "blocks": Btr[::200], "p50": q(0.5), "p90": q(0.9),
            "cv_med": cvs[len(cvs) // 2][0], "cv_max": cvs[-1][0],
            "pinned": sum(1 for c in cvs if c[0] < 0.05), "long": len(cvs),
            "net": net, "stats": st, "E": [E0, Etr[-1]]}


out = [run(p) for p in ("loosest", "random", "densest")]
json.dump(out, open("piece_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("\npiece_report.json 已写")