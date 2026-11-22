# -*- coding: utf-8 -*-
"""注册表一致性校验（CI 用）——纯标准库，零依赖。

对账四处注册表：
  network/module_nodes.txt      ↔ OpenSPUM/core/network/module_nodes.txt   （节点）
  network/edges.txt             ↔ OpenSPUM/core/network/edges.txt          （边）

检查项：
  1. 节点计数一致 + 节点 ID 集合一致（含 BUD-001~035 族级展开）
  2. 边计数一致 + 边 (from,to) 对集合一致
  3. 悬空引用：边端点未注册（含族级展开后仍未命中）→ 警告计数
  4. 重复边：同一 (from,to) 对出现多次 → 错误

用法：
  python scripts/check_registry.py            # 校验，失败退出码 1
  python scripts/check_registry.py --quiet    # 只输出结果行

退出码：0 = 全部通过；1 = 存在错误（计数不一致/重复边）。
悬空引用当前按警告处理（历史遗留边允许渐进清理），不阻塞 CI。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUIET = "--quiet" in sys.argv

NODE_RE = re.compile(r"^([A-Z]+-\d+(?:~\d+)?)\s*\|")
# 端点 ID 两种形态：带连字符（PROG-001/LING-013/PHIL-001）与 N 空间（N001~N022，无连字符）
EDGE_RE = re.compile(r"^([A-Za-z]+-\d+|N\d+)\s*\|\s*([A-Za-z]+-\d+|N\d+)\s*\|")
RANGE_RE = re.compile(r"^([A-Z]+)-(\d+)~(\d+)$")


def warn(msg):
    if not QUIET:
        print(f"  [警告] {msg}")


def err(msg):
    print(f"  [错误] {msg}")


def read_lines(path):
    p = ROOT / path
    if not p.exists():
        return None
    return p.read_text(encoding="utf-8").splitlines()


def parse_nodes(lines):
    """返回 (有注册行文本集合, 展开后节点 ID 集合)。"""
    raw, ids = set(), set()
    for ln in lines:
        m = NODE_RE.match(ln)
        if not m:
            continue
        token = m.group(1)
        raw.add(token)
        rm = RANGE_RE.match(token)
        if rm:
            prefix, lo, hi = rm.group(1), int(rm.group(2)), int(rm.group(3))
            ids.update(f"{prefix}-{i:03d}" for i in range(lo, hi + 1))
        else:
            ids.add(token)
    return raw, ids


def parse_edges(lines):
    """返回 [(from, to)] 列表（跳过注释行）。"""
    pairs = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#") or "|" not in s:
            continue
        m = EDGE_RE.match(s)
        if m:
            pairs.append((m.group(1), m.group(2)))
    return pairs


def _load_nspace():
    """N 空间根节点（network/nodes.txt，N001~N022）——悬空检查的合法端点。"""
    ids = set()
    p = ROOT / "network/nodes.txt"
    if not p.exists():
        return ids
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(N\d+)\s*\|", ln.strip())
        if m:
            ids.add(m.group(1))
    return ids


def main():
    errors = 0
    warnings = 0

    # —— 1/2. 节点对账 ——
    root_nodes_lines = read_lines("network/module_nodes.txt")
    eng_nodes_lines = read_lines("OpenSPUM/core/network/module_nodes.txt")
    if root_nodes_lines is None or eng_nodes_lines is None:
        err("module_nodes.txt 文件缺失")
        sys.exit(1)
    root_raw, root_ids = parse_nodes(root_nodes_lines)
    eng_raw, eng_ids = parse_nodes(eng_nodes_lines)
    if len(root_ids) != len(eng_ids):
        err(f"节点计数不一致: root={len(root_ids)} engine={len(eng_ids)}")
        errors += 1
    only_root = root_ids - eng_ids
    only_eng = eng_ids - root_ids
    if only_root:
        err(f"仅 root 有的节点({len(only_root)}): {sorted(only_root)[:8]}...")
        errors += 1
    if only_eng:
        err(f"仅 engine 有的节点({len(only_eng)}): {sorted(only_eng)[:8]}...")
        errors += 1
    print(f"节点对账: root={len(root_ids)} engine={len(eng_ids)} "
          f"{'一致' if not only_root and not only_eng else '不一致'}")

    # —— 3/4. 边对账 ——
    root_edges_lines = read_lines("network/edges.txt")
    eng_edges_lines = read_lines("OpenSPUM/core/network/edges.txt")
    if root_edges_lines is None or eng_edges_lines is None:
        err("edges.txt 文件缺失")
        sys.exit(1)
    root_edges = parse_edges(root_edges_lines)
    eng_edges = parse_edges(eng_edges_lines)
    if len(root_edges) != len(eng_edges):
        err(f"边计数不一致: root={len(root_edges)} engine={len(eng_edges)}")
        errors += 1
    root_pairs, eng_pairs = set(root_edges), set(eng_edges)
    diff_r = root_pairs - eng_pairs
    diff_e = eng_pairs - root_pairs
    if diff_r or diff_e:
        err(f"边集合不一致: 仅root={len(diff_r)} 仅engine={len(diff_e)}")
        for p in sorted(diff_r | diff_e)[:5]:
            err(f"  差异边: {p[0]} -> {p[1]}")
        errors += 1
    print(f"边对账: root={len(root_edges)} engine={len(eng_edges)} "
          f"{'一致' if not diff_r and not diff_e else '不一致'}")

    # —— 5. 悬空引用（警告） ——
    registered = root_ids | _load_nspace()
    dangling = [(f, t) for (f, t) in root_edges if f not in registered or t not in registered]
    if dangling:
        warnings += len(dangling)
        warn(f"悬空边引用 {len(dangling)} 条（端点未在节点注册表，含族级展开）: "
             + ", ".join(f"{f}->{t}" for f, t in dangling[:6])
             + ("..." if len(dangling) > 6 else ""))
    else:
        print("悬空引用: 0")

    # —— 6. 重复边（错误） ——
    seen, dup = set(), []
    for p in root_edges:
        if p in seen:
            dup.append(p)
        seen.add(p)
    if dup:
        err(f"重复边 {len(dup)} 条: " + ", ".join(f"{f}->{t}" for f, t in dup[:6]))
        errors += 1
    else:
        print("重复边: 0")

    print(f"结果: {'通过' if errors == 0 else '失败'}（错误 {errors}，警告 {warnings}）")
    sys.exit(0 if errors == 0 else 1)


if __name__ == "__main__":
    main()
