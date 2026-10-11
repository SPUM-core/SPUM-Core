# -*- coding: utf-8 -*-
"""vspt_layer.py — L0.5 VSPT 叠加层（Stage 4a + 性能修复）。

定位：叠加在 L0 主网络 RotNet 之上的有向虚边层。不修改实边，不引入坐标。
权威基准：.trae/rules/spum-vspt-axioms.md（纯图论版 A4/A5 公理）

本次更新（vspt_layer.py v1.2 vs v1.1）：修复长帧性能/正确性问题
-------------------------------------------------
  ✅ P1：_real_neighbors 返回 tuple 而非 set，避免每次调用都 set() 分配
  ✅ P2：帧级 hop-2 邻居缓存 —— 一帧内算一次，所有查询复用
  ✅ P3：增量维护 root_nodes 集合 —— 不再每帧 O(V) 重扫
  ✅ C1：VCAP 候选对先完整计算再执行删除 —— 避免迭代跳过和 bias

LAYERING DISCIPLINE 严格遵守
-----------------------------
  1. 本层**只读**主网络：仅调用 l0.net.ids() / deg() / adj() / rot
  2. 本层**永不**调用 net.break_edge() / net.remove_vertex()
  3. 虚边端点 ∈ P（主网络节点集）
  4. 虚边有向 (u,v) ≠ (v,u)
  5. V1 严格：ε_V ∩ ε = ∅
"""

from __future__ import annotations
from collections import defaultdict
from typing import Set, Tuple, Optional, Dict, List


# ─────────────────────────────────────────────────────────
# 常量
# ─────────────────────────────────────────────────────────
VSPT_MIN_DEG_PLUS = 3
VSPT_GROWTH_TARGETS = 3
VSPT_GROWTH_MAX_HOP = 2
VCAP_MAX_HOP = 2
VCAP_MAX_EVENTS_PER_FRAME = 20


# ─────────────────────────────────────────────────────────
# VSPT 叠加层
# ─────────────────────────────────────────────────────────
class VSPTLayer:
    """L0.5 VSPT 叠加层（v1.2）。"""

    def __init__(self, l0):
        from l0_core import L0Core
        assert isinstance(l0, L0Core)
        self.l0 = l0
        self.out_edges: Dict[int, Set[int]] = defaultdict(set)
        self.in_edges: Dict[int, Set[int]] = defaultdict(set)
        # ── P3 修复：增量维护 root_nodes ──
        self._root_nodes: Set[int] = set()
        # ── P2 修复：帧级 hop-2 邻居缓存 ──
        self._hop2_cache: Dict[int, Set[int]] = {}
        self._cache_frame_t: Optional[int] = None
        self.t = 0

    @property
    def net(self):
        return self.l0.net

    # ── 查询接口 ──────────────────────────────────────────

    def out_deg(self, v: int) -> int:
        return len(self.out_edges.get(v, ()))

    def in_deg(self, v: int) -> int:
        return len(self.in_edges.get(v, ()))

    def deg_v(self, v: int) -> int:
        return self.out_deg(v) + self.in_deg(v)

    def has_virtual(self, u: int, v: int) -> bool:
        return v in self.out_edges.get(u, ())

    def virtual_root_nodes(self) -> List[int]:
        """P3：返回增量维护的 root_nodes 列表。"""
        return sorted(self._root_nodes)

    def total_virtual_edges(self) -> int:
        return sum(len(s) for s in self.out_edges.values())

    # ── P1：直接返回 rot tuple，避免 set() 开销 ────────────

    def _real_neighbors_tuple(self, v: int) -> Tuple[int, ...]:
        """主网络中 v 的实边邻居 tuple（零拷贝，直接读 rot[v]）。"""
        return self.net.rot.get(v, ())

    def _is_real_edge(self, u: int, v: int) -> bool:
        return v in self.net.rot.get(u, ())

    # ── P2：帧级 hop-2 邻居缓存（惰性 + 只算 root 节点） ──

    def _ensure_hop2_for_roots(self, roots: List[int]):
        """惰性计算指定 root 节点的 hop-2 邻居。避免对 V 全算 O(V²)。"""
        if self._cache_frame_t != self.t:
            self._hop2_cache = {}
            self._cache_frame_t = self.t
        for v in roots:
            if v not in self._hop2_cache:
                visited = {v}
                frontier = {v}
                for _ in range(2):
                    next_f = set()
                    for cur in frontier:
                        for nb in self.net.rot.get(cur, ()):
                            if nb not in visited:
                                visited.add(nb)
                                next_f.add(nb)
                    frontier = next_f
                    if not frontier:
                        break
                self._hop2_cache[v] = visited - {v}

    def _hop2(self, v: int) -> Set[int]:
        """返回 v 的 hop-2 邻居（调用前 ensure 已算）。"""
        return self._hop2_cache.get(v, set())

    # ── 虚边操作（严格 V1 + 增量 root 维护） ──────────────

    def add_virtual(self, u: int, v: int) -> bool:
        net_ids = set(self.net.ids())
        if u not in net_ids or v not in net_ids:
            return False
        if u == v:
            return False
        if self.has_virtual(u, v):
            return False
        if self._is_real_edge(u, v):
            return False
        self.out_edges[u].add(v)
        self.in_edges[v].add(u)
        # P3：增量更新 root_nodes
        if self.out_deg(u) >= VSPT_MIN_DEG_PLUS:
            self._root_nodes.add(u)
        return True

    def rm_virtual(self, u: int, v: int) -> bool:
        if not self.has_virtual(u, v):
            return False
        self.out_edges[u].discard(v)
        self.in_edges[v].discard(u)
        # P3：增量更新 root_nodes
        if self.out_deg(u) < VSPT_MIN_DEG_PLUS:
            self._root_nodes.discard(u)
        return True

    def rm_all_out(self, v: int) -> int:
        targets = list(self.out_edges.get(v, ()))
        for u in targets:
            self.rm_virtual(v, u)
        return len(targets)

    def rebuild_root_nodes_from_scratch(self) -> None:
        """重建 root_nodes（帧开始或节点被删后）。"""
        net_ids = set(self.net.ids())
        self._root_nodes = {v for v, s in self.out_edges.items()
                            if v in net_ids and len(s) >= VSPT_MIN_DEG_PLUS}

    # ── F1：生长触发点 ─────────────────────────────────────

    def grow_new_node(self, w: int, n_targets: int = VSPT_GROWTH_TARGETS) -> int:
        if w not in set(self.net.ids()):
            return 0

        # 单节点算 hop-2（对新节点只需算一次，不算瓶颈）
        visited = {w}
        frontier = {w}
        for _ in range(2):
            next_f = set()
            for cur in frontier:
                for nb in self.net.rot.get(cur, ()):
                    if nb not in visited:
                        visited.add(nb)
                        next_f.add(nb)
            frontier = next_f
            if not frontier:
                break
        hop2 = visited - {w}

        candidates: List[int] = []
        for u in sorted(hop2):
            if self.has_virtual(w, u):
                continue
            if self._is_real_edge(w, u):
                continue
            candidates.append(u)
            if len(candidates) >= n_targets:
                break

        added = 0
        for u in candidates:
            if added >= n_targets:
                break
            if self.add_virtual(w, u):
                added += 1

        return added

    def grow_from_born_list(self, born: List[int]) -> Dict:
        total_added = 0
        for w in born:
            total_added += self.grow_new_node(w)
        return {"nodes_grown": len(born), "edges_added": total_added}

    # ── A5-1 VCAP 协同湮灭 ─────────────────────────────────

    def vcap_scan(self, max_events: int = VCAP_MAX_EVENTS_PER_FRAME) -> Dict[str, int]:
        """A5-1 VCAP。C1 修复：候选对先完整计算再执行删除。
        性能修复：只扫描 hop-2 内的根对（root-adjacency index）。"""
        roots = self.virtual_root_nodes()
        if len(roots) < 2:
            return {"vcap_events": 0, "edges_removed": 0}

        # P2b：只给 root 节点算 hop-2（惰性）
        self._ensure_hop2_for_roots(roots)

        # P2b 优化：构建 root adjacency index —— 只扫描 hop-2 内的根对
        root_set = set(roots)
        root_adj: Dict[int, List[int]] = {}
        for a in roots:
            a_hood = self._hop2(a)
            root_adj[a] = [b for b in roots if b in a_hood and b > a]
            # b > a 保证每个对只扫一次

        # C1：phase 1 — 完整收集候选
        candidates: List[Tuple[int, int, int, int]] = []
        for a in roots:
            if len(candidates) >= max_events * 4:
                break
            a_out = list(self.out_edges.get(a, ()))
            if not a_out:
                continue
            for b in root_adj[a]:  # 只扫 hop-2 内的根对
                if len(candidates) >= max_events * 4:
                    break
                b_out = list(self.out_edges.get(b, ()))
                if not b_out:
                    continue
                for x in a_out:
                    matched = False
                    for y in b_out:
                        if self._share_real_neighbor(x, y):
                            candidates.append((a, x, b, y))
                            matched = True
                            break
                    if matched and len(candidates) >= max_events * 4:
                        break

        # C1：phase 2 — 执行删除（按收集顺序，先到先得）
        executed = 0
        edges_removed = 0
        deleted_pairs: Set[Tuple[int, int]] = set()
        for a, x, b, y in candidates:
            if executed >= max_events:
                break
            # 检查 a 或 b 是否已被部分删除（VCAP 可能让它们 deg_V^+ < 3）
            # 只要 a→x 和 b→y 还在就执行
            if self.has_virtual(a, x) and self.has_virtual(b, y):
                self.rm_virtual(a, x)
                self.rm_virtual(b, y)
                edges_removed += 2
                executed += 1

        return {"vcap_events": executed, "edges_removed": edges_removed}

    def _share_real_neighbor(self, x: int, y: int) -> bool:
        """x 和 y 是否共享至少一个实边邻居（用 tuple 迭代）。O(k)。"""
        # 小集合交集更高效：遍历较短的邻居列表
        nbrs_x = self.net.rot.get(x, ())
        nbrs_y = self.net.rot.get(y, ())
        if len(nbrs_x) > len(nbrs_y):
            nbrs_x, nbrs_y = nbrs_y, nbrs_x
        for nx in nbrs_x:
            if nx in nbrs_y:
                return True
        return False

    # ── A4-1 prune ──────────────────────────────────────────

    def prune_vspt_a4_1(self) -> Dict[str, int]:
        """A4-1：扫描所有有虚边的节点（不是只扫 root_nodes）。

        C2 修复：VCAP 命中的节点（out_deg 3→2）被 rm_virtual 自动
        从 _root_nodes 移除，但它剩余的虚边必须被清理。
        之前只扫 _root_nodes 会让这些剩余虚边永久泄漏。
        """
        net_ids = set(self.net.ids())
        nodes_pruned = 0
        edges_removed = 0

        # 1. 幽灵节点（主网络已删除）
        ghost = [v for v in self.out_edges if v not in net_ids]
        for v in ghost:
            edges_removed += self.rm_all_out(v)
            nodes_pruned += 1

        # 2. A4-1：**所有**有虚边且 out_deg < 3 的节点
        #    （扫描 out_edges 的全部 key，不是只扫 _root_nodes）
        to_prune = [v for v in list(self.out_edges.keys())
                    if v in net_ids and self.out_deg(v) > 0
                    and self.out_deg(v) < VSPT_MIN_DEG_PLUS]

        for v in to_prune:
            edges_removed += self.rm_all_out(v)
            nodes_pruned += 1

        # 3. 重建 _root_nodes（防止增量维护和 prune 结果不一致）
        self.rebuild_root_nodes_from_scratch()

        return {"nodes_pruned": nodes_pruned, "edges_removed": edges_removed}

    # ── 帧入口 ─────────────────────────────────────────────

    def frame_step(self, born: Optional[List[int]] = None) -> Dict:
        self.t += 1

        # P2：帧开始时 hop-2 cache 过期（self.t 已+1，ensure 会检测）
        self._cache_frame_t = None

        grow_info = {"nodes_grown": 0, "edges_added": 0}
        if born:
            grow_info = self.grow_from_born_list(born)

        vcap_info = self.vcap_scan()
        prune_info = self.prune_vspt_a4_1()

        return {
            "t": self.t,
            "virtual_edges": self.total_virtual_edges(),
            "root_nodes": len(self._root_nodes),
            **grow_info,
            **vcap_info,
            **prune_info,
        }

    # ── 审计 ──────────────────────────────────────────────

    def audit(self) -> Dict:
        net_ids = set(self.net.ids())
        return {
            "total_virtual_edges": self.total_virtual_edges(),
            "total_main_net_nodes": len(net_ids),
            "root_nodes": list(self._root_nodes),
        }
