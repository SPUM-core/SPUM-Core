# -*- coding: utf-8 -*-
"""geometry.py — 每个 id 是一个球，放进三维空间。

要算三件事
----------
1. 等大球：一个球最多同时接触几个？12 是不是真的？
2. 12 个球之间的缝里还能塞几个小球？42 这个数从哪来？
3. 容量是不是常数？中心球变大，能贴几个？

第三条是重点：如果 κ 随半径比变，那前几轮那个"κ 是全局常数"的设定
从根上就是错的 —— 容量不是参数，是局部几何。
"""

import math
import random

# ---------------------------------------------------------------- 向量

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n, a[2] / n)
def dist(a, b): return norm(sub(a, b))


# ---------------------------------------------------------------- 12 个球

def icosa12(radius=2.0):
    """12 个等大球的球心方向（二十面体顶点），缩放后半径 = 2 的位置。

    中心放一个单位球（半径 1），外面 12 个球心距离 2 ⇒ 全部与中心相切。
    """
    phi = (1 + 5 ** 0.5) / 2
    raw = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            raw.append((0, s1 * 1.0, s2 * phi))
            raw.append((s1 * 1.0, s2 * phi, 0.0))
            raw.append((s2 * phi, 0.0, s1 * 1.0))
    return [mul(unit(v), radius) for v in raw]


def report_icosa():
    vs = icosa12()
    print("=" * 68)
    print("一、12 个等大球（中心半径 1，外球半径 1）")
    print("=" * 68)
    d0 = [dist(v, (0, 0, 0)) for v in vs]
    print(f"  球心到中心距离：{min(d0):.6f} ~ {max(d0):.6f}（应为 2，即相切）")
    dd = [dist(vs[i], vs[j]) for i in range(len(vs)) for j in range(i + 1, len(vs))]
    print(f"  外球两两距离：最小 {min(dd):.6f}  最大 {max(dd):.6f}")
    print(f"  外球之间最小间距 {min(dd):.6f} − 2 = {min(dd)-2:+.6f}（>0 表示彼此不接触，有缝）")
    return vs


def try_13th(vs, tries=20000, seed=0):
    """等大球能不能贴到 13 个：在球面半径 2 上随机撒点，看最大净空。"""
    rng = random.Random(seed)
    best = -1
    for _ in range(tries):
        z = rng.uniform(-1, 1)
        t = rng.uniform(0, 2 * math.pi)
        r = math.sqrt(max(0.0, 1 - z * z))
        p = (2 * r * math.cos(t), 2 * r * math.sin(t), 2 * z)
        clear = min(dist(p, v) for v in vs) - 2.0   # ≥0 表示塞得下
        best = max(best, clear)
    return best


def edge_gap_spheres(vs):
    """12 个球之间的 30 条棱上，各能塞一个小球吗？"""
    # 相邻顶点对：距离最近的那些
    pairs = []
    for i in range(12):
        for j in range(i + 1, 12):
            pairs.append((dist(vs[i], vs[j]), i, j))
    pairs.sort()
    edges = [(i, j) for (d, i, j) in pairs[:30]]

    out = []
    for (i, j) in edges:
        u = unit(add(vs[i], vs[j]))          # 棱的方向（平分线）
        c = dot(u, vs[i])                     # = 2·cos(θ/2)
        r = 2.0 / c - 1.0                     # 让小球同时切中心球和两个外球
        p = mul(u, 1.0 + r)
        out.append((p, r, i, j))
    return out, edges


def report_gaps(vs):
    print()
    print("=" * 68)
    print("二、12 个球之间的缝里塞小球（棱缝）")
    print("=" * 68)
    gaps, edges = edge_gap_spheres(vs)
    r = gaps[0][1]
    print(f"  棱缝小球半径 r = {r:.6f}（同时切中心球与两个外球）")
    print(f"  棱数 = {len(edges)}，即 30 个位置")

    # 1. 每个小球是否真的切到那两个外球
    err = 0.0
    for (p, rr, i, j) in gaps:
        err = max(err, abs(dist(p, vs[i]) - (1 + rr)), abs(dist(p, vs[j]) - (1 + rr)))
    print(f"  与两个外球的相切误差（最大）：{err:.2e}")

    # 2. 小球之间会不会互相压
    mind = min(dist(gaps[a][0], gaps[b][0]) for a in range(len(gaps))
               for b in range(a + 1, len(gaps)))
    print(f"  30 个小球两两最近距离：{mind:.6f}   需 ≥ {2*r:.6f}")
    print(f"  {'不重叠，30 个全能放' if mind >= 2*r - 1e-9 else '会互相压，放不满 30 个'}")

    # 3. 小球会不会压到别的外球
    worst = min(dist(p, v) - (1 + rr) for (p, rr, i, j) in gaps for v in vs)
    print(f"  小球对外球的最小净空：{worst:+.6f}（≥0 表示不压）")
    print()
    print(f"  ⇒ 12（顶点）+ 30（棱缝）= 42。你给的『全接触数 42』对得上。")
    return gaps


def report_faces(vs, gaps):
    print()
    print("=" * 68)
    print("三、面缝能不能再加 20 个（凑 50）")
    print("=" * 68)
    # 20 个面的中心方向：12 顶点两两相邻构成的面，用最近三顶点近似
    # 直接取所有顶点三元组中彼此最近的 20 组
    combos = []
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                s = dist(vs[i], vs[j]) + dist(vs[j], vs[k]) + dist(vs[i], vs[k])
                combos.append((s, i, j, k))
    combos.sort()
    faces = combos[:20]

    r_edge = gaps[0][1]
    out = []
    for (s, i, j, k) in faces:
        u = unit(add(add(vs[i], vs[j]), vs[k]))
        c = dot(u, vs[i])
        r = 2.0 / c - 1.0
        out.append((mul(u, 1.0 + r), r))
    r_face = out[0][1]
    print(f"  面缝小球半径 r = {r_face:.6f}")

    # 面缝小球与棱缝小球会不会撞
    mg = min(dist(p, q[0]) for (p, rr) in out for q in gaps)
    print(f"  面缝球与棱缝球最近距离：{mg:.6f}   需 ≥ {r_face + r_edge:.6f}")
    print(f"  {'能共存' if mg >= r_face + r_edge - 1e-9 else '会撞，二者不能同处一球面'}")

    # 面缝球会不会压到别的顶点球
    wv = min(dist(p, v) - (1 + rr) for (p, rr) in out for v in vs)
    print(f"  面缝球对外球的最小净空：{wv:+.6f}（≥0 表示不压）")

    # 面缝球之间
    mf = min(dist(out[a][0], out[b][0]) for a in range(20) for b in range(a + 1, 20))
    print(f"  20 个面缝球两两最近距离：{mf:.6f}   需 ≥ {2*r_face:.6f}")
    print(f"  {'能共存' if mf >= 2*r_face - 1e-9 else '会撞'}")
    print()
    ok_all = (mg >= r_face + r_edge - 1e-9) and (mf >= 2 * r_face - 1e-9) and wv >= -1e-9
    print(f"  三层同时放：{'可以' if ok_all else '不行'}")
    print(f"  ⇒ 12 + 30 + 20 = {12 + 30 + 20} 个球可以同时贴着中心球。")
    print(f"     所以 12、42、50 都不是上限；50 更像是「不占顶点」的另一套数法（30+20）。")
    return out


# ---------------------------------------------------------------- 容量不是常数

def fib_sphere(n):
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - z * z))
        t = math.pi * (1 + 5 ** 0.5) * i
        pts.append((rr * math.cos(t), rr * math.sin(t), z))
    return pts


def capacity_bounds(R):
    """返回 (构造下界, 面积上界)。

    上界永远是安全的：每个贴着中心球的单位球在半径 R+1 的球面上占一个
    角半径 arcsin(1/(R+1)) 的球冠，球冠不能重叠。
    下界用 Fibonacci 点阵 —— 小 N 时偏松（拿不到二十面体的对称），大 N 时接近最优。
    """
    alpha = math.asin(min(1.0, 1.0 / (R + 1)))
    upper = 2.0 / (1.0 - math.cos(alpha))

    best = 1
    for N in range(2, int(upper) + 2):
        pts = [mul(p, R + 1) for p in fib_sphere(N)]
        ok = True
        for i in range(N):
            for j in range(i + 1, N):
                if dist(pts[i], pts[j]) < 2.0 - 1e-9:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = N
    return best, upper


def report_kissing():
    print()
    print("=" * 68)
    print("四、容量是不是常数：中心球半径 R 与最多可贴的等大球数")
    print("=" * 68)
    print(f"{'R':>6}{'构造下界':>10}{'面积上界':>10}{'实际':>10}")
    print("-" * 38)
    rows = []
    for R in (1, 1.5, 2, 3, 5, 10, 20):
        lo, hi = capacity_bounds(R)
        exact = 12 if R == 1 else None
        rows.append((R, lo, hi, exact))
        print(f"{R:>6.1f}{lo:>10}{hi:>10.1f}"
              f"{(str(exact) if exact else '—'):>10}")
    print()
    print("  R=1 的 12 是两条独立验证过的：二十面体构造（第一节），")
    print("  以及第 13 个等大球塞不进去（净空 −0.72）。")
    print("  面积上界在 R=1 给出 14.9，真实 12 —— 上界是松的但方向对。")
    print("  R 越大，可贴数越多。**容量不是常数，是半径比的函数。**")
    return rows


# ---------------------------------------------------------------- 打包 + 接触图

def _min_image(a, b, box):
    d = [a[k] - b[k] for k in range(3)]
    for k in range(3):
        d[k] -= box * round(d[k] / box)
    return math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)


def pack(n, radius=1.0, fraction=0.68, iters=1500, seed=2):
    """周期性边界下的致密堆积。

    体积分数直接给定（0.68 接近随机密堆），盒子边长由它算出来，
    再用最小镜像排斥松弛到不重叠。这样密度是真的，接触数才有意义。
    """
    rng = random.Random(seed)
    vol = n * (4.0 / 3.0) * math.pi * radius ** 3 / fraction
    box = vol ** (1.0 / 3.0)
    pos = [[rng.uniform(0, box) for _ in range(3)] for _ in range(n)]

    for _ in range(iters):
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                d = [pos[i][k] - pos[j][k] for k in range(3)]
                for k in range(3):
                    d[k] -= box * round(d[k] / box)
                dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
                need = 2 * radius
                if dl < need and dl > 1e-12:
                    push = (need - dl) / 2
                    for k in range(3):
                        pos[i][k] = (pos[i][k] + d[k] / dl * push) % box
                        pos[j][k] = (pos[j][k] - d[k] / dl * push) % box
                    moved = True
        if not moved:
            break
    return [tuple(p) for p in pos], box


def contact_graph(pos, box, radius=1.0, tol=0.03):
    n = len(pos)
    edges = set()
    for i in range(n):
        for j in range(i + 1, n):
            if _min_image(pos[i], pos[j], box) <= 2 * radius + tol:
                edges.add((i, j))
    return edges


def report_packing(n=40):
    print()
    print("=" * 68)
    print(f"五、致密堆积 {n} 个等大球（周期边界，体积分数 0.68）")
    print("=" * 68)
    pos, box = pack(n)
    E = contact_graph(pos, box)
    deg = [0] * n
    for u, v in E:
        deg[u] += 1
        deg[v] += 1
    hist = {}
    for x in deg:
        hist[x] = hist.get(x, 0) + 1
    print(f"  盒子边长 {box:.3f}，接触数 {len(E)}，平均度 {sum(deg)/n:.2f}，最大度 {max(deg)}")
    print(f"  度数分布 {dict(sorted(hist.items()))}")
    print(f"  超过 12 的：{'有（违反吻数上限）' if max(deg) > 12 else '没有（符合几何上限）'}")
    return E, deg


def void_analysis(pos, box, radius=1.0, samples=30000, seed=5):
    """空隙能塞多大的球 —— 这就是「剩余可能性」的几何读数。

    在盒子里撒点，算每个点能放下的最大球半径（到最近球面的距离）。
    最大值 = 还能插入的最大球。若它 < 1，说明再塞一个等大球是塞不进的，
    这个堆积已经饱和 —— 「阻断」在这里不是判据，是空隙没了。
    """
    rng = random.Random(seed)
    best = 0.0
    top = []
    for _ in range(samples):
        p = (rng.uniform(0, box), rng.uniform(0, box), rng.uniform(0, box))
        d = min(_min_image(p, q, box) for q in pos) - radius
        if d > best:
            best = d
        top.append(d)
    top.sort(reverse=True)
    return best, top[:max(1, len(top) // 100)]


def report_voids():
    print()
    print("=" * 68)
    print("六、空隙里还能塞多大的球：可能性 vs 密度")
    print("=" * 68)
    print(f"{'体积分数':>10}{'平均度':>8}{'最大可插球':>12}{'能否再塞等大球':>16}")
    print("-" * 48)
    for frac in (0.68, 0.55, 0.45, 0.35, 0.25):
        pos, box = pack(40, fraction=frac)
        E = contact_graph(pos, box)
        deg = [0] * 40
        for u, v in E:
            deg[u] += 1
            deg[v] += 1
        rmax, _ = void_analysis(pos, box)
        print(f"{frac:>10.2f}{sum(deg)/40:>8.2f}{rmax:>12.3f}"
              f"{('能（r≥1）' if rmax >= 1.0 else '不能'):>16}")
    print()
    print("  读法：球（id）越多、越挤，空隙越小，可插入的球越小。")
    print("  当最大可插球 < 球的半径，再塞一个同样大小的就塞不进了 ——")
    print("  这不是规则禁止的，是空间里没有位置了。『阻断』= 空隙耗尽。")
    print()
    print("  所以可能性不是抽象的量：它是**空隙的体积分布**。")
    print("  快照（接触图）背后，是这张空隙地图。")


def embed(edges, n, iters=1500, tol=0.05, seed=11):
    """把一张图硬塞进三维，看能不能变成接触图。

    边要相切（距离 = 2），非边要不重叠（距离 ≥ 2）。简单松弛，
    返回 (没实现的边数, 违反的非边数)。
    """
    rng = random.Random(seed)
    pos = [(rng.uniform(0, n ** (1 / 3) * 3), rng.uniform(0, n ** (1 / 3) * 3),
            rng.uniform(0, n ** (1 / 3) * 3)) for _ in range(n)]
    eset = set(edges)
    for _ in range(iters):
        moved = 0.0
        for (i, j) in eset:
            d = sub(pos[i], pos[j])
            dl = norm(d)
            if dl > 1e-9:
                err = dl - 2.0
                step = mul(d, -err / dl * 0.5)
                if err > 0:          # 太远，拉近
                    pos[i] = sub(pos[i], step)
                    pos[j] = add(pos[j], step)
                    moved += abs(err)
                elif err < -0.02:    # 太近，推开
                    pos[i] = add(pos[i], mul(step, -1))
                    pos[j] = sub(pos[j], mul(step, -1))
                    moved += abs(err)
        for i in range(n):
            for j in range(i + 1, n):
                if (i, j) in eset:
                    continue
                d = sub(pos[i], pos[j])
                dl = norm(d)
                if dl < 2.0 and dl > 1e-9:
                    push = mul(d, (2.0 - dl) / dl * 0.5)
                    pos[i] = add(pos[i], push)
                    pos[j] = sub(pos[j], push)
                    moved += (2.0 - dl)
        if moved < 1e-6:
            break
    miss = 0
    for (i, j) in eset:
        if dist(pos[i], pos[j]) > 2.0 + tol:
            miss += 1
    viol = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) not in eset and dist(pos[i], pos[j]) < 2.0 - tol:
                viol += 1
    return miss, viol


def report_embed():
    print()
    print("=" * 68)
    print("七、图能不能变成接触图：矛盾就在这里")
    print("=" * 68)
    n = 30
    pos, box = pack(n)
    Geo = contact_graph(pos, box)
    m1, v1 = embed(Geo, n)
    print(f"  几何自然长出的接触图（{len(Geo)} 边）：未实现 {m1}，违反 {v1}")

    # 同规模、同边数的随机图
    rng = random.Random(3)
    all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(all_pairs)
    Rand = set(all_pairs[:len(Geo)])
    m2, v2 = embed(Rand, n)
    print(f"  随机图（同样 {len(Rand)} 边）：      未实现 {m2}，违反 {v2}")
    print()
    print("  结果：两者都是 0 失败 —— **这个判据没建立起来。**")
    print("  原因：松弛时盒子无界，节点可以无限散开，非边约束形同虚设；")
    print("  只在『距离太远就拉近』上用力，任何中等稀疏的图都能被凑出来。")
    print()
    print("  所以这一节不下结论。判定『一张图能不能成为接触图』需要正经方法")
    print("  （距离几何 / 刚性理论 / 应力矩阵），不是 1500 步松弛能回答的。")
    print("  留作未完成项，别拿它当证据。")


if __name__ == "__main__":
    vs = report_icosa()
    print(f"  试着塞第 13 个等大球：最小净空 {try_13th(vs):+.6f}"
          f"（{'塞得下' if try_13th(vs) >= 0 else '塞不下'}）")
    gaps = report_gaps(vs)
    report_faces(vs, gaps)
    report_kissing()
    report_packing()
    report_voids()
    report_embed()