# SPUM 桥接通用模板 · 母体-子项目契约

> **定位**：本模板是 **SPUM 母体分离机制**的工程规格。任何从 spum-core 分离出去的新项目，必须按本模板与 core 建立桥接。
> **已有项目**：qingmeng（青檬引擎）、qingnang（青囊生活管家）——两者的桥接已按本模板的早期版本实现。
> **审计文档**：`docs/母体定位差距审计.md` — 母体定位四要素与现有实现的差距清单。
>
> 机器读版本：见各项目的 `bridge/manifest.json`，schema 由本模板 §三 定义。

---

## 一、SPUM 母体定位（所有桥接的前提）

### 1.1 什么是 spum-core

spum-core 是 SPUM 的**理论母体**——公理的唯一权威来源、推导图谱的唯一注册中心、所有子项目的理论裁定者。

```
                    ┌── qingmeng（青檬引擎）
                    │
   spum-core  ───┬──┤
  (理论母体)      │  └── qingnang（青囊生活管家）
                  │
                  └── {未来新项目 N}  ← 当子模块达量级时从此分离
```

### 1.2 母体对所有子项目的权利与义务

**权利**：
- 所有子项目的核心理论支持从 core 桥接，子项目不得自行定义公理层
- 子项目运行中产生的理论冲突、新发现、感悟必须上报 core 裁定
- 裁定结果对子项目有约束力（采纳→更新公理，驳回→保持原样，待验证→列入实验清单）

**义务**：
- core 的公理/规则/推演结论更新后，必须通过桥接通道同步给所有子项目
- core 对上报的反馈必须给出裁定，不得沉默或无限搁置
- core 不得删除已被采纳的公理层结论，除非新裁定推翻

### 1.3 子项目对母体的权利与义务

**权利**：
- 免费获取 core 的所有理论产物（公理/规则/节点图/推演结论）
- 独立运行、独立迭代、独立商业化（代码零耦合）
- 对 core 的裁定申请复议（附新证据）

**义务**：
- 代码零耦合：不得 `import spum`，跨仓只走 exchange 目录
- 反馈必须上报：理论冲突、新发现、感悟不得私藏
- 裁定必须执行：采纳的结论必须反映到子项目的实现中

---

## 二、分离准入标准（子模块何时可以独立）

当 spum-core 内部某子模块同时满足以下三条，即可申请分离为独立项目：

| # | 标准 | 判定方法 |
|---|------|---------|
| S1 | **模块边界清晰** | 子模块的文件集合在物理目录上与其他模块无循环依赖；AGENT.md 可独立加载子模块而不加载全局 |
| S2 | **可独立运行** | 子模块有独立的入口脚本/包名/测试套件；单独 clone 子模块目录后，其 `selftest=1` 全绿 |
| S3 | **有明确产出** | 子模块有可对外投递的产物清单（至少 3 种 artifact），且能被消费方（core 或其他子项目）有效使用 |

### 分离流程

```
1. 申请：在 spum-core 创建 issue「分离申请：<子模块名>」，附 S1/S2/S3 自检清单
2. 审查：core 维护者（AI 或人类）按本模板检查清单
3. 执行：创建新项目目录（e:/工作/<子模块名>），复制子模块文件，建立 BRIDGE.md + manifest.json
4. 注册：在 spum-core 的 BRIDGE.md §六 对侧文件列表中追加新项目
5. 首桥：core 按 manifest 投递初始产物（公理/规则/节点图），子项目回传初始运行报告
```

---

## 三、Manifest 通用 Schema（机器读契约）

### 3.1 Schema 版本

```json
{
  "schema": "spum-bridge/2.0"
}
```

v2.0 相对于 v1.0 的变化：
- 新增 `role: "child-project"` 角色（原 v1.0 只有 source-of-truth / executor）
- 新增 `feedback` 字段组（反馈裁定协议，见 §五）
- `peer` 字段改为数组，支持一个 core 同时桥接 N 个子项目

### 3.2 母体侧（source-of-truth）manifest 模板

```json
{
  "schema": "spum-bridge/2.0",
  "self": {
    "project": "spum-core",
    "root": "<仓库根路径>",
    "role": "source-of-truth",
    "entrypoint": "spum:SPUM",
    "version": "source-of-truth"
  },
  "peers": [
    {
      "project": "<子项目名>",
      "root": "<子项目仓库根路径>",
      "role": "child-project",
      "entrypoint": "<子项目入口，如 qingmeng:QingmengEngine>"
    }
    // 可追加 N 个 peers
  ],
  "contract": {
    "self_doc": "BRIDGE.md",
    "template": "../spum-core/BRIDGE_TEMPLATE.md",
    "interface_rule": "<接口护栏文件路径，如 .trae/rules/spum-qingmeng-guard.md>"
  },
  "exchange": {
    "base": "bridge/exchange",
    "inbox": "bridge/exchange/inbox",
    "outbox": "bridge/exchange/outbox",
    "checksum": "sha256",
    "payload_pattern": "<artifact-id>.<ext>",
    "sidecar_pattern": "<artifact-id>.<ext>.manifest.json",
    "sidecar_fields": [
      "artifact",
      "producer",
      "generated_at",
      "sha256",
      "source_frames",
      "notes"
    ]
  },
  "exports": [
    {
      "id": "<artifact-id>",
      "path": "<仓库内相对路径>",
      "kind": "doc | data | contract",
      "purpose": "<给子项目的用途说明>"
    }
    // 必须至少 3 项（见分离准入 S3）
  ],
  "imports": [
    {
      "id": "<artifact-id>",
      "producer": "<子项目的产出方法或产出位置>",
      "ext": "<文件扩展名>",
      "purpose": "<core 消费此产物的用途>"
    }
  ],
  "feedback": {
    "channel": "bridge/exchange/inbox",
    "artifact_types": ["conflict-report", "discovery-report", "insight-report"],
    "ack_required": true,
    "sla_hours": 168
  },
  "constraints": [
    "禁止 import 对侧代码包，跨仓只经 exchange 目录",
    "公理层改动只能发生在本仓，子项目不得自行修改公理",
    "投递产物必须携带同名 .manifest.json 边车与 sha256",
    "反馈必须在 SLA 内裁定，裁定结果必须下发"
  ]
}
```

### 3.3 子项目侧（child-project）manifest 模板

```json
{
  "schema": "spum-bridge/2.0",
  "self": {
    "project": "<子项目名>",
    "root": "<本仓库根路径>",
    "role": "child-project",
    "entrypoint": "<本项目入口>"
  },
  "peer": {
    "project": "spum-core",
    "root": "<spum-core 仓库根路径>",
    "role": "source-of-truth",
    "entrypoint": "spum:SPUM"
  },
  "contract": {
    "self_doc": "BRIDGE.md",
    "peer_doc": "../spum-core/BRIDGE.md",
    "template": "../spum-core/BRIDGE_TEMPLATE.md",
    "interface_rule": "<对侧接口护栏文件路径>"
  },
  "exchange": {
    "base": "bridge/exchange",
    "inbox": "bridge/exchange/inbox",
    "outbox": "bridge/exchange/outbox",
    "checksum": "sha256",
    "payload_pattern": "<artifact-id>.<ext>",
    "sidecar_pattern": "<artifact-id>.<ext>.manifest.json",
    "sidecar_fields": [
      "artifact",
      "producer",
      "generated_at",
      "sha256",
      "source_frames",
      "notes"
    ]
  },
  "imports": [
    {
      "id": "<对侧导出 artifact-id>",
      "peer_path": "<spum-core 内相对路径>",
      "kind": "doc | data | contract",
      "consumed_by": "<本项目内消费此产物的模块>",
      "purpose": "<本项目的使用说明>"
    }
  ],
  "exports": [
    {
      "id": "<artifact-id>",
      "producer": "<本项目的产出方法或位置>",
      "ext": "<文件扩展名>",
      "purpose": "<core 消费此产物的用途>"
    }
    // 必须至少 3 项（见分离准入 S3）
  ],
  "feedback": {
    "channel": "bridge/exchange/outbox",
    "types": ["conflict-report", "discovery-report", "insight-report"]
  },
  "constraints": [
    "禁止 import spum，跨仓只经 exchange 目录",
    "公理层改动只能由 spum-core 发布，本项目不得自行修改公理",
    "投递产物必须携带同名 .manifest.json 边车与 sha256",
    "收到 core 裁定结果后必须执行或申请复议"
  ]
}
```

---

## 四、桥接通道（双向交换）

### 4.1 目录结构

```
<project>/bridge/
├── manifest.json              # 机器读契约（v2.0 schema）
├── BRIDGE.md                  # 人读契约（引用本模板）
├── manifest.schema.json       # 可选：v2.0 schema 的本地副本
└── exchange/
    ├── inbox/                 # 对侧投递进来的产物（本侧只读）
    │   ├── <artifact-id>.<ext>
    │   └── <artifact-id>.<ext>.manifest.json   # 边车
    └── outbox/                # 本侧产出待投递的产物
        ├── <artifact-id>.<ext>
        └── <artifact-id>.<ext>.manifest.json
```

### 4.2 投递流程（与 v1.0 一致，sidecar sha256 校验不变）

1. 本侧产出 → 写入 `bridge/exchange/outbox/<artifact-id>.<ext>`
2. 生成边车 `bridge/exchange/outbox/<artifact-id>.<ext>.manifest.json`
3. 放置到对侧 `bridge/exchange/inbox/<artifact-id>.<ext>`（含边车）
4. 对侧校验 sha256 后使用

### 4.3 Core 更新自动分发（v2.0 新增说明）

"core 更新自动影响所有项目" — 当前为**人工投递**模式（通过 sidecar sha256 保证完整性）。

自动化脚本（可选）：`spum-core/tools/bridge_sync.py` 可按 manifest 的 `peers` 数组，将 core 的 exports 批量投递到所有子项目的 inbox。脚本生成的产物仍需携带 sidecar sha256。

---

## 五、反馈裁定协议（v2.0 新增）

> 这是母体定位中最核心也最薄弱的环节。子项目在运行/构建/迭代过程中产生的理论层发现，必须有正式的上报通道、裁定流程和下发机制。

### 5.1 三类反馈 Artifact

| 类型 | artifact-id | 触发场景 | 典型内容 |
|------|-------------|---------|---------|
| **理论冲突** | `conflict-report` | 子项目运行时发现某公理/规则在特定条件下给出矛盾预测 | 冲突点定位（引用 core 的具体规则文件 + 行号）+ 复现步骤 + 子项目的测试用例 |
| **新发现** | `discovery-report` | 子项目探索中发现当前 core 公理未覆盖的现象或结构 | 新发现的描述 + 与现有公理的关系（是补充？是挑战？）+ 初步验证数据 |
| **新感悟** | `insight-report` | 子项目开发者/AI 在长期使用中产生的理论层启发 | 感悟内容 + 启发来源（哪个领域的运行数据？哪个帧迭代的结果？）+ 建议的公理层修订方向 |

### 5.2 反馈 Artifact 格式

```json
// 文件名：conflict-report-20260922-001.json
// 边车文件名：conflict-report-20260922-001.json.manifest.json

// 边车（sidecar）
{
  "artifact": "conflict-report",
  "producer": "<子项目名>@<版本>",
  "generated_at": "2026-09-22T10:00:00+08:00",
  "sha256": "<payload sha256>",
  "notes": "<可选备注>"
}

// payload（实际反馈内容）
{
  "type": "conflict-report",
  "id": "<子项目名>-conflict-<日期>-<序号>",
  "severity": "blocker | major | minor",
  "conflict_location": {
    "file": "<spum-core 内相对路径>",
    "section": "<章节或规则 ID>",
    "quote": "<冲突触发的原文引用>"
  },
  "reproduction": {
    "steps": ["步骤 1", "步骤 2", "..."],
    "test_code": "<可选：复现脚本或测试用例>",
    "actual_behavior": "<子项目运行时的实际输出>"
  },
  "suggestion": "<子项目建议的修正方向，可选>",
  "evidence": ["<相关测试结果文件路径>", "<相关帧快照>"]
}
```

discovery-report 和 insight-report 的 payload 结构类似，区别在于字段：
- `discovery-report` 用 `phenomenon`（现象描述）+ `coverage_gap`（当前公理的缺口）+ `preliminary_data`（初步数据）
- `insight-report` 用 `inspiration`（感悟内容）+ `source_context`（启发来源）+ `axiom_direction`（建议的公理修订方向）

### 5.3 Core 侧裁定流程（四步协议）

```
上报（子项目 outbox）           受理（core）              裁定（core）              下发（core outbox）
┌──────────────────┐        ┌──────────────────┐     ┌──────────────────┐      ┌──────────────────┐
│ feedback artifact │──────▶ │ 生成受理回执      │────▶│ 三种裁定路径       │─────▶│ 裁定结果 artifact  │
│ + sidecar         │        │ feedback-ack.json │     │                   │      │ feedback-verdict  │
└──────────────────┘        └──────────────────┘     └──────────────────┘      └──────────────────┘
                                                                                      │
                                                                                      ▼
                                                                            子项目 inbox → 执行
```

#### Step 1：上报 → 受理

子项目将 feedback artifact 放入 core 的 inbox。core 侧（AI 或人类维护者）**必须在 SLA（默认 168 小时 = 7 天）内**生成受理回执：

```json
// feedback-ack.json（core 侧生成，写入子项目 inbox）
{
  "feedback_id": "<上报时的 id>",
  "ack_at": "2026-09-23T08:00:00+08:00",
  "handler": "spum-core@v1.0",
  "estimated_verdict_date": "2026-09-28",
  "notes": "<受理时的初步分类，可选>"
}
```

#### Step 2：审查 → 裁定

core 侧按反馈类型走不同裁定路径：

| 反馈类型 | 裁定主体 | 核心问题 | 裁定标准 |
|---------|---------|---------|---------|
| conflict-report | core 公理维护者 | "这是真的冲突还是子项目的实现 bug？" | 能否在 L0 本体层复现矛盾？是 → 采纳；否 → 驳回 |
| discovery-report | core 公理维护者 + 领域维护者 | "这是新现象还是已知现象的变种？" | 现有公理能否解释？能 → 驳回（已知）；不能 → 采纳（需补充公理） |
| insight-report | core 公理维护者 | "这个感悟指向真实的公理缺口还是子项目的认知偏差？" | 能否提供可执行的验证方案？能 → 待验证；不能 → 驳回 |

#### Step 3：裁定 → 下发

```json
// feedback-verdict.json（core 侧生成，写入子项目 inbox）
{
  "feedback_id": "<原始上报 id>",
  "verdict": "accepted | rejected | pending-verification",
  "verdict_at": "2026-09-28T16:00:00+08:00",
  "handler": "spum-core@v1.0",
  "rationale": "<裁定的详细理由>",
  "actions": [
    {
      "target": "<spum-core 内待修改文件>",
      "action": "修改 | 新增 | 删除",
      "description": "<具体修改内容>"
    }
  ],
  "follow_up": "<采纳后子项目需要执行的动作；待验证时的实验方案>"
}
```

#### 裁定结果三态

| 状态 | 含义 | 子项目义务 |
|------|------|-----------|
| **accepted** | core 采纳反馈，公理层已修订 | 按 `actions` 更新 core 侧文件；按 `follow_up` 执行子项目侧同步 |
| **rejected** | core 驳回（冲突不存在 / 现象已知 / 感悟缺乏依据） | 接受裁定，可在 30 天内附新证据申请复议 |
| **pending-verification** | core 认为反馈有价值但需要验证 | 按 `follow_up` 的实验方案执行，实验结果回传后再裁定 |

---

## 六、现有项目参照

| 项目 | BRIDGE.md | manifest.json | 备注 |
|------|-----------|---------------|------|
| qingmeng | `qingmeng/BRIDGE.md` | `qingmeng/bridge/manifest.json` | v1.0 版，需按本模板升级到 v2.0（新增 feedback 字段组） |
| qingnang | `qingnang/BRIDGE.md` | `qingnang/bridge/manifest.json` | v1.0 版，同上；另有旧路径技术债待清理 |

> **升级路径**：现有项目不需要重写桥接契约，只需在 manifest.json 中追加 `feedback` 字段组（§三 v2.0 新增部分），并在 BRIDGE.md 中引用本模板即可。
