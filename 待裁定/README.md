# 待裁定登记区

> **定位**：理论冲突 / 新发现 / 新感悟的正式上交区。
>
> 依据 `BRIDGE_TEMPLATE.md` §五 反馈裁定协议：母体对上报的反馈必须给出裁定，不得沉默或无限搁置。
>
> **归档三态**：采纳（更新公理层结论） / 驳回（保持原样，须给出可回写的理由） / 待验证（列入实验清单）。
>
> **纪律**：教学层工件**不承担裁定**——发现隐喻或机制与正式文档冲突时，就地标注并上交此区，
> 不得私自选边（见 `.trae/rules/spum-review.md` §五之二 第 3 条、节点 AGT-002）。

---

## 待裁定清单

| 编号 | 类型 | 严重度 | 主题 | 状态 |
|---|---|---|---|---|
| [conflict-report-20261118-001](conflict-report-20261118-001.json) | 理论冲突 | major | 膨胀机制：多中心收缩（COSM-002/006）vs 物质离散机制 | **已裁定·观测简并（不判本体）** — [feedback-verdict-20261118-001](feedback-verdict-20261118-001.json) v2 裁定 L4 单中心层对 A/B 观测简并（rho_bg=-1.0 记账恒等式零区分力），COSM-002/006 维持竞争机制标注；**pending human core 本体拍板** |
| [discovery-report-20261122-001](discovery-report-20261122-001.json) | 新发现 | minor | 折叠账本：商图折叠三判据与精确计数账本（L0.5） | **已裁定·partial-accept** — [feedback-verdict-20261122-001](feedback-verdict-20261122-001.json)（2026-11-22）：(a) 四层回写已执行（spum-core.md + SPUM2611.md 对齐总纲 §6.1）；(b) 覆盖契约驳回公理上升，采纳为 L0.5 契约；(c) χ_g/χ_c 统一为文档层约定（低风险，GT-019/SPUM2610 标注待办）；(d) 多商节点 f_Q v1 已实现，列入 P1 |
| [discovery-report-20261123-001.json](discovery-report-20261123-001.json) | 新发现 | minor | 阴阳二分 = V⁺ 覆盖域划分（定理级候选）——容量阳部 = 拓扑缺陷位（χ=2） | **待裁定** — 正式登记（sidecar sha256 `3be711fc…`）：A2+V⁺局域性三步推论零新增本体承诺（定理级，不上升公理）；YB-001 实测（OpenSPUM `2f1fa04`）修正草案四元组（冠占比=(1−R/d)/2，1/2 仅 d→∞ 极限，0.3364 vs 0.3370 吻合）+ 降级几何判据 + **新发现 κ=6 容量阳部=12 个五价拓扑缺陷位（χ=2）**——"限制可达的因素是自身"的最本体读数 = 拓扑缺陷位 vs 正常位；节点注册（父 N009/N005 二选一）与定位留 core。人读全文见 [discovery-report-20261123-001-yinyang-AGT001.md](discovery-report-20261123-001-yinyang-AGT001.md) |

> **裁定进展（2026-11-18，v2 修订）**：`l4_arbitration.py` 做区分力审计（vminus dense/dangling × cap12/cap64 四组合）——
> `rho_bg` 四组合恒为 −1.0000（**记账恒等式，零区分力**），`rho_core` 随规则变（**规则读数，非机制读数**）；
> 且 A（空间流向物质）与 B（物质离散）**都预测核心净湮灭+背景净创生**，该读数两造共预测。
> 裁定：`L4 单中心层观测简并（不可区分）`，不判任一造胜出。v1 的「B 9/9 胜出」已作废（把规则恒等式误作机制证据 + C3 硬编码常量）。
> A 的差异化主张（膨胀=视界投影）落在 L4 不采样的观测者视角面（CTL-004/COG-008），**测不到不等于 A 错**。
> **此判定限观察层区分力，不判外部宇宙膨胀本体**；最终采纳/驳回由人类 core 拍板。
> 复现：`python engine/openSPUM/openspum.py arbitrate`（或独立 `python l4_arbitration.py selftest=1`，9/9，干净 GBK 控制台 exit=0）。

---

## 归档格式

- payload：`conflict-report-<日期>-<序号>.json` / `discovery-report-*.json` / `insight-report-*.json`
- sidecar：同名 `.manifest.json`（含 artifact / producer / generated_at / sha256）
- 字段规范见 `BRIDGE_TEMPLATE.md` §5.2
- 运行时交换副本同步写入 `bridge/exchange/outbox/`（该目录被 .gitignore 排除，走人工搬运）
