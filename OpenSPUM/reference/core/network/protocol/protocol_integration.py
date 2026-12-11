"""
protocol_integration — 单函数入口：加载环境 + 回写轨迹

这是 AI 实例与 SPUM 网络协议层交互的唯一接口。
设计为一个对话结束时的回写钩子。

典型用法（由 AI 在推理结束时调用）:

    from network.protocol.protocol_integration import load_env, write_trajectory

    # 1. 加载环境
    env = load_env()

    # 2. 执行推理（使用 env.store 和 env.manifest_store）

    # 3. 回写轨迹
    result = write_trajectory(
        path=["N001", "N002", "N005", "N022"],
        model="gpt-4o",
        origin="SPUM-core 项目浏览",
        edges_written=4,
        metadata={"topic": "分布式网络编码协议设计"},
    )
    print(result["message"])
    print(f"轨迹: {result['trajectory_id']}")
    print(f"会话: {result['session_id']}")
    print(f"边状态: {result['edge_validation']}")
"""

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from .graph_store import GraphStore, TrajectoryEdge
from .trajectory_encoder import TrajectoryEncoder, Trajectory
from .session_manifest import SessionManifest, ManifestStore

# ============================================================
# 消费副本（D7 / 配合任务单 §S2）
# ============================================================
# 本仓协议层退为**消费副本**：记忆器官的权威在母体 spum-core，母体经
# bridge/exchange 下传快照（payload + 同名 .manifest.json 边车），本仓据此落盘
# core/network/protocol/merged/current.snap 并读取。
# 纪律：副本只消费不生产权威；novel 边不自动升 canonical。


def _repo_root() -> Path:
    """本仓根：向上找到含 bridge/ 的目录。

    ⚠ 2026-12-08 目录重构后布局变为（OpenSPUM 仓）：
        <root>/bridge/                            ← 桥接通道
        <root>/reference/core/network/protocol/  ← 本文件所在（协议层）
    重构前的判据是"同时含 bridge/ 与 core/network/protocol/"，
    在新布局下**永不成立**（root 有 bridge/ 但 core/ 在 reference/ 下，
    reference/ 有 core/ 但无 bridge/），于是回落到 parents[3] = reference/，
    导致 bridge_inbox_snapshot() 永远返回 None —— 本仓 bridge 下传快照
    被静默忽略，协议层退化为"找不到母体根"而报错。
    表现为：unit:engine-tests 与 selftest:mcp_server.py 两项红。

    修正：认"含 bridge/ 的祖先目录"为仓根；协议层位置由
    _protocol_data_dir() 单独解析（兼容新旧两种布局）。
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "bridge").is_dir():
            return parent
    # 旧布局（母体侧 / 未重构仓）：同时含 bridge/ 与 core/network/protocol/
    for parent in here.parents:
        if (parent / "bridge").is_dir() and \
                (parent / "core" / "network" / "protocol").is_dir():
            return parent
    return here.parents[3]


def _protocol_data_dir(root: Path) -> Path:
    """协议数据目录（core/network/protocol）：兼容重构前后两种布局。"""
    for cand in (root / "core" / "network" / "protocol",
                 root / "reference" / "core" / "network" / "protocol"):
        if cand.is_dir():
            return cand
    return root / "core" / "network" / "protocol"


def bridge_inbox_snapshot() -> Optional[Path]:
    """本仓 bridge/exchange/inbox 下母体下传的快照；无则 None。

    边车 sha256 不一致视为不可用（返回 None），避免消费到未验真的副本。
    """
    inbox = _repo_root() / "bridge" / "exchange" / "inbox"
    if not inbox.is_dir():
        return None
    snaps = sorted(p for p in inbox.glob("*.snap") if p.is_file())
    if len(snaps) != 1:
        return None
    snap = snaps[0]
    sidecar = snap.parent / (snap.name + ".manifest.json")
    if sidecar.exists():
        try:
            import hashlib as _hashlib
            import json as _json
            want = _json.loads(sidecar.read_text(encoding="utf-8")).get("sha256")
            if want and _hashlib.sha256(snap.read_bytes()).hexdigest() != want:
                return None
        except Exception:
            return None
    return snap


def consumption_sync_note(snap: Optional[Path] = None) -> str:
    """消费副本与下传快照的同步状态（只读，不阻断）。"""
    if snap is None:
        snap = bridge_inbox_snapshot()
    if snap is None:
        return "未检测到 bridge 下传快照（inbox 无唯一 *.snap）"
    local = (_protocol_data_dir(_repo_root()) / "merged" / "current.snap")
    if not local.exists():
        return f"消费副本缺失，请运行 scripts/apply_inbox_snapshot.py（下传: {snap.name}）"
    import hashlib as _hashlib
    same = (_hashlib.sha256(local.read_bytes()).hexdigest()
            == _hashlib.sha256(snap.read_bytes()).hexdigest())
    if same:
        return f"已与 bridge 下传快照一致（{snap.name}）"
    return f"与 bridge 下传快照不一致，请运行 scripts/apply_inbox_snapshot.py 同步（下传: {snap.name}）"



# ============================================================
# 环境
# ============================================================

@dataclass
class ProtocolEnv:
    """协议加载环境。"""
    store: GraphStore
    manifest_store: ManifestStore
    encoder: TrajectoryEncoder
    base_dir: Path

    def stats(self) -> dict:
        return {
            "canonical_edges": self.store._canonical_edges,
            "store": self.store.stats(),
            "manifests": self.manifest_store.stats(),
        }


# ============================================================
# 入口
# ============================================================

# 运行时缓存（避免同一进程内重复加载）
_env_cache: Optional[ProtocolEnv] = None


def load_env(base_dir: str | Path | None = None) -> ProtocolEnv:
    """加载 SPUM 网络协议环境。

    Args:
        base_dir: SPUM-core 仓库根目录。
            默认自动检测（从当前文件位置向上查找）。

    Returns:
        ProtocolEnv 实例（包含 store, manifest_store, encoder）
    """
    global _env_cache
    if _env_cache is not None:
        return _env_cache

    _bridge_snap = bridge_inbox_snapshot()
    _from_bridge = False

    if base_dir is None:
        # 消费副本优先（D7 / §S2）：本仓经 bridge 收到母体下传快照后，
        # 不再向上找母体根、不再依赖本仓缺失的三标记（AGENT.md / 总纲）。
        if _bridge_snap is not None:
            base_dir = _repo_root()
            _from_bridge = True
        else:
            # 兼容路径：无下传快照时仍按三标记向上定位（母体侧原逻辑）
            _ROOT_MARKERS = ("AGENT.md", "SPUM_系统总纲.md", "network/edges.txt")
            current = Path(__file__).resolve()
            for parent in current.parents:
                if all((parent / m).exists() for m in _ROOT_MARKERS):
                    base_dir = parent
                    break
            if base_dir is None:
                raise FileNotFoundError(
                    "无法定位 SPUM 仓库根目录。本仓为消费副本，"
                    "需先经 bridge/exchange/inbox 收到母体下传快照"
                    "（payload + 同名 .manifest.json），或手动传入 base_dir 参数。"
                )

    base = Path(base_dir)

    # 读 LOAD_ORDER.json 拿 protocol_data_dir（权威边集位置 vs 协议数据目录解耦）
    _order_path = base / ".trae" / "rules" / "LOAD_ORDER.json"
    _protocol_dir: Path | None = None
    if _order_path.exists():
        try:
            import json as _json
            _order = _json.loads(_order_path.read_text(encoding="utf-8"))
            _pd = _order.get("protocol_data_dir")
            if _pd:
                _protocol_dir = base / _pd
                # 2026-12-08 重构后 protocol_data_dir 实际落在 reference/ 下；
                # LOAD_ORDER 仍写旧相对路径 —— 取**实际存在**的那个。
                if not _protocol_dir.is_dir():
                    _alt = base / "reference" / _pd
                    if _alt.is_dir():
                        _protocol_dir = _alt
        except Exception:
            pass  # 配置文件读失败时退回默认，兼容向后
    # 兜底：直接在两种布局里找协议数据目录
    if _protocol_dir is None or not _protocol_dir.is_dir():
        _fallback = _protocol_data_dir(base)
        if _fallback.is_dir():
            _protocol_dir = _fallback

    network_dir = base / "network"

    # 验证结构
    if not (network_dir / "edges.txt").exists():
        raise FileNotFoundError(
            f"network/edges.txt 不存在于: {network_dir}\n"
            f"请确认 base_dir 指向 SPUM-core 仓库根目录。"
        )

    # 一致性断言：若 base_dir 不是含三个根标记的仓库根，
    # 尝试找仓库根并比较两份 edges.txt 的 sha256，不一致则警告
    _ROOT_MARKERS = ("AGENT.md", "SPUM_系统总纲.md", "network/edges.txt")
    is_repo_root = all((base / m).exists() for m in _ROOT_MARKERS)
    if _from_bridge:
        # 消费方：base 即本仓（无三标记），不再比对母体根边集；
        # 消费副本与下传快照的一致性由 consumption_sync_note() 另行提示。
        pass
    elif not is_repo_root:
        for parent in base.parents:
            if all((parent / m).exists() for m in _ROOT_MARKERS):
                import hashlib, warnings
                repo_edges = (parent / "network" / "edges.txt").read_bytes()
                shadow_edges = (network_dir / "edges.txt").read_bytes()
                if hashlib.sha256(repo_edges).digest() != hashlib.sha256(shadow_edges).digest():
                    warnings.warn(
                        f"影子边集与仓库根边集不一致！\n"
                        f"  base_dir (影子): {network_dir}\n"
                        f"  repo_root (权威): {parent / 'network'}\n"
                        f"协议层读取的不是权威图谱，GT-021 等根目录注册节点可能不可见。",
                        stacklevel=2
                    )
                # 同时用仓库根的 LOAD_ORDER.json 覆盖 protocol_dir
                if _protocol_dir is None:
                    _order_path = parent / ".trae" / "rules" / "LOAD_ORDER.json"
                    if _order_path.exists():
                        try:
                            import json as _json2
                            _order2 = _json2.loads(_order_path.read_text(encoding="utf-8"))
                            _pd2 = _order2.get("protocol_data_dir")
                            if _pd2:
                                _protocol_dir = parent / _pd2
                        except Exception:
                            pass
                break

    store = GraphStore(network_dir, protocol_dir=_protocol_dir)
    store.load_canonical()

    manifest_store = ManifestStore(network_dir, protocol_dir=_protocol_dir)
    encoder = TrajectoryEncoder(store)

    _sync_note = consumption_sync_note(_bridge_snap)

    _env_cache = ProtocolEnv(
        store=store,
        manifest_store=manifest_store,
        encoder=encoder,
        base_dir=base,
    )

    print(f"[ProtocolEnv] 已加载: {base}")
    print(f"[ProtocolEnv] 规范边: {len(store._canonical_edges)} 条")
    print(f"[ProtocolEnv] 已有轨迹: {len(store.list_trajectories())} 条")
    print(f"[ProtocolEnv] 已有会话: {len(manifest_store.list_all())} 个")
    print(f"[ProtocolEnv] 消费副本: {_sync_note}")
    return _env_cache


# ============================================================
# 回写
# ============================================================

def write_trajectory(
    path: List[str],
    model: str,
    origin: str,
    edges_written: int = 0,
    parent_trajectories: List[str] | None = None,
    metadata: Dict[str, str] | None = None,
    edge_override: List[TrajectoryEdge] | None = None,
) -> Dict:
    """将一次推理轨迹回写入共享协议层。

    这是 AI 实例在推理结束时调用的单函数入口。

    Args:
        path: 遍历的节点序列
        model: 模型名称
        origin: 触发轨迹的上下文描述
        edges_written: 写入边数（用于 manifest 统计）
        parent_trajectories: 加载的前序轨迹 ID 列表
        metadata: 附加元数据
        edge_override: 手动指定边集（而非从 path 自动编码）

    Returns:
        包含轨迹写入结果的字典
    """
    env = load_env()

    # 1. 创建会话 manifest
    manifest = SessionManifest.create(
        model=model,
        origin=origin,
        parent_trajectories=parent_trajectories,
    )

    # 2. 编码轨迹
    if edge_override:
        trajectory = env.encoder.encode_edges(
            edges=edge_override,
            session_id=manifest.session_id,
            model=model,
            origin=origin,
            metadata=metadata,
        )
    else:
        trajectory = env.encoder.encode_path(
            path=path,
            session_id=manifest.session_id,
            model=model,
            origin=origin,
            metadata=metadata,
        )

    # 3. 验证每条边的合法性
    edge_statuses = []
    for e in trajectory.edges:
        is_valid, reason = env.store.validate_edge(e.source, e.target, e.edge_type)
        edge_statuses.append({
            "edge": f"{e.source} → {e.target} [{e.edge_type}]",
            "valid": is_valid,
            "status": reason,
        })

    # 4. 持久化
    snap_path = env.encoder.persist(trajectory)

    # 5. 更新 manifest
    manifest.edges_written = len(trajectory.edges) if not edge_override else edges_written
    manifest.trajectories_created = [trajectory.trajectory_id]
    manifest.inference_path = path
    manifest.path_depth = len(path)

    # 如果有父轨迹，统计继承的边数
    if parent_trajectories:
        total_loaded = 0
        for tid in parent_trajectories:
            try:
                total_loaded += len(env.store.read_trajectory(tid))
            except FileNotFoundError:
                pass
        manifest.loaded_edges = total_loaded

    manifest_path = env.manifest_store.write(manifest)

    # 6. 合并
    merged_path = env.store.merge_all()

    result = {
        "trajectory_id": trajectory.trajectory_id,
        "session_id": manifest.session_id,
        "snap_file": snap_path,
        "manifest_file": manifest_path,
        "merged_file": merged_path,
        "edge_count": len(trajectory.edges),
        "edge_validation": edge_statuses,
        "message": (f"轨迹 {trajectory.trajectory_id} 已写入 "
                    f"({len(trajectory.edges)} 条边, "
                    f"{sum(1 for s in edge_statuses if s['status'] == 'novel')} 条新边)"),
    }

    return result


# ============================================================
# 状态查询
# ============================================================

def get_network_status() -> Dict:
    """查询 SPUM 网络协议层状态。"""
    env = load_env()
    return {
        "protocol_version": "v0.1",
        "store": env.store.stats(),
        "manifests": env.manifest_store.stats(),
    }


def get_trajectory(trajectory_id: str) -> Dict:
    """加载并解码一条轨迹。"""
    env = load_env()
    traj = env.encoder.decode(trajectory_id)
    return {
        "trajectory_id": traj.trajectory_id,
        "session_id": traj.session_id,
        "model": traj.model,
        "origin": traj.origin,
        "path": traj.path,
        "node_count": traj.node_count(),
        "edge_count": traj.edge_count(),
        "edges": [
            {"source": e.source, "target": e.target,
             "type": e.edge_type, "confidence": e.confidence}
            for e in traj.edges
        ],
    }
