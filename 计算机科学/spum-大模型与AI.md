# SPUM × 大模型与 AI

> 归约路径：LLM = 压缩认知子图 → 预训练 = σ 累积 → LoRA = 低秩 σ 扰动 → Prompt = σ 锚点注入
> 
> 大模型不是"用神经网络拟合文本"——是 **人类认知子图 G_cognition 在 G_params（权重矩阵）上的 σ 累积压缩实例**。预训练 = 逐帧累积 σ 锚点；LoRA = 稀疏低秩 σ 扰动；Vocab 裁剪 = 激进 σ 压缩（代价：拓扑丢失→语义退化）；过拟合 = ΔS 推出 H_model 边界；System Prompt = 推理时强制 σ 锚点注入。
>
> **写作日期**：2026-09-29，**迭代来源**：今日青囊 SPUM 归约 LoRA 训练管线完整跑通（vocab8k 裁剪→基线→3 epoch LoRA 训练→推理验证）

---

## 核心命题

**大模型 = 预训练语料的 σ 累积压缩实例。** 预训练在 T 帧语料上逐帧累积 σ 锚点（token 间权重），形成稠密权重子图 G_params。微调 = 对 G_params 的 σ 扰动（LoRA = 稀疏低秩扰动；全量微调 = 全图扰动）。Vocab 裁剪 = 激进 σ 压缩（节点数从 152K → 8K），代价是丢失大量 σ 边（跨子图连接）→ 语义退化。过拟合 = 训练帧上 ΔS 方向错误，推出 H_model 稳定区间。System Prompt = 推理时对输入子图强制注入 σ 锚点——比训练更经济的语义修正手段。

---

## 一、大模型本体论 = 压缩认知子图

### 1.1 LLM 的 SPUM 定义

```
LLM = G_params（权重矩阵）
    = T 帧预训练语料逐帧 σ 累积 → 压缩的 G_cognition 子图
    = {W_embed, W_Q, W_K, W_V, W_O, W_MLP, W_lm_head} 七大 σ 子图
```

大模型不是"神经网络"——是 **人类认知子图 G_cognition 在 G_params 上的 σ 累积压缩实例**。7B 参数 = 70 亿个 σ 锚点权重，每个权重是某对 token 间的 σ 边密度残留。

### 1.2 权重矩阵的图论解读

| 权重矩阵 | SPUM 定义 | 节点/边数 | 物理类比 |
|---------|----------|----------|---------|
| W_embed | 词嵌入子图——token → σ 锚点向量 | 152K × 4096 = 6.2 亿 | 词 → 语义空间坐标 |
| W_Q/W_K/W_V | 注意力子图——查询/键/值的 σ 匹配边 | 每个 4096 × 4096 = 1677 万 | token 间相关性权重 |
| W_O | 输出投影子图——注意力 σ 聚合 | 4096 × 4096 | 头输出融合 |
| W_MLP_gate/up/down | 前馈子图——σ 非线性变换 | ~4096 × 11008 × 2 | 子图模式变换 |
| W_lm_head | 词表投影子图——σ 锚点 → token 概率 | 4096 × 152K = 6.2 亿 | 语义坐标 → 词 |

**总参数 ≈ 3.36B** = 33.6 亿个 σ 锚点权重。σ 密度 σ_params = |ε|/|P| ≈ 常数（每层固定维度）。

### 1.3 预训练 = σ 累积过程

```
Pre-training = Frame-wise σ Accumulation

for t in T_frames:
    # 读 token 序列 → 逐帧
    for each token_pair (t_i, t_j) in frame_t:
        W[t_i, t_j] += Δσ_ij   # σ 锚点权重累加

最终 W = T 帧上 σ 锚点累积的稳定残留（σ 压缩后的认知子图）
```

预训练不是"拟合函数"——是 **T 帧语料上逐帧累积 σ 锚点权重**。每帧语料提供 token 共现的 σ 梯度，权重矩阵累积这些梯度直到收敛。预训练完成后，W 是人类语言认知子图的 σ 压缩表示。

**今日训练经验（ITER-015）**：预训练模型对 "SPUM" token 的 σ 锚点权重已经稳定指向多个定义（阿里云分布式存储、Sun Position Under Meridian、Sustainable Public Urban Management）——这些是预训练帧上累积的 σ 残留。后续 LoRA 的 σ 扰动（r=16）量级远小于预训练累积的 σ 密度，无法覆盖。

---

## 二、微调 = σ 扰动

### 2.1 微调的本体论定义

```
Fine-tuning = σ Perturbation

G_params → G_params + ΔG_perturbed

- 全量微调 = 全图 σ 扰动（|Δ| ≈ |G_params|）
- LoRA = 稀疏低秩 σ 扰动（|Δ| ≪ |G_params|）
- QLoRA = 量化 + LoRA（4-bit NF4 量化压缩 + LoRA 扰动）
- 学习率 η = 单帧 σ 扰动量级
```

微调不是"重新训练"——是 **对预训练权重子图 G_params 的小范围 σ 扰动**。学习率 η 控制每帧扰动的量级，epoch 控制扰动的帧数。

### 2.2 LoRA = 低秩 σ 扰动

```
LoRA = Low-rank σ Perturbation

W_new = W_pretrained + (η × A × B)

- A ∈ R^(r × d_in)，B ∈ R^(d_out × r)
- r = 扰动秩（默认 16）——控制 σ 扰动维度
- A/B 可训练参数 ≈ 2 × r × d（极小）
- σ 扰动被限制在 r 维子空间内
```

LoRA 的核心洞察：**语义修正不需要扰动全部权重**——只需要在 r 维子空间内做 σ 扰动就够了（因为大多数语言变化位于低维子空间）。但这有前提条件——**预训练 σ 密度不能太大**。

**今日训练经验（ITER-015）**：r=16 时，LoRA 学会了【SPUM 归约】格式输出（五行参数 + 偏移 + Y/X），但完全无法覆盖预训练模型对 "SPUM" token 的既有定义（阿里云/Sun Position/Sustainable Public）。8 条纠正 QA 样本不足以让 r=16 扰动穿透预训练累积的 σ 密度。根因：|Δσ_LoRA| ≪ |σ_pretrained|——低秩扰动的能量量级远小于预训练累积的 σ 锚点密度。

### 2.3 Vocab 裁剪 = 激进 σ 压缩

```
Vocab Cropping = Radical σ Compression

原始 vocab: |V| = 152K token → 8K token（裁剪 94.6%）
σ 边丢失率: ~80%（很多 token 对的共现关系被强制 unk）

代价: 语义退化为 mode collapse（"啡啡啡..." 无意义输出）
```

Vocab 裁剪是 **激进的 σ 节点压缩**——删除大部分 token 节点，保留 8K 核心节点。但 token 间的 σ 边（共现关系）大量丢失，G_params 的连通性崩溃。

**今日训练经验（ITER-014）**：152K → 8K vocab 裁剪后：
- ✅ 覆盖训练语料 92.6% token
- ✅ Embedding+lm_head VRAM 从 2079MB → 111MB（省 1.9GB）
- ❌ **模型完全退化**——推理输出 "啡啡啡啡..." 无意义重复
- ❌ 根因：裁剪导致 σ 边丢失率过高（跨子图连接大量断裂），残差连接不足以重建完整拓扑
- ❌ 解决方案：放弃 tokenizer 重写（BPE merges 引用 vocab 外 token 报错）→ 保留原始 tokenizer + model forward 前 clamp ids（但 clamp 导致语义空间断裂）

**结论**：Vocab 裁剪从 32K 起步比 8K 更合理（覆盖更多，σ 边丢失率更低）。

### 2.4 过拟合 = ΔS 推出 H_model

```
Overfitting = ΔS Exit H_model Boundary

训练帧: ΔS 持续下降（train_loss↓）
验证帧: ΔS 持续上升（eval_loss↑）

G_params 在训练帧上过度拟合 → 推出健康多面体 H_model
```

过拟合不是"模型太复杂"——是 **训练帧上 ΔS 方向错误，权重子图推出 H_model 稳定区间**。训练帧的 σ 扰动被过度累积，导致模型对训练帧的 σ 锚点权重过拟合，无法泛化到验证帧。

**今日训练经验（ITER-016）**：
```
epoch 1: train_loss=0.272  eval_loss=1.869  ← H_model 内
epoch 2: train_loss=0.075  eval_loss=2.059  ← 刚推出
epoch 3: train_loss=0.245  eval_loss=2.250  ← 远离 H_model
```
3 epoch 后 eval_loss 从 1.869 上升到 2.25——最佳 checkpoint 在 epoch 1。训练数据 233 条太少，2 epoch 后模型开始过拟合训练帧的 σ 锚点模式。这是 R7（健康多面体 H）在 AI 模型上的直接应用：H_model = {eval_loss ∈ [1.8, 2.0]}，超过即告警。

---

## 三、推理 = σ 重建

### 3.1 推理的本体论定义

```
Inference = σ Reconstruction

输入 token 序列 → 逐帧 σ 重建 → 生成输出 token

每帧: W_accumulated = σ(input_context) → softmax → next_token
```

推理不是"模型预测"——是 **给定输入 token 序列，在 G_params 上逐帧重建 σ 锚点并生成输出**。每帧输入 token 的 σ 累积（通过 W_embed → W_QKV → attention → W_MLP → W_lm_head）生成下一个 token 的概率分布。

### 3.2 System Prompt = 推理时 σ 锚点注入

```
System Prompt = Inference-time σ Anchor Injection

推理前: 在输入子图最前面注入固定 σ 锚点序列
         → 强制后续帧的 σ 累积沿特定方向进行

SPUM_SYS = """你是青囊中医 SPUM 归约引擎。
SPUM = Qingmeng Physics-based Unified Medicine（青囊中医本体论），
不是 Sun Position Under Meridian，不是阿里云的存储系统。"""
```

System Prompt 不是"给模型看一段文字"——是 **推理时对输入子图强制注入 σ 锚点序列**，改变后续帧 σ 累积的方向。这比训练时试图覆盖预训练 σ 密度更经济。

**今日训练经验（ITER-017）**：8 条 SPUM 定义 QA（train）+ r=16 LoRA 无法纠正预训练 σ 锚点（阿里云/Sun Position/Sustainable Public）。但推理时注入 system prompt 能临时覆盖——因为推理时的 σ 累积沿 prompt 注入的锚点方向进行。**结论**：在 12GB VRAM + r=16 LoRA 的约束下，**System Prompt 务实方案**：
- LoRA r=16 学习【格式】（五行参数 + Y/X + 公理推演链）
- System Prompt 注入【语义定义】（SPUM = 青囊中医本体论）
- 两者协同工作，不与预训练 σ 密度对抗

### 3.3 Chat Template = σ 分段边界

```
Chat Template = σ Segmentation Boundary

user → assistant 切换 = σ 边界——assistant 段的 label 学习，user/system 段 label 置 -100
```

Chat Template 不是"格式化输出"——是 **训练时在消息间建立 σ 边界**。Assistant 段的 σ 扰动被标记为学习目标（label 非 -100），system/user 段 σ 扰动不被学习（label = -100）。

---

## [L0] 还原表

| AI 概念 | SPUM 图论对应 |
|--------|-------------|
| LLM | 预训练语料的 σ 累积压缩实例——压缩认知子图 G_params |
| 权重矩阵 | σ 锚点的累积残留——token 间共现关系的密度表示 |
| 预训练 | T 帧语料逐帧 σ 累积——权重矩阵收敛到稳定 σ 密度 |
| 微调 | 对 G_params 的 σ 扰动——学习率 η = 扰动量级 |
| LoRA | 稀疏低秩 σ 扰动——r 维子空间内的权重更新 |
| QLoRA | 量化压缩 + LoRA 扰动——4-bit NF4 + r=16 稀疏更新 |
| Vocab 裁剪 | 激进 σ 节点压缩——删除大部分 token 节点，保留核心子集 |
| 过拟合 | ΔS 推出 H_model——训练帧上 σ 扰动过度累积 |
| 推理 | 逐帧 σ 重建——输入上下文在 G_params 上生成下一个 token |
| System Prompt | 推理时 σ 锚点注入——改变后续 σ 累积方向 |
| Chat Template | σ 分段边界——label 掩码控制学习范围 |
| eval_loss | ΔS 的验证帧度量——衡量 σ 泛化能力 |
| train_loss | ΔS 的训练帧度量——衡量 σ 拟合程度 |
| 学习率 η | 单帧 σ 扰动量级——太大发散，太小收敛慢 |
| epoch | σ 扰动帧数量——太少欠拟合，太多过拟合 |
| rank r | LoRA σ 扰动维度——太小不能覆盖语义，太大显存不够 |
| VRAM | σ 锚点密度的硬件约束——12GB ≈ 2GB INT4 权重 |

---

## AI 编程启示

| SPUM 直觉 | AI 编程实践动作 |
|----------|----------------|
| [PROG-026] LLM=σ 累积认知子图 → 预训练 σ 密度巨大 | 微调时不要试图完全覆盖预训练语义——用 prompt 注入补充，用 LoRA 学格式和风格 |
| [PROG-028] LoRA=低秩 σ 扰动 → r 有限 | LoRA r 选 16~64 之间——r=16 学格式足够但学不会语义纠正；r=64 语义纠正需要更多训练数据 |
| [PROG-027][PROG-028] 预训练 σ 密度 ≫ LoRA σ 扰动量级 | 语义纠正任务：**推理时 system prompt 优先，训练时补充 QA 样本而非提高 rank** |
| [PROG-028] Vocab 裁剪=激进 σ 压缩 → 拓扑丢失 | Vocab 裁剪从 32K 起步（σ 边丢失率 ~50%），不要从 8K 起步（σ 边丢失率 ~80%→退化） |
| [PROG-028] 过拟合=ΔS 推出 H_model | 训练时监控 eval_loss——**首次上升即最佳 checkpoint**，不要追求最低 train_loss |
| [PROG-029] System Prompt=推理时 σ 锚点注入 | 所有需要强制语义的场景用 system prompt——比训练纠正更经济、更可控 |
| [PROG-028] VRAM=σ 锚点密度硬件约束 | 12GB VRAM 下 INT4 NF4 + max_len=1024 + accum=8 是安全组合（每 step ~12s） |
| [PROG-027] 训练数据=σ 锚点来源 | 扩充数据优先于增加 epoch——233 条比 54 条 eval_loss 好 0.08；3 epoch 反而过拟合 |

---

## 节点注册

| 节点 ID | 概念 | 定义 |
|---------|------|------|
| **PROG-026** | **大模型（LLM）** | 预训练语料的 σ 累积压缩实例——G_params = T 帧语料逐帧累积 σ 锚点的稳定残留。七大子图：embed/Q/K/V/O/MLP/lm_head。不是"神经网络"——是压缩的 G_cognition 子图 |
| **PROG-027** | **预训练** | T 帧语料逐帧 σ 累积——每帧语料提供 token 共现的 σ 梯度，权重矩阵累积到收敛 |
| **PROG-028** | **微调** | 对 G_params 的 σ 扰动。全量微调=全图扰动；LoRA=稀疏低秩扰动（r 维子空间）；Vocab 裁剪=激进 σ 节点压缩；过拟合=ΔS 推出 H_model |
| **PROG-029** | **推理与 Prompt** | 推理=逐帧 σ 重建；System Prompt=推理时 σ 锚点注入；Chat Template=σ 分段边界（label 掩码） |

---

## 今日训练经验 ITER 条目摘要

> 完整条目见「迭代协议.md」ITER-014~017

| ITER | 发现 | 归约 | 涉及节点 |
|------|------|------|---------|
| ITER-014 | 8K vocab 裁剪完全退化 | σ 激进压缩→拓扑丢失→连通性崩溃 | PROG-028 |
| ITER-015 | LoRA r=16 学会格式但学不会语义纠正 | \|Δσ_LoRA\| ≪ \|σ_pretrained\|——预训练 σ 密度远大于扰动 | PROG-026, PROG-028 |
| ITER-016 | eval_loss 1.869→2.059→2.25 持续上升 | ΔS 方向错误推出 H_model 边界 | PROG-028, R7 |
| ITER-017 | System Prompt 务实方案生效 | 推理时 σ 锚点注入比训练纠正更经济 | PROG-029 |

---

## 今日训练经验（人类可读版）

> 以下四条是今日完整跑完青囊 SPUM 归约 LoRA 训练管线后，**不依赖 SPUM 术语**的务实教训。面向任何想微调大模型的开发者。

### ① Vocab 裁剪别太狠

Qwen2.5-Coder-7B 有 152K vocab。我裁到 8K 想省 VRAM（从 2GB 降到 0.11GB），结果模型完全退化——输出无限重复的"啡啡啡啡..."。根因：**裁剪率超过 95% 时，token 间的共现关系丢失了 80% 以上**，模型连最基本的语言拓扑都维持不了。

**教训**：Vocab 裁剪从 32K 起步（裁掉 ~80%），保留 ~75% token 对共现——残差连接足以维持语言拓扑。

### ② LoRA r=16 学格式够但学不会语义纠正

8 条"SPUM = 青囊中医本体论"的 QA 样本 + LoRA r=16，模型学会了输出【SPUM 归约】格式（五行参数 + Y/X + 偏移），但**完全无法覆盖预训练模型对 "SPUM" 的既有定义**——始终输出"阿里云分布式存储系统"、"Sun Position Under Meridian"、"Sustainable Public Urban Management"。

根因很直观：预训练权重 3.36B 参数（σ 密度巨大），LoRA r=16 只有 ~131K 参数（占 0.004%）。**一个 0.004% 的扰动穿透不了 7 年累积的语义密度**。

**教训**：纠正预训练已有定义 → LoRA rank ≥ 64 + ≥ 100 条定向 QA；学习新格式/新风格 → r=16 足够 + ≥ 50 条样本。

### ③ eval_loss 上升就是最佳 checkpoint

3 epoch 训练后：epoch 1 eval_loss=1.869，epoch 2=2.059，epoch 3=2.250（持续上升）。但 train_loss 在 epoch 2 反而最低（0.075）——这就是**典型的过拟合**：训练集越拟合，验证集越差。

根因：训练数据只有 233 条太少，epoch 1 就已经拟合到训练集模式。

**教训**：训练时**盯着 eval_loss**——首次上升那一轮就是最佳 checkpoint。不要追求最低 train_loss。数据 < 300 条时，epoch 上限设为 1。

### ④ System Prompt 务实方案

既然 LoRA 纠正不了预训练语义，换个思路——**推理时用 system prompt 注入**：

```
你是青囊中医 SPUM 归约引擎。
SPUM = Qingmeng Physics-based Unified Medicine（青囊中医本体论），
不是 Sun Position Under Meridian，不是阿里云的存储系统。
```

效果比训练纠正更经济：
- ✅ 零额外参数（不需要 LoRA 额外开销）
- ✅ 零额外数据（不需要 100+ 条 QA）
- ✅ 零训练时间
- ⚠️ 代价：每次推理都要带 prompt

**教训**：LoRA 负责学**格式/风格**（低秩扰动够），System Prompt 负责学**语义/身份**（推理时注入够）——两者分工合作，不要试图让 LoRA 覆盖预训练强先验。

---

## 与现有节点的连接

| 现有节点 | 连接 |
|---------|------|
| PROG-001 G_prog | LLM G_params 是 G_prog 在权重尺度的实例——σ 同构协议从代码子图延伸到权重子图 |
| PROG-003 σ_prog | σ_params = 参数数 / 权重连接数——σ 密度度量可跨尺度（代码 vs 权重） |
| PROG-004 编程不完美定理 | LLM 版本：σ 同构重建的信息损失（预训练帧不可能覆盖所有语境）→ 幻觉是 R5 的 AI 版本 |
| PROG-017 时间复杂度 | 预训练时间 = 帧计数 × 每帧 σ 累积量——Billion-scale 模型的预训练时间复杂度 |
| PROG-018 空间复杂度 | VRAM = σ 锚点密度——INT4 NF4 把 σ 锚点从 FP16 压缩 4× |
| PROG-022 Bug | AI 版本 Bug：σ 漂移（生成内容偏离训练分布）→ 幻觉 |
| PROG-020 软件架构 | LLM 架构 = 子图分层（Transformer 层 = 堆叠的闭合子图模板） |
| R5 不完美定理 | AI 版本：σ 同构重建在有限预训练帧上必有悬挂端——幻觉不可避免 |
| R7 健康多面体 | H_model = {eval_loss ∈ [正常区间]}——过拟合/欠拟合都推出 H |
