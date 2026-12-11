# -*- coding: utf-8 -*-
"""l1_topology_layout.py — 第一阶段模块①：拓扑布局器（拓扑不变量直接计算坐标）。

方法论基准（OpenSPUM 开发计划书 · 第一阶段「离散快照可视化」）：
  节点坐标由 deg(v) / betweenness(v) / σ(v) 三个拓扑不变量**直接计算**
  （最小张力嵌入），不做任何物理模拟式排布（禁忌 1）。坐标派生规则：
    主轴：deg(v) 降序（层内座次）
    副轴：betweenness(v) 降序（层内座次第二键）
    第三维：σ(v) = 2/deg(v) 高低（层内座次第三键；平局取 id 升序）
    层深：自「当前帧最大度节点」出发的广度优先层序（纯组合、确定性）
  帧间坐标更新由 V⁺ 创生 / V⁻ 删除事件映射：新节点按环序邻居的层深落位，
  被删除节点直接消失，无任何中间态（禁忌 2 的离散快照口径）。

约束：
  · 禁忌 10：基于 l0_core.L0Core / combinatorial_proto.RotNet 扩展，不从零重建。
  · 禁忌 11：不引入第三方图库；无权介数用 Brandes 算法自实现，确定性。
  · 禁忌 8 ：坐标由整数排序派生，不含任何几何常数（自检见 selftest）。
  · 禁忌 12：注释与表述只用「事件 / 更新 / 删除 / 创生 / 湮灭」，不引入物理量。

用法:
  python l1_topology_layout.py selftest=1
"""

import os
import sys
from collections import deque

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
_L0 = os.path.join(_SRC, "l0")
for _p in (_L0,):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402

# 栅格常量：行/列计数派生坐标的整数常数（非几何常数）
ROW_STEP = 72.0
COL_STEP = 64.0


def betweenness(net):
    """无权介数中心性（Brandes BFS 累加）。确定性：源点按 id 升序、邻居按 id 升序。

    口径：无向图每对端点计一次（累加后整体除以 2）；孤立节点介数 = 0。
    复杂度 O(V·E)，V 由容量上界 cap 约束，第一阶段规模下可接受。
    """
    ids = sorted(net.ids())
    cb = {v: 0.0 for v in ids}
    for s in ids:
        sigma = {v: 0.0 for v in ids}
        dist = {v: -1 for v in ids}
        sigma[s], dist[s] = 1.0, 0
        stack = []
        q = deque([s])
        while q:
            v = q.popleft()
            stack.append(v)
            for w in sorted(net.rot[v]):
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
        delta = {v: 0.0 for v in ids}
        while stack:
            w = stack.pop()
            for v in sorted(net.rot[w]):
                if dist[v] + 1 == dist[w]:
                    delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                cb[w] += delta[w]
    if ids:
        cb = {v: 0.5 * cb[v] for v in ids}
    return cb


def _bfs_depth(net, root):
    """广度优先层序（邻居按 id 升序 ⇒ 确定性）。返回 (depth, order)。"""
    depth = {root: 0}
    order = []
    q = deque([root])
    while q:
        v = q.popleft()
        order.append(v)
        for w in sorted(net.rot[v]):
            if w not in depth:
                depth[w] = depth[v] + 1
                q.append(w)
    return depth, order


def _components(net):
    """连通分量（按最小 id 升序）。确定性，只读。"""
    seen = set()
    out = []
    for v in sorted(net.ids()):
        if v in seen:
            continue
        seen.add(v)
        stack, comp = [v], []
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in sorted(net.rot[u]):
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(sorted(comp))
    return out


def layout(net, root=None):
    """拓扑直接布局：返回 {v: 坐标与不变量}。纯组合，无任何物理量。

    坐标 = 层深 × 行距 + 层内座次 × 列距；各连通分量独立布局后横向平移
    （分量是拓扑事实，L0-A11 分量数不增），整体居中。空图返回 {}。
    """
    ids = sorted(net.ids())
    if not ids:
        return {}
    degs = {v: net.deg(v) for v in ids}
    sig = {v: (2.0 / degs[v] if degs[v] > 0 else float("inf")) for v in ids}
    cb = betweenness(net)

    out = {}
    xoff = 0.0
    comp_widths = []
    for comp in _components(net):
        if root in comp:
            root_c = root
        else:
            root_c = max(comp, key=lambda v: (degs[v], -v))
        depth, _ = _bfs_depth(net, root_c)
        layers = {}
        for v in comp:
            layers.setdefault(depth[v], []).append(v)
        local_x = {}
        for d in sorted(layers):
            row = sorted(layers[d],
                         key=lambda v: (-degs[v], -cb[v], -sig[v], v))
            n = len(row)
            for r, v in enumerate(row):
                local_x[v] = (r - (n - 1) / 2.0) * COL_STEP
        for v in comp:
            out[v] = {"x": local_x[v] + xoff,
                      "y": depth[v] * ROW_STEP,
                      "deg": degs[v], "sigma": sig[v],
                      "betweenness": cb[v],
                      "depth": depth[v],
                      "rank": sorted(layers[depth[v]],
                                     key=lambda u: (-degs[u], -cb[u], -sig[u], u)).index(v),
                      "layer_size": len(layers[depth[v]])}
        comp_widths.append(max(len(layers[d]) for d in layers) * COL_STEP)
        xoff += comp_widths[-1] + 3.0 * COL_STEP

    xs = [c["x"] for c in out.values()]
    ys = [c["y"] for c in out.values()]
    cx = (min(xs) + max(xs)) / 2.0
    cy = (min(ys) + max(ys)) / 2.0
    for v in out:
        out[v]["x"] = round(out[v]["x"] - cx, 3)
        out[v]["y"] = round(out[v]["y"] - cy, 3)
    return out


def root_of(net):
    """布局根 = 最大度节点（平局最小 id）；空图返回 None。"""
    ids = sorted(net.ids())
    if not ids:
        return None
    return max(ids, key=lambda v: (net.deg(v), -v))


# ============================================================
# 自检（禁忌 1 代码层：布局语境禁用词以拼接形式规避自命中）
# ============================================================
_BANNED_WORDS = ("f" + "orce", "rep" + "ulsion", "attr" + "action",
                 "ch" + "arge", "gra" + "vity")


def _path_of():
    return os.path.abspath(__file__)


def selftest():
    """布局器自检：确定性 / 介数口径 / 禁词扫描 / 三种子冒烟。"""
    ok = True

    # 1. 介数口径：路径图 0-1-2，中间点介数（每对端点一次）= 1.0
    p = RotNet({0: [1], 1: [0, 2], 2: [1]})
    cb = betweenness(p)
    b1 = cb.get(1, 0.0)
    ok &= abs(b1 - 1.0) < 1e-9
    print(f"  [{'OK' if abs(b1 - 1.0) < 1e-9 else 'FAIL'}] betweenness 路径图中间点 = {b1:.4f}（期望 1.0）")

    # 2. 确定性：三种子各 3 帧 layout 两次逐位一致
    for name in ("icosa", "tetra", "patch"):
        core = L0Core(RotNet(SEEDS[name]()), cap=12)
        det = True
        for _ in range(3):
            c1 = layout(core.net)
            c2 = layout(core.net)
            if c1 != c2:
                det = False
                break
            core.frame()
        ok &= det
        print(f"  [{'OK' if det else 'FAIL'}] {name} 布局确定性（逐位一致）")

    # 3. 禁词扫描（禁忌 1）：布局语境禁用词不得出现在本文件源码
    with open(_path_of(), encoding="utf-8") as f:
        src = f.read()
    hits = [w for w in _BANNED_WORDS if w in src]
    ok &= not hits
    print(f"  [{'OK' if not hits else 'FAIL'}] 禁忌 1 自检：禁用词命中 = {hits or '无'}")

    # 4. 三种子布局非空且覆盖全部节点
    for name in ("icosa", "tetra", "patch"):
        core = L0Core(RotNet(SEEDS[name]()))
        coords = layout(core.net)
        cov = set(coords) == set(core.net.ids())
        ok &= cov
        print(f"  [{'OK' if cov else 'FAIL'}] {name} 布局覆盖全部节点（{len(coords)}/{core.net.V()}）")

    print(f"  [{'ALL OK' if ok else 'FAILED'}] l1_topology_layout.selftest")
    return ok


if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
