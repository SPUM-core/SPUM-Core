"""L0 对称漏斗诊断 —— 「塌缩」是节点数漏斗，还是构型漏斗？

诊断动机
    「多帧后塌缩为少数节点」这一现象，有两种互斥的机制必须区分：
      (a) 节点数漏斗：V 单调下降，最后只剩几个节点 —— 是删除阈值在吃节点；
      (b) 构型漏斗：V 未必小，但**对称度单调升高**（自同构轨道数下降、
          WL 等价类数下降、最大轨道占比上升），最终所有节点局部不可区分。
    二者给出的处方完全不同：(a) 是阈值/预算问题，(b) 是**闭合系统缺破缺源**
    问题。本脚本只做读数，不作处方。

    数学依据：置换等变的演化映射与图自同构群交换 ⇒ 自同构群的轨道是不变集。
    故若初态落在高对称轨道内，演化无法自行离开 —— 这正是"漏斗"的形式表述。

读数（逐帧，只读、无副作用）
    V/E/F/chi/S  —— 拓扑账本（S = Σ(6−deg)）
    wl           —— 1 维 WL 颜色细化后的等价类数。wl=1 表示所有节点在当前
                    局部邻域意义下不可区分（度数一致只是其特例）
    orb          —— 自同构轨道数。orb=1 且 V>1 ⇒ 顶点传递（顶点在全对称群下等价）
    orbmax       —— 最大轨道占全部节点的比例
    iso          —— 若同构于已知对称种子则报名字（tetra / icosa / bipyramid-n）

    relabel=1 另做**重标记不变性**检验：把节点标签整体平移后重跑，逐帧比对
    无标签图是否同构。若某帧起不同构 ⇒ 存在按标签序的隐含仲裁（全局 ID
    在决策链中起了作用，而非纯记账）。

调用（在 src/l0/ 下）
    python l0_symmetry.py selftest=1                    # 验证度量能区分已知结构
    python l0_symmetry.py sweep=1 nframes=24             # 配置扫描
    python l0_symmetry.py seed=patch nframes=30 drive=saturate
    python l0_symmetry.py seed=patch nframes=8 relabel=1 # 重标记不变性

注：本脚本是**诊断工具**，不注册 L0-Ax 断言，也不改动任何帧规则。
    精确自同构枚举在 V 较大或高度正则时可能很慢，故设 cap，并在 V>vmax 时跳过。
"""

import sys
from collections import Counter

from combinatorial_proto import RotNet, SEEDS, seed_bipyramid
from l0_core import L0Core


# ============================================================
# 1. 局部等价类：1 维 WL 颜色细化
# ============================================================
def wl_classes(net):
    """1 维 Weisfeiler–Leman 颜色细化。

    返回 (类数, 最大类占比, 各类大小降序)。颜色只细分（划分单调变细），
    故类数单调不减，循环必终止。
    """
    ids = sorted(net.ids())
    if not ids:
        return 0, 0.0, []
    col = {v: net.deg(v) for v in ids}
    ncol = len(set(col.values()))
    while True:
        sig = {v: (col[v], tuple(sorted(col[w] for w in net.rot[v]))) for v in ids}
        uniq = {s: i for i, s in enumerate(sorted(set(sig.values()), key=repr))}
        new = {v: uniq[sig[v]] for v in ids}
        nnew = len(set(new.values()))
        if nnew == ncol:
            break
        col, ncol = new, nnew
    sizes = sorted(Counter(col.values()).values(), reverse=True)
    return ncol, sizes[0] / len(ids), sizes


# ============================================================
# 2. 自同构轨道
# ============================================================
def _to_nx(net):
    """RotNet → 无标签语义的 nx.Graph（仅作边界转换，不作本体层）。"""
    import networkx as nx

    ids = sorted(net.ids())
    G = nx.Graph()
    G.add_nodes_from(ids)
    for v in ids:
        for w in net.rot[v]:
            if v < w:
                G.add_edge(v, w)
    return G


def automorphism_orbits(net, cap=20000):
    """枚举自同构并按并查集合并轨道。

    返回 (轨道数, 最大轨道占比, 已枚举自同构数, 是否截断)。
    轨道数=1 且 V>1 ⇒ 顶点传递。
    """
    import networkx as nx
    from networkx.algorithms.isomorphism import GraphMatcher

    ids = sorted(net.ids())
    if not ids:
        return 0, 0.0, 0, False
    G = _to_nx(net)
    parent = {v: v for v in ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    cnt, trunc = 0, False
    for m in GraphMatcher(G, G).isomorphisms_iter():
        cnt += 1
        for a, b in m.items():
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra
        if cnt >= cap:
            trunc = True
            break
    sizes = sorted(Counter(find(v) for v in ids).values(), reverse=True)
    return len(sizes), sizes[0] / len(ids), cnt, trunc


# ============================================================
# 3. 参照图：识别漏斗终点
# ============================================================
def _reference_graphs():
    """已知对称结构参照图，按 V 分组。"""
    refs = {}

    def add(name, rot):
        net = RotNet(rot)
        refs.setdefault(net.V(), []).append((name, net))

    add("tetra", SEEDS["tetra"]())
    add("icosa", SEEDS["icosa"]())
    for n in range(4, 31):
        add(f"bipyramid-{n}", seed_bipyramid(n))
    return refs


def iso_name(net, refs):
    """若同构于某参照图则返回其名，否则返回空串。"""
    import networkx as nx

    cands = refs.get(net.V(), ())
    if not cands:
        return ""
    G = _to_nx(net)
    for nm, R in cands:
        if R.E() != net.E():
            continue
        if nx.is_isomorphic(G, _to_nx(R)):
            return nm
    return ""


# ============================================================
# 4. 单帧读数
# ============================================================
def measure(t, net, want_orbits=True, vmax=80, refs=None):
    V, E = net.V(), net.E()
    F = len(net.faces())
    S = sum(6 - net.deg(v) for v in net.ids())
    wl_n, wl_max, _ = wl_classes(net)
    row = {"t": t, "V": V, "E": E, "F": F, "chi": V - E + F, "S": S,
           "wl": wl_n, "wl_max": wl_max, "orb": -1, "orb_max": -1.0,
           "n_auto": 0, "trunc": False, "iso": ""}
    if want_orbits and 1 < V <= vmax:
        o, om, na, tr = automorphism_orbits(net)
        row.update(orb=o, orb_max=om, n_auto=na, trunc=tr)
    if refs is not None and 1 < V <= 40:
        row["iso"] = iso_name(net, refs)
    return row


def run_config(seed_name, nframes, puncture=False, want_orbits=True,
               vmax=80, refs=None, **kw):
    """跑一个配置，返回 (core, rows)；rows[0] 为种子帧，其后每帧一行。"""
    core = L0Core(RotNet(SEEDS[seed_name]()), **kw)
    rows = [measure(0, core.net, want_orbits, vmax, refs)]
    if puncture:
        core.puncture()
        rows.append(measure(0, core.net, want_orbits, vmax, refs))
    for _ in range(nframes):
        core.frame()
        rows.append(measure(core.t, core.net, want_orbits, vmax, refs))
    return core, rows


# ============================================================
# 5. 重标记不变性检验
# ============================================================
_OFFSET = 100000


def _shift(net, off=_OFFSET):
    """节点标签整体平移（RotNet 会据 max(rot)+1 重设 nid，故不会与新生 id 碰撞）。"""
    return RotNet({v + off: [w + off for w in r] for v, r in net.rot.items()})


def relabel_test(seed_name, nframes, **kw):
    """返回首个"无标签图不同构"的帧号 (帧, V_a, V_b)；全程同构则返回 None。"""
    import networkx as nx

    ca = L0Core(RotNet(SEEDS[seed_name]()), **kw)
    cb = L0Core(_shift(RotNet(SEEDS[seed_name]())), **kw)
    for k in range(nframes):
        ca.frame()
        cb.frame()
        ga, gb = _to_nx(ca.net), _to_nx(cb.net)
        if (ga.number_of_nodes() != gb.number_of_nodes()
                or not nx.is_isomorphic(ga, gb)):
            return (k + 1, ca.net.V(), cb.net.V())
    return None


# ============================================================
# 6. 打印
# ============================================================
_HDR = (f"{'t':>4} {'V':>5} {'E':>6} {'F':>6} {'chi':>4} {'S':>5} "
        f"{'wl':>4} {'wlmax':>6} {'orb':>5} {'orbmax':>7} {'auto':>6}  iso")


def _row(r):
    orb = "  -  " if r["orb"] < 0 else f"{r['orb']:5d}"
    obm = "   -   " if r["orb_max"] < 0 else f"{r['orb_max']:7.3f}"
    au = "     -" if r["n_auto"] == 0 else f"{r['n_auto']:6d}"
    tr = "+" if r["trunc"] else " "
    return (f"{r['t']:4d} {r['V']:5d} {r['E']:6d} {r['F']:6d} {r['chi']:4d} "
            f"{r['S']:5d} {r['wl']:4d} {r['wl_max']:6.3f} {orb} {obm} "
            f"{au}{tr}  {r['iso'] or '-'}")


def _sample(rows, picks=(0, 1, 2, 3, 5, 8, 13, 21, 34)):
    idx = sorted({i for i in picks if i < len(rows)} | {len(rows) - 1})
    return [rows[i] for i in idx]


def verdict(rows):
    """把读数翻成结论（只描述现象，不给处方）。"""
    last = rows[-1]
    V0, V = rows[0]["V"], last["V"]
    msgs = []
    if V <= 4:
        msgs.append(f"节点数漏斗 V {V0}→{V}（≤4）")
    if last["V"] > 1 and last["orb"] == 1:
        msgs.append("顶点传递（仅 1 个自同构轨道）")
    if last["V"] > 1 and last["wl"] == 1:
        msgs.append("WL 类数=1（全部节点局部不可区分）")
    if last["orb"] == 1 and last["wl"] == 1 and last["V"] > 1:
        msgs.append("⇒ 构型漏斗成立")
    elif V <= 4:
        msgs.append("⇒ 节点数漏斗成立")
    if last["iso"]:
        msgs.append(f"终点同构于 {last['iso']}")
    if not msgs:
        msgs.append(f"未见漏斗：V {V0}→{V}，WL {rows[0]['wl']}→{last['wl']}，"
                    f"轨道 {rows[0]['orb']}→{last['orb']}")
    return "；".join(msgs)


# ============================================================
# 7. 配置扫描
# ============================================================
CONFIGS = [
    ("tetra·slack",    "tetra", {"dmin": 3, "drive": "slack"}),
    ("tetra·saturate", "tetra", {"dmin": 3, "drive": "saturate"}),
    ("icosa·slack",    "icosa", {"dmin": 3, "drive": "slack"}),
    ("icosa·saturate", "icosa", {"dmin": 3, "drive": "saturate"}),
    ("patch·slack",    "patch", {"dmin": 3, "drive": "slack"}),
    ("patch·saturate", "patch", {"dmin": 3, "drive": "saturate"}),
    ("patch·dense",    "patch", {"dmin": 3, "drive": "slack", "vminus": "dense"}),
    ("patch·gap",      "patch", {"dmin": 3, "drive": "slack", "vplus": "gap"}),
    ("patch·wallk",    "patch", {"dmin": 3, "drive": "slack", "wallk": "auto"}),
    ("patch·puncture", "patch", {"dmin": 3, "drive": "slack", "puncture": True}),
    ("patch·dmin2",    "patch", {"dmin": 2, "drive": "slack"}),
]


def _print_sweep(nframes, want_orbits, vmax, refs):
    print("=" * 92)
    print(f"[L0 对称漏斗诊断] 配置扫描  nframes={nframes}")
    print(_HDR)
    print("-" * 92)
    for name, seed, kw in CONFIGS:
        kw = dict(kw)
        puncture = bool(kw.pop("puncture", False))
        try:
            _, rows = run_config(seed, nframes, puncture=puncture,
                                 want_orbits=want_orbits, vmax=vmax, refs=refs)
        except Exception as e:            # 配置本身不合法时不中断整轮扫描
            print(f"  {name:16s} !! {type(e).__name__}: {e}")
            continue
        print(f"-- {name:16s} {len(rows)} 帧")
        for r in _sample(rows):
            print("  " + _row(r))
        print(f"   → {verdict(rows)}")
    print("=" * 92)


# ============================================================
# 8. 自检：验证度量确实能区分已知结构
# ============================================================
def selftest():
    refs = _reference_graphs()
    print("=" * 92)
    print("[l0_symmetry selftest] 度量判别力验证")
    print(_HDR)
    print("-" * 92)
    ok_all = True

    def chk(name, net, wl_exp=None, orb_exp=None, iso_exp=None):
        nonlocal ok_all
        r = measure(0, net, True, 200, refs)
        good = True
        if wl_exp is not None and r["wl"] != wl_exp:
            good = False
        if orb_exp is not None and r["orb"] != orb_exp:
            good = False
        if iso_exp is not None and r["iso"] != iso_exp:
            good = False
        ok_all &= good
        print(("  ok  " if good else "  FAIL") + " " + _row(r)
              + f"   ({name})")

    chk("tetra V=4", RotNet(SEEDS["tetra"]()), 1, 1, "tetra")
    chk("octa V=6", RotNet(seed_bipyramid(4)), 1, 1, "bipyramid-4")
    chk("bipyramid-5 V=7", RotNet(seed_bipyramid(5)), 2, 2, "bipyramid-5")
    chk("icosa V=12", RotNet(SEEDS["icosa"]()), 1, 1, "icosa")
    chk("patch-2 V=19", RotNet(SEEDS["patch"]()))

    print("-" * 92)
    print("  判据：顶点传递结构(tetra/octa/icosa) 应 wl=1 orb=1；"
          "双锥-5 应 wl=2 orb=2（两极与赤道不同）；patch-2 应 wl≥2")
    print("  " + ("PASS" if ok_all else "FAIL"))
    print("=" * 92)
    return ok_all


# ============================================================
# 9. 入口
# ============================================================
def _kw_from(kv):
    """从命令行构造 L0Core 参数。"""
    kw = {"cap": int(kv.get("cap", 64)),
          "dmin": int(kv.get("dmin", 3)),
          "drive": kv.get("drive", "slack"),
          "pairing": kv.get("pairing", "none"),
          "vminus": kv.get("vminus", "dangling"),
          "vplus": kv.get("vplus", "any"),
          "kappa": int(kv.get("kappa", 6))}
    wk = kv.get("wallk", "")
    if wk in ("", "0"):
        kw["wallk"] = None
    elif wk == "auto":
        kw["wallk"] = "auto"
    else:
        kw["wallk"] = int(wk)
    return kw


def main():
    kv = {}
    for a in sys.argv[1:]:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v

    if kv.get("selftest", "0") == "1":
        selftest()
        return

    nframes = int(kv.get("nframes", 24))
    want_orbits = kv.get("orbits", "1") == "1"
    vmax = int(kv.get("vmax", 80))
    refs = _reference_graphs()

    if kv.get("sweep", "0") == "1":
        _print_sweep(nframes, want_orbits, vmax, refs)
        return

    if kv.get("relabel", "0") == "1":
        seed = kv.get("seed", "patch")
        kw = _kw_from(kv)
        print("=" * 92)
        print(f"[L0 重标记不变性] seed={seed} nframes={nframes} "
              f"标签平移 +{_OFFSET}")
        print("=" * 92)
        r = relabel_test(seed, nframes, **kw)
        if r is None:
            print(f"  全程 {nframes} 帧无标签图同构 ⇒ 标签纯记账，"
                  f"决策链不含按标签序的仲裁")
        else:
            k, va, vb = r
            print(f"  第 {k} 帧起不同构（V: {va} vs {vb}）⇒ 存在按标签序的"
                  f"隐含仲裁，全局 ID 参与了决策")
        print("=" * 92)
        return

    seed = kv.get("seed", "patch")
    kw = _kw_from(kv)
    puncture = kv.get("puncture", "0") == "1"
    core, rows = run_config(seed, nframes, puncture=puncture,
                            want_orbits=want_orbits, vmax=vmax, refs=refs)
    print("=" * 92)
    print(f"[L0 对称漏斗] seed={seed} nframes={nframes} "
          f"{' '.join(f'{k}={v}' for k, v in kw.items())}"
          f"{' puncture' if puncture else ''}")
    print(_HDR)
    print("-" * 92)
    for r in rows:
        print(_row(r))
    print("-" * 92)
    print(f"→ {verdict(rows)}")
    print(f"  state_hash={core.state_hash()}")
    print("=" * 92)


if __name__ == "__main__":
    main()
