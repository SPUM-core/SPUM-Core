# SPUM 几何应用桥

> 节点 GEO-034~038 | 跨模块几何接口
>
> 前置：[spum-几何公理.md](spum-geometric-axioms.md) GEO-008（五层几何角色）

---

## 一、物理学→几何桥（GEO-034）

**引力场的读数 = ∇σ 在 Finsler 度量下的几何表达。**（引力本体是空间流；∇σ 是它的读数。）

在 Riemannian 框架下，引力（空间流）的读数 = σ 场的径向变化（f(σ) 的位置依赖）。在 Finsler 框架下，该读数额外有方向依赖分量——∇σ 进入 b_i 项，使不同方向的度量畸变不同。

- SPUM 预言：a = −2kc²m/r³（r⁻³，区别于牛顿 r⁻²）
- Finsler 补充：非均匀场中，径向和切向的引力分量不同——Riemannian 无法给出这个差异
- 对接：[物理学/基本相互作用/引力.md](../physics/fundamental-interactions/gravity.md)

---

## 二、宇宙学→几何桥（GEO-035）

**红移 = 链上累积读数的 Finsler 表达。**

现有 `宇宙学/redshift_verification/` 的红移验证使用 σ 的标量累积。Finsler 框架将其升级为方向依赖的累积读数：

$$z \propto \int_{\gamma}\frac{\sigma - \sigma_0}{\sigma_0}\,dl\quad\Longleftrightarrow\quad z \propto \sum_k \frac{\sigma(l_k)-\sigma_0}{\sigma_0}$$

**口径（不得违反）**：红移是**光子数据链**的聚合读数——光子在发射端封装完毕、途中不被改造，链上逐跳追加局部 σ 记录。**不是**"光在途中被拉长"，也不是"两端 σ 之比"（后者给出 z ∝ 1/r² 的错误幂次）。基准见 `.trae/rules/spum-vocabulary.md` §三第 6 条。

方向依赖度量使路径不可逆——沿 ∇σ 正方向（红移增加）与反方向（蓝移）代价不同。这是 V⁺/V⁻ 不可逆性的直接几何后果。

**与 induced_metric.md 的关系**：升级而非废弃。Riemannian g_ij 是 Finsler 在 b=0 的特例。保留现有 `embedding.py` 的 BFS 实现，新增 b_i = ∇σ 项。

- 对接：宇宙学/skill.md (source repository only) | 宇宙学/L0.5_induced_metric.md (source repository only)
- 代码：宇宙学/induced_metric/embedding.py (source repository only) | 宇宙学/induced_metric/uniform_limit.py (source repository only)

---

## 三、元素化学→几何桥（GEO-036）

**GT-027~032 球体几何是 L3/L4 物质层直接本体，不是隐喻。**

到达 L3（原子核）/L4（化学）层，关系已结晶为球体：永恒粒子是带缺口的凸球体，原子核是 12 个球体的正二十面体密堆簇。球体几何在 L3/L4 是直接本体——角度、键角、配位数是实在的物理量。

| 几何量 | 值 | 来源 |
|--------|-----|------|
| 摆动角 Δθ | 28.7185° | GT-027，G2 不可穿透约束 |
| 键角互补 | 151.2815° | GT-028 |
| 配位上限 | 12 | GT-029，与 GEO-019 一致 |
| 壳层堆叠角 | 14.359° | GT-030 |

**与本模块的关系**：GT-027~032 是 L3 球体几何（直接本体），本模块 Finsler 是 L2 投影工件。两者由同一张关系网络锁定，但投影层不同。

- 对接：[`spum-geometric-graph-theory.md`](../graph-theory/spum-geometric-graph-theory.md) GT-027~032

---

## 四、图论→几何桥（GEO-037）

**图论指标 δ/σ/Δμ 在 Finsler 度量下的几何意义。**

| 图论指标 | 离散定义 | Finsler 几何意义 |
|---------|---------|-----------------|
| σ | \|P\|/\|ε\| | 度量尺度因子——g_ij ∝ (σ₀/σ)^{2/3} |
| ∇σ | 离散密度差 | 度量方向漂移——b_i ∝ ∇σ |
| δ | 悬挂端密度 | 嵌入不稳定度——f(σ) 在 δ>0 区域不一致 |
| Δμ | 锚点漂移率 | 度量帧间重分布——F(x,dx) 在 Δμ 大的区域帧间变化大 |

- 对接：[`spum-graph-metrics.md`](../graph-theory/spum-graph-metrics.md) GT-005~008

---

## 五、L0-L4 几何角色统一（GEO-038）

五层在 Finsler 框架下的统一形式化：

```
L0  纯组合       rot[v] 环序整数    — 无几何，Finsler 不适用
L1  局部标架     球面码 + f(σ)步长  — 局部 Riemannian 度量（各向同性部分）
L2  全局嵌入     Finsler 度量 F     — g_ij(σ) + b_i(∇σ)，方向依赖工件
L3  帧间几何     d_topo + Δμ       — 坐标无关的拓扑距离，不依赖 F
L4  事件分区     deg 三分          — 纯组合分类，无几何量
```

**Finsler 度量只活在 L2**。L1 是它的各向同性部分（b=0），L3/L4 不需要度量。这是"几何是投影，不是本体"的形式化表达——只有投影层需要度量，本体层只有整数。

---

## 六、跨模块节点连接图

```
物理学/ 引力 ──────── GEO-034 ──── GEO-029 引力幂次
                                    │
宇宙学/ 红移 ──────── GEO-035 ──── GEO-030 红移累积读数
                                    │
图论/ GT-027~032 ──── GEO-036 ──── GEO-006 球体必然性
                                    │
图论/ GT-005~008 ──── GEO-037 ──── GEO-027~028 σ 场度量
                                    │
openSPUM L0~L4 ────── GEO-038 ──── GEO-008 五层几何角色
```
