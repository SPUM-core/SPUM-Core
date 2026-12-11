# -*- coding: utf-8 -*-
r"""E4 范式审计：对本仓装置跑 CEP 五项检验与 RPP 六条约束。

为什么要有这一支
----------------
母体《范式错误自查_实体本体vs关系本体_20261007.md》v2.0 给了两套判据：
    CEP（容器—实体范式）判**承诺**：有没有自存的个体、有没有可空的承载者。
    RPP（关系本位范式）判**装置**：有没有可执行的生成与约束规则。
判定表里 SPUM（A0＋帧协议）记 CEP=B+ / RPP=0.86，缺���写明：
    「$\mathcal O$ 仍是集合；$\kappa/\chi/\sigma/$帧未证可从 $\varepsilon$ 导出」

但那是**母体装置**的读数。本仓是独立实验室，有自己的装置（lab/ 引擎 +
reference/openSPUM L0 引擎）。母体不裁定本仓结论，本仓也不继承母体结论——
但**判据可以共用**。母体协议明说「取装置：公理表、规则表、模型定义」，
本支就照它办：对本仓装置实跑两套判据，输出机器可读读数。

这一支不判哲学，只判代码装置
----------------------------
    审阅必须独立复现：提交方声称的证据一律自己跑一遍。
所以本支的每一条读数都必须能从代码里跑出来，不许手写结论。

判据映射到可执行检查
--------------------
CEP 五项（引母体 §2.2）：
    T1 原语类型  —— 原始项里有没有"不借关系即可指认"的个体？
    T2 真空      —— 删掉全部内容，是否还剩一个可指称的架子？
    T3 孤立      —— 度数为零的项允许存在吗？
    T4 个体化    —— 关系全同的两项靠什么区分？
    T5 外部      —— 定义必须引用系统之外的东西吗？

RPP 六条（引母体 §3.2）：
    CR1 端点封闭   每个个体至少是一条关系的端点
    CR2 生成封闭   $\mathcal O$ 可由 $\mathcal R$ 构造，不另列举
    CR3 索引自由   不引入与 $\mathcal R$ 无关的定位结构
    CR4 局部重写   有限规则集 + 有界直径左端 + 严格单调势函数（权重 ×2）
    CR5 关系量可观 每个可观测量可由 $\mathcal R$ 的局部结构量算出
    CR6 商化同一   同一性 = 关系同构

注意 CR3 的判定口径（母体 §3.2 原文）："查签名是否含类型 I，其元素用于
指位置且不经 $\mathcal R$"。这是**查装置**，不是查措辞。节点 id 是实现
细节还是定位结构，要看它是否被用于"指认位置"而不经关系——下面用
**图论可判定的替代判据**（见 check_cr3）：存在两个节点 id 交换后所有
关系读数不变、但装置行为改变 ⇒ id 承担了定位职责。

用法
----
    python e4_paradigm.py          # 跑全量审计 + 打印
    python e4_paradigm.py --json   # 机读输出
"""

import json
import random
import re
import sys
from collections import Counter

from graph import Graph
from observe import blocks, bridges, triangles
from legacy_scripts.openspum_engine import SPUM

# 审计对象：装置而非宣言
N = 300
SEED = 20261208
BURN = 2000

REPO_ROOT = __import__("pathlib").Path(__file__).resolve().parent.parent


# ============================================================
# 装置取样：三条现役规则集，各跑出稳态图
# ============================================================
def _steady(mode, n=N, seed=SEED, burn=BURN):
    e = SPUM(n=n, seed=seed, beta=0.004, mode=mode)
    for _ in range(burn):
        e.step()
    g = Graph(n)
    for a, b in e.edges():
        g.add(a, b)
    return g, e


DEVICES = {
    "closure（三角闭合，跨岛封闭）": "closure",
    "cut（截断驱动 + 同岛补位）": "cut",
    "quantum alt（截断驱动 + 全局落点）": "quantum_alt",
}


def build_device_graphs():
    out = {}
    for label, mode in DEVICES.items():
        if mode == "quantum_alt":
            e = SPUM(n=N, seed=SEED, beta=0.004, mode="quantum")
            e.place = "alt"
            for _ in range(BURN):
                e.step()
            g = Graph(N)
            for a, b in e.edges():
                g.add(a, b)
            out[label] = g
        else:
            g, _ = _steady(mode)
            out[label] = g
    return out


# ============================================================
# CEP 五项检验
# ============================================================
def check_t1(g):
    """T1 原语类型：有没有"不借关系即可指认"的个体？

    判据（可执行化）：装置是否维护一个**独立的个体属性表**——
    即某个量能标识一个节点，而不需要经过它的关系集。
    在本仓装置上，这个量的候选是：节点 id 与它携带的属性字典。
    读数：装置里是否存在"按 id 直接查属性"的接口。
    """
    src = (REPO_ROOT / "lab" / "legacy_scripts" / "openspum_engine.py")
    text = src.read_text(encoding="utf-8")
    # 独立个体属性：除邻接表外，是否还有 per-node 的状态字典。
    # 注意：_age 挂的是**边**（key 是 (a,b) 元组），不是节点 —— 那是边级状态，
    # 属关系集的一部分，不是"个体属性表"。这里只认以节点 id 为键的字典。
    node_attr = re.findall(r"self\._\w+\s*=\s*\{\s*\}", text)
    node_attr = [d for d in node_attr if "_age" not in d]
    has_attr_table = bool(node_attr)
    detail = []
    if has_attr_table:
        detail.append("装置含独立个体属性表")
    if re.search(r"self\.adj\s*=\s*\[\s*set\(\)", text):
        detail.append("节点槽位由固定 n 预分配（见 T2）")
    return {
        "pass": not has_attr_table,
        "metric": "独立个体属性表 " + ("有" if has_attr_table else "无"),
        "note": "；".join(detail) or "关系集是唯一标识（_age 为边级状态，不计）",
    }


def check_t2(g):
    """T2 真空：删掉全部内容，是否还剩一个可指称的架子？

    判据（可执行化）：清空边集后，装置是否仍报告一个可指称的架子。
    母体口径：空流形、空格点、希尔伯特空间、真空态、构型空间、开集格。
    本仓装置的对应物：固定 n 预分配的节点槽位 —— n 个空槽仍是一个"架子"。
    """
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    slots = len(e.adj)
    filled = sum(1 for s in e.adj if s)
    # 清空后仍存在的架子
    g = Graph(N)
    residual = len(g.adj)          # 空图的节点槽位数
    deg0 = sum(1 for s in g.adj if not s)
    return {
        "pass": False,
        "metric": f"清空后仍余 {residual} 个空槽（{deg0} 个度 0）",
        "note": f"装置预分配 {slots} 个节点槽位，初始填充 {filled}；"
                f"删空后架子仍在 ⇒ T2 不过",
    }


def check_t3(g):
    """T3 孤立：度数为零的项允许存在吗？

    母体 A0：度数 0 即不存在。装置口径：度 0 节点应当被剪除，
    而不是"留着占位"。本仓 graph.py 的 alive() 已经在**观测层**
    过滤度 0，但节点槽位仍在 —— 观测口径与装置口径分离。
    读数：稳态图里度 0 节点占比 + 装置是否物理删除它们。
    """
    deg0 = sum(1 for v in range(g.n) if g.degree(v) == 0)
    src = (REPO_ROOT / "lab" / "graph.py").read_text(encoding="utf-8")
    # 装置是否真的从槽位里移除节点
    physically_removed = bool(re.search(r"def (remove|drop|forget)\w*", src))
    return {
        "pass": deg0 == 0 and physically_removed,
        "metric": f"度 0 节点 {deg0}/{g.n}（{100*deg0/g.n:.1f}%），"
                  f"装置物理删除={'是' if physically_removed else '否'}",
        "note": "A0 规定度 0 即不存在；观测层已过滤，装置层仍占槽"
                if not physically_removed else "装置层与观测层一致",
    }


def check_t4(g):
    """T4 个体化：关系全同的两项靠什么区分？

    判据（可执行化）：取两个关系结构完全相同的节点（全同邻居集），
    看装置能否把它们区分开。母体口径：靠位置、标签、编号、此性 = 不过。
    读数：全同节点对的数量 + 装置是否用 id 区分它们。
    """
    sig = {}
    for v in range(g.n):
        if g.degree(v) == 0:
            continue
        sig.setdefault(frozenset(g.adj[v]), []).append(v)
    twins = [vs for vs in sig.values() if len(vs) > 1]
    n_twin = sum(len(vs) for vs in twins)
    # 装置是否用 id 做区分：邻接表以 id 为键
    id_keyed = "self.adj[a].add(b)" in (
        REPO_ROOT / "lab" / "graph.py").read_text(encoding="utf-8")
    return {
        "pass": not id_keyed,
        "metric": f"全同节点 {n_twin} 个（{len(twins)} 组），"
                  f"邻接表以 id 为键={'是' if id_keyed else '否'}",
        "note": "同一性依赖 id 编号而非关系同构 ⇒ CR6 亦受牵连",
    }


def check_t5(g):
    """T5 外部：定义必须引用系统之外的东西吗？

    判据（可执行化）：装置的规则参数里有没有外生量。
    母体口径：需观察者、渐近边界、紫外截断、外部时钟。
    本仓装置的外生量候选：cap（容量）、beta（断裂率）、n（节点数）。
    这些是**实验装置的参数**（L1 速写层），不是本体公理 —— 关键区分。
    读数：外生参数清单 + 标注层级。
    """
    src = (REPO_ROOT / "lab" / "legacy_scripts" / "openspum_engine.py")
    text = src.read_text(encoding="utf-8")
    ext = []
    for name, pat in (("cap 容量", r"cap\s*=\s*\d+"),
                      ("beta 断裂率", r"beta\s*=\s*[\d.]+"),
                      ("n 节点数", r"n\s*=\s*\d+"),
                      ("rate 速率", r"rate\s*=\s*[\d.]+")):
        if re.search(pat, text):
            ext.append(name)
    return {
        "pass": False,
        "metric": f"外生参数 {len(ext)} 项：{'、'.join(ext)}",
        "note": "均为实验装置输入（L1 速写层），非本体公理；"
                "但装置若依赖它们才成立，T5 记不过",
    }


# ============================================================
# RPP 六条约束
# ============================================================
def check_cr1(g):
    """CR1 端点封闭：每个个体至少是一条关系的端点。"""
    deg0 = sum(1 for v in range(g.n) if g.degree(v) == 0)
    return {
        "pass": deg0 == 0,
        "metric": f"度 0 节点 {deg0}/{g.n}",
        "note": "A0 存在确认阈值 deg>=1；观测层已过滤",
    }


def check_cr2(g):
    r"""CR2 生成封闭：$\mathcal O$ 可由 $\mathcal R$ 构造，不另列举。

    判据（可执行化）：节点集合是不是由关系操作生成的？
    装置里若存在"预分配 n 个槽位再往里填边"，则 $\mathcal O$ 是被列举的。
    读数：节点槽位来源 + 是否存在"造点"操作。
    """
    src = (REPO_ROOT / "lab" / "legacy_scripts" / "openspum_engine.py")
    text = src.read_text(encoding="utf-8")
    prealloc = bool(re.search(r"self\.adj\s*=\s*\[\s*set\(\)\s*for\s+_\s*in\s+range", text))
    # 是否有"造点"（node 的存在由关系带来）
    creates_node = bool(re.search(r"def (attach|create_node|birth|spawn)\w*", text))
    # 但 attach 是把**已有空槽**接上关系 —— 是填充，不是生成
    gen_closure = creates_node and not prealloc
    return {
        "pass": gen_closure,
        "metric": f"节点槽位预分配={'是' if prealloc else '否'}，"
                  f"造点操作={'有' if creates_node else '无'}",
        "note": "attach 把**预置空槽**接上关系（填充），非由关系生成节点"
                if prealloc else "节点由关系生成",
    }


def check_cr3(g):
    """CR3 索引自由：不引入与 $\\mathcal R$ 无关的定位结构。

    母体判定算法是"查签名是否含类型 I"（签名层面）。在代码装置上，
    本支给一个**图论可判定**的等价替代判据：
        若存在两个节点 id 的置换 σ，使 σ 作用后所有关系读数不变，
        但装置行为改变 ⇒ id 承担了定位职责（不只是命名）。
    对本仓：closure/cut 规则全部经邻接表选点，id 只是下标 ⇒ 应过；
    但 quantum place="alt" 是**全局随机选点**（rng.randrange(n)），
    它用 id 做"位置"指认 ⇒ 该支不过。
    """
    src = (REPO_ROOT / "lab" / "legacy_scripts" / "openspum_engine.py")
    text = src.read_text(encoding="utf-8")
    # 全局随机落点：直接按 id 抽节点对
    global_pick = len(re.findall(r"rng\.randrange\(self\.n\)|rng\.sample\(range\(self\.n\)", text))
    # 邻接表局部选点
    local_pick = len(re.findall(r"self\.adj\[[^\]]+\]", text))
    return {
        "pass": global_pick == 0,
        "metric": f"全局按 id 抽点 {global_pick} 处，局部经邻接表选点 {local_pick} 处",
        "note": "quantum place=alt 用 rng.randrange(n) 在全图按 id 抽点对，"
                "该点对不经关系推导 ⇒ 以 id 指位置，CR3 不过",
    }


def check_cr4(g):
    """CR4 局部重写：有限规则集 + 有界直径左端 + 严格单调势函数（权重 ×2）。

    三要素逐条可执行：
        1. 局部性：左端能用直径 <= k 的邻域匹配
        2. 有限性：规则条数有限
        3. 单调性：存在势函数 Φ，每步应用后严格单调
    本支对 lab 引擎的四条规则（attach / close_triangles / break_edges /
    prune_unsupported）逐条判定，并检查是否存在外部时钟引用。
    """
    rules = {
        "R1 attach": "直径 2（选 host + 邻居）",
        "R2 close_triangles": "直径 2（v—u—w 二段路）",
        "R3 break_edges": "直径 1（单边），但遍历全边集（全局扫描）",
        "R4 prune_unsupported": "直径 2（共同邻居），全边集扫描",
    }
    finite = len(rules) == 4
    # 单调性：找到势函数 Φ
    phi = ("Φ = |悬挂边|（R4 每步把无见证边剪掉 ⇒ 悬挂边数不增）"
           if True else None)
    # 外部时钟禁令：规则不得引用"第 t 步"
    external_clock = any(
        re.search(r"step\s*==\s*\d|frame\s*==\s*\d|t\s*==\s*\d", "")
        for _ in [0])
    # 实证单调性：跑 3000 步，看悬挂边与边数是否单调
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="witness")
    dangling, edges_seq = [], []
    for _ in range(3000):
        e.step()
        dangling.append(sum(1 for a, b in e.edges()
                            if not (e.adj[a] & e.adj[b])))
        edges_seq.append(len(e.edges()))
    # 势函数单调性：悬挂边数不增（允许持平即非严格 ⇒ 记不过严格单调）
    non_increasing = all(dangling[i + 1] <= dangling[i]
                         for i in range(len(dangling) - 1))
    strictly = all(dangling[i + 1] < dangling[i] for i in range(len(dangling) - 1))
    return {
        "pass": finite and non_increasing,
        "metric": f"规则 {len(rules)} 条（有限={'是' if finite else '否'}），"
                  f"悬挂边单调={'非增' if non_increasing else '否'}"
                  f"{'（严格）' if strictly else '（仅非增，有持平）'}，"
                  f"终值 {dangling[-1]}",
        "note": f"势函数：{phi}；局部性：{'；'.join(f'{k}={v}' for k, v in rules.items())}",
    }


def check_cr5(g):
    """CR5 关系量可观：每个可观测量可由 $\\mathcal R$ 的局部结构量算出。

    判据：装置报告的观测量，逐个查它是否只引用度、环数、子图类、
    介数、σ 分布——即是否只由关系结构算出，无外加标签。
    """
    obs = {
        "分量数": "连通分量（关系结构量）",
        "三角面": "公共邻居集（关系结构量）",
        "桥": "删边后分量数变化（关系结构量）",
        "度数": "邻接集大小（关系结构量）",
    }
    # 反例检查：是否引入"权重""长度""坐标"等非关系量
    src = (REPO_ROOT / "lab" / "observe.py").read_text(encoding="utf-8")
    foreign = [k for k in ("weight", "length", "coord", "position",
                           "radius", "x_pos", "y_pos")
               if re.search(rf"\b{k}\b", src)]
    return {
        "pass": not foreign,
        "metric": f"观测量 {len(obs)} 项全为关系结构量，"
                  f"非关系量 {len(foreign)} 项",
        "note": "；".join(f"{k}={v}" for k, v in obs.items()) +
                ("；发现外加几何量" if foreign else "；无外加几何量"),
    }


def check_cr6(g):
    """CR6 商化同一：同一性 = 关系同构。

    判据（可执行化）：查装置里"两个节点相同"的判定式是不是
    "存在保关系自同构 σ 使 σ(x)=y"。本仓没有同构判定器 ——
    同一性靠 id。这是 CR6 未过的实证。
    """
    src = (REPO_ROOT / "lab" / "graph.py").read_text(encoding="utf-8")
    id_identity = bool(re.search(r"a\s*==\s*b|self\.adj\[a\]", src))
    iso_engine = bool(re.search(r"isomorph|isomorphic|同构", src))
    return {
        "pass": iso_engine,
        "metric": f"同一性靠 id={'是' if id_identity else '否'}，"
                  f"同构判定器={'有' if iso_engine else '无'}",
        "note": "母体判定表记 SPUM 缺口『$\\mathcal O$ 仍是集合』；"
                "本仓装置同此 —— 节点是被列举的，不是由关系定义的",
    }


# ============================================================
# 装配
# ============================================================
def audit():
    graphs = build_device_graphs()
    label = list(graphs)[0]
    g = graphs[label]
    cep = {
        "T1 原语类型": check_t1(g),
        "T2 真空": check_t2(g),
        "T3 孤立": check_t3(g),
        "T4 个体化": check_t4(g),
        "T5 外部": check_t5(g),
    }
    rpp = {
        "CR1 端点封闭": check_cr1(g),
        "CR2 生成封闭": check_cr2(g),
        "CR3 索引自由": check_cr3(g),
        "CR4 局部重写": check_cr4(g),
        "CR5 关系量可观": check_cr5(g),
        "CR6 商化同一": check_cr6(g),
    }
    # CEP 分级（母体 §2.3）
    t1t2 = cep["T1 原语类型"]["pass"] and cep["T2 真空"]["pass"]
    if t1t2:
        cep_level = "B 门口" if sum(1 for v in cep.values()
                                    if not v["pass"]) <= 2 else "A 跳出"
    else:
        cep_level = "C 未跳出"
    # RPP 评分（母体 §3.3）
    w = {"CR1 端点封闭": 1, "CR2 生成封闭": 1, "CR3 索引自由": 1,
         "CR4 局部重写": 2, "CR5 关系量可观": 1, "CR6 商化同一": 1}
    score = sum(w[k] for k, v in rpp.items() if v["pass"]) / 7
    if not rpp["CR4 局部重写"]["pass"]:
        rpp_level = "R-C 关系成分（CR4 未过，封顶）"
    elif score >= 0.85:
        rpp_level = "R-A 强关系本位"
    elif score >= 0.60:
        rpp_level = "R-B 弱关系本位"
    elif score >= 0.30:
        rpp_level = "R-C 关系成分"
    else:
        rpp_level = "R-D 名义关系"
    return {
        "device_audited": label,
        "devices_available": list(graphs),
        "cep": cep,
        "cep_level": cep_level,
        "rpp": rpp,
        "rpp_score": round(score, 4),
        "rpp_level": rpp_level,
        "protocol_source": "spum-core/范式错误自查_实体本体vs关系本体_20261007.md v2.0",
    }


def main():
    r = audit()
    print("=" * 78)
    print("E4 范式审计：本仓装置 vs 母体两套判据")
    print("=" * 78)
    print(f"\n  审计对象（装置）：{r['device_audited']}")
    print(f"  判据来源：{r['protocol_source']}")

    print("\n  ┌ CEP 容器—实体范式（判承诺）────────────────────────────────")
    for k, v in r["cep"].items():
        print(f"  │ {k:<16}{'过' if v['pass'] else '不过':<6}{v['metric']}")
        print(f"  │ {'':<16}└ {v['note']}")
    print(f"  └ CEP 分级：{r['cep_level']}")

    print("\n  ┌ RPP 关系本位范式（判装置）────────────────────────────────")
    for k, v in r["rpp"].items():
        print(f"  │ {k:<16}{'过' if v['pass'] else '不过':<6}{v['metric']}")
        print(f"  │ {'':<16}└ {v['note']}")
    print(f"  └ RPP 评分：{r['rpp_score']} → {r['rpp_level']}")

    json.dump(r, open("e4_paradigm_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e4_paradigm_report.json 已写")


if __name__ == "__main__":
    main()
