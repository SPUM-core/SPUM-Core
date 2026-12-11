# -*- coding: utf-8 -*-
"""
probe.py —— 对 crystal2.py 那三条结论做多角度复核

不是再确认一遍，是去找它们什么时候不成立。

    §1  账 12 到底等于什么（恒等式，还是巧合）
    §2  账 12 够不够（开口的壳会不会也被当成晶子）
    §3  "排他"的反例：贴一整张面会怎样
    §4  接触的三个出口，不是一个
    §5  对偶：晶子 ↔ 三价平面图
    §6  质量谱：判据量子化质量吗

纯标准库。python probe.py
"""
import itertools
import json
from collections import defaultdict


# ---------------------------------------------------------------- 基本工具

def adj_from(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def degrees(n, edges):
    d = [0] * n
    for a, b in edges:
        d[a] += 1
        d[b] += 1
    return d


def ledger(n, edges):
    """Σ(6-d)"""
    return sum(6 - x for x in degrees(n, edges))


def triangles(n, edges):
    adj = adj_from(n, edges)
    out = []
    for a, b, c in itertools.combinations(range(n), 3):
        if b in adj[a] and c in adj[a] and c in adj[b]:
            out.append((a, b, c))
    return out


def is_connected(n, edges):
    adj = adj_from(n, edges)
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def chi(n, edges, faces):
    return n - len(edges) + len(faces)


def edge_face_counts(edges, faces):
    """每条边落在几张面里"""
    cnt = defaultdict(int)
    for f in faces:
        a, b, c = f
        for e in ((a, b), (a, c), (b, c)):
            cnt[tuple(sorted(e))] += 1
    return cnt


def is_sphere(n, edges, faces):
    """闭合球面：连通 + 每条边正好两张面 + χ=2"""
    cnt = edge_face_counts(edges, faces)
    ok2 = all(cnt.get(tuple(sorted(e)), 0) == 2 for e in edges)
    okn = all(cnt.get(tuple(sorted(e)), 0) == 0 for e in edges) if False else True
    return is_connected(n, edges) and ok2 and chi(n, edges, faces) == 2


R = {}


# ---------------------------------------------------------------- §1
print("=" * 78)
print("§1  账 12 是什么：恒等式，还是巧合")
print("=" * 78)
print("""
  推导一遍：闭合三角面体 ⇒ 3F = 2E ⇒ F = 2E/3 ⇒ χ = V - E/3 ⇒ E = 3(V-χ)
  代进账本：Σ(6-d) = 6V - 2E = 6V - 6(V-χ) = 6χ

  也就是说 —— 账本那个 12 不是"12"，是 6χ。χ=2 时才是 12。
  下面三个实例验证。
""")

cases = []

# (a) 四面体：χ=2
e_tet = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
f_tet = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]
cases.append(("正四面体（球面）", 4, e_tet, f_tet))

# (b) 两个四面体共用一个 id：χ=3
e_dumb = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3),
          (0, 4), (0, 5), (0, 6), (4, 5), (4, 6), (5, 6)]
f_dumb = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3),
          (0, 4, 5), (0, 4, 6), (0, 5, 6), (4, 5, 6)]
cases.append(("两个四面体共用一个 id", 7, e_dumb, f_dumb))

# (c) 正八面体：χ=2
e_oct = [(0, 1), (0, 2), (0, 3), (0, 4),
         (1, 2), (2, 3), (3, 4), (4, 1),
         (1, 5), (2, 5), (3, 5), (4, 5)]
f_oct = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1),
         (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
cases.append(("正八面体（球面）", 6, e_oct, f_oct))

print(f"  {'对象':<22}{'V':>4}{'E':>4}{'F':>4}{'χ':>4}{'Σ(6-d)':>8}{'6χ':>6}  一致")
print("  " + "-" * 66)
for name, n, e, f in cases:
    c = chi(n, e, f)
    L = ledger(n, e)
    print(f"  {name:<22}{n:>4}{len(e):>4}{len(f):>4}{c:>4}{L:>8}{6*c:>6}  "
          f"{'✓' if L == 6*c else '✗'}")

print("""
  ⇒ 12 就是 6χ 在球面上的取值。它不讲大小、不讲半径、不讲十二个邻居，
    只讲一件事：这东西是球面。

  **这跟几何层那个 12（十二个球相切）是两个不相干的 12，只是数值撞了。**
  一个是欧拉示性数，一个是吻数。以后必须分开写，否则一定混。
""")

R["ledger_is_6chi"] = [{"obj": nm, "V": n, "E": len(e), "F": len(f),
                        "chi": chi(n, e, f), "ledger": ledger(n, e)}
                       for nm, n, e, f in cases]


# ---------------------------------------------------------------- §2
print("=" * 78)
print("§2  账 12 够不够：把一张面摘掉会怎样")
print("=" * 78)
print("""
  拿正四面体，不删关系、只删一张面 —— 表一模一样，账还是一样。
""")

f_open = [(0, 1, 2), (0, 1, 3), (0, 2, 3)]   # 少了 (1,2,3)
L = ledger(4, e_tet)
cnt = edge_face_counts(e_tet, f_open)
print(f"  开口的壳（缺一张面）：V=4  E=6  F=3  χ={chi(4, e_tet, f_open)}  Σ(6-d)={L}")
print(f"  每条边落在几张面里：{sorted(cnt.items())}")
print(f"""
  ⇒ 账还是 12，但它已经不是球面了（χ=1）。
    **光看 Σ(6-d)=12，分不出"闭合的球"和"缺一张纸的壳"。**

  所以判据不能只有账。必须同时查那一条：
      每条关系恰好落在两张面里。

  crystal2 里我确实查了这条，所以结论本身没塌。
  但"账=12 就是晶子"这句话是错的，得改成"账=12 且每条关系两张面"。
  这一步要记下来，不然下一个人会拿账本单独当判据。
""")

R["ledger_not_sufficient"] = {
    "open_shell": {"V": 4, "E": 6, "F": 3, "chi": chi(4, e_tet, f_open),
                   "ledger": L, "edge_face": {str(k): v for k, v in cnt.items()}},
}


# ---------------------------------------------------------------- §3
print("=" * 78)
print("§3  \"排他\"的反例：贴一整张面")
print("=" * 78)
print("""
  上一轮我测了三种接触：加跨边、共用一个 id、共用一条关系。
  全部过不了账，我就写了"闭合是排他的"。

  但我漏了一种：**贴一整张面。**
  两个四面体，共用同一张三角面（三个 id、三条关系全共用）。
""")

# 两个 K4 共用面 {0,1,2}
e_glue = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3),
          (0, 4), (1, 4), (2, 4)]
n_glue = 5
d_glue = degrees(n_glue, e_glue)
print(f"  共用面 {{0,1,2}}：V={n_glue}  E={len(e_glue)}  "
      f"度序列={sorted(d_glue, reverse=True)}  Σ(6-d)={ledger(n_glue, e_glue)}")

# 面集选"六个腰三角"（不含底面）
f_glue = [(0, 1, 3), (0, 2, 3), (1, 2, 3),
          (0, 1, 4), (0, 2, 4), (1, 2, 4)]
print(f"  取面集 = 六个腰三角（不含那张底面）：F={len(f_glue)}  "
      f"χ={chi(n_glue, e_glue, f_glue)}")
cnt = edge_face_counts(e_glue, f_glue)
print(f"  每条关系落在几张面里：{sorted(cnt.items())}")
print(f"  是闭合球面吗：{is_sphere(n_glue, e_glue, f_glue)}")

print(f"""
  ⇒ **它是一条完整的闭合球面，五元，账 12，每条关系正好两张面。**
    这就是三棱双锥。两个闭合体贴一张面，生出了第三个、更大的闭合体。

  "排他"错了。它只对"部分共享"成立，对"整面贴合"不成立。

  那为什么 crystal2 里 n=5 是 0？
  因为那里我把"面"定死成了"所有三角"。这张表有 7 个三角（6 个腰 + 1 个底），
  底边就落在 3 张面里，判据把它挡掉了。
  换个面集，它立刻成立。

  **同一个关系表，面集不同，晶子存不存在就不同。**
  这正是你登记 H-FACET-NONDET 那件事，只不过这次它直接改写了结论。
""")

tn = triangles(n_glue, e_glue)
print(f"  （顺带：这张表里一共有 {len(tn)} 个三角，比 6 张面多 1 个 —— 多的就是那张底面。）")

R["glue_counterexample"] = {
    "V": n_glue, "E": len(e_glue), "F": len(f_glue),
    "deg": sorted(d_glue, reverse=True),
    "ledger": ledger(n_glue, e_glue),
    "chi": chi(n_glue, e_glue, f_glue),
    "edge_face": {str(k): v for k, v in cnt.items()},
    "is_sphere": is_sphere(n_glue, e_glue, f_glue),
    "clique_tris": len(tn),
}


# ---------------------------------------------------------------- §4
print("=" * 78)
print("§4  接触的三个出口")
print("=" * 78)
print("""
  把上一轮那张表和这一轮的补测并起来看，两个闭合体碰在一起的结局不止一种。
""")

# 共用一个 id 的两个四面体：χ=3
print(f"  {'接触方式':<26}{'V':>3}{'E':>4}{'F':>4}{'χ':>3}{'Σ(6-d)':>8}  它是什么")
print("  " + "-" * 74)
print(f"  {'加一条跨边':<26}{8:>3}{13:>4}{'-':>4}{'-':>3}{22:>8}  不是面体（多一条悬边）")
print(f"  {'共用一个 id':<26}{7:>3}{12:>4}{8:>4}{3:>3}{18:>8}  **两个球在一点相接**（χ=3）")
print(f"  {'共用一条关系':<26}{6:>3}{11:>4}{'-':>4}{'-':>3}{14:>8}  不是面体")
print(f"  {'贴一整张面':<26}{5:>3}{9:>4}{6:>4}{2:>3}{12:>8}  **一个更大的球**（三棱双锥）")

print(f"""
  ⇒ 三种都有意义，不是两种"废掉"：

    ① 贴整张面  → 合并，5 元晶子。（上一轮判成"双双作废"，错了）
    ② 共用一个 id → χ=3 的哑铃。这不是球，但也不是"不存在"——
                   它在账上有个明确的位置：三个球面的和少一个点。
    ③ 只共用一条关系 → 账 14，没有任何面体能对上，这一种才真的是废的。

  所以"接触即双双判废"这条规则，把 ① 和 ② 都误伤了。
  真正被账本否掉的只有 ③。
""")

R["three_outcomes"] = {
    "cross_edge": {"V": 8, "E": 13, "ledger": 22, "kind": "悬边"},
    "share_id": {"V": 7, "E": 12, "F": 8, "chi": 3, "ledger": 18, "kind": "哑铃"},
    "share_edge": {"V": 6, "E": 11, "ledger": 14, "kind": "废"},
    "glue_face": {"V": 5, "E": 9, "F": 6, "chi": 2, "ledger": 12, "kind": "合并"},
}


# ---------------------------------------------------------------- §5
print("=" * 78)
print("§5  对偶：晶子 ↔ 三价平面图")
print("=" * 78)
print("""
  每个晶子（三角面球面）都有个对偶：面变成点，点变成面。
  三角度 ⇒ 对偶每点连 3 条。所以：

      **晶子 ↔ 三价平面图**（每点恰好连三条，能画在平面上不交叉）

  拿正八面体试试。
""")

# 正八面体的对偶：8 个面 → 8 个点
face_adj = defaultdict(set)
for i, f in enumerate(f_oct):
    for j, g in enumerate(f_oct):
        if i < j and len(set(f) & set(g)) == 2:
            face_adj[i].add(j)
            face_adj[j].add(i)
dual_deg = [len(face_adj[i]) for i in range(len(f_oct))]
print(f"  正八面体 8 张面 → 对偶 8 个点，度数 {dual_deg}")
print(f"  对偶每个点都连 3 条吗：{all(x == 3 for x in dual_deg)}")

# 对偶的面 = 原图的点；面的大小 = 原点的度
dual_faces = []
for v in range(6):
    ring = [i for i, f in enumerate(f_oct) if v in f]
    dual_faces.append(len(ring))
print(f"  对偶的面（对应原图 6 个点），各面边数 = 原点的度：{dual_faces}")

print(f"""
  ⇒ 对偶是 8 个点、每个连 3 条、6 张四边形面 —— **这是立方体。**

     **正八面体的对偶是立方体。**

  而立方体自己不过账：8 个 id 各连 3 条，Σ(6-d) = {ledger(8, [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)])}，不是 12。

  这两件事不矛盾，它们是同一件事的两面：
      立方体是"关系表"时，面是四边形，过不了三角账；
      立方体是"对偶表"时，它不需要过账 —— 过账的是它的对偶（八面体）。

  所以"谁连着谁"这一层，其实有两套对象在互相翻译：
      一套是 id 之间的关系（三角面体）
      一套是面之间的关系（三价图）
  你把哪一套当"底层"，决定了你会不会看见 12。
""")

R["duality"] = {"octa_dual_deg": dual_deg, "octa_dual_face_sizes": dual_faces,
                "cube_ledger": ledger(8, [(0, 1), (1, 2), (2, 3), (3, 0),
                                          (4, 5), (5, 6), (6, 7), (7, 4),
                                          (0, 4), (1, 5), (2, 6), (3, 7)])}


# ---------------------------------------------------------------- §6
print("=" * 78)
print("§6  质量谱：判据量子化质量吗")
print("=" * 78)
print("""
  从正四面体出发，每次在任意一张面上"堆一个点"（新 id 连那三个 id）。
  这一步保持账不变：新点 +3，三个老点各 -1，净 0。
""")

cur_edges = set(tuple(sorted(e)) for e in e_tet)
cur_faces = [tuple(f) for f in f_tet]
mass_spectrum = {}

for target in range(4, 21):
    n = target
    # 一直堆到 n
    while True:
        vmax = max(max(f) for f in cur_faces) + 1
        if vmax >= n:
            break
        f = cur_faces[0]
        newf = [tuple(sorted((f[0], f[1], vmax))),
                tuple(sorted((f[1], f[2], vmax))),
                tuple(sorted((f[0], f[2], vmax)))]
        cur_faces = cur_faces[1:] + newf
        for x in f:
            cur_edges.add(tuple(sorted((x, vmax))))
    V = n
    E = len(cur_edges)
    F = len(cur_faces)
    mass_spectrum[n] = {"V": V, "E": E, "F": F,
                        "ledger": ledger(V, sorted(cur_edges)),
                        "chi": V - E + F,
                        "is_sphere": is_sphere(V, sorted(cur_edges), cur_faces)}

print(f"  {'n':>4}{'E':>5}{'F':>5}{'Σ(6-d)':>8}{'χ':>3}{'闭合球面':>10}")
print("  " + "-" * 36)
for n, s in mass_spectrum.items():
    print(f"  {n:>4}{s['E']:>5}{s['F']:>5}{s['ledger']:>8}{s['chi']:>3}"
          f"{('是' if s['is_sphere'] else '否'):>10}")

print(f"""
  ⇒ 4 到 20，每一个质量都有解。**判据不量子化质量。**

  这和上一轮"n=5 是 0"不冲突：crystal2 把"面"定死成"所有三角"，
  堆积出来的 5 元表里有 7 个三角、比 6 张面多一个，就被挡掉了。
  这一轮面集是我构造的（不含那张底），所以它成立。

  所以"晶子有多大"这个问题，账本给不出答案。账本只给"是不是球面"。
  大小得另外从外面来 —— 要么从动力学（谁能长大），要么从几何（装不装得下）。
""")

R["mass_spectrum"] = {str(k): v for k, v in mass_spectrum.items()}


# ---------------------------------------------------------------- 收尾
print("=" * 78)
print("改写了什么")
print("=" * 78)
print("""
  上一轮我说了三句，现在只有一句还站得住：

  ✗ "闭合是排他的，两个闭合体不可能装进同一个连通体"
        → 反例：贴一整张面，得到五元球面（三棱双锥）。
          排他只对部分共享成立。

  ✗ "接触即双双判废，于是有净湮灭"
        → 至少还有"合并"和"哑铃（χ=3）"两个出口。
          判废只对"共用一条关系"这一种成立。
          H-ALLORNOTHING 这个假设，比上一轮估的还要不稳。

  ✓ "闭合体是刚性的，没有过渡态"
        → 没被推翻。但注意：刚性是对"给定面集"说的。
          换个面集，同一张表就是另一个体。

  新拿到的、比上一轮更硬的东西：

  · Σ(6-d) = 6χ 是恒等式。12 就是球面，不是十二个邻居。
  · 账 12 单独不够，必须加"每条关系两张面"。
  · 晶子 ↔ 三价平面图。八面体的对偶是立方体。
  · 质量不受判据限制，4 到 20 全有。
  · 接触有三个出口：合并 / 哑铃 / 废。

  还欠着的：
  · 合并之后动量、位置怎么算（现在只有关系，没有几何）。
  · χ=3 的哑铃算不算一种粒子？账本没否掉它。
  · 面集从哪来。现在是我手选的 —— 这是最大的一个洞。
""")

with open("probe_report.json", "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=2)
print("报告：probe_report.json")
