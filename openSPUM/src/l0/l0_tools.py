# -*- coding: utf-8 -*-
"""l0_tools.py — L0 本体的 function-calling 工具入口。

把 L0 内核/拓扑/计数接口包成带 JSON Schema 的工具（tool），供
  1. 微调数据生成（`qingmeng-engine/finetune/build_dataset.py` 的 `tool_use` 任务）——真实计算、零编造；
  2. 推理期 function-calling——LLM 调用引擎读关系状态、服从不变量判据。

设计原则
--------
- **读状态，不背状态**：工具返回的是「这次计算出来的读数」，不是字典里的答案。
- **判据在返回里**：闭合 / 角亏 / 整除强制 / 预设门控的判据，全部由 L0 现算；
  LLM 的职责是「调用 → 读返回 → 下结论」，而非复现规则文本。
- **可序列化**：所有返回都可 `json.dumps`（numpy 标量 / tuple 统一归一）。

工具集
------
  build_graph   构造图（三角剖分种子图附带面表；其余只给边表）
  combinatorics 组合拓扑：闭合 2-流形判定 / χ / F / 坏边 / 坏 link
  curvature     曲率与度数：deg 直方图 / ΣK / Σ(6−deg)
  count         计数投影算子 Π_c：预设门控读数（值 / undefined）
  forced_N      整除强制定理：(6−C)|12 ⇒ N
  frame         帧演化：跑 nframes 帧，读创生/湮灭/净 ΔE 与末态拓扑

用法
----
  from l0_tools import TOOLS, call_tool, jsonable
  r = call_tool("build_graph", {"kind": "icosa"})
"""

import json
import os
import sys
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import numpy as np  # noqa: E402

from combinatorial_proto import (  # noqa: E402
    RotNet, SEEDS, audit,
)
from l0_core import L0Core  # noqa: E402
from l0_count import OBJ_CLASSES, count as _count, forced_N  # noqa: E402
from l0_topology import (  # noqa: E402
    build_rand23, build_regular, combinatorics as _combinatorics,
    curvature as _curvature, g_bipyramid, g_grid, g_icosa, g_subicosa,
)

# 三角剖分种子图：有面表，可演化 / 计数 / 多元模式。
_SEED_KINDS = ("icosa", "tetra", "bipyramid", "patch")
# 纯边表图：无面表，只能读组合量 / 曲率 / 谱。
_EDGE_KINDS = ("subicosa", "grid", "regular", "rand23")


def jsonable(obj):
    """递归把 numpy 标量 / tuple / ndarray 归一为 JSON 可序列化类型。"""
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return jsonable(obj.tolist())
    if isinstance(obj, (bool, int, float, str)) or obj is None:
        return obj
    return str(obj)


# ============================================================
# 内部：从「种子身份」构造旋转系统（count / frame 用；边表不足以重建环序）
# ============================================================
def _rotnet(kind, n=None):
    if kind == "bipyramid":
        return RotNet(SEEDS["bipyramid"](int(n) if n is not None else 5))
    if kind in ("tetra", "icosa", "patch"):
        return RotNet(SEEDS[kind]())
    raise ValueError(
        f"count/frame 仅支持三角剖分种子图，收到 kind={kind!r}（须 ∈ {_SEED_KINDS}）")


def _audit_brief(a):
    """audit 输出的精简读数（去 cryst 等重字段，保留判据所需）。"""
    return {
        "V": a["V"], "E": a["E"], "F": a["F"], "chi": a["chi"],
        "genus": a["genus"], "S": a["S"], "d3v6": a["d3v6"],
        "n_holes": a["n_holes"], "max_hole": a["max_hole"],
        "open_ratio": a["open_ratio"], "T3": a["T3"], "sep": a["sep"],
        "struct_ok": a["struct_ok"],
        "hist": {str(k): int(v) for k, v in a["hist"].items()},
    }


# ============================================================
# 工具实现
# ============================================================
def _t_build_graph(args):
    kind = args["kind"]
    if kind in _SEED_KINDS:
        net = _rotnet(kind, args.get("n"))
        faces = sorted({tuple(sorted(net.face_vertices(c)))
                        for c in net.faces() if len(c) == 3})
        edges = sorted({(min(u, v), max(u, v))
                        for v in net.ids() for u in net.rot[v]})
        return {"kind": kind, "V": net.V(),
                "edges": [list(e) for e in edges],
                "faces": [list(f) for f in faces]}
    if kind == "subicosa":
        V, E = g_subicosa()
    elif kind == "grid":
        V, E = g_grid(int(args.get("m", 6)))
    elif kind == "regular":
        V = int(args.get("V", 42))
        E = build_regular(V, int(args.get("d", 6)))
        if E is None:
            raise ValueError(f"regular 图构造失败：V={V} d={args.get('d', 6)}")
    elif kind == "rand23":
        V = int(args.get("V", 50))
        E = build_rand23(V)
        if E is None:
            raise ValueError(f"rand23 图构造失败：V={V}")
    else:
        raise ValueError(f"未知 kind={kind!r}")
    return {"kind": kind, "V": V, "edges": [list(e) for e in E], "faces": None}


def _t_combinatorics(args):
    V = int(args["V"])
    edges = [tuple(e) for e in args["edges"]]
    faces = args.get("faces")
    if faces is not None:
        faces = [tuple(f) for f in faces]
    r = _combinatorics(V, edges, faces)
    return {"F": r["F"], "chi": r["chi"], "closed": r["closed"],
            "bad_edges": [list(e) for e in r["bad_edges"]],
            "bad_links": r["bad_links"]}


def _t_curvature(args):
    V = int(args["V"])
    edges = [tuple(e) for e in args["edges"]]
    deg, _K, sK = _curvature(V, edges)
    degs = deg.tolist()
    return {"deg_hist": {str(k): int(v) for k, v in
                         sorted(Counter(degs).items())},
            "sumK": float(sK),
            "V_minus_E_over_3": float(V - len(edges) / 3.0),
            "sum6deg": int(sum(6 - d for d in degs))}


def _t_count(args):
    G = _rotnet(args["kind"], args.get("n"))
    obj = args["obj_class"]
    presets = {}
    for key, ctor in (("closed_chi2", bool), ("tri_only", bool),
                      ("uniform_C", int), ("dmin", int)):
        if args.get(key) is not None:
            presets[key] = ctor(args[key])
    return _count(G, obj, **presets)


def _t_forced_N(args):
    C = int(args["C"])
    N = forced_N(C)
    if N is not None:
        note = (f"闭合三角剖分 + 均匀饱和 C={C} ⇒ N(6−C)=12 ⇒ N={N}")
    else:
        note = (f"C={C}：6−C={6 - C} 不整除 12（或 C<3）⇒ 无正整数解")
    return {"C": C, "N": N, "note": note}


def _t_frame(args):
    G = _rotnet(args["kind"], args.get("n"))
    core = L0Core(G, cap=int(args.get("cap", 64)), dmin=int(args.get("dmin", 3)),
                  drive=args.get("drive", "slack"), pairing=args.get("pairing", "none"),
                  vminus=args.get("vminus", "dangling"), vplus=args.get("vplus", "any"),
                  kappa=int(args.get("kappa", 6)))
    nframes = int(args.get("nframes", 1))
    frames = [core.frame() for _ in range(nframes)]
    return {"kind": args["kind"], "frames": frames,
            "final": _audit_brief(audit(core.net))}


# ============================================================
# 工具调度
# ============================================================
_DISPATCH = {
    "build_graph": _t_build_graph,
    "combinatorics": _t_combinatorics,
    "curvature": _t_curvature,
    "count": _t_count,
    "forced_N": _t_forced_N,
    "frame": _t_frame,
}


def call_tool(name, args):
    """按名称调用工具，返回可 `json.dumps` 的结果字典。"""
    if name not in _DISPATCH:
        raise ValueError(f"未知工具 {name!r}（须 ∈ {sorted(_DISPATCH)}）")
    return jsonable(_DISPATCH[name](dict(args)))


# ============================================================
# JSON Schema（function-calling 协议）
# ============================================================
def _fn(name, desc, properties, required):
    return {"type": "function",
            "function": {"name": name, "description": desc,
                         "parameters": {"type": "object",
                                        "properties": properties,
                                        "required": required}}}


TOOLS = [
    _fn("build_graph",
        "构造一个 SPUM 关系网络图。三角剖分种子图（icosa/tetra/bipyramid/patch）"
        "会附带无向三角面表 faces，可用于多元模式判定；其余图（subicosa/grid/"
        "regular/rand23）只返回边表，faces 为 null。",
        {"kind": {"type": "string", "enum": list(_SEED_KINDS) + list(_EDGE_KINDS),
                  "description": "图类型"},
         "n": {"type": "integer", "description": "bipyramid 的赤道边数（默认 5）"},
         "V": {"type": "integer", "description": "regular/rand23 的节点数"},
         "d": {"type": "integer", "description": "regular 的度数"},
         "m": {"type": "integer", "description": "grid 的边长"},
         },
        ["kind"]),
    _fn("combinatorics",
        "组合拓扑读数：判定边表是否为闭合 2-流形三角剖分，返回 F / χ / 是否闭合 / "
        "坏边 / 坏 link。faces 传三角面表走多元模式，不传则按 3-团 flag 复形推断。",
        {"V": {"type": "integer", "description": "节点数"},
         "edges": {"type": "array",
                   "items": {"type": "array", "items": {"type": "integer"},
                             "minItems": 2, "maxItems": 2},
                   "description": "无向边表 [[u,v], ...]"},
         "faces": {"type": "array",
                   "items": {"type": "array", "items": {"type": "integer"},
                             "minItems": 3, "maxItems": 3},
                   "description": "声明的三角面 [[a,b,c], ...]，可为 null"},
         },
        ["V", "edges"]),
    _fn("curvature",
        "曲率与度数读数：deg 直方图、ΣK（= V−E/3）、Σ(6−deg)。仅依赖边表，无坐标。",
        {"V": {"type": "integer", "description": "节点数"},
         "edges": {"type": "array",
                   "items": {"type": "array", "items": {"type": "integer"},
                             "minItems": 2, "maxItems": 2},
                   "description": "无向边表 [[u,v], ...]"},
         },
        ["V", "edges"]),
    _fn("count",
        "计数投影算子 Π_c：在预设门控下对三角剖分种子图计数。预设不成立时返回 "
        "kind=undefined、value=null（不是 0）。obj_class ∈ V/E/F/deg_hist/sum6deg/"
        "holes/n_shells。",
        {"kind": {"type": "string", "enum": list(_SEED_KINDS),
                  "description": "种子图身份"},
         "n": {"type": "integer", "description": "bipyramid 的赤道边数（默认 5）"},
         "obj_class": {"type": "string", "enum": list(OBJ_CLASSES),
                       "description": "计数对象"},
         "closed_chi2": {"type": "boolean", "description": "预设：χ==2"},
         "tri_only": {"type": "boolean", "description": "预设：无非三角面（无洞）"},
         "uniform_C": {"type": "integer", "description": "预设：全 deg==C"},
         "dmin": {"type": "integer", "description": "预设：全 deg>=k"},
         },
        ["kind", "obj_class"]),
    _fn("forced_N",
        "整除强制定理：闭合三角剖分 + 均匀饱和（全 deg=C）下，节点数 N 被 N(6−C)=12 "
        "强制。返回 N；无正整数解（(6−C)∤12 或 C<3）返回 null。",
        {"C": {"type": "integer", "description": "均匀饱和度 C"},
         },
        ["C"]),
    _fn("frame",
        "帧演化：跑 nframes 帧（创生→连接→变化体积→判断→删除），返回每帧创生/湮灭/"
        "净 ΔE 与末态拓扑读数。",
        {"kind": {"type": "string", "enum": ["icosa", "tetra", "bipyramid"],
                  "description": "种子图身份"},
         "n": {"type": "integer", "description": "bipyramid 的赤道边数（默认 5）"},
         "cap": {"type": "integer", "description": "容量上界（默认 64）"},
         "dmin": {"type": "integer", "description": "删除阈值（默认 3）"},
         "drive": {"type": "string", "enum": ["slack", "saturate"],
                   "description": "创生优先级（默认 slack）"},
         "pairing": {"type": "string", "enum": ["none", "conserved"],
                     "description": "湮灭配平（默认 none）"},
         "vminus": {"type": "string", "enum": ["dangling", "dense"],
                    "description": "湮灭规则（默认 dangling）"},
         "vplus": {"type": "string", "enum": ["any", "gap"],
                   "description": "创生抑制（默认 any）"},
         "kappa": {"type": "integer", "description": "平坦阈值（默认 6）"},
         "nframes": {"type": "integer", "description": "帧数（默认 1）"},
         },
        ["kind"]),
]
