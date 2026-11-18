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
| [conflict-report-20261118-001](conflict-report-20261118-001.json) | 理论冲突 | major | 膨胀机制：多中心收缩（COSM-002/006）vs 物质离散机制 | ⏸️ 待裁定 |

---

## 归档格式

- payload：`conflict-report-<日期>-<序号>.json` / `discovery-report-*.json` / `insight-report-*.json`
- sidecar：同名 `.manifest.json`（含 artifact / producer / generated_at / sha256）
- 字段规范见 `BRIDGE_TEMPLATE.md` §5.2
- 运行时交换副本同步写入 `bridge/exchange/outbox/`（该目录被 .gitignore 排除，走人工搬运）
