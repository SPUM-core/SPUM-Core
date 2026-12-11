# -*- coding: utf-8 -*-
"""E1h 长存簇是关节还是挂件：摘掉它，图会不会散架？

E1g 证明"刚性"是构造性的（所有面簇都 2-连通，基线 100%），不是判据。
剩下的唯一解释是"端口少 = 孤立 = 没人扰动，所以活得久"。若如此，
长存簇只是挂在外围的死件，不可能成为扰动的来源。

判据：摘掉簇的顶点后，剩余图是否碎裂。
    role = 1 - 最大剩余分量 / 全部剩余节点
    role ≈ 0  摘掉它，其余仍连成一片  → 挂件
    role > 0  摘掉它，图裂成几块      → 关节
对照组：同刻全体簇按尺寸的 role 分布。若长存簇 role 显著高于同尺寸簇，
说明它撑住了结构，不是被遗忘的末梢。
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
BASE_EVERY = 2000


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def role(g, v):
    """摘掉 v 后，它自己那个连通体是否碎裂。

    整图本就碎成五六十个岛，用全局最大分量会饱和（基线 0.94=常数）。
    只在簇所属的连通体内量：role≈0 说明它挂在末端，摘了不影响别人。
    """
    v = set(v)
    # 先取它所在的连通体
    seed = next(iter(v))
    comp, stack = {seed}, [seed]
    while stack:
        x = stack.pop()
        for y in g.adj[x]:
            if y not in comp:
                comp.add(y)
                stack.append(y)
    rest = [x for x in comp if x not in v]
    if not rest:
        return 0.0
    seen = set()
    sizes = []
    for s in rest:
        if s in seen:
            continue
        stack, cnt = [s], 0
        seen.add(s)
        while stack:
            x = stack.pop()
            cnt += 1
            for y in g.adj[x]:
                if y not in v and y not in seen:
                    seen.add(y)
                    stack.append(y)
        sizes.append(cnt)
    return 1.0 - max(sizes) / len(rest)


def ports(g, v):
    return sum(1 for x in v for y in g.adj[x] if y not in v)


def main():
    print("=" * 78)
    print("E1h 长存簇：关节还是挂件")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    base = defaultdict(list)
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
                    tr["role"] = role(g, v)
            else:
                nid += 1
                tracks.append({"id": nid, "v": v, "birth": f, "last": f,
                               "ports": pt, "role": None})
        if f % BASE_EVERY == 0:
            for v, pt in cur:
                k = len(v)
                band = "1-2" if k <= 2 else ("3-4" if k <= 4 else
                                             ("5-9" if k <= 9 else "10+"))
                base[band].append(role(g, v))
        done.extend(tr for tr in tracks if tr["last"] != f)
        tracks = [tr for tr in tracks if tr["last"] == f]
    done.extend(tracks)

    long_sel = [t for t in done if t["last"] - t["birth"] > 2000]
    print(f"\n  长存簇 {len(long_sel)} 条：")
    print(f"  {'序号':>4}{'寿命':>7}{'顶点':>6}{'端口':>6}{'role':>8}  判读")
    rs = []
    for i, t in enumerate(sorted(long_sel, key=lambda x: -(x["last"] - x["birth"])), 1):
        r = t["role"]
        if r is None:
            continue
        rs.append(r)
        tag = "关节" if r > 0.3 else ("半关节" if r > 0.1 else "挂件")
        print(f"  {i:>4}{t['last']-t['birth']:>7}{len(t['v']):>6}"
              f"{t['ports']:>6}{r:>8.2f}  {tag}")
    if rs:
        print(f"\n  长存簇 role：均 {sum(rs)/len(rs):.2f}，中位 "
              f"{sorted(rs)[len(rs)//2]:.2f}，>0.3 的 {sum(1 for x in rs if x>0.3)}/{len(rs)}")

    print(f"\n  基线（同刻全体簇）：")
    print(f"  {'尺寸':<7}{'role 均':>9}{'中位':>8}{'>0.3占比':>10}{'样本':>8}")
    for k in ("1-2", "3-4", "5-9", "10+"):
        s = base[k]
        if s:
            s2 = sorted(s)
            print(f"  {k:<7}{sum(s)/len(s):>9.2f}{s2[len(s2)//2]:>8.2f}"
                  f"{100*sum(1 for x in s if x>0.3)/len(s):>9.0f}%{len(s):>8}")

    # 同尺寸比较：长存簇 vs 基线
    cmp = {}
    for band, (lo, hi) in {"1-2": (1, 2), "3-4": (3, 4), "5-9": (5, 9), "10+": (10, 99)}.items():
        sel = [t["role"] for t in long_sel if t["role"] is not None and lo <= len(t["v"]) <= hi]
        if sel and base[band]:
            cmp[band] = (sum(sel) / len(sel), sum(base[band]) / len(base[band]), len(sel))
            print(f"  {band:<5} 长存簇 role {cmp[band][0]:.2f} vs 基线 {cmp[band][1]:.2f}"
                  f"（n={cmp[band][2]}）")

    json.dump({"long": len(long_sel), "role_mean": sum(rs) / len(rs) if rs else None,
               "base": {k: sum(v) / len(v) for k, v in base.items() if v},
               "cmp": cmp},
              open("e1h_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1h_report.json 已写")


if __name__ == "__main__":
    main()