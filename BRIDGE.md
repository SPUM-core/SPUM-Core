# 桥接契约 · spum-core ⇄ {青檬引擎, 青檬前端, 青囊生活管家}

> 本文件是**人读**的桥接契约。机器读版本在同目录 [`bridge/manifest.json`](bridge/manifest.json)。
> 对侧文件：
> - `e:/工作/qingmeng-engine/BRIDGE.md`（青檬引擎 · SPUM 自研大模型发布 + 推理服务）
> - `e:/工作/qingmeng/BRIDGE.md`（青檬前端 · 开发者控制台 UI，消费 qingmeng-engine REST）
> - `e:/工作/qingnang/BRIDGE.md`（青囊生活管家）

## 1. 定位

`qingmeng-engine` 与 `qingmeng` 已于 2026-09-23 **重新定位**：
- `qingmeng-engine` 从"推理后端 + 本地 Ollama 模型"升级为 **"SPUM 自研大模型发布体"**（旧四层推理引擎已废弃）。
- `qingmeng` 保持前端承载层定位（开发者控制台 Taro 小程序），直接消费 qingmeng-engine 的 REST API。

本仓**不再包含青檬引擎代码**，两者代码零耦合，只通过本契约交换**成果产物**。

| | spum-core（本仓） | 青檬引擎（对侧 · 大模型） | 青檬前端（对侧 · UI） |
|:---|:---|:---|:---|
| 路径 | `e:/工作/spum-core` | `e:/工作/qingmeng-engine` | `e:/工作/qingmeng` |
| 角色 | **source-of-truth**：公理 + 本体论 + QLoRA 微调管线 | **model-release**：SPUM 自研大模型打包 + Ollama 推理服务 | **frontend**：开发者控制台 UI |
| 产出 | 公理规则 / 节点-边图谱 / 微调管线 / system prompt | Ollama Modelfile / REST API / CLI 推理工具 | UI 页面 / REST API 调用 |
| 入口 | `spum.SPUM`（`from spum import SPUM`） | `qingmeng_engine.QingmengModel` | Taro H5/WeApp |
| 模型 | `qingmeng-engine/finetune/`（QLoRA → GGUF，权重外迁 E:/spum/） | `models/Modelfile`（FROM + TEMPLATE + SYSTEM） | 无（消费 REST） |
| 通信 | bridge/exchange 产物 | HTTP REST（`localhost:8000`） | HTTP REST → qingmeng-engine |

## 2. 交换目录

```
bridge/
├── manifest.json          # 机器读契约（路径、清单、校验方式）
├── exchange/
│   ├── inbox/             # 对侧投递进来的产物（本侧只读）
│   └── outbox/            # 本侧产出待投递的产物
```

产物不入 git（`.gitignore` 只保留目录结构占位）。搬运为**人工或脚本按 manifest 执行**，不做自动同步。

### 投递流程

1. 本侧导出：产物写入 `bridge/exchange/outbox/<artifact-id>.<ext>`；
2. 生成边车：同名 `.manifest.json`，字段见下；
3. 放置到对侧 `bridge/exchange/inbox/`（同一路径名）；
4. 对侧按边车 `sha256` 校验后使用。

### 边车（sidecar）字段

```json
{
  "artifact": "finetune-readme",
  "producer": "spum-core@source-of-truth",
  "generated_at": "2026-09-23T10:00:00+08:00",
  "sha256": "<payload 的 sha256 十六进制>",
  "notes": "可选"
}
```

## 3. 本侧导出（写给对侧）

| id | 本仓路径 | 用途 | 消费方 |
|:---|:---|:---|:---|
| `finetune-readme` | `qingmeng-engine/finetune/` | QLoRA 训练管线参考 | qingmeng-engine |
| `system-prompt` | `qingmeng-engine/finetune/neutral_system.txt` | 训练所用 system 提示 | qingmeng-engine（写入 Modelfile） |
| `ollama-modelfile-ref` | `qingmeng-engine/finetune/out/Modelfile` | ChatML template + SYSTEM Prompt 参考 | qingmeng-engine |
| `spum-coder-modelfile` | `spum-coder-32k.modelfile` | 32K ctx 能力参考 | qingmeng-engine |
| `spum-core-rules` | `.trae/rules/spum-core.md` | 公理与本体论基准 | qingnang |
| `graph-nodes` | `network/nodes.txt` | 22 个核心节点定义 | qingnang |

## 4. 本侧导入（读对侧）

| id | 产出方法 | 内容 | 来源 |
|:---|:---|:---|:---|
| `finetune-quality-report` | qingmeng-engine 运行时回传 | 模型回答偏离 SPUM 底线的 JSON | qingmeng-engine |
| `conflict-report` | qingmeng-engine 训练/运行异常 | 不可解释拟合异常的 JSON | qingmeng-engine |
| `insight-report` | qingmeng-engine 开发者感悟 | 理论感悟的 Markdown | qingmeng-engine |

## 5. 硬约束

1. **禁止跨仓 import**：本仓不得 `import qingmeng_engine` 或 `import qingnang`。
   需要对方数据时走交换目录的产物文件。
2. **SYSTEM Prompt 同步**：本仓 `qingmeng-engine/finetune/neutral_system.txt` 与对侧 `models/Modelfile` 的 SYSTEM 字段必须语义一致。
   任何一方修改后，另一方需跟进对齐。
3. **权重外迁**：任何 `.safetensors`、`.gguf` 文件不进 git，外迁到 `E:/spum/`。
4. **护栏已归档**：`.trae/rules/spum-qingmeng-guard.md` 已于 2026-09-23 归档至
   `.trae/rules/_archive/spum-qingmeng-guard.DEPRECATED.20260923.md`（旧推理引擎四层架构已废弃，
   11 条不变量护栏不再适用）。
5. **产物必须带边车**：无 `sha256` 的产物视为未投递。

## 6. 对侧文件

### 青檬引擎（qingmeng-engine · 大模型发布）
- `e:/工作/qingmeng-engine/BRIDGE.md`
- `e:/工作/qingmeng-engine/bridge/manifest.json`

### 青檬前端（qingmeng · weapp）
- `e:/工作/qingmeng/BRIDGE.md`
- `e:/工作/qingmeng/weapp/`（Taro 开发者控制台）

### 青囊生活管家（qingnang）
- `e:/工作/qingnang/BRIDGE.md`
- `e:/工作/qingnang/bridge/manifest.json`

## 7. 通用模板（v2.0 · 已升级）

本桥接契约是 SPUM 母体分离机制的**一个具体实例**。通用工程规格见根目录 `BRIDGE_TEMPLATE.md`。

**本仓已于 2026-09-23 完成 v2.0 升级**（同步 qingmeng-engine 定位重构）：
- `schema` → `spum-bridge/2.0`
- `peer`（单对象）→ `peers` 数组（含 qingmeng-engine / qingmeng / qingnang 共三个子项目）
- 新增 `feedback` 字段组（channel / artifact_types / ack_required / sla_hours / adjudication_protocol）
- 子项目角色细化为 `model-release` / `frontend` / `product`（不再统一用 `executor`）

`docs/母体定位差距审计.md` 的差距清单已被 2026-09-23 重构成果取代，待后续评审是否归档。
