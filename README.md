---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: e481ad6ee04e2abcc5574a477e9532da_ca475578b89f11f1b172525400248c00
    ReservedCode1: i3cTbLI2HYkc/EDnNvHke5CyOd3eTbYgCqpbbeD73k27coHGdczwRUbGAfiJpRDTm1eJaBG25w173/mpQLmEKcTs5/AaAepzMhncBLR+Ndv2AYlU+HBbY6FUrgTV+eJ337e9XEPFAPwkZyjUkiuhbfO8E5myUjZN/VD0isKfcre3PtDe2RHeOg8B8xc=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: e481ad6ee04e2abcc5574a477e9532da_ca475578b89f11f1b172525400248c00
    ReservedCode2: i3cTbLI2HYkc/EDnNvHke5CyOd3eTbYgCqpbbeD73k27coHGdczwRUbGAfiJpRDTm1eJaBG25w173/mpQLmEKcTs5/AaAepzMhncBLR+Ndv2AYlU+HBbY6FUrgTV+eJ337e9XEPFAPwkZyjUkiuhbfO8E5myUjZN/VD0isKfcre3PtDe2RHeOg8B8xc=
---

# SPUM 引擎（spum-engine）｜青囊后端引擎服务器

> **最后更新：2026-09-25 | 版本：v0.1（设计阶段） | 严格消费级，非医疗器械**
> **角色定位**：青囊生活管家的后端引擎服务器——承载先天向量生成、后天漂移拟合、药膳反馈校正等 SPUM 核心向量计算；对外提供 FastAPI 服务；跨仓消费 spum-core 权威基准。
> **生态关系**：qingnang = 资料库（本仓只参考其工具层清单，不复制内容）；spum-core = 理论权威（映射规则唯一修订方）；qingmeng-engine = 推理服务参照（FastAPI 模式）。

## 命名区分声明

| 项目名 | 拼音 | 一句话 |
|--------|------|--------|
| **SPUM 引擎** | spum-engine | 本仓。青囊后端引擎服务器，向量计算与推演服务 |
| 青檬引擎 | qingmeng-engine | SPUM 自研大模型发布仓库（Ollama + 推理服务） |
| 青囊生活管家 | qingnang | 可穿戴硬件产品（本仓的资料库参考） |

⚠️ 三者拼音近似（spum · qīng méng · qīng náng），文档、命名、对外介绍一律用中文全名。

## 目录结构

```
spum-engine/
├─ README.md                          ← 本文件
├─ docs/                              ← 核心设计文档
│   ├─ 01_核心向量计算伪代码.md         ← 三大模块伪代码（先天/漂移/药膳反馈）
│   ├─ 02_数据库表结构设计.md           ← PostgreSQL 表结构（Phase 2 目标，SQLite 兼容）
│   └─ 03_前端拓扑可视化页面设计.md      ← Vue3 + ECharts 可视化
├─ bridge/                            ← 预留 spum-bridge/2.0 契约（manifest.json + exchange/）
├─ app/                               ← 预留 FastAPI 服务代码（参照 qingmeng-engine 模式）
├─ core/                              ← 预留向量计算实现（复用 qingnang 工具层清单，不复制）
└─ web/                               ← 预留 Web 可视化端（Vue3）
```

**拓扑本体层（Phase 0 原型，2026-09-25 实证完成）**

> TopoEngine + InstinctBridge + WuXingMetrics 三组件当前位于 `qingmeng-engine/qingmeng_engine/spum/`，随青檬引擎仓发布。Phase 0 验证阶段跨仓调用（经 bridge 契约），Phase 1+ 迁入本仓 `core/spum/` 子包。

| 组件 | 当前位置 | 职责 | 实证 |
|------|---------|------|------|
| TopoEngine | `qingmeng_engine/spum/topo_engine.py` | 正二十面体骨架 + 帧演化（悬挂→创生→修复 自然循环） | ✅ 种子边→frame 30 hanging=2→frame 60 hanging=0 |
| InstinctBridge | `qingmeng_engine/spum/instinct_bridge.py` | 触觉投影（用户输入 → 触碰拓扑身体 → 触感信号） | ✅ "放新概念青囊"触发最强触碰 0.54 vs 基线 0.37 |
| WuXingMetrics | `qingmeng_engine/spum/wuxing.py` | 五形健康诊断（拓扑图 → 五维向量 + 病理） | ✅ 原生 networkx/numpy，零外部依赖 |

**Phase 0 实证里程碑（完整数据归档于 `qingmeng-engine/neutral_vs_lora.json`、`mbpp_results.json`、`bridge_closed_loop_result.json`）**

| 实验 | 结果 |
|------|------|
| neutral vs lora PPL 裁决 | MERGED 10.41 vs BASE 15.89（-34.5%） |
| MBPP-100 回归测试 | MERGED 56% vs BASE 36%（+20 pp） |
| Bridge→LLM 信号响应 | spum_basic Jaccard 0.170（完全不同视角） |
| 拓扑悬挂自然循环 | 种子边→frame 30 hanging=2→frame 60 hanging=0 |

## 设计基准

| 维度 | 基准 |
|------|------|
| 全生态架构 | 《SPUM-PROJECT/01_研发中心/青囊产品开发文档/青囊生活管家全生态架构.md》 |
| 硬件参数 | ESP32 + MAX30102，PPG 采样 50Hz（对齐《青囊固件架构设计》） |
| 合规 | 非医疗；全部「趋势观察提示」措辞；禁用诊断/治疗/疗效/处方等词汇；文案强制前置标注 |
| 跨仓契约 | spum-bridge/2.0：manifest.json + exchange/，产物带 sha256 边车，禁止跨仓 import |
| 权威映射 | 八字干支→五形 S 向量、PPG 波形→脉象观测向量 均在 spum-core 修订，本仓经 bridge 消费 |
| 存储 | Phase 0：SQLite + 本地文件；PostgreSQL/InfluxDB/MinIO/Celery 按阶段引入 |

## 设计文档索引

1. [01_核心向量计算伪代码.md](<E:\工作\spum-engine\docs\01_核心向量计算伪代码.md>) —— 先天基底向量生成、后天漂移拟合、药膳反馈校正
2. [02_数据库表结构设计.md](<E:\工作\spum-engine\docs\02_数据库表结构设计.md>) —— 用户/向量/PPG 时序/干预记录/知识库表
3. [03_前端拓扑可视化页面设计.md](<E:\工作\spum-engine\docs\03_前端拓扑可视化页面设计.md>) —— 五形向量空间 + 漂移矢量图

## 生态协同说明

- **输入**：生辰（用户录入）、观测样本（PPG/问诊/舌象/声纹，经网关中转层）、spum-core 权威映射产物（exchange 投递）
- **输出**：V_base / ΔV 漂移 / 干预校正报告 / 生活方案建议（趋势观察提示）
- **不越权**：不定义权威映射、不跨仓 import、不存储原始敏感数据出仓（PPG 原始数据仅本仓私有）
*（内容由AI生成，仅供参考）*
