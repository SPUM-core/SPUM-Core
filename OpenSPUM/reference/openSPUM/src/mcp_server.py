# -*- coding: utf-8 -*-
"""SPUM MCP 节点（stdio MVP）——把 SPUM 本体暴露为 LLM 可发现的工具服务。

> ⚠️ DEPRECATED（2026-10-25 分仓）：本文件已迁移至独立仓库 spum-node
> （e:/工作/spum-node，Gitee 公开仓）。新仓为 ROOT 耦合改造版
> （bridge/exchange/inbox 数据目录，代码零耦合，server.py + sync_from_core.py）。
> 本副本**保留至 VPS（/opt/spum-core 路径）切换到新仓后删除**——期间继续可用，
> selftest 与 CI 不受影响。新功能只在 spum-node 开发，勿在此处添加。

五个工具（全部携带 spum_hash 公理哈希，用于多节点一致性校验）：
  spum_get_axioms        公理集查询（base=§〇 公理体系 / full=全规范）+ sha256
  spum_validate          反模式校验——八模式禁用词扫描（硬类恒查，软类仅 strict）
  spum_ontology_query    本体三元组查询——module_nodes.txt/edges.txt 即三元组存储
  spum_p_frame_infer     ⟨P,ε⟩ 五步帧推演——包装 l0_discrete_reasoning 帧引擎
  spum_trajectory_query  轨迹谱系查询——current.snap 记忆器官（跨实例边集统计/节点关联）

本体纪律（与仓库 anti-pattern 档案一致）：
  ε 是边集（ε : P×P → {0,1}），不是标量——推演入参是 seed_edges/events/frames，
  不接受 "epsilon: number" 这类连续统降格参数。
  五形是 水木土金火 S 向量，本节点不暴露 "风统五行" 等未登记语义。

用法（仓库 kv 参数惯例）：
  python mcp_server.py serve                                  # stdio（需 pip install mcp）
  python mcp_server.py serve transport=streamable-http port=8800   # HTTP 端点 /mcp（需 mcp+uvicorn）
  python mcp_server.py serve transport=streamable-http json=0 log=warning  # 关闭 JSON 响应/静默日志
  python mcp_server.py selftest=1                             # 纯标准库自检（CI 用，不 import mcp）

json（默认 1）：POST 响应回 application/json 而非 SSE 帧。MCP 2025-03-26 规范允许
  （Accept 含 text/event-stream 时服务端 MAY 任选其一）。IDE 类客户端（Trae/VSCode
  旧构建）普遍只解析 application/json 响应体——SSE 帧化会导致 initialize 成功但
  tools/list 静默失败（症状：面板显示已连接、工具数为 0）。json=1 即兼容性修复。
"""
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

def _resolve_root() -> Path:
    """OpenSPUM 仓根解析。

    ⚠ 2026-12-10 修正（2026-12-08 目录重构遗留）：
    本文件在 ``<root>/reference/openSPUM/src/mcp_server.py``，
    ``parents[2]`` = ``<root>/reference/`` —— 但仓根是 ``<root>/``，
    ``.trae/rules/`` 与 ``network/`` 都在 ``<root>/`` 下。
    于是 ROOT 指错 ⇒ tool_get_axioms 读不到 spum-core.md ⇒ 返回
    ``{"ok": False, "error": ...}``（**无 content 键**），
    而自检直接取 ``ax_b["content"]`` ⇒ KeyError: 'content' ⇒ mcp_server 项红。

    判据：含 ``.trae/rules/`` 与 ``network/`` 的祖先目录才是仓根。
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".trae" / "rules").is_dir() and \
                (parent / "network").is_dir():
            return parent
    # 旧布局（分离前为 spum-core/engine/...）：parents[3]
    return here.parents[3]


ROOT = _resolve_root()                            # OpenSPUM 仓根


def _sub(*parts: str) -> Path:
    """仓根下的子路径，兼容 2026-12-08 重构前后的两种布局。

    重构前：``<root>/engine/{tools,core}``
    重构后：``<root>/reference/{tools,core}``
    取**实际存在**的那个；都不存在时返回重构后路径（便于报错信息可读）。
    """
    for prefix in ("reference", "engine", ""):
        cand = ROOT.joinpath(*([prefix] if prefix else []), *parts)
        if cand.exists():
            return cand
    return ROOT.joinpath("reference", *parts)


L0_DIR = Path(__file__).resolve().parents[0] / "l0"  # openSPUM/src/l0
SERVER_VERSION = "0.2.1"  # 0.2.1: spum_hash/registry_hash 行尾归一（跨 OS 门禁确定性）

AXIOM_FILES = [
    ".trae/rules/spum-core.md",
    ".trae/rules/spum-evolution.md",
    ".trae/rules/spum-anti-pattern.md",
    ".trae/rules/spum-knowledge.md",
    ".trae/rules/spum-vocabulary.md",
    ".trae/rules/spum-openspum.md",
    ".trae/rules/spum-root-nodes.md",
    ".trae/rules/spum-wuxing.md",
    ".trae/rules/spum-vspt-axioms.md",
    ".trae/rules/spum-reasoning.md",
    ".trae/rules/spum-review.md",
    ".trae/rules/spum-output-template.md",
    ".trae/rules/spum-structure.md",
    ".trae/rules/spum-reasoner-skill.md",
]
# 注：AXIOM_FILES 与 LOAD_ORDER.json.l0 的规则文件条目同步。
# spum_hash 现在覆盖全部 14 个活跃规则文件，漂移即报错的阻断逻辑待实现（T4 剩余）。
REGISTRY_FILES = [
    "network/module_nodes.txt",
    "network/edges.txt",
]


def _sha256_of_files(rel_paths):
    h = hashlib.sha256()
    for rel in sorted(rel_paths):
        p = ROOT / rel
        if p.exists():
            h.update(rel.encode("utf-8"))
            # 行尾归一（CRLF→LF）：Windows autocrlf 检出与 Linux 检出字节不同，
            # 不归一则同一 blob 跨 OS 产出不同哈希——spum_hash 一致性门禁失真
            h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    return "sha256:" + h.hexdigest()[:32]


def _spum_hash():
    existing = [rel for rel in AXIOM_FILES if (ROOT / rel).exists()]
    return _sha256_of_files(existing)


def _registry_hash():
    return _sha256_of_files(REGISTRY_FILES)


def _fmt_frac(x):
    if isinstance(x, Fraction):
        return str(x) if x.denominator != 1 else str(x.numerator)
    return x


# ================= 工具 1：公理集查询 =================

def tool_get_axioms(scope="full"):
    """返回公理集文本 + 全局哈希。scope: base | full | tc。"""
    core_path = ROOT / ".trae/rules/spum-core.md"
    if not core_path.exists():
        return {"ok": False, "error": "spum-core.md 未找到", "spum_hash": _spum_hash()}
    text = core_path.read_text(encoding="utf-8")

    if scope == "tc":
        return {"ok": False,
                "error": "青囊临床子集（tc）尚未在本节点登记，不对外暴露未定义语义",
                "spum_hash": _spum_hash(),
                "hint": "需先在 qingnang 侧登记临床公理子集并纳入 AXIOM_FILES"}

    if scope == "base":
        m = re.search(r"^## 〇、.*?(?=^## 一、)", text, re.M | re.S)
        payload = m.group(0) if m else text[:4000]
    else:
        payload = text

    return {"ok": True, "scope": scope, "content": payload,
            "spum_hash": _spum_hash(), "version": SERVER_VERSION,
            "files": list(AXIOM_FILES)}


# ================= 工具 2：反模式校验 =================

# 硬类：命中即本体违规（anti-pattern 档案一~六模式）
_HARD = {
    "连续统": (["逐渐", "趋近", "渐近", "无限接近", "平滑过渡", "连续变化",
                "趋于平衡", "最终趋于", "随着时间推移", "渐渐地"],
               "帧离散：变化按帧计数，帧间无插值；用 '逐帧' 替代 '逐渐'"),
    "容器思维": (["填充空间", "填充于空间", "空间容器", "背景空间", "时空舞台",
                  "在空间中运动", "空间中存在"],
                 "没有背景容器——泡泡本身就是空间；位置由连接关系定义"),
    "力驱动": (["第一推动", "力驱动", "推动力", "外部推动", "逻辑力",
                "被一种力", "驱动力使"],
               "变化不被驱动——V⁺/V⁻ 事件与几何矛盾是唯一引擎"),
    "概率本体化": (["概率云", "波函数坍缩", "坍缩为", "以概率形式存在",
                    "观测时才坍缩"],
                   "概率是信息不完备的认知投影，不是本体状态"),
    "起点/终点": (["宇宙始于", "宇宙诞生于", "大爆炸起点", "热寂", "创生瞬间"],
                  "关系网络无始无终——当前状态总从前一步演化而来"),
    "数学物理化": (["宇宙的基本常数", "宇宙固有常数", "π是宇宙", "π 是宇宙",
                    "决定了空间曲率"],
                   "π 是认知投影；宇宙本体只记录整数与拓扑约束"),
}
# 软类：仅 strict=True 时报告（模糊词跳过推理，模式八）
_SOFT = {
    "模糊词": (["显然", "显而易见", "不言而喻", "自然出现", "自然形成",
                "自然而然", "神秘", "神奇"],
               "给出推导链——数字与结构来自强制解，不来自'自然/显然'"),
}


def tool_validate(text, strict=True):
    """扫描推理文本中的反模式残留，返回违规项 + 修正建议。"""
    violations = []
    categories = dict(_HARD)
    if strict:
        categories.update(_SOFT)
    for cat, (words, hint) in categories.items():
        severity = "soft" if cat in _SOFT else "hard"
        for w in words:
            start = 0
            while True:
                i = text.find(w, start)
                if i < 0:
                    break
                ctx_l, ctx_r = max(0, i - 18), min(len(text), i + len(w) + 18)
                violations.append({
                    "category": cat, "severity": severity, "match": w,
                    "context": text[ctx_l:ctx_r].replace("\n", " "),
                    "hint": hint,
                })
                start = i + len(w)
    order = {"hard": 0, "soft": 1}
    violations.sort(key=lambda v: (order[v["severity"]], v["match"]))
    hard_n = sum(1 for v in violations if v["severity"] == "hard")
    return {"ok": hard_n == 0,
            "violations": violations,
            "hard_count": hard_n, "soft_count": len(violations) - hard_n,
            "strict": strict, "spum_hash": _spum_hash(),
            "note": "硬类=本体违规；软类=模糊词提醒。MCP 只提供校验读数，"
                    "强制约束须写入 Agent 侧 system prompt"}


# ================= 工具 3：本体三元组查询 =================

_NODE_RE = re.compile(r"^(\S+)\s*\|\s*([^|]+)\|\s*([^|]+)\|(.*)$")
_EDGE_RE = re.compile(r"^([A-Za-z]+-\d+)\s*\|\s*([A-Za-z]+-\d+)\s*\|\s*(\w+)\s*\|(.*)$")
_RANGE_RE = re.compile(r"^([A-Z]+)-(\d+)~(\d+)$")


def _load_nodes():
    rows = []
    p = ROOT / "network/module_nodes.txt"
    if not p.exists():
        return rows
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = _NODE_RE.match(ln.strip())
        if m:
            rows.append({"id": m.group(1), "name": m.group(2).strip(),
                         "definition": m.group(3).strip(),
                         "source": m.group(4).strip()})
    return rows


def _load_edges():
    edges = []
    p = ROOT / "network/edges.txt"
    if not p.exists():
        return edges
    for ln in p.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        m = _EDGE_RE.match(s)
        if m:
            edges.append({"from": m.group(1), "to": m.group(2),
                          "type": m.group(3), "description": m.group(4).strip()})
    return edges


def _expand_family(node_id, rows):
    """BUD-023 → 命中 BUD-001~035 族级行时返回该行。"""
    rm = re.match(r"^([A-Z]+)-(\d+)$", node_id)
    if not rm:
        return None
    prefix, n = rm.group(1), int(rm.group(2))
    for row in rows:
        fm = _RANGE_RE.match(row["id"])
        if fm and fm.group(1) == prefix:
            if int(fm.group(2)) <= n <= int(fm.group(3)):
                return row
    return None


def tool_ontology_query(query, kind="auto", limit=20):
    """三元组存储查询。kind: auto|node|search|edges_of|edge_type|stats"""
    rows, edges = _load_nodes(), _load_edges()
    limit = max(1, min(int(limit), 100))
    base = {"registry_hash": _registry_hash(), "spum_hash": _spum_hash(),
            "version": SERVER_VERSION}

    if kind == "stats":
        by_prefix = {}
        for r in rows:
            px = re.match(r"^([A-Z]+)", r["id"]).group(1)
            by_prefix[px] = by_prefix.get(px, 0) + 1
        return {**base, "node_rows": len(rows), "edge_count": len(edges),
                "nodes_by_prefix": dict(sorted(by_prefix.items(),
                                               key=lambda kv: -kv[1]))}

    q = (query or "").strip()
    if kind == "edge_type":
        hits = [e for e in edges if e["type"] == q][:limit]
        return {**base, "kind": kind, "count": len(hits), "edges": hits}

    if kind == "edges_of":
        hits = [e for e in edges if e["from"] == q or e["to"] == q][:limit]
        return {**base, "kind": kind, "node": q, "count": len(hits),
                "edges": hits}

    if kind == "search":
        hits = [r for r in rows if q.lower() in (r["name"] + r["definition"]).lower()]
        return {**base, "kind": kind, "count": len(hits),
                "nodes": hits[:limit]}

    # node / auto：精确 ID
    row = next((r for r in rows if r["id"] == q), None)
    if row is None:
        row = _expand_family(q, rows)
    if row is not None:
        related = [e for e in edges if e["from"] == q or e["to"] == q][:limit]
        return {**base, "kind": "node", "node": row, "related_edges": related}
    if kind == "node":
        return {**base, "kind": kind, "node": None,
                "error": f"未注册节点 {q}"}
    # auto 兜底 → search
    hits = [r for r in rows if q.lower() in (r["name"] + r["definition"]).lower()]
    return {**base, "kind": "search_fallback", "count": len(hits),
            "nodes": hits[:limit]}


# ================= 工具 4：⟨P,ε⟩ 帧推演 =================

def _json_safe_frame(fr):
    return {"frame": fr["frame"],
            "V_plus": sorted("-".join(map(str, e)) for e in fr["V_plus"]),
            "V_minus": sorted("-".join(map(str, e)) for e in fr["V_minus"]),
            "rule_applied": fr["rule_applied"],
            "metrics": {k: _fmt_frac(v) if isinstance(v, Fraction)
                        else (round(v, 4) if isinstance(v, float) else v)
                        for k, v in fr["metrics"].items()}}


def tool_p_frame_infer(graph="concept", frames=6, mode="spum", max_steps=None):
    """⟨P,ε⟩ 五步帧推演。graph: concept|bridge_dominated；mode: spum|softmax|both。
    ε 是边集不是标量——初始边集与事件序列由引擎按 preset 确定性给出。"""
    sys.path.insert(0, str(L0_DIR))
    import l0_discrete_reasoning as l0d

    frames = max(1, min(int(frames), 12))
    if graph == "bridge_dominated":
        E_global = l0d.build_bridge_dominated_graph()
        E_initial = l0d.bridge_initial_prompt_edges()
    else:
        E_global = l0d.build_concept_graph()
        E_initial = l0d.initial_prompt_edges()
    steps = frames if max_steps is None else min(int(max_steps), 12)

    out = {"graph": graph, "requested_frames": frames,
           "registry_hash": _registry_hash(), "spum_hash": _spum_hash(),
           "version": SERVER_VERSION}
    if mode in ("spum", "both"):
        traj, _E_final = l0d.spum_generation(E_global, E_initial, max_steps=steps)
        out["spum"] = [_json_safe_frame(f) for f in traj]
    if mode in ("softmax", "both"):
        traj, _E_final = l0d.softmax_generation(E_global, E_initial, max_steps=steps)
        out["softmax"] = [_json_safe_frame(f) for f in traj]
    return out


# ================= MCP 服务（stdio / streamable-http 双传输） =================

# ================= 工具 5：轨迹谱系查询（记忆器官） =================

def _snap_rel() -> str:
    """从 LOAD_ORDER.json 动态找 current.snap 路径（替代硬编码）。"""
    order_path = ROOT / ".trae" / "rules" / "LOAD_ORDER.json"
    if order_path.exists():
        try:
            order = json.loads(order_path.read_text(encoding="utf-8"))
            for key in ("protocol_merged", "l0"):
                value = order.get(key)
                if isinstance(value, str) and value.endswith("merged"):
                    return f"{value}/current.snap"
                if isinstance(value, list):
                    for entry in value:
                        if entry.endswith("current.snap"):
                            return entry
        except Exception:
            pass
    return "core/network/protocol/merged/current.snap"  # 兜底


SNAP_REL = _snap_rel()


def _snap_path() -> Path:
    """current.snap 的实际路径（兼容 2026-12-08 重构前后布局）。

    LOAD_ORDER.json 里的 protocol_merged 写的是重构前的相对路径
    （core/network/protocol/merged），重构后实际落在 reference/ 下。
    这里取**实际存在**的那个。
    """
    cand = ROOT / SNAP_REL
    if cand.exists():
        return cand
    alt = ROOT / "reference" / SNAP_REL
    if alt.exists():
        return alt
    # 逐级剥前缀再试（reference/core/... 之外的其它嵌套）
    parts = Path(SNAP_REL).parts
    for i in range(1, len(parts)):
        alt = ROOT.joinpath(*parts[i:])
        if alt.exists():
            return alt
    return cand


def tool_trajectory_query(query="", kind="stats", limit=20):
    """查询跨 AI 实例的推理轨迹谱系（current.snap，AGENT.md 帧协议产物）。

    kind:
      stats — 谱系总览：总边数/去重节点数/边类型分布/规范与novel分布/会话分布/最新时间戳
      node  — 与某节点相关的全部轨迹边（query=节点ID，如 N013 / AGT-001）
      edges — 按 snap 顺序返回前 limit 条轨迹边原文
    """
    snap = _snap_path()
    if not snap.exists():
        return {"ok": False, "error": f"{SNAP_REL} 不存在", "spum_hash": _spum_hash()}
    edges = []
    for line in snap.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 8:
            edges.append({
                "source": parts[0], "target": parts[1], "edge_type": parts[2],
                "session": parts[3], "trajectory": parts[4], "timestamp": parts[5],
                "confidence": parts[6], "status": parts[7],
            })
    if kind == "node":
        q = query.strip().upper()
        hits = [e for e in edges if e["source"] == q or e["target"] == q]
        return {"ok": True, "query": q, "count": len(hits),
                "edges": hits[:limit], "spum_hash": _spum_hash()}
    if kind == "edges":
        return {"ok": True, "count": len(edges), "edges": edges[:limit],
                "spum_hash": _spum_hash()}
    from collections import Counter
    ts = sorted(e["timestamp"] for e in edges)
    nodes = set()
    for e in edges:
        nodes.add(e["source"])
        nodes.add(e["target"])
    return {
        "ok": True,
        "total_edges": len(edges),
        "unique_nodes": len(nodes),
        "edge_types": dict(Counter(e["edge_type"] for e in edges)),
        "status": dict(Counter(e["status"] for e in edges)),
        "sessions": dict(Counter(e["session"] for e in edges)),
        "latest": ts[-1] if ts else None,
        "snap": SNAP_REL,
        "spum_hash": _spum_hash(),
    }


def _build_mcp():
    try:
        try:
            from mcp.server.fastmcp import FastMCP          # mcp 1.x
        except ImportError:
            from mcp.server.mcpserver import MCPServer as FastMCP  # mcp 2.x
    except ImportError:
        print("缺少 mcp SDK：pip install mcp  （CI/自检不需要本依赖）",
              file=sys.stderr)
        sys.exit(1)

    try:
        mcp = FastMCP(
            "spum-node",
            instructions=(
                "SPUM 离散关系本体节点。宇宙本体 = ⟨P,ε⟩ 动态关系网络："
                "关系先于存在、帧离散、无背景容器。"
                "工具返回均携带 spum_hash（公理集 sha256），"
                "多节点混推前请先比对哈希一致。"
            ),
            version=SERVER_VERSION,
        )
    except TypeError:   # 1.x 旧版不接受 version kwarg
        mcp = FastMCP(
            "spum-node",
            instructions=(
                "SPUM 离散关系本体节点。宇宙本体 = ⟨P,ε⟩ 动态关系网络："
                "关系先于存在、帧离散、无背景容器。"
                "工具返回均携带 spum_hash（公理集 sha256），"
                "多节点混推前请先比对哈希一致。"
            ),
        )

    @mcp.tool()
    def spum_get_axioms(scope: str = "full") -> dict:
        """获取 SPUM 公理集。scope: base=§〇公理体系(A0-A5/T0-T11)；full=完整规范。"""
        return tool_get_axioms(scope)

    @mcp.tool()
    def spum_validate(text: str, strict: bool = True) -> dict:
        """校验推理文本是否违背 SPUM 公理（反模式八模式扫描）。
        返回违规项、修正建议；硬类=本体违规，软类=模糊词提醒（仅 strict）。"""
        return tool_validate(text, strict)

    @mcp.tool()
    def spum_ontology_query(query: str, kind: str = "auto", limit: int = 20) -> dict:
        """SPUM 本体三元组查询（779 节点 ID / 269 边对）。
        kind: node=按ID精确查 | search=名称/定义子串 | edges_of=节点关联边
              | edge_type=按边类型 | stats=注册表统计。"""
        return tool_ontology_query(query, kind, limit)

    @mcp.tool()
    def spum_p_frame_infer(graph: str = "concept", frames: int = 6,
                           mode: str = "spum") -> dict:
        """⟨P,ε⟩ 五步帧推演（创生→连接→变化体积→判断→删除悬挂边）。
        graph: concept|bridge_dominated；mode: spum|softmax|both。逐帧返回
        V⁺/V⁻ 事件与四元组指标（ρ 闭环密度 / δ 悬挂端率 / kbar / dbar）。"""
        return tool_p_frame_infer(graph, frames, mode)

    @mcp.tool()
    def spum_trajectory_query(query: str = "", kind: str = "stats",
                              limit: int = 20) -> dict:
        """跨 AI 实例推理轨迹谱系查询（记忆器官 current.snap）。
        kind: stats=谱系总览 | node=按节点查关联轨迹边（query=节点ID）
              | edges=轨迹边原文列表。"""
        return tool_trajectory_query(query, kind, limit)

    @mcp.tool()
    def spum_ready() -> dict:
        """加载链全链校验——包装 engine/tools/load_check.py，
        10 项确定性检查（根标记唯一 / L0 文件存在 / 影子副本一致 /
        协议目录存在 / current.snap 可读 / numpy 探针 / mcp SDK 等）。
        PASS 才可启动推理；FAIL 时返回问题清单，阻断加载。"""
        sys.path.insert(0, str(_sub("tools")))
        try:
            from load_check import check as _lc_check, find_repo_root
            order_path = ROOT / ".trae" / "rules" / "LOAD_ORDER.json"
            issues = _lc_check(ROOT, order_path)
        except Exception as e:
            return {"ok": False, "error": f"校验器自身异常: {e}", "spum_hash": _spum_hash()}
        if issues:
            return {
                "ok": False, "check": "FAIL", "count": len(issues),
                "issues": issues, "spum_hash": _spum_hash(),
                "message": "加载链校验失败，请按问题清单修复后再启动推理。"
            }
        return {"ok": True, "check": "PASS", "spum_hash": _spum_hash()}

    @mcp.tool()
    def spum_route(query: str) -> dict:
        """关键词路由——给定用户查询词，返回建议加载的规则文件路径与
        段落锚点（匹配 MODULES.md 关键词路由表与 LOAD_ORDER.json.l0 清单）。
        用途：替代 LLM 自己"读 markdown 做路由"的不可靠行为。"""
        query_lower = query.lower().strip()
        hits = []

        # 1. 先扫 MODULES.md 的关键词路由表（人类可读主表）
        modules_path = ROOT / "MODULES.md"
        if modules_path.exists():
            for line in modules_path.read_text(encoding="utf-8").splitlines():
                line_lower = line.lower()
                if query_lower and query_lower in line_lower:
                    # 提取文件路径（markdown 链接）
                    import re
                    m = re.search(r"\[([^\]]+)\]\(([^)]+)\)", line)
                    if m:
                        hits.append({
                            "match": m.group(1), "path": m.group(2).lstrip("./"),
                            "source": "MODULES.md 关键词路由"
                        })

        # 2. 扫 L0 规则文件的文件名（简单覆盖：query 子串在文件名中）
        for rule in AXIOM_FILES:
            fname = Path(rule).name.lower()
            if query_lower and query_lower.replace(".md", "") in fname:
                hits.append({
                    "match": Path(rule).name, "path": rule,
                    "source": "L0 规则文件名匹配"
                })

        # 去重
        seen = set()
        unique = []
        for h in hits:
            key = (h["path"], h["match"])
            if key not in seen:
                seen.add(key)
                unique.append(h)

        if not unique:
            return {
                "ok": True, "query": query, "route": "L0 only",
                "message": "未命中 L1 关键词路由——使用 L0 核心层推理即可。"
            }
        return {"ok": True, "query": query, "route": unique, "spum_hash": _spum_hash()}

    @mcp.tool()
    def spum_cog_verdict(node_id: str, title: str, ancestors: str = "",
                         edges: str = "", apply: str = "false",
                         session_id: str = "mcp_cog") -> dict:
        """认知合法性审计 + 可选自动注册。
        判据追溯 GT-001~021 + 总纲 v5.2 A0-A5：
          C1 根锚定 (ancestors 至少一个在 A0-A5/N001-N022/GT-001~021)
          C2 节点 ID 格式 (PREFIX-NNN 如 LOG-022)
          C3 最小度数 (初始边 ≥ 2)
          C4 边目标合法 (已注册节点 ∪ 根节点)
          C5 dv/dt 软检查 (初始边数 ≤ DV_DT_MAX)
        ancestors/edges 用逗号分隔（CLI 风格）。
        apply="true"：审计通过后自动注册到 module_nodes.txt + edges.txt + protocol 层。"""
        sys.path.insert(0, str(_sub("core")))
        sys.path.insert(0, str(_sub("tools")))
        try:
            from spum.evolution import CognitiveFrameEngine, NewNodeProposal
        except ImportError as e:
            return {"ok": False, "error": f"evolution.py 导入失败: {e}",
                    "spum_hash": _spum_hash()}

        engine = CognitiveFrameEngine()
        edges_path = ROOT / "network" / "edges.txt"
        edges_list = engine._parse_edges_txt(str(edges_path))
        engine.load_graph_from_edges_list(edges_list)
        registered = engine._parse_module_nodes(str(ROOT / "network" / "module_nodes.txt"))

        # 解析 ancestors 和 edges 字符串
        anc_list = [a.strip() for a in ancestors.split(",") if a.strip()] if ancestors else []
        edge_list = []
        for e_str in (edges.split(",") if edges else []):
            e_str = e_str.strip()
            if not e_str or "->" not in e_str:
                continue
            parts = e_str.split("->")
            if len(parts) == 2:
                src = parts[0].strip()
                rest = parts[1].strip()
                tgt, etype = rest.split(":", 1) if ":" in rest else (rest, "drives")
                edge_list.append((src, tgt.strip(), etype.strip()))

        proposal = NewNodeProposal(
            node_id=node_id, title=title, description="",
            ancestors=anc_list, edges=edge_list, session_id=session_id,
        )
        verdict = engine.is_legitimate_V_plus(proposal, existing_node_ids=registered)

        # apply=true + verdict.pass → 自动注册
        apply_result = None
        if apply.lower() in ("true", "1", "yes") and verdict.passed:
            apply_result = engine.merge_proposal(proposal, repo_root=str(ROOT))

        return {
            "ok": verdict.passed,
            "node_id": node_id,
            "checks": verdict.checks,
            "failures": verdict.failures,
            "frame_metrics": {
                "dangling_density": engine.compute_frame_metrics().dangling_density,
                "sigma": engine.compute_frame_metrics().sigma,
            },
            "apply": apply_result,
            "spum_hash": _spum_hash(),
        }

    @mcp.tool()
    def spum_cog_audit_repo() -> dict:
        """全仓库认知合法性审计（基准测试）——返回 469 节点注册表的帧状态指标、
        根节点覆盖率、拓扑常数 12 满足状态。"""
        sys.path.insert(0, str(_sub("core")))
        try:
            from spum.evolution import CognitiveFrameEngine, ALL_ROOT_NODES
        except ImportError as e:
            return {"ok": False, "error": f"evolution.py 导入失败: {e}",
                    "spum_hash": _spum_hash()}

        engine = CognitiveFrameEngine()
        edges_path = ROOT / "network" / "edges.txt"
        edges_list = engine._parse_edges_txt(str(edges_path))
        engine.load_graph_from_edges_list(edges_list)
        registered = engine._parse_module_nodes(str(ROOT / "network" / "module_nodes.txt"))
        metrics = engine.compute_frame_metrics()

        roots_covered = registered & ALL_ROOT_NODES
        return {
            "ok": True,
            "registered_nodes": len(registered),
            "edges_count": len(edges_list),
            "frame_metrics": {
                "node_count": metrics.node_count,
                "edge_count": metrics.edge_count,
                "dangling_density": metrics.dangling_density,
                "angle_deficit_sum": metrics.angle_deficit_sum,
                "constant_12_satisfied": metrics.angle_deficit_constant_satisfied,
                "sigma": metrics.sigma,
            },
            "root_coverage": {
                "total_roots": len(ALL_ROOT_NODES),
                "covered": len(roots_covered),
            },
            "note": "Σ(6-deg)≠12 是正常的——概念图非闭合球面子图。δ>0 符合 GT-002",
            "spum_hash": _spum_hash(),
        }

    return mcp


def serve(transport="stdio", host="127.0.0.1", port=8800, allow_hosts=None,
          json_mode=True, log_level="info"):
    mcp = _build_mcp()
    if transport in ("streamable-http", "http"):
        # Streamable HTTP（MCP 2025-03-26+ 规范传输，取代 HTTP+SSE）
        # 生产建议：nginx TLS 反代 → 127.0.0.1:port/mcp
        try:
            import uvicorn
        except ImportError:
            print("HTTP 传输需要 uvicorn：pip install uvicorn", file=sys.stderr)
            sys.exit(1)
        # DNS rebinding 防护（SDK 默认白名单只含 localhost，公网 Host 会被 421）
        # allow_hosts: 逗号分隔的额外主机名/IP，每个自动扩展 <h> 与 <h>:* 两条
        hosts = ["127.0.0.1:*", "localhost:*", "[::1]:*",
                 str(host), f"{host}:{port}"]
        for h in (allow_hosts or "").split(","):
            h = h.strip()
            if h:
                hosts += [h, f"{h}:*"]
        app = None
        try:
            from mcp.server.transport_security import TransportSecuritySettings
            ts_kw = {"transport_security": TransportSecuritySettings(
                allowed_hosts=hosts)}
            try:
                # json_response=True：POST 响应回 application/json（非 SSE 帧）。
                # IDE 客户端兼容性修复——initialize 成功但 tools/list 静默失败
                # 的典型根因是客户端不解析 SSE 帧化响应体。
                app = mcp.streamable_http_app(json_response=json_mode, **ts_kw)
            except TypeError:
                # 旧版 SDK 无 json_response 参数——退回带传输安全层的默认调用
                app = mcp.streamable_http_app(**ts_kw)
        except (ImportError, TypeError):
            # 旧版 SDK 无传输安全层或无此参数——退回默认调用
            app = mcp.streamable_http_app()
        print(f"SPUM MCP 节点 (streamable-http) 监听 http://{host}:{port}/mcp "
              f"| Host 白名单: {hosts} | json_response={json_mode}",
              file=sys.stderr)
        uvicorn.run(app, host=host, port=port, log_level=log_level)
    else:
        mcp.run()  # stdio


# ================= 自检（纯标准库，CI 用） =================

def selftest():
    failures = []

    def check(name, cond, detail=""):
        tag = "PASS" if cond else "FAIL"
        print(f"  T [{tag}] {name}" + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            failures.append(name)

    # T1 公理查询
    ax_b = tool_get_axioms("base")
    ax_f = tool_get_axioms("full")
    check("axioms.base 含 A0/T11", "A0" in ax_b["content"] and "T11" in ax_b["content"])
    check("axioms.hash 格式", ax_b["spum_hash"].startswith("sha256:"))
    check("axioms.full > base", len(ax_f["content"]) > len(ax_b["content"]))
    check("axioms.tc 拒绝未登记语义", tool_get_axioms("tc")["ok"] is False)

    # T2 反模式校验
    bad = tool_validate("空间粒子逐渐填充空间，随着时间推移趋于平衡")
    check("validate 硬类命中", bad["hard_count"] >= 3, str(bad["violations"]))
    clean = tool_validate("粒子每帧加边，ρ 逐帧上升，帧间无插值")
    check("validate 干净文本通过", clean["ok"] and clean["hard_count"] == 0)
    soft = tool_validate("该解显然唯一", strict=False)
    soft_s = tool_validate("该解显然唯一", strict=True)
    check("validate 软类仅 strict 报告",
          soft["soft_count"] == 0 and soft_s["soft_count"] >= 1)
    check("validate 携带 hash", bad["spum_hash"].startswith("sha256:"))

    # T3 本体查询
    st = tool_ontology_query("", kind="stats")
    check("ontology.stats 节点规模", st["node_rows"] >= 300, str(st["node_rows"]))
    node = tool_ontology_query("ECON-006", kind="node")
    check("ontology.node ECON-006=货币", node["node"] is not None
          and "货币" in node["node"]["name"])
    fam = tool_ontology_query("BUD-023", kind="node")
    check("ontology 族级展开 BUD-023", fam["node"] is not None)
    eo = tool_ontology_query("ECON-006", kind="edges_of")
    check("ontology.edges_of 非空", eo["count"] >= 1)
    se = tool_ontology_query("汇率", kind="search")
    check("ontology.search 汇率", se["count"] >= 1)

    # T4 帧推演：确定性 + JSON 安全
    a = json.dumps(tool_p_frame_infer("concept", 3, "spum"), sort_keys=True,
                   ensure_ascii=False)
    b = json.dumps(tool_p_frame_infer("concept", 3, "spum"), sort_keys=True,
                   ensure_ascii=False)
    check("infer 确定性（两次全等）", a == b)
    ta = json.loads(a)["spum"]
    check("infer 帧数 ≥ 2", len(ta) >= 2)
    check("infer metrics 含 rho/delta",
          "rho" in ta[0]["metrics"] and "delta" in ta[0]["metrics"])
    check("infer V± 已序列化为字符串列表",
          all(isinstance(x, str) for x in ta[-1]["V_plus"]))
    bd = tool_p_frame_infer("bridge_dominated", 4, "both")
    check("infer bridge 模式双轨迹", "spum" in bd and "softmax" in bd)

    # T5 注册表对账联动（复用 CI 脚本逻辑走一遍 stats 一致性）
    check("registry_hash 格式", st["registry_hash"].startswith("sha256:"))

    # T6 轨迹谱系查询（记忆器官）
    tq = tool_trajectory_query("", "stats")
    check("trajectory.stats 读数>0", tq["ok"] is True and tq["total_edges"] > 0,
          str(tq.get("total_edges")))
    check("trajectory.stats 含会话分布", len(tq.get("sessions", {})) >= 1)
    tn = tool_trajectory_query("N013", "node")
    check("trajectory.node N013 命中", tn["ok"] is True and tn["count"] > 0,
          str(tn.get("count")))
    te = tool_trajectory_query("", "edges", limit=3)
    check("trajectory.edges limit 截断", te["ok"] is True and len(te["edges"]) <= 3)
    check("trajectory 携带 hash", tq["spum_hash"].startswith("sha256:"))

    print(f"selftest 结果: {'全部通过' if not failures else '失败 ' + str(failures)}")
    return len(failures) == 0


def main(argv):
    kv = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v
        else:
            kv[a] = True
    if "selftest" in kv:
        sys.exit(0 if selftest() else 1)
    if "serve" in kv:
        serve(transport=str(kv.get("transport", "stdio")),
              host=str(kv.get("host", "127.0.0.1")),
              port=int(kv.get("port", 8800)),
              allow_hosts=kv.get("allow_hosts"),
              json_mode=str(kv.get("json", "1")) == "1",
              log_level=str(kv.get("log", "info")))
        return
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
