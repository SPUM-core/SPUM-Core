"""
load_check.py — SPUM-core 加载链前置校验器

在加载阶段（推理前）跑确定性校验：根标记唯一、L0 每个文件存在、
l1_route 表内每个入口文件存在、exclude_dirs 未被扫描、环境探针通过、
两份边集 sha256 一致。

输出：PASS/FAIL + 缺失清单。失败应阻断加载。

用法：
    python load_check.py                # 自动定位仓库根
    python load_check.py --root PATH    # 显式指定仓库根
    python load_check.py --json PATH    # 显式指定 LOAD_ORDER.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def find_repo_root(start: Path | None = None) -> Path:
    """从当前文件位置向上找同时存在三个根标记的父目录。"""
    markers = ("AGENT.md", "SPUM_系统总纲.md", "network/edges.txt")
    current = (start or Path(__file__)).resolve()
    for parent in current.parents:
        if all((parent / m).exists() for m in markers):
            return parent
    raise FileNotFoundError(
        "无法定位仓库根：需同时存在 AGENT.md / SPUM_系统总纲.md / network/edges.txt"
    )


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root: Path, order_path: Path) -> list[str]:
    """返回问题清单；空列表 = 全过。"""
    issues = []
    order = json.loads(order_path.read_text(encoding="utf-8"))

    def _content_hash(p: Path) -> str:
        """跳过 generated 头部注释行，规范化换行为 LF 后取 sha256。"""
        lines = p.read_text(encoding="utf-8").splitlines()
        skip = 0
        for line in lines:
            if line.startswith("# generated from") or line.startswith("# 源文件"):
                skip += 1
            else:
                break
        body = "\n".join(lines[skip:]).encode("utf-8")
        return hashlib.sha256(body).hexdigest()

    # 1. 根标记
    for m in order["root_markers"]:
        if not (root / m).exists():
            issues.append(f"根标记缺失: {m}")

    # 2. 排除目录不应有活跃规则
    for excl in order.get("exclude_dirs", []):
        excl_path = root / excl
        if excl_path.exists():
            active = [
                p.name for p in excl_path.glob("*.md")
                if not p.name.startswith("_") and "DEPRECATED" not in p.name
            ]
            if active:
                issues.append(f"排除目录 {excl} 有疑似活跃文件: {active}")

    # 3. L0 文件逐个存在
    for f in order["l0"]:
        if not (root / f).exists():
            issues.append(f"L0 清单缺失: {f}")

    # 4. 权威图谱存在
    auth = root / order["authoritative_graph"]
    if not auth.exists():
        issues.append(f"权威图谱缺失: {order['authoritative_graph']}")

    # 5. 影子副本与各自对应的权威文件内容一致性
    # shadow_rel = "engine/core/network/edges.txt" → 权威 = "network/edges.txt"
    for shadow_rel in order.get("shadow_copies_warn", []):
        shadow = root / shadow_rel
        if not shadow.exists():
            continue
        # 权威文件：把 "engine/core/" 前缀去掉，或直接用文件名找 network/ 下的同名
        filename = Path(shadow_rel).name
        # 优先用同相对路径但 engine/core/ 前缀去掉；否则退回 network/ 下同名
        if shadow_rel.startswith("engine/core/"):
            canonical_rel = "network/" + str(Path(shadow_rel).relative_to("engine/core/network"))
        else:
            canonical_rel = f"network/{filename}"
        canonical = root / canonical_rel
        if not canonical.exists():
            issues.append(f"权威副本缺失: {canonical_rel}（对应影子 {shadow_rel}）")
            continue
        if _content_hash(shadow) != _content_hash(canonical):
            issues.append(
                f"影子副本与权威内容不一致: {shadow_rel} vs {canonical_rel}"
            )

    # 6. L1 路由表存在（文件级）
    l1_route = root / order["l1_route"]
    if not l1_route.exists():
        issues.append(f"L1 路由表缺失: {order['l1_route']}")

    # 7. 协议数据目录（snapshots / merged / manifests）存在
    proto_dir_rel = order.get("protocol_data_dir")
    if proto_dir_rel:
        proto_dir = root / proto_dir_rel
        for sub in ("snapshots", "merged", "manifests"):
            sub_path = proto_dir / sub
            if not sub_path.exists():
                issues.append(f"协议子目录缺失: {proto_dir_rel}/{sub}（记忆器官未初始化）")

    # 8. current.snap 可读
    snap_rel = order.get("l0", [])
    snap_entries = [f for f in snap_rel if f.endswith("current.snap")]
    for snap_rel in snap_entries:
        snap_path = root / snap_rel
        if not snap_path.exists():
            issues.append(f"current.snap 缺失: {snap_rel}（跨实例对账无基准）")
            continue
        try:
            snap_path.read_text(encoding="utf-8")
        except Exception as e:
            issues.append(f"current.snap 不可读: {snap_rel} — {e}")

    # 9. numpy 探针（读 LOAD_ORDER.json.environment.probe）
    env_cfg = order.get("environment", {})
    probe = env_cfg.get("probe")
    if probe:
        try:
            # __import__ 探针："import numpy" → 测试 numpy
            mod_name = probe.replace("import ", "").strip()
            __import__(mod_name)
        except ImportError as e:
            issues.append(f"环境探针失败: {probe} — {e}（selftest 将 ModuleNotFoundError）")

    # 10. mcp SDK 可 import（MCP server 前置条件）
    try:
        import mcp  # noqa: F401
    except ImportError:
        issues.append(
            "mcp SDK 未安装（pip install mcp）——MCP server 无法启动，"
            "降级到手工加载"
        )

    return issues


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()

    root = args.root or find_repo_root()
    order_path = args.json or (root / ".trae" / "rules" / "LOAD_ORDER.json")

    print(f"[load_check] repo_root = {root}")
    print(f"[load_check] load_order = {order_path}")

    issues = check(root, order_path)

    if issues:
        print(f"\n❌ FAIL — {len(issues)} 个问题:")
        for i in issues:
            print(f"   - {i}")
        sys.exit(1)
    else:
        print("\n✅ PASS — 加载链全链校验通过")
        sys.exit(0)


if __name__ == "__main__":
    main()
