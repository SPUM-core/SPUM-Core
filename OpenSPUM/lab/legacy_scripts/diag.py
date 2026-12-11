# -*- coding: utf-8 -*-
"""diag.py —— 先看清这条网是怎么活的、怎么死的"""
import random
from collections import deque
import persist  # 复用 Net

N = persist.N
SEED = persist.SEED


def trace(beta, steps=6000, every=500, seed=SEED, tries=4):
    net = persist.Net(seed=seed)
    out = [len(net.edges())]
    grow_ok = 0
    for t in range(steps):
        before = len(net.edges())
        # 拆开 grow 与 break 分别计数
        net.grow(tries)
        after_grow = len(net.edges())
        grow_ok += after_grow - before
        if net.rng.random() < 0.05:
            a, b = net.rng.sample(range(N), 2)
            net._add(a, b)
        net.break_edges(beta)
        if (t + 1) % every == 0:
            out.append(len(net.edges()))
    return out, grow_ok


print("=" * 70)
print("E(t) 轨迹：每步 4 次三角闭合，看它能不能撑住")
print("=" * 70)
print(f"  {'β':>7}  " + "  ".join(f"t={t}" for t in range(0, 6001, 500)))
print("  " + "-" * 66)
for beta in (0.0060, 0.0050, 0.0040, 0.0030, 0.0020):
    traj, gk = trace(beta)
    print(f"  {beta:>7.4f}  " + "  ".join(f"{x:>5}" for x in traj)
          + f"   | 累计生成 {gk}")

print("""
  每步平均生成成功的条数 = 累计生成 / 步数。
  稳态要求：生成率 = β × E。
""")


print("=" * 70)
print("为什么生成会失速：看候选池有多大")
print("=" * 70)


def pool_stats(beta, steps=4000):
    net = persist.Net(seed=SEED)
    for _ in range(steps):
        net.step(tries=4, beta=beta)
    full = sum(1 for v in range(N) if len(net.adj[v]) >= net.cap)
    iso = sum(1 for v in range(N) if not net.adj[v])
    # 平均候选池
    tot = 0
    cnt = 0
    for v in range(N):
        if len(net.adj[v]) >= net.cap:
            continue
        cand = set()
        for u in net.adj[v]:
            for w in net.adj[u]:
                if w != v and w not in net.adj[v] and len(net.adj[w]) < net.cap:
                    cand.add(w)
        tot += len(cand)
        cnt += 1
    return {"E": len(net.edges()), "full": full, "iso": iso,
            "pool": tot / cnt if cnt else 0}


print(f"  {'β':>7}{'E':>7}{'满位节点':>10}{'孤立节点':>10}{'平均候选池':>12}")
print("  " + "-" * 46)
for beta in (0.0050, 0.0030, 0.0025, 0.0020, 0.0010):
    st = pool_stats(beta)
    print(f"  {beta:>7.4f}{st['E']:>7}{st['full']:>10}{st['iso']:>10}"
          f"{st['pool']:>12.1f}")

print("""
  ⇒ 候选池大 = 还有生长余地；候选池缩到 1 以下 = 这条局部已经长完了。
    "长到阈值就停"这件事，如果存在，应该在这里看得见。
""")