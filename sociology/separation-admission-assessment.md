# SPUM 社会学模块·分离准入评估（S1/S2/S3）

> 评估日期：2026-10-21（Phase 5 完成时）
> 评估依据：`AGENT.md` 模块分离准入三条；`inclusion-plan.md` §5.4
> 重要前提：**分离不是目标也不预设结论**。本评估只核验技术条件是否满足；
> 不通过就继续留在母体，按"公理唯一、更新自动下传"执行。

---

## 一、S1 模块边界清晰　结论：✅ 基本通过（含 1 处跨尺度缺口，如实记录）

**要求**：G_social 与 G_econ / G_ling 的子图包含（或横切）关系完全形式化。

| 关系 | 形式化状态 | 证据 |
|------|-----------|------|
| G_econ ⊂ G_social | ✅ 已形式化 | ECON-001 注册 `G_econ ⊂ G_social ⊂ ⟨P,ε⟩`；GT-013（社会学→图论桥）；SOC↔ECON 10 条正式边（货币、企业、危机、制度崩溃↔σ重构等） |
| G_social ⊂ ⟨P,ε⟩ | ✅ 已形式化 | GT-013→SOC-001（社会网络=本体图在人类关系语义下的子图）；SOC-001→R1 |
| 语言 G_ling 与 G_social | ✅ 以横切协议形式化（非子图包含） | LING-015 言语行为=社会边操作；SOC↔LING 6 边；语言是认知子图间的 σ 同构协议，横切社会子图而非其子集 |
| 图论 GT 作为度量层 | ✅ 已形式化 | GT-005/002→SOC-004、GT-008→SOC-003/011、GT-013→SOC-008（每个社会指标的图论出处） |
| 五行 WX 跨尺度同构 | ✅ 已形式化（同构非包含） | WX-003~007→SOC-029/014/003/037/011 五形映射；skill.md §5.1 |
| 淮南子 HNZ 治理 | ✅ 已形式化 | HNZ-001~017 + SOC↔HNZ 22 边 |
| **缺口**：G_social 与健康 G_medical、与物理/化学层的跨尺度边界 | ⚠️ 未完全形式化 | 目前仅经五形/σ 隐式同构，无显式 SOC↔医学/物理边；属跨尺度投影而非子图包含，不影响社会学子图内部闭合 |
| **缺口（D11）**：G_social 与儒释道 RU/DAO/FO | ⚠️ 阻塞 | 儒释道节点未注册，SOC→RU 边仅注释登记；这是**外模块欠债**，非社会学边界缺陷 |

**判定**：社会子图内部边界（与经济、语言、图论、五行、淮南子）均已形式化并双向可查；
遗留两处一处是跨尺度（健康/物理，可后续显式化）、一处是外模块未注册（D11）。
S1 判定为**基本通过**，不构成分离障碍。

---

## 二、S2 可独立运行　结论：✅ 通过

**要求**：模拟引擎不 import core 即可跑（纯标准库）。

核查（`grep import sim/*.py + verify_sociology.py`）：

| 文件 | 依赖 |
|------|------|
| `sim/metrics.py` | 仅 `math / collections` |
| `sim/society_core.py` | `random` + 包内 `metrics` |
| `sim/shocks.py` | `random / copy` + 包内 `metrics` |
| `sim/dashboard.py` / `org_diagnose.py` / `policy_sandbox.py` | `argparse/csv/io/json/os/sys` 标准库 + 包内模块 |
| `verify_sociology.py` / `verify_thresholds.py` | `argparse/copy/random/statistics/os/sys` + `sim` 包 |

**全模块零 `OpenSPUM/core` 依赖，无 numpy/networkx**（对齐五行 verify 先例）。
任意机器 `python verify_sociology.py --selftest 1` 开箱即跑（15/15 硬断言）；
`verify_thresholds.py` 方向断言 3/3。S2 **通过**。

---

## 三、S3 ≥3 种 artifact　结论：✅ 通过（实测 4 种）

| # | artifact 类型 | 实物 |
|---|--------------|------|
| ① | 理论文档集 | 七大基础 + 经典四大家 + 中层九篇 + 淮南子 + 社会网络，共 21 篇 .md |
| ② | 可执行 verify | `verify_sociology.py`（E1~E7，硬断言 15/15）+ `verify_thresholds.py`（方向断言 3/3）|
| ③ | 可交互工具 | `sim/dashboard.py`（健康仪表盘）、`sim/org_diagnose.py`（组织诊断+并联建议）、`sim/policy_sandbox.py`（δ 预警沙盘）|
| ④ | 经典归约集 | 齐美尔/涂尔干/韦伯/马克思四篇（T1 拓扑翻译+映射表+排除清单）|

S3 要求 ≥3，**实测 4 种，达标**。

---

## 四、总体结论与建议

| 准入条 | 结论 |
|--------|------|
| S1 边界清晰 | ✅ 基本通过（跨尺度/外模块两处缺口已登记，不阻塞）|
| S2 可独立运行 | ✅ 通过（纯标准库，零 core 依赖）|
| S3 ≥3 种 artifact | ✅ 通过（4 种）|

**技术准入条件已满足，但建议：暂不物理分离，继续留在 spum-core 母体。**

理由（基于 SPUM 治理而非技术做不到）：
1. 公理唯一、更新自动下传：R1~R9、META-T1~T8 仍在演化（如本轮 R5 社会版已被 E4 修正为条件命题）；
   分离后核心公理更新需手动回灌，制造同步成本与分叉风险（本项目已三次遇到双副本分叉）。
2. 跨模块桥接刚正式化（Phase 4 共 134 条 SOC 端点边），SOC↔ECON/LING/HNZ/PROG 正处于高频双向修订期，
   同仓便于边集与节点的一致性校验。
3. D11（儒释道）未注册、跨尺度边界（健康/物理）未显式化——社会学子图尚未完全脱离母体的待发育连接。

**复评条件**：当 D11 落地、跨尺度边界显式化、且母体公理（R/META-T）进入稳定冻结期后，
可再次以本评估三条复评；在此之前，模块以"目录级独立（代码纯标准库、可整目录拷出）"形态
维持**逻辑独立、物理同仓**，兼顾可运行性与公理一致性。

---

## 五、复现命令

```bash
python 社会学/verify_sociology.py --selftest 1     # E1~E7 硬断言 15/15
python 社会学/verify_thresholds.py --seeds 10      # 健康阈值方向断言 3/3
python 社会学/sim/dashboard.py                     # 仪表盘（合成社会）
python 社会学/sim/org_diagnose.py                  # 组织诊断（15 人合成演示）
python 社会学/sim/policy_sandbox.py                # δ 预警沙盘
```
