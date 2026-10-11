# SPUM Hard Constraints for Pulse Diagnosis

> 从 spum-core.md / spum-wuxing.md / ITER-007~011 提炼的脉诊专用硬约束。
> 任何违反这些的改动 = 一定引入 bug。改代码前先过一遍。

## 1. 五行是 5 视角投影，不是 5 独立实体

> 来源：ITER-007 / MATH-026

- 五个 Wuxing 分量共享**同一个底层血管状态**
- 合法 ΔF 只占 R^5 中一个低维流形（GT-033）
- ΔF 分量强耦合是正确设计，不是误差传播
- 算法必须按**模式匹配**组织，不能逐分量独立判定

## 2. 五行相克约束（生理因果链）

> 来源：spum-wuxing.md §二（两个操作方向）+ 迭代 4 实测

| 原发状态 | 必有后果 | ΔF 指标 |
|----------|----------|---------|
| 木亢（弦脉） | 消耗土储备 | 土↓ 或 ≈0（**不能土↑**） |
| 木僵 | 金形修剪激活 | 金↑（ΔF_金 微正） |
| 土虚（细脉） | 火代偿性亢 | 火↑（次亢） |
| 金亢（碎裂波） | 消耗木储备 | 木≈0 或微↓ |
| 火衰（温差趋零） | 其他维度紊乱 | 火↓↓↓ 极端值 |

**实测反例**：肝阳上亢测试向量土=+0.32 → 激活脾虚湿困模板（sig_土=0.5 w_土=0.8），导致假阳性。

## 3. 迭代 4 模板签名约定

> 来源：ITER-011 / MATH-027 + 迭代 4 修复

肝阳上亢模板 sig = [1.0, 0.5, 0.0, 0.3, -0.5] （木↑↑火↑金微↑水↓）——
金↑ 是 SPUM 木僵→金修剪激活的直接推论，不是随便加的。

**新增模板必须先写 SPUM 相克推导，再定 sig/weight**。

## 4. active_ratio 降权机制

> 来源：ITER-011 解法

```python
active_ratio = n_active / 5.0                              # 默认解释力
if n_active <= 2 and max_abs_deviation > 0.6:
    active_ratio = max(active_ratio, 0.6)                  # 极端危急信号加成
```

- 窄模板（如火衰、心肾不交）默认降权到 0.2–0.4
- 窄模板活跃维有 |dF| > 0.6 时触发加成（室速火=-0.75）
- 阈值 0.6 和分母 5.0 是**经验值**，迭代 3 临床定标可改

## 5. Fallback 单条件原则

> 来源：ITER-012 + 迭代 4 简化

```python
if mean_dev < fallback_threshold:  # 独立充分条件，不再叠加 score
    primary_syn = 正常脉象
```

原因：cos_sim×active_ratio 对低幅度向量天然偏高，score 判断反而干扰。
mean_dev 低本身就是"正常"的物理证据，不需要再看 score。

## 6. Baseline 统一原则

> 来源：ITER-013

同一 fusion 调用中所有模态（脉诊/望诊/闻诊/问诊/八字）
**必须共享同一 baseline 参数**。不同 baseline = ΔF 被拉到不同局部坐标系 →
融合结果完全不可信。

## 7. Bridge ΔF 正常分布

> 来源：QUALITY_ANCHORS + 实测

- 模拟 PPG（72 BPM）mean_dev ≈ 0.08–0.12
- 真实临床 PPG（待迭代 3 定标）mean_dev 预计略高
- fallback_threshold 有 baseline = 0.14，无 baseline = 0.18

## 8. A1_raw 原始域必须保留

> 来源：ITER-012

beat 级 min-max 归一化后 A1 ≡ 1.0 → A1_cv ≡ 0 → smooth_score ≡ 1.0（恒滑脉）。
必须在归一化**前**保存 A1_raw，smooth_score 用 A1_raw_cv。
