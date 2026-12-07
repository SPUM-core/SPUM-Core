# SPUM 经济学

> 经济交换子图的拓扑形式化。将经济学的全部研究对象——市场、货币、价格、供需、劳动、资本、增长、周期、危机——统一还原为 ⟨P, ε⟩ + σ 梯度 + V⁺/V⁻ 的图论表达。
>
> **核心立场**：经济学不是"关于稀缺资源配置的学问"——是关于**资源 σ 分布在交换子图中如何通过 V⁺/V⁻ 操作进行重配置的拓扑动力学**。亚当·斯密的"看不见的手" = ∇σ 梯度。马克思的"生产关系" = 度数分布不对称。凯恩斯的"有效需求不足" = ∇σ 通讯断裂。
>
> **导航**：skill.md (source repository only) — 研究范式（22 节点）

---

## 目录结构

```
经济学/
├── README.md                    # 本文件 — 总索引
├── 模块推进计划.md               # 执行总纲（Phase E0~E5，2026-10-21 立）
├── skill.md                     # SPUM 经济学子网研究范式 Skill（37 节点）
├── spum-经济网络.md               #   经济作为交换子图的形式化定义（4 节点）
├── spum-货币与价值.md              #   货币=V⁺/V⁻标准化令牌，价值=∇σ信号（3 节点）
├── spum-市场与价格.md              #   市场=高连通子图，价格=σ交换比瞬时编码（3 节点）
├── spum-供需与分配.md              #   供需=σ缺口 vs σ盈余，分配=σ分布快照（3 节点）
├── spum-劳动与资本.md              #   劳动=deg消耗（流量），资本=累积V⁺容量（存量）（3 节点）
├── spum-增长与周期.md              #   增长=净V⁺累积，周期=σ阻尼振荡（3 节点）
├── spum-经济危机.md               #   危机=V⁻级联，重构=σ重置（3 节点）
├── spum-制度与政策.md              #   制度边=元约束，政策=V⁺/V⁻注入，监管=防火墙（3 节点，2026-10-21）
├── spum-金融中介.md               #   信贷=内生货币V⁺，利率=跨帧折现率分层（3 节点，2026-10-21）
├── spum-企业与组织.md              #   企业=内部V⁺替代市场V⁺，交易成本，委托-代理（3 节点，2026-10-21）
├── spum-信息与博弈.md              #   信息=σ采样，博弈=同帧策略互动，声誉=边历史（3 节点，2026-10-21）
└── spum-贸易与汇率.md              #   贸易=跨子图交易边，汇率=σ_money交换比，货币层级=子图嵌套（3 节点，2026-10-21）
```

---

## 文件索引

| 文件 | 核心命题 | 节点 |
|------|---------|------|
| [spum-经济网络.md](spum-economic-network.md) | G_econ ⊂ G_social ⊂ ⟨P,ε⟩；交易=双向V⁺/V⁻；σ_econ；经济不完美定理 | ECON-001~004 |
| [spum-货币与价值.md](spum-money-and-value.md) | 价值=∇σ_resource拓扑信号；货币=标准化V⁺/V⁻对偶令牌；价格=货币边/资源边交换比 | ECON-005~007 |
| [spum-市场与价格.md](spum-markets-and-prices.md) | 市场=高连通替代路径子图；竞争=替代路径存在；均衡=∇σ趋零；一价定律=小世界收敛 | ECON-008~010 |
| [spum-供需与分配.md](spum-supply-demand-and-distribution.md) | 需求=σ缺口；供给=σ盈余；分配=σ分布快照；市场出清=剩余∇σ<运输成本 | ECON-011~013 |
| [spum-劳动与资本.md](spum-labor-and-capital.md) | 劳动=deg消耗（流量）；资本=累积V⁺容量（存量）；工资=deg定价；利息=跨帧折现率 | ECON-014~016 |
| [spum-增长与周期.md](spum-growth-and-cycles.md) | 增长=净V⁺累积；GDP=交易边权重和；周期=σ阻尼振荡；稳态=拓扑饱和 | ECON-017~019 |
| [spum-经济危机.md](spum-economic-crisis.md) | 危机=V⁻级联；系统性风险=全连通无防火墙；σ重构=清除坏边后重建 | ECON-020~022 |
| [spum-制度与政策.md](spum-institutions-and-policy.md) | 制度边=元约束（产权/契约/准入）；政策=V⁺/V⁻注入（ΔS，META-T7）；监管防火墙=子图隔离边 | ECON-023~025 |
| [spum-金融中介.md](spum-financial-intermediation.md) | 金融中介=货币边创生子图；信贷=内生货币V⁺；利率=跨帧折现率分层（L0→L1→L2） | ECON-026~028 |
| [spum-企业与组织.md](spum-firms-and-organizations.md) | 企业=内部V⁺替代市场V⁺的闭合子图；交易成本=市场边开销；委托-代理=内部边不对称deg | ECON-029~031 |
| [spum-信息与博弈.md](spum-information-and-games.md) | 信息=σ采样；信息不对称=采样邻域包含；博弈=同帧策略互动；声誉=边历史统计 | ECON-032~034 |
| [spum-贸易与汇率.md](spum-trade-and-exchange-rates.md) | 贸易=跨子图交易边；汇率=σ_money跨子图交换比；国际货币层级=子图嵌套 | ECON-035~037 |

---

## 37 节点速查表

| 节点 ID | 概念 | 一句话定义 | 来源 |
|---------|------|----------|------|
| ECON-001 | G_econ | 经济子图——交易有向加权边 | spum-经济网络.md |
| ECON-002 | 交易 V⁺/V⁻ | 双向边创建——V⁻_resource + V⁺_money | spum-经济网络.md |
| ECON-003 | σ_econ | 经济密度 = \|V\|/\|E_econ\| | spum-经济网络.md |
| ECON-004 | 经济不完美 | 永远存在 deg_econ<2 和 ∇σ≠0 | spum-经济网络.md |
| ECON-005 | 价值 | ∇σ_resource——稀缺性梯度信号 | spum-货币与价值.md |
| ECON-006 | 货币 | 标准化 V⁺/V⁻ 对偶令牌 | spum-货币与价值.md |
| ECON-007 | 价格 | 货币边/资源边——σ压缩信号 | spum-货币与价值.md |
| ECON-008 | 市场 | 高连通+替代路径子图 | spum-市场与价格.md |
| ECON-009 | 竞争 | 替代交易路径 ≥ 2 | spum-市场与价格.md |
| ECON-010 | 均衡 | ∇σ_resource = 0（永不完美达到） | spum-市场与价格.md |
| ECON-011 | 需求 | σ_resource 缺口 | spum-供需与分配.md |
| ECON-012 | 供给 | σ_resource 盈余 | spum-供需与分配.md |
| ECON-013 | 分配 | σ_resource 分布的当前快照 | spum-供需与分配.md |
| ECON-014 | 劳动 | deg 消耗流量——用于 V⁺_resource | spum-劳动与资本.md |
| ECON-015 | 资本 | 跨帧累积 V⁺ 容量——存量 | spum-劳动与资本.md |
| ECON-016 | 工资与利润 | 工资=deg定价；利润=资本V⁺增量 | spum-劳动与资本.md |
| ECON-017 | 经济增长 | 净 V⁺ > V⁻ 的持续累积 | spum-增长与周期.md |
| ECON-018 | 经济周期 | σ_econ 分布阻尼振荡 | spum-增长与周期.md |
| ECON-019 | 增长极限 | dv/dt 逼近天花板——稳态 | spum-增长与周期.md |
| ECON-020 | 经济危机 | V⁻ 级联——关键节点触发连锁删边 | spum-经济危机.md |
| ECON-021 | 系统性风险 | 子图全连通——无防火墙隔离 | spum-经济危机.md |
| ECON-022 | σ 重构 | 危机后清除坏边+重建交易边 | spum-经济危机.md |
| ECON-023 | 制度边 | 约束交易边可行域的元边——产权/契约/准入三型 | spum-制度与政策.md |
| ECON-024 | 政策V⁺注入 | 政府子图的定向V⁺/V⁻事件序列（ΔS干预） | spum-制度与政策.md |
| ECON-025 | 监管防火墙 | 低权重/高成本边——阻断V⁻级联，代价是替代路径减少 | spum-制度与政策.md |
| ECON-026 | 金融中介 | 高deg+高介数货币边节点簇——期限转换+信贷创生 | spum-金融中介.md |
| ECON-027 | 信贷创造 | 内生货币V⁺——贷款成对创造资产边+存款货币边 | spum-金融中介.md |
| ECON-028 | 利率结构 | 跨帧折现率分层L0政策→L1基准→L2信贷 | spum-金融中介.md |
| ECON-029 | 企业子图 | 内部V⁺替代市场V⁺的闭合区域——C_internal<C_market | spum-企业与组织.md |
| ECON-030 | 交易成本 | 市场边建立/维护开销——搜索∝L_econ+协商+担保+适应 | spum-企业与组织.md |
| ECON-031 | 委托-代理 | 内部边不对称deg——治理=采样边+替代路径再注入 | spum-企业与组织.md |
| ECON-032 | 信息不对称 | 采样邻域包含——买家σ采样⊂卖家；柠檬市场=逆向选择 | spum-信息与博弈.md |
| ECON-033 | 博弈帧态 | 多子图同帧策略互动——纳什均衡=无单方有利V⁺的帧态 | spum-信息与博弈.md |
| ECON-034 | 声誉边 | 交易边历史跨帧统计——跨帧信息压缩 | spum-信息与博弈.md |
| ECON-035 | 跨子图贸易边 | 跨国V⁺/V⁻桥+运输/关税/汇兑附加；比较优势=转化比差异 | spum-贸易与汇率.md |
| ECON-036 | 汇率 | 两种货币子图的σ_money交换比——ECON-007跨子图投影 | spum-贸易与汇率.md |
| ECON-037 | 国际货币层级 | 储备⊃区域⊃本国货币子图嵌套——路径依赖锁定 | spum-贸易与汇率.md |

---

## R1-R9 经济学映射

| 编号 | 根节点 | SPUM 定义 | 经济学映射 |
|------|--------|----------|---------|
| R1 | **⟨P, ε⟩** | 节点集 + 边集 | G_econ——经济交换子图。人为节点，交易为有向加权边 |
| R2 | **V⁺/V⁻** | 创生/湮灭事件 | 交易——双向 V⁺/V⁻：商品流出+货币流入 |
| R3 | **离散帧 τ** | 演化步数 | 经济变化的逐帧累积——没有"趋势"，只有逐笔交易 |
| R4 | **dv/dt ≤ const** | 单帧变化上限 | 交易容量天花板——单人单帧能完成的交易数有限 |
| R5 | **不完美定理** | 每帧必残留悬挂端 | 永远存在经济孤立者（deg_econ<2）和资源稀缺（∇σ≠0） |
| R6 | **S 向量** | 五维结构健康向量 | 经济健康向量——σ分布、∇σ幅度、deg分布等 |
| R7 | **健康多面体 H** | S 向量的稳定区间 | H_econ——周期振幅在可容忍范围内的经济健康区间 |
| R8 | **ΔS** | 单帧 S 变化量 | ΔS_econ——一帧内的GDP变化+σ分布变化 |
| R9 | **σ** | 空间密度 = \|P\|/\|ε\| | σ_resource——资源分布密度，∇σ = 经济驱动力 |

---

## 与社会学模块的连接

经济学模块继承并扩展社会学模块：

| 社会学基础 | 经济学扩展 |
|-----------|----------|
| SOC-001 G_social | ECON-001 G_econ ⊂ G_social |
| SOC-002 社会 V⁺/V⁻ | ECON-002 交易 V⁺/V⁻ ——社会 V⁺ 的子集 |
| SOC-008 权力 | ECON-014/015 劳动与资本——权力的经济来源 |
| SOC-011 不平等 | ECON-013 分配——不平等在资源 σ 上的投影 |
| SOC-020~022 社会变迁 | ECON-020~022 经济危机——快变迁在经济子图上的表现 |

---

## 股票分析工具（代码在子项目 qingmeng-engine）

> **⚠️ 2026-09-25 迁移说明（2026-10-21 回写修正）**：本模块的全部实现代码（18 个 .py + `_lib/`）已于 2026-09-25（spum-core commit `5f80d57`「全量迁出 C 类实现代码」）迁至子项目 **`qingmeng-engine/experiments/economics/`**。spum-core 自此为纯理论仓（.md/.txt/.csv），本目录不含任何 .py——按旧版 README 在本目录运行 `from daily_phase import ...` 必然 ImportError。
>
> **使用方式**：进入 `qingmeng-engine/experiments/economics/` 后按下方架构与示例运行；理论依据以本目录七个 `spum-*.md` 为唯一权威。验证结论已按母体反馈协议回流为 **[SPUM_股票预测_关键发现与代码总结.md](SPUM_stock-prediction-findings-and-code-summary.md)**（v1.2，2026-08-13）。

将 SPUM 五形相位理论应用于 A 股市场，从"价格曲线拟合"转向"实体相位识别"。

| 层 | 文件（位于 `qingmeng-engine/experiments/economics/`） | 职责 | 依赖 |
|----|------|------|------|
| **核心** | `daily_phase.py` | ★ 五形相位检测引擎(主交付物) — 自适应百分位+方向预测+网格校准 | numpy, pandas |
| **验证** | `verify_daily_phase.py` | 验证脚本 — 合成语义 8 项 + 真实回测 + 跨股票规则诊断 | akshare |
| **相位** | `spum_cycle.py` | 五形相位识别 + 耦合链过渡预测 + 股价投影（季度级，待验证） | industry_mapping.py, numpy |
| **映射** | `industry_mapping.py` | 行业专属指标→相位映射表（科技/消费/制造/地产） | — |
| **回测** | `spum_backtest.py` | 历史回测 + 结果分析框架 | daily_phase.py |
| 数据 | `stock_sigma.py` | σ 振荡器 — 作为市场层参考信号 | akshare |
| 财务 | `stock_wuxing.py` | 五形财务分析 — 从财报提取五形向量 S | akshare |
| 扩展 | `stock_sigma_multi.py` | 多股 G_econ 子图联动 | stock_sigma.py |
| 执行 | `stock_sigma_trader.py` | 交易信号执行 + 仓位管理 + 风控 | stock_sigma.py |
| 预测 | `stock_sigma_predictor.py` | 方向概率预测器 | stock_sigma.py |
| 调优 | `stock_sigma_optimizer.py` | 参数网格搜索 + 历史回测 | stock_sigma.py |

**快速使用（推荐 — daily_phase 核心引擎）：**

> 数据源说明：`stock_zh_a_hist`（东方财富）在 2026-08 存在连接失败问题，推荐使用新浪源
> `stock_zh_a_daily`（含 volume 列，daily_phase 量比计算必需）。腾讯源 `stock_zh_a_hist_tx`
> 可用但返回列为 amount 而非 volume。

```python
# 工作目录 = qingmeng-engine/experiments/economics/
from daily_phase import DailyPhaseDetector, backtest, calibrate
import akshare as ak
import pandas as pd

# 1. 获取日线数据 (新浪源, 含 volume)
df = ak.stock_zh_a_daily(symbol='sz002415')  # 海康威视(最佳标的)
df['date'] = pd.to_datetime(df['date'])
df = df.set_index('date').sort_index().tail(500)

# 2. 方向预测 (下一帧)
detector = DailyPhaseDetector()
profile = detector.detect(df)
direction, confidence, reason = profile.predict_next_direction()
print(f'{direction} conf={confidence:.0%} [{reason}]')

# 3. 回测验证
result = backtest(df, window=240, min_confidence=0.30)
print(f'acc={result["accuracy"]:.0%} sig={result["signals"]}')

# 4. 个股参数校准
best = calibrate(df, window_base=240, fast=True)
print(best['params'])
```

**备用 — spum_cycle 财务相位分析：**

```python
# 工作目录 = qingmeng-engine/experiments/economics/
from spum_cycle import analyze_company, print_cycle_report

ind = ak.stock_financial_analysis_indicator(
    symbol='300750', start_year='2022'
)
result = analyze_company('300750', '宁德时代', 'tech', indicators=ind)
```

**核心架构：**

```
financial data → industry_mapping.py → phase detection → coupling chain → price projection
                    (可配置指标映射)    (相位占优度≠健康)   (火→金→土→火→水→木)  (相位过渡→货币投影)
```

## 里程碑

> **执行总纲**：[模块推进计划.md](module-roadmap.md)（2026-10-21 立，Phase E0~E5）。下表版本状态随计划执行滚动更新。

| 版本 | 日期 | 内容 |
|------|------|------|
| v1.0 | 2026-06-16 | 22 节点，7 大子领域全部建立 |
| v1.1 | 2026-07-09 | **股票分析工具**：五形相位识别 + 行业适配映射 + 耦合链过渡预测 |
| v1.2 | 2026-08-13 | **引擎验证与校准**：合成语义 8/8 通过；修复 percentile 并列极值 bug、earth 公式缺陷；预测规则 v3 数据校准（火亢=动量延续↗、金亢=突破↗、火+水=过热反转↘）；跨股票回测 acc 50.5%，↘ 信号 53.0% 为最强方向 |
| v1.2.x | 2026-10-21 | **债务清理（计划 Phase E0）**：代码迁出回写（README/股票总结文档改指 qingmeng-engine）、悬空跨模块引用修正、skill.md 版本对齐 |
| v1.2.1 | 2026-10-21 | **E5 验证闭环**：spum_cycle 行情路径 40/40 结构有效；日线→季度领先性检验阴性（26.7% vs 持续性 78.9%，p=0.62，如实记录）；A 股 σ 分布实测 G=0.7438/HHI≈190（5097 只，2026-10-21）——见 [SPUM_经济学模块_E5验证记录_20261021.md](SPUM_economics-module_E5-verification-record_20261021.md) |
| v1.3 | ✅ 2026-10-21 | 制度与金融（ECON-023~028）+ 企业与信息（ECON-029~034）+ 跨模块交叉边（计划 Phase E1~E3） |
| v1.4 | ✅ 2026-10-21 | 经济政策（货币/财政/产业）的 SPUM 形式化——已并入 Phase E1 `spum-institutions-and-policy.md` |
| v2.0 | ✅ 2026-10-21 | 全球经济子图——贸易网络、汇率、国际金融体系（计划 Phase E4 `spum-trade-and-exchange-rates.md`，ECON-035~037） |

---

## 引用规范

- **内部引用**：`ECON-001` 或 `[ECON-001]`
- **跨模块引用**：`SOC-001` → `ECON-001`（经济子图是社会子图的子图）
- **根节点引用**：`R1, R2, R5, R9`（R1-R9 为全局共享根节点）
- **与传统经济学区分**：引用传统理论时标注 `[经典]`，注明"以下为 [L1] 认知投影层——基底见 §X"
