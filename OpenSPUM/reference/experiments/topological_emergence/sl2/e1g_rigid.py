# -*- coding: utf-8 -*-
"""E1g 长存簇在自己活着的时候刚性吗？对照同刻全体簇。

E1f 用末态图检查几十步前就死的簇，测错了时间。本实验在簇自身存续期内量，
并给出同刻全体簇的基线，避免"所有簇都刚性"造成的假阳性。

刚性 = 诱导子图 2-连通（内部无割点，至少 3 点）。
端口 = 对外边数。
"""

import json
from collections import defaultdict

from observe import face_clusters
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 16000
SAMPLE = 25
MATCH = 0.5
WATCH = 1500
BASE_EVERY = 1000


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def cut_in(g, v):
    """诱导子图是否有割点。返回割点数。"""
    v = set(v)
    if len(v) < 3:
        return len(v) - 1 if len(v) == 2 else 0
    disc, low, t, cuts = {}, {}, [0], set()

    def dfs(s):
        stack = [(s, -1, iter(sorted(g.adj[s] & v)))]
        disc[s] = low[s] = t[0]
        t[0] += 1
        child = 0
        while stack:
            x, par, it = stack[-1]
            pushed = False
            for y in it:
                if y == par:
                    continue
                if y in disc:
                    low[x] = min(low[x], disc[y])
                else:
                    disc[y] = low[y] = t[0]
                    t[0] += 1
                    if par == -1:
                        child += 1
                    stack.append((y, x, iter(sorted(g.adj[y] & v))))
                    pushed = True
                    break
            if pushed:
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[x])
                if stack[-1][1] != -1 and low[x] >= disc[u]:
                    cuts.add(u)
        nonlocal_child = child
        return nonlocal_child

    import sys
    for s in sorted(v):
        if s in disc:
            continue
        c = dfs(s)
        if c > 1:
            cuts.add(s)
    return len(cuts)


def ports(g, v):
    ext = 0
    for x in v:
        for y in g.adj[x]:
            if y not in v:
                ext += 1
    return ext


def main():
    print("=" * 78)
    print("E1g 长存簇的刚性（在它自己活着的时候量）")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    base = defaultdict(lambda: [0, 0])   # 尺寸 -> [刚性数, 总数]
    tracks, done, nid = [], [], 0

    for f in range(1, STEPS + 1):
        g.step()
        if f % SAMPLE:
            continue
        cur = []
        for c in face_clusters(g):
            v = vset(c)
            cur.append((v, ports(g, v)))
        used = set()
        for v, pt in cur:
            best, bv = None, 0.0
            for i, tr in enumerate(tracks):
                if i in used:
                    continue
                un = len(v | tr["v"])
                sc = len(v & tr["v"]) / un if un else 0.0
                if sc > bv:
                    best, bv = i, sc
            if best is not None and bv >= MATCH:
                used.add(best)
                tr = tracks[best]
                tr["v"] = v
                tr["last"] = f
                tr["ports"] = pt
                if f - tr["birth"] > WATCH:
                    tr["rigid"] = cut_in(g, v) == 0
                    tr["cut"] = cut_in(g, v)
            else:
                nid += 1
                tracks.append({"id": nid, "v": v, "birth": f, "last": f,
                               "ports": pt, "rigid": None, "cut": None})
        # 基线：同刻全体簇的刚性率
        if f % BASE_EVERY == 0:
            for c in face_clusters(g):
                v = vset(c)
                k = len(v)
                band = "1-2" if k <= 2 else ("3-4" if k <= 4 else ("5-9" if k <= 9 else "10+"))
                base[band][1] += 1
                if k >= 3 and cut_in(g, v) == 0:
                    base[band][0] += 1
        done.extend(tr for tr in tracks if tr["last"] != f)
        tracks = [tr for tr in tracks if tr["last"] == f]
    done.extend(tracks)

    long_sel = [t for t in done if t["last"] - t["birth"] > 2000]
    print(f"\n  轨道 {len(done)}，寿命>2000 的 {len(long_sel)} 条")
    print(f"\n  {'序号':>4}{'寿命':>7}{'顶点':>6}{'刚性':>6}{'割点':>6}{'端口':>6}")
    rig = 0
    for i, t in enumerate(sorted(long_sel, key=lambda x: -(x["last"] - x["birth"])), 1):
        life = t["last"] - t["birth"]
        r = t["rigid"]
        if r:
            rig += 1
        print(f"  {i:>4}{life:>7}{len(t['v']):>6}"
              f"{('是' if r else ('否' if r is False else '-')):>6}"
              f"{(t['cut'] if t['cut'] is not None else '-'):>6}{t['ports']:>6}")
    print(f"\n  长存簇中刚性（2-连通）的：{rig}/{len(long_sel)}")

    print(f"\n  基线（同刻全体簇）：")
    print(f"  {'尺寸':<7}{'刚性率':>9}{'样本':>8}")
    for k in ("1-2", "3-4", "5-9", "10+"):
        if base[k][1]:
            print(f"  {k:<7}{100*base[k][0]/base[k][1]:>8.0f}%{base[k][1]:>8}")

    mp = sorted(t["ports"] for t in long_sel)
    if mp:
        print(f"\n  长存簇端口数：中位 {mp[len(mp)//2]}，范围 {mp[0]}–{mp[-1]}")

    json.dump({"tracks": len(done),
               "long": len(long_sel), "rigid": rig,
               "baseline": {k: {"rigid_rate": v[0] / v[1] if v[1] else None,
                                "n": v[1]} for k, v in base.items()},
               "long_rows": [{"life": t["last"] - t["birth"], "k": len(t["v"]),
                              "rigid": t["rigid"], "cut": t["cut"],
                              "ports": t["ports"]} for t in long_sel]},
              open("e1g_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1g_report.json 已写")


if __name__ == "__main__":
    main()