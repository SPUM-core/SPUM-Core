---
name: spum-pulse-refactor
description: Safe refactor of SPUM pulse-diagnosis pipeline (ppg_processing, bridge, decoder). Use when the user asks to fix, tune, or extend pulse algorithm, decoder template, six-qualities, or Wuxing delta-F mapping. Do not use for hardware-only or cross-product refactors that don't touch these three modules.
---

# SPUM Pulse Module Refactor

## Core Files (always edit these three together)

| File | Role |
|------|------|
| `青囊/脉诊/理论/ppg_processing.py` | PPG signal → six qualities (hard/smooth/coarse/rate/strength/depth) |
| `青囊/脉诊/理论/ppg_to_wuxing_bridge.py` | Six qualities → ΔF (5-dim Wuxing shift), then ΔF → syndrome via decoder |
| `青囊/脉诊/理论/syndrome_decoder.py` | ΔF → syndrome templates + five-modalities fusion |

## Before You Touch Any Code

### 1. Downstream Coupling Check

Run these greps BEFORE changing decoder/bridge signatures:

```
# ⚠️ 2026-09-23 qingmeng-engine 随 spum-engine 迁出，以下 greps 仅适用于原项目结构
# qingnang-APP 和 qingmeng-engine 不应该有直接调用
Grep "decode_syndrome|fuse_five_modalities" in qingnang-APP
Grep "decode_syndrome|fuse_five_modalities" in qingmeng-engine
```

期望结果：只有 bridge 和 decoder 自测有调用。APP/engine 通过 bridge 封装解耦。**如果 APP/engine 有直接调用，先修封装再加 grep 到 tests 目录白名单**。

### 2. SPUM Hard Constraints (read `references/spum-hard-constraints.md`)

违反这些 = 一定引入 bug。特别是：
- 五行是**同一底层血管状态的 5 视角投影**，不是 5 独立实体 → ΔF 五维强耦合
- 肝阳上亢（木亢）→ 土应↓或≈0（木消耗土储备），不能土↑
- 木僵 → 金形修剪激活 → ΔF_金 应微↑
- 模板 sig/weight 必须与测试向量方向一致

### 3. Fallback Threshold Lock

`snyndrome_decoder.py` 的 `decode_syndrome()` 中：
- `fallback_threshold = 0.14`（有 baseline）/ `0.18`（无 baseline）
- bridge 正常 mean_dev ≈ 0.08–0.12（QUALITY_ANCHORS 校正后）
- **只在 bridge 实测分布变化时调整**，不要为了让某个 case 过而调

## Core Refactor Checklist

### ppg_processing.py

| 改动点 | 规则 |
|--------|------|
| `extract_beat_features` beat 归一化 | A1_raw 必须在归一化前保存 |
| `smooth_score` 计算 | 必须用 **A1_raw_cv**（原始域），不能用 A1_cv（归一化域恒 0） |
| `compute_si` | ΔT = t(dicrotic_peak) − t(onset)；无身高 → None（不要 1.70 默认） |
| `six_qualities_from_features` 错误分支 | 返回 None + '_unmeasured'，不投假票 0.5 |
| `generate_test_ppg` | 必须含切迹+重搏波（AIx ≈ 0.20–0.28）+ 每拍 ±10% 幅值变异 |

### syndrome_decoder.py

**当前 score 语义（迭代 4）**：
```
score = cos_sim × active_ratio
cos_sim = ⟨f, w·s⟩ / (‖f‖_w · ‖s‖_w)     # 加权余弦相似度，消去模板长度依赖
active_ratio = n_active / 5.0                # 活跃维度覆盖度
# 极端加成（窄模板危急信号）：
#   n_active ≤ 2 且 max|dF| > 0.6 → active_ratio ≥ 0.6
```

| 改动点 | 规则 |
|--------|------|
| fallback 条件 | `mean_dev < threshold` 是独立充分条件，**不再叠加 score 判断** |
| `mag_scale` 参数 | 迭代 4 中为 dead parameter，保留签名仅为兼容；不要删除 |
| SYNDROMES 模板 sig/weight | 新增模板必须在 SPUM 相克约束下设计；肝阳上亢 sig 有金微↑（木僵→金修剪） |
| `fuse_five_modalities` baseline | 所有模态**必须共享同一 baseline 参数**，不能按模态分 |

### ppg_to_wuxing_bridge.py

| 改动点 | 规则 |
|--------|------|
| QUALITY_ANCHORS | 物理锚点，不要为过测试改 |
| decode_syndrome 调用 | 不传 mag_scale（用 decoder 默认 0.5） |
| SQI 降权公式 | `confidence = 0.3 + 0.5 * min(1.0, max(0.2, SQI))`，默认 0.8 兼容 |

## Self-Test Procedure (fixed order)

### Step 1 — Run Three Self-Tests

```
cd 青囊/脉诊/理论/
python ppg_processing.py      # 必须：AIx ≈ 0.20-0.28, hard ≈ 0.25-0.35, smooth ≈ 0.7-0.85
python ppg_to_wuxing_bridge.py  # 必须：测试 2 主证=正常脉象, 六品质合理
python syndrome_decoder.py    # 必须：见 Step 2 自测矩阵
```

### Step 2 — Syndrome Decoder Pass Matrix

| 测试用例 | mean_dev | 期望主证 | 备注 |
|----------|----------|----------|------|
| 正常 | 0.04 | 正常脉象 | mean_dev < 0.14 → fallback |
| 肝阳上亢 | 0.39 | 肝阳上亢 | 木↑↑火↑土≈0金微↑水↓ |
| 阴虚火旺 | 0.34 | 阴虚火旺 | 火↑↑土↓↓木↑水↓ |
| 心阳虚 | 0.28 | 心阳虚 | 木火土皆亏+金代偿 |
| 气滞血瘀 | 0.33 | 气滞血瘀 或 心脉瘀阻 | ⚠️ 近邻歧义，临床定标可解 |
| 室速/室颤 | 0.26 | 火衰 | 极端加成触发（火=-0.75） |
| 五诊合参 | — | 肝阳上亢 5/5 一致 | 各模态同方向 |

### Step 3 — Temporary Script Cleanup

`青囊/脉诊/理论/` 下所有 `_diag_*.py`、`_diag_fuse.py`、`_diag_*.py` 临时诊断脚本**每次改动后删除**。

## Documentation Writeback

改完代码必须同步：

1. **迭代协议**：`spum-core/计算机科学/迭代协议.md`
   - 新增 ITER-N 条目（编号自增）
   - 表格 + 完整归约卡片（SPUM 节点链接）

2. **迭代方向**：`青囊/脉诊/理论/SPUM-脉诊算法迭代方向-2026-09-27.md`
   - P 编号修完标记 ✅
   - 新增迭代 X 小节（触发场景 + 核心公式 + 前后对比）
   - 更新"迭代顺序"章节的 ✅/⏳ 状态

## Red Flags (stop and re-check)

- fallback 触发了非正常 case → 看 mean_dev 是真的低，还是 baseline 错了
- 窄模板（活跃维 ≤2）抢宽模板 → 看 active_ratio 是否生效，极端偏移阈值是否需要调
- 自测向量土=+0.32 却期望肝阳上亢 → 违反 SPUM 相克，改测试向量不是改模板
- bridge 输出 hard_score=0.000 → A1_raw 没保存，归一化副作用
