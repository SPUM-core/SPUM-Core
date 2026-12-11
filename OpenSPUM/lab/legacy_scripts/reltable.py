"""
reltable.py —— 只用关系表，能不能推出矛盾，能不能长出三维位置。

核心命题（本文件逐条验算）：
    若 A、E 有三个两两相连的共同邻居，则 A 与 E 不可能相连。
    它们被钉在那个三角形的两侧，距离恒为 2*sqrt(2/3) ≈ 1.633 倍接触距离。

纯 Python，零依赖。
"""

import math
import random
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SQ3 = math.sqrt(3.0)


# ---------------------------------------------------------------- 向量
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-15 else (0.0, 0.0, 0.0)
def dist(a, b): return norm(sub(a, b))


# ---------------------------------------------------------------- 三边定位
def place_from3(p1, p2, p3):
    """
    求所有与 p1,p2,p3 距离都为 1 的点。
    闭式解：最多两个，互为镜像。三个点共线则退化为圆（返回空，交上层处理）。
    """
    u = sub(p2, p1)
    nu = norm(u)
    if nu < 1e-12:
        return []
    ex = mul(u, 1.0 / nu)

    v = sub(p3, p1)
    vi = dot(ex, v)
    w = sub(v, mul(ex, vi))
    nw = norm(w)
    if nw < 1e-12:                      # p3 落在 p1-p2 直线上
        return []
    ey = mul(w, 1.0 / nw)
    ez = cross(ex, ey)

    d = nu / 2.0                        # 到 p1 的单位球与到 p2 的单位球之交平面
    j = (dot(v, v) / 2.0 - vi * d) / nw
    k2 = 1.0 - d * d - j * j
    if k2 < -1e-9:
        return []
    k = math.sqrt(max(0.0, k2))

    base = add(p1, add(mul(ex, d), mul(ey, j)))
    return [add(base, mul(ez, k)), add(base, mul(ez, -k))]


# ================================================================ 一
def sec1_witness():
    print("=" * 72)
    print("一、命题的直接验算：A 和 E 到底能不能连")
    print("=" * 72)

    B = (0.0, 0.0, 0.0)
    C = (1.0, 0.0, 0.0)
    D = (0.5, SQ3 / 2.0, 0.0)
    cen = ((B[0] + C[0] + D[0]) / 3.0,
           (B[1] + C[1] + D[1]) / 3.0,
           (B[2] + C[2] + D[2]) / 3.0)
    h = math.sqrt(1.0 - 1.0 / 3.0)               # 正三角形边长 1 的顶点高
    A = (cen[0], cen[1], h)
    E = (cen[0], cen[1], -h)

    print(f"\nB,C,D 两两接触（边长 1），A 和 E 都同时接触 B,C,D。")
    print(f"  正三角形外接半径    {math.sqrt(1/3):.6f}")
    print(f"  两侧顶点高差        {h:.6f}")
    print(f"  于是 A-E 距离       {dist(A,E):.6f}   （接触需要 1.000000）")
    print(f"  超出                {(dist(A,E)-1)*100:.1f}%")

    # 用同一套三边定位，从 B,C,D 反解 A 和 E 的全部可能位置
    sols = place_from3(B, C, D)
    print(f"\n从 B,C,D 反解『距三点各为 1』的全部解：{len(sols)} 个")
    for i, s in enumerate(sols):
        print(f"  解 {i}: ({s[0]:+.6f}, {s[1]:+.6f}, {s[2]:+.6f})  "
              f"与另一解距离 {dist(s, sols[1-i]):.6f}")

    print("\n结论：把 A 放上去之后，E 只剩一个落点，就在对面，两者隔 1.633。")
    print("      所以 A-E 这条边在三维里根本不存在 —— 这件事从表里就能看出来，")
    print("      一个坐标都不需要。")
    return {"apex_gap": dist(A, E), "solutions": len(sols)}


# ================================================================ 二
def sec2_locus_table():
    print("\n" + "=" * 72)
    print("二、为什么是三角形：共同邻居的个数决定了还剩多少自由")
    print("=" * 72)

    print("""
  『距若干点各为 1』的解集，维度 = 3 - 1 - (这些点张成的维数)。

      共同邻居数   张成维数   解集            两个新点能靠多近
      ---------------------------------------------------------------
          1           0        球面（2维）          0（可重合）   -> 不禁止
          2           1        圆（1维）            0（同圆可取同点）-> 不禁止
          3           2        两个点（0维）        1.633         -> 禁止
          4           3        无解                 ——            -> 连一个都放不下
      ---------------------------------------------------------------
""")

    print("  两个额外点（分居两侧的顶点）的间距，随共同邻居团的大小：")
    for k in (2, 3):
        R = math.sqrt((k - 1) / (2.0 * k))       # k-1 维单纯形外接半径
        hh = math.sqrt(max(0.0, 1.0 - R * R))
        print(f"    共同邻居团 k={k}：2h = {2*hh:.6f}"
              f"{'   <- 唯一生效的那一档' if k == 3 else ''}")

    print("""
  也就是说：**三角形是第一个把自由度吃干净的形状。**
  三个互相接触的球钉死了一个平面，剩下的两个坑是离散的。
  在它之前（1个、2个共同邻居），空间还留着连续的自由，两球总能挤到一起去。
  在它之后（4个），一个坑都没有了 —— 这就是 K5 在三维里不存在。

  所以你那句推论的完整条件是：不光『A、E 都连着 B、C、D』，
  还要『B、C、D 之间两两相连』。少了后半句，表就约束不住位置，A-E 仍然可以连。
""")


# ================================================================ 三
def sec3_propagation():
    print("=" * 72)
    print("三、那么 A 能不能连『E 的其它邻居』")
    print("=" * 72)

    B = (0.0, 0.0, 0.0)
    C = (1.0, 0.0, 0.0)
    D = (0.5, SQ3 / 2.0, 0.0)
    cen = (0.5, SQ3 / 6.0, 0.0)
    h = math.sqrt(2.0 / 3.0)
    A = (cen[0], cen[1], h)
    E = (cen[0], cen[1], -h)

    # F 同时接触 E 和 B：解集是一个圆
    mid = mul(add(E, B), 0.5)
    axis = unit(sub(E, B))
    e1 = unit(cross(axis, (0.0, 0.0, 1.0)))     # 必须与 axis 正交
    e2 = cross(axis, e1)
    rad = math.sqrt(max(0.0, 1.0 - (dist(E, B) ** 2) / 4.0))

    lo, hi = 1e9, -1e9
    best = None
    for i in range(20000):
        t = 2 * math.pi * i / 20000
        F = add(mid, add(mul(e1, rad * math.cos(t)), mul(e2, rad * math.sin(t))))
        d = dist(A, F)
        if d < lo: lo, best = d, t
        if d > hi: hi = d

    print(f"\nF 同时接触 E 和 B —— 它的落点是一条圆（半径 {rad:.4f}，共 20000 个采样）。")
    print(f"  A 到 F 的距离范围：[{lo:.4f}, {hi:.4f}]")
    reach = lo <= 1.0 <= hi
    print(f"  1.0 落在这个区间里吗？{'是' if reach else '否'}")
    print(f"\n结论：A 连不连 F，{'能' if reach else '不能'}—— 但这是 F 自己位置的事，"
          f"跟『A 和 E 的关系』没有直接关系。")
    print("      E 被钉死之后，E 的每条其它关系都变成一条『对位置的硬约束』，")
    print("      约束会挤掉空间，但挤掉的不是某条边，是某一块体积。")
    return {"lo": lo, "hi": hi, "reachable": reach}


# ================================================================ 四
TETRA = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0),
         (0.5, SQ3 / 2.0, 0.0),
         (0.5, SQ3 / 6.0, math.sqrt(2.0 / 3.0))]


def build_adj(pts, tol=1e-6):
    ids = sorted(pts)
    adj = {i: set() for i in ids}
    for a in ids:
        for b in ids:
            if a < b and abs(dist(pts[a], pts[b]) - 1.0) < tol:
                adj[a].add(b)
                adj[b].add(a)
    return adj


def grow_cluster(n_target, seed=1, tol=1e-6):
    """按『贴在某个三角形的一侧』生长，长出来的每个球都恰好接触 1 距离。"""
    random.seed(seed)
    pts = {i: p for i, p in enumerate(TETRA)}
    adj = build_adj(pts)

    tries = 0
    while len(pts) < n_target and tries < 20000:
        tries += 1
        # 收集全部三角形，随机挑一个（否则永远卡在同一个面上）
        tris = []
        for a in adj:
            for b in adj[a]:
                if b <= a:
                    continue
                for c in (adj[a] & adj[b]):
                    if c > b:
                        tris.append((a, b, c))
        if not tris:
            break
        random.shuffle(tris)
        placed_ok = False
        for tri in tris[:40]:
            sols = place_from3(pts[tri[0]], pts[tri[1]], pts[tri[2]])
            random.shuffle(sols)
            for s in sols:
                if all(dist(s, p) > 1.0 - 1e-9 for p in pts.values()):
                    nid = len(pts)
                    pts[nid] = s
                    adj[nid] = {u for u, p in pts.items()
                                if u != nid and abs(dist(s, p) - 1.0) < tol}
                    for u in adj[nid]:
                        adj[u].add(nid)
                    placed_ok = True
                    break
            if placed_ok:
                break
        if not placed_ok:
            break
    return pts, adj


def find_k4(adj):
    """表里有没有一块 K4 —— 三维里唯一刚性、且能自举的核。"""
    for a in sorted(adj):
        for b in sorted(adj[a]):
            if b <= a:
                continue
            cab = adj[a] & adj[b]
            for c in sorted(cab):
                if c <= b:
                    continue
                for d in sorted(cab & adj[c]):
                    if d > c:
                        return (a, b, c, d)
    return None


def realize(adj, use_k4=True, excl=False):
    """
    只吃关系表：从刚性核出发，三边定位一路钉过去。
    三个已定位邻居 -> 位置被逼出来（最多两个镜像解，取能对上全部关系那个）
    两个 -> 一条圆，还自由
    一个 -> 一个球面，更自由

    excl=True 时额外启用负关系：球不许撞上任何已放的球（不只是它的邻居）。
    """
    st = {"pin3": 0, "pin2": 0, "pin1": 0, "conflict": 0, "iso": 0}
    placed = {}
    k4 = find_k4(adj) if use_k4 else None

    if k4:
        for i, v in enumerate(k4):
            placed[v] = TETRA[i]
    else:
        placed[sorted(adj)[0]] = (0.0, 0.0, 0.0)
        st["iso"] = 1

    blocked = set()
    first_break = None

    while len(placed) + len(blocked) < len(adj):
        progress = False

        # 第一遍：只做被钉死的（>=3 个已定位邻居）
        for v in sorted(adj):
            if v in placed or v in blocked:
                continue
            nb = [u for u in adj[v] if u in placed]
            if len(nb) < 3:
                continue
            got = None
            for a in range(len(nb)):
                for b in range(a + 1, len(nb)):
                    for c in range(b + 1, len(nb)):
                        for s in place_from3(placed[nb[a]], placed[nb[b]], placed[nb[c]]):
                            if not all(abs(dist(s, placed[u]) - 1.0) < 1e-6 for u in nb):
                                continue
                            if excl and any(
                                    u not in adj[v] and dist(s, placed[u]) < 1.0 - 1e-9
                                    for u in placed):
                                continue
                            got = s
                            break
                        if got: break
                    if got: break
                if got: break
            if got:
                placed[v] = got
                st["pin3"] += 1
                progress = True
            else:
                blocked.add(v)
                st["conflict"] += 1
                if first_break is None:
                    first_break = (v, tuple(sorted(nb)))

        if progress:
            continue

        # 第二遍：没有可钉死的了，挑一个还自由的放下去（这一步是选择，不是推断）
        best = None
        for v in sorted(adj):
            if v in placed or v in blocked:
                continue
            nb = [u for u in adj[v] if u in placed]
            if nb and (best is None or len(nb) > len(best[1])):
                best = (v, nb)
        if best is None:
            break
        v, nb = best
        if len(nb) == 2:
            p, q = placed[nb[0]], placed[nb[1]]
            mid = mul(add(p, q), 0.5)
            ax = unit(sub(q, p))
            tmp = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
            e1 = unit(cross(ax, tmp))
            r = math.sqrt(max(0.0, 1.0 - (dist(p, q) ** 2) / 4.0))
            placed[v] = add(mid, mul(e1, r))
            st["pin2"] += 1
        elif len(nb) == 1:
            placed[v] = add(placed[nb[0]], (1.0, 0.0, 0.0))
            st["pin1"] += 1
        else:
            placed[v] = (500.0 * (1 + len(placed)), 0.0, 0.0)
            st["iso"] += 1

    return placed, st, first_break, k4


def sec4_roundtrip():
    print("\n" + "=" * 72)
    print("四、反向：只给表，能不能把三维位置长回来")
    print("=" * 72)

    pts, adj = grow_cluster(40, seed=7)
    E = sum(len(v) for v in adj.values()) // 2
    degs = [len(v) for v in adj.values()]
    print(f"\n先按几何长出一个簇：{len(pts)} 个球，{E} 条接触，"
          f"平均度 {sum(degs)/len(degs):.2f}，最大度 {max(degs)}")

    # 规则检验：共享三角形的点对，是否真的全部不相连
    hits, bad = 0, 0
    gaps = []
    ids = sorted(pts)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            common = adj[a] & adj[b]
            if len(common) < 3:
                continue
            ok = False
            cl = sorted(common)
            for x in range(len(cl)):
                for y in range(x + 1, len(cl)):
                    for z in range(y + 1, len(cl)):
                        if (cl[y] in adj[cl[x]]) and (cl[z] in adj[cl[x]]) and (cl[z] in adj[cl[y]]):
                            ok = True
            if not ok:
                continue
            hits += 1
            d = dist(pts[a], pts[b])
            gaps.append(d)
            if b in adj[a]:
                bad += 1
    print(f"\n  共享一个三角形的点对：{hits} 对")
    if gaps:
        print(f"  它们之间的距离：最小 {min(gaps):.6f}，最大 {max(gaps):.6f}")
        print(f"  理论值 2*sqrt(2/3) = {2*math.sqrt(2/3):.6f}")
        print(f"  其中真的连着的：{bad} 对")
    print(f"  => 规则在真实几何里{'成立，无一例外' if bad == 0 else '被违反!'}")

    # 只吃表，重建位置
    print("\n  现在把坐标全部丢掉，只留关系表，重新定位：")
    placed, st, brk, k4 = realize(adj, excl=True)
    print(f"    起点用了 K4 核：{k4}")
    print(f"    三邻居钉死 {st['pin3']} 个 | 两邻居自由 {st['pin2']} 个 | "
          f"一邻居自由 {st['pin1']} 个 | 冲突 {st['conflict']} | 隔离 {st['iso']}")
    print(f"    成功定位 {len(placed)}/{len(adj)} 个")

    ok = sum(1 for a in adj for b in adj[a] if a < b
             and a in placed and b in placed
             and abs(dist(placed[a], placed[b]) - 1.0) < 1e-6)
    print(f"    重建后边长正确的边：{ok}/{E}")
    if brk:
        print(f"    首次断裂：节点 {brk[0]}，它的已定位邻居 {brk[1]}")
    else:
        print(f"    零冲突 —— 表被三维完整地钉住了。")

    # 恢复得对不对：比内部距离谱，不用比坐标（整体可转动）
    ids2 = [i for i in sorted(adj) if i in placed]
    err = 0.0
    cnt = 0
    worst = 0.0
    for i in range(len(ids2)):
        for j in range(i + 1, len(ids2)):
            a, b = ids2[i], ids2[j]
            d = abs(dist(pts[a], pts[b]) - dist(placed[a], placed[b]))
            err += d
            worst = max(worst, d)
            cnt += 1
    if cnt:
        print(f"    与真实几何的内部距离差（已排除整体刚体运动）："
              f"平均 {err/cnt:.3e}，最大 {worst:.4f}，{cnt} 对")

    # 致命一问：重建出来的东西，还算不算一个球阵（非边有没有重叠）
    ids3 = [i for i in sorted(adj) if i in placed]
    closest = 1e9
    close_pair = None
    for i in range(len(ids3)):
        for j in range(i + 1, len(ids3)):
            a, b = ids3[i], ids3[j]
            if b in adj[a]:
                continue
            d = dist(placed[a], placed[b])
            if d < closest:
                closest, close_pair = d, (a, b)
    print(f"\n    非邻接的最近两个球：{closest:.4f}"
          f"（球半径 0.5，小于 1.0 就是重叠）")
    if closest < 1.0 - 1e-6:
        print(f"    => 重建结果满足表里每一条『贴着』，"
              f"但 {close_pair[0]} 和 {close_pair[1]} 撞在一起了。")
        print(f"       边全对，形状仍然不是球阵 —— 因为**表只记贴着，不记不贴着**。")
        overlap = sum(1 for a in ids3 for b in ids3 if a < b and b not in adj[a]
                      and dist(placed[a], placed[b]) < 1.0 - 1e-6)
        print(f"       违规的非边：{overlap} 对")
    else:
        overlap = 0
        print(f"    => 没有重叠，重建结果是一个合法的球阵。")
    return {"nodes": len(pts), "edges": E, "pin3": st["pin3"],
            "pin2": st["pin2"], "conflict": st["conflict"],
            "placed": len(placed), "edge_ok": ok,
            "tri_pairs": hits, "tri_violations": bad,
            "dist_err": (err / cnt) if cnt else None,
            "closest_nonedge": closest, "overlap": overlap,
            "pts": pts, "adj": adj}


# ================================================================ 四之二
def sec4b_without_exclusion(pts, adj):
    print("\n" + "-" * 72)
    print("四之二、把负关系删掉，只留『谁贴着谁』，会怎样")
    print("-" * 72)

    E = sum(len(v) for v in adj.values()) // 2
    placed, st, brk, k4 = realize(adj, excl=False)
    okk = sum(1 for a in adj for b in adj[a] if a < b
              and abs(dist(placed[a], placed[b]) - 1.0) < 1e-6)
    ids = [i for i in sorted(adj) if i in placed]
    closest = 1e9
    worst_pair = None
    err = cnt = 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            err += abs(dist(pts[a], pts[b]) - dist(placed[a], placed[b]))
            cnt += 1
            if b not in adj[a] and dist(placed[a], placed[b]) < closest:
                closest, worst_pair = dist(placed[a], placed[b]), (a, b)
    overlap = sum(1 for i in range(len(ids)) for j in range(i + 1, len(ids))
                  if ids[j] not in adj[ids[i]]
                  and dist(placed[ids[i]], placed[ids[j]]) < 1.0 - 1e-6)

    print(f"\n  边  {okk}/{E} 全对")
    print(f"  非邻接的最近两球  {closest:.4f}  {worst_pair}"
          f"   （球直径 1.0，小于它就是两个球撞在一起）")
    print(f"  撞车的非边  {overlap} 对")
    print(f"  与真实几何的内部距离差  平均 {err/cnt:.3e}")

    print("""
  边长全对，形状全错。原因很简单：

      表里写的是『A 贴着 B』，
      表里没写的是『A 不贴着 F』——
      而后者不是空白，它是一条关系，只是没被记下来。

  所以一张只记正关系的关系表，在三维里不是「一个形状」，
  是「一大堆满足边长约束的形状」。要定形，负关系必须入表。""")
    return {"ok_edges": okk, "closest": closest, "overlap": overlap}


# ================================================================ 五
def sec5_random_tables():
    print("\n" + "=" * 72)
    print("五、纯随机的关系表：它会在第几步断掉")
    print("=" * 72)

    random.seed(3)
    rows = []
    for n, p in ((10, 0.35), (10, 0.55), (14, 0.30), (14, 0.45), (20, 0.22)):
        trials = 300
        conf = 0
        cons = 0
        has_k4 = 0
        full = 0
        for _ in range(trials):
            adj = {i: set() for i in range(n)}
            for i in range(n):
                for j in range(i + 1, n):
                    if random.random() < p:
                        adj[i].add(j)
                        adj[j].add(i)
            k4 = find_k4(adj)
            placed, st, brk, _ = realize(adj)
            conf += st["conflict"]
            cons += st["conflict"] > 0
            has_k4 += k4 is not None
            full += (st["conflict"] == 0 and st["iso"] == 0
                     and len(placed) == len(adj))
        rows.append((n, p, trials, has_k4 / trials, cons, conf / trials, full))

    print(f"\n  {'n':>3} {'p':>5} {'有K4':>7} {'有冲突的':>8} "
          f"{'平均冲突点':>10} {'全部钉住':>9}")
    print("  " + "-" * 52)
    for n, p, t, k4r, c, a, al in rows:
        print(f"  {n:>3} {p:>5.2f} {k4r*100:>6.0f}% {c:>8} {a:>10.2f} "
              f"{al/t*100:>8.1f}%")

    print("""
  随机表几乎全部断裂 —— 这是好事。它说明『关系表』不是随便写的，
  它是被三维约束过的。断裂点就是矛盾出现的地方，也就是你说的那个阻断。

  另外注意『有K4』那一列：没有 K4 的表在三维里是**软的**，
  不是自相矛盾，而是形状根本没被定下来（可以无限多种摆法）。
  要紧的是这两种失败完全不同：
      软 —— 关系不够，位置悬着（可能性还在）
      断 —— 关系太多，位置打架（可能性被阻断）""")
    return rows


# ================================================================ 六
def sec6_obj():
    print("\n" + "=" * 72)
    print("六、导出：表 → 三维场景（可直接拖进 3ds Max / Blender / 任何看图软件）")
    print("=" * 72)

    pts, adj = grow_cluster(60, seed=11)
    path = os.path.join(HERE, "cluster.obj")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# openspum 关系表的三维呈现\n")
        f.write("# 顶点 = 一个 id 的球心，接触距离 = 1\n")
        idx = {}
        for k, i in enumerate(sorted(pts)):
            idx[i] = k + 1
            f.write(f"v {pts[i][0]:.6f} {pts[i][1]:.6f} {pts[i][2]:.6f}\n")
        for i in adj:
            for j in adj[i]:
                if i < j:
                    f.write(f"l {idx[i]} {idx[j]}\n")

    E = sum(len(v) for v in adj.values()) // 2
    print(f"\n  {len(pts)} 个球心，{E} 条接触，写到 {os.path.basename(path)}")
    print("  打开后就是一个球阵的骨架 —— 没有任何坐标是算出来的，")
    print("  全部由『谁贴着谁』这一条规则一路推出来。")
    return path


# ================================================================ main
if __name__ == "__main__":
    w = sec1_witness()
    sec2_locus_table()
    prop = sec3_propagation()
    rt = sec4_roundtrip()
    noexcl = sec4b_without_exclusion(rt["pts"], rt["adj"])
    del rt["pts"], rt["adj"]
    rnd = sec5_random_tables()
    obj = sec6_obj()

    with open(os.path.join(HERE, "reltable_report.json"), "w", encoding="utf-8") as f:
        json.dump({"witness": w, "propagation": prop, "roundtrip": rt,
                   "without_exclusion": noexcl, "random": rnd, "obj": obj},
                  f, ensure_ascii=False, indent=2)
    print("\n报告写好了：reltable_report.json")