# -*- coding: utf-8 -*-
"""E27 "正则 ⇒ 完全不可区分" 不成立：一个可验证的反例

E26 立了定理：连通分量正则 ⟺ 主特征向量全平。定理与证明都对，我认。

但清册 §5.1 把它用成了第一层判据：
    第一层  这个分量"完全不可区分"吗？ → 用正则性判定，零规范

这一步不成立。正则只保证 Perron 平，不保证"完全不可区分"。
反例到处都是：任何连通的、正则的、但非顶点传递的图。
那种图里 Perron 全平（定理保证），可顶点之间是能被结构分辨的。

本脚本随机造一个立方图（3-正则）当反例，三件事一起验：
  1 3-正则 + 连通          → 定理前提满足，Perron 必须全平
  2 Perron 极比 ≈ 1         → 确认平
  3 距离剖面 ≥2 种          → 顶点可被结构分辨（不是"完全不可区分"）
  4 1-WL 稳定划分为一类      → 连 1-WL 也看不出差别
反例成立 ⇒ "Perron 平" ≠ "完全不可区分"。
"""

import random
from collections import Counter, deque


# ---------- 随机 3-正则图 ----------
def random_cubic(n, rng, tries=2000):
    if n % 2:
        return None
    for _ in range(tries):
        stubs = [v for v in range(n) for _ in range(3)]
        rng.shuffle(stubs)
        adj = [set() for _ in range(n)]
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b or b in adj[a]:
                ok = False
                break
            adj[a].add(b)
            adj[b].add(a)
        if not ok:
            continue
        if len(components(adj, n)) == 1:
            return adj
    return None


def components(adj, n):
    seen, out = set(), []
    for s in range(n):
        if s in seen:
            continue
        comp, dq = set(), deque([s])
        seen.add(s)
        while dq:
            v = dq.popleft()
            comp.add(v)
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    dq.append(w)
        out.append(frozenset(comp))
    return out


# ---------- 三项检验 ----------
def distance_profiles(adj, n):
    """每个顶点的距离剖面（到各距离的顶点数）。自同构必保持它。"""
    profs = []
    for s in range(n):
        dist = {s: 0}
        dq = deque([s])
        while dq:
            v = dq.popleft()
            for w in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    dq.append(w)
        cnt = Counter(dist.values())
        profs.append(tuple(cnt.get(k, 0) for k in range(max(cnt) + 1)))
    return profs


def perron(adj, n):
    """A+I 移位幂迭代（避开二部图的负主特征值振荡，E25 用的就是这一招）。"""
    x = [1.0] * n
    for _ in range(5000):
        y = [0.0] * n
        for v in range(n):
            acc = x[v]
            for w in adj[v]:
                acc += x[w]
            y[v] = acc
        mx = max(y)
        y = [t / mx for t in y]
        if max(abs(y[i] - x[i]) for i in range(n)) < 1e-15:
            x = y
            break
        x = y
    return x


def wl_colors(adj, n):
    color = [0] * n
    for _ in range(n):
        sig = [(color[v], tuple(sorted(color[w] for w in adj[v])))
               for v in range(n)]
        uniq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if len(set(new)) == len(set(color)):
            return new
        color = new
    return color


def main():
    rng = random.Random(20261210)
    print("=" * 72)
    print("E27 反例：正则 ≠ 完全不可区分")
    print("=" * 72)
    found = 0
    for n in (10, 12, 14, 16):
        for attempt in range(400):
            adj = random_cubic(n, rng)
            if adj is None:
                continue
            profs = distance_profiles(adj, n)
            if len(set(profs)) < 2:
                continue                      # 顶点传递性还成立，换一个
            s = perron(adj, n)
            ratio = max(s) / min(s)
            cols = wl_colors(adj, n)
            degs = {len(adj[v]) for v in range(n)}
            print(f"\n  n={n}  度集合={sorted(degs)}  连通=是")
            print(f"    Perron 极比 = {ratio:.12f}"
                  f"  {'（平）' if abs(ratio - 1) < 1e-9 else '（不平）'}")
            print(f"    距离剖面种类 = {len(set(profs))} / {n} 个顶点")
            print(f"    1-WL 稳定颜色数 = {len(set(cols))}"
                  f"  {'（全同色，看不出差别）' if len(set(cols)) == 1 else ''}")
            print(f"    → 正则 ⟹ Perron 平：{'成立' if abs(ratio-1) < 1e-9 else '不成立'}")
            print(f"    → 但顶点可被结构分辨（距离剖面 {len(set(profs))} 种）")
            print(f"    ⇒ \"Perron 平\" ≠ \"完全不可区分\"，反例成立")
            edges = sorted((a, b) for a in range(n) for b in adj[a] if a < b)
            print(f"    边表 {edges}")
            if found == 0:
                with open("e27_counterexample_edges.txt", "w", encoding="utf-8") as f:
                    f.write(f"n={n}\n")
                    f.write(" ".join(f"{a}-{b}" for a, b in edges) + "\n")
            found += 1
            if found >= 2:
                break
        if found >= 2:
            break
    print(f"\n  一共给出 {found} 个反例")
    print("  结论：第一步只能判\"Perron 平不平\"，不能判\"完全不可区分\"。")


if __name__ == "__main__":
    main()