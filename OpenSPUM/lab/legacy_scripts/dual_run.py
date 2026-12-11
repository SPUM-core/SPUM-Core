# -*- coding: utf-8 -*-
"""
dual_run.py —— 换坐标：位置不是顶点，是被关系围出来的面

公理说"关系定义存在"。那么一个位置之所以存在，是因为有若干关系把它围住。
在图里，这个"被围住"的唯一严格形态就是：三条关系闭合成一个三角，
三角内部是一片被界定的区域 —— 那就是一个位置。

于是"位置"= 三角面，"位置之间的关系"= 两个面共用一条原关系。
这套坐标不引入任何新节点、不引入任何参数，只是换一套看同一张网的眼光。

要问三件事：
  1. 面有多少个？面簇（面对偶的连通块）有多少个？尺寸谱什么样？
  2. 面簇和顶点连通块是什么关系 —— 是一一对应，还是面簇更细？
  3. 守恒动力学把系统推向"接缝归零"，在面视角下这叫什么？
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000


def triangles(e):
    """所有三角面，每个用排序后的三元组表示（去重）。"""
    out = set()
    for a, b in e.edges():
        for c in (e.adj[a] & e.adj[b]):
            out.add(tuple(sorted((a, b, c))))
    return out


def face_clusters(tris):
    """面对偶的连通块：两个面共一条边则相邻（交集大小为 2）。"""
    faces = list(tris)
    owner = {}
    for i, f in enumerate(faces):
        for k in range(3):
            pair = (f[k], f[(k + 1) % 3])
            owner.setdefault(pair, []).append(i)
    nbr = defaultdict(list)
    for pair, ids in owner.items():
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                nbr[a].append(b)
                nbr[b].append(a)

    seen = [False] * len(faces)
    clusters = []
    for s in range(len(faces)):
        if seen[s]:
            continue
        seen[s] = True
        stack, comp = [s], []
        while stack:
            v = stack.pop()
            comp.append(faces[v])
            for w in nbr[v]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        clusters.append(comp)
    return clusters


def seams(e):
    return sum(1 for a, b in e.edges() if not (e.adj[a] & e.adj[b]))


def portrait(e, tag=""):
    tris = triangles(e)
    cl = face_clusters(tris)
    bl = [g for g in e.components() if len(g) > 1]
    sz = sorted(len(c) for c in cl)
    verts = set()
    for c in cl:
        vs = set()
        for f in c:
            vs |= set(f)
        verts.add(frozenset(vs))
    print(f"\n  {tag}")
    print(f"     顶点 {N}  关系 {len(e.edges())}  三角面 {len(tris)}"
          f"  接缝 {seams(e)}")
    print(f"     顶点块 {len(bl)} 个（p50 {sorted(len(g) for g in bl)[len(bl) // 2]}）"
          f"   面簇 {len(cl)} 个"
          f"（p50 {sz[len(sz) // 2]} p90 {sz[int(0.9 * len(sz))]} max {sz[-1]}）")
    # 每块里几个面簇
    per = Counter()
    for g in bl:
        k = sum(1 for c in cl if set(c[0]) and set(c[0]) <= g)
        # 用面的顶点是否都在 g 里判断归属
        k = 0
        for c in cl:
            if set(c[0]) <= g:
                k += 1
        per[k] += 1
    print(f"     每个顶点块里有几个面簇：{dict(sorted(per.items()))}")
    return {"tris": len(tris), "faces": len(cl), "blocks": len(bl),
            "size": sz, "per": dict(per)}


def sweep(steps=8000, mode="quantum", place="local", every=500):
    """守恒动力学下，面簇数怎么走 —— 净湮灭在面视角下的样子。"""
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure", place=place)
    for _ in range(BURN):
        e.step()
    e.mode = mode
    rows = []
    for f in range(steps + 1):
        if f % every == 0:
            cl = face_clusters(triangles(e))
            sz = sorted(len(c) for c in cl)
            rows.append((f, len(triangles(e)), len(cl), seams(e),
                         sz[-1] if sz else 0))
        if f < steps:
            e.step()
    print(f"\n  守恒重排（place={place}）：面簇的走向")
    print("     步  " + "  ".join(f"{r[0]:>5}" for r in rows))
    for i, lab in enumerate(("面数", "面簇", "接缝", "最大簇"), 1):
        print(f"     {lab}" + "  " + "  ".join(f"{r[i]:>5}" for r in rows))
    return rows


if __name__ == "__main__":
    print("=" * 92)
    print("位置 = 被三条关系围出的面")
    print("=" * 92)
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()
    out = {"portrait": portrait(e, "closure 稳态")}

    # 对照：也看一眼守恒动力学终态
    e2 = SPUM(n=N, seed=SEED, beta=0.004, mode="closure", place="local")
    for _ in range(BURN):
        e2.step()
    e2.mode = "quantum"
    for _ in range(8000):
        e2.step()
    out["frozen"] = portrait(e2, "守恒重排 8000 步后")

    out["sweep"] = sweep()
    json.dump(out, open("dual_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\ndual_report.json 已写")