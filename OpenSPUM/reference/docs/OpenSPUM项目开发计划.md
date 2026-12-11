# OpenSPUM 项目开发计划

> **版本** v1.0（2026-11-22）　|　**载体**：本仓 `OpenSPUM/`（Gitee `space-particle-universe-model/OpenSPUM`，分支 `openspum-v1`）
> **依据**：`POSITIONING.md` §六 验收标准 / §七 边界声明 · `SPUM-PROJECT/00_项目总控/审阅意见-OpenSPUM偏离数字物理实验室初衷.md`（D1–D7 台账）· `SPUM-PROJECT/00_项目总控/任务看板.md`「📅 2027 关键工作路线」· `SPUM-PROJECT/00_项目总控/里程碑计划.md`
> **基线**：2026-11-22 实测，提交 `552ab14`（46 文件 / +6098 −34）

---

## 〇、这份计划的边界

1. 本文件是 **OpenSPUM 仓级执行视图**，只回答「本仓下一段做什么、做到什么算完成」。
2. 年度目标与责任线以总控 `SPUM_2027关键工作路线.md`（母体正本 `spum-core/SPUM_2027白皮书.md`）与 `里程碑计划.md` 为准；**冲突时以母体为准**。本文件只做映射，不新立目标、不改动年度行动定义。
3. 定位、验收标准、文案护栏的**唯一现行声明**是 `POSITIONING.md`；本文件不复制、不改写其条款，只引用。
4. 排期单位是「帧」（本仓/总控的派工节奏），不引入新的日历承诺；时间窗只沿用 `里程碑计划.md` 已有的 Phase 划分。

---

## 一、目标

一句话：**把「数字物理实验室」从定位声明，变成可被外部复现的读数。**

翻译成四条终点，与 `POSITIONING.md` §六 四要件一一对应：

| 要件 | 终点定义 |
|---|---|
| 预言驱动 | P0–P8 每条都有「可跑、可判定、可复现、能失败」的验证项；本仓不承担者如实登记并注明承担方 |
| 实验可审计 | 每个域 = 脚本 + `report.json` + CI 门禁 + 三态结论，且**判据非空** |
| 对外可复现 | 干净环境单条命令复现全部读数，全绿 |
| 开放通道 | 外部可提交实验与反例，README 给出路径与所需信息 |

---

## 二、实测基线（2026-11-22）

### 2.1 四要件当前值

| 要件 | 机检命令 | 实测 | 判定 |
|---|---|---|---|
| 预言驱动 | `python openSPUM/openspum.py list` 可 grep P0–P8 | 8 条标识齐；但三态为 **PASS 2 / FAIL 0 / PENDING 7**，P3/P4/P6/P7 本仓无验证项或仅反推 | ❌ 未达成 |
| 实验可审计 | `find experiments -name report.json`；`.github/workflows/` | 4 域各 1 个 `report.json`；`experiments.yml#structure-gate` 已进 CI；`openspum.py` 已引用 `experiments` | ⚠️ 形式达成，**判据未齐**（见 2.3） |
| 对外可复现 | `pip install -r requirements.txt && python openSPUM/openspum.py all` | ✅ **26/26 全绿**（D7 落盘后由 25/26 迁移）；顶层 `requirements.txt` 已建（F6-5 裁定 A 引用式：`-r tools/requirements.txt` + `numpy>=1.24`）——干净环境端到端待独立复核 | ✅ 达成 |
| 开放通道 | README grep 提交路径 | 无外部实验/反例提交通道；母体侧 `待裁定/` 有，本仓无入口 | ❌ 未达成 |

### 2.2 D1–D7 台账当前处置

| 编号 | 原始定义（审阅意见原文摘要） | 优先级 | 当前处置 |
|---|---|:---:|---|
| **D1** | 可检验预言的验证实现存在，但没有门禁入口与三态结论——8 条预言实现散落在 `experiments/`、`docs/` 下，`openspum.py` 不引用 | P0 | ✅ 已整改（三入口 + `list` 列 P0–P8），**深水区未完成** → F1 |
| **D2** | 实验层未接入门禁——4 域存在，但 0 个 `report.json`、0 个 CI 工作流 | P0 | ✅ 已整改，**判据未齐** → F2 |
| **D3** | 分离引入实质缺陷——`.trae/rules/` 未随迁，`selftest:mcp_server.py` FAIL | P0 | ⚠️ 影子补齐（最小可逆修复）；**正式方案待裁定** → F6 |
| **D4** | 定位表述已漂移——README 从「数字物理实验室」改为「数字模拟推演引擎」 | P1 | ✅ 已整改（README 首行回归 + `POSITIONING.md` v1.0 设立） |
| **D5** | 独立可复现性受损——无 `.trae/`、无 `requirements.txt`/`pyproject.toml`、无 CI | P1 | ⚠️ 部分整改（`.trae/` 已补齐并提交、CI 已建）；**顶层 `requirements.txt` 仍缺** → F3 |
| **D6** | 开放实验室要件缺失——无外部实验提交通道、无争议/反例提交通道 | P2 | ❌ 未整改 → F4 |
| **D7** | 协议层迁走了，但它的根仍长在母体 | P0 | ✅ 已闭环（`load_env()` 消费副本优先，协议层退为消费副本） |

### 2.3 四域门禁判据现状

| 域 | 三态 | `criterion_gate` |
|---|:---:|---|
| chemistry | PENDING | 已接记录判据（T-N1 / angular-increment / nuclear-link-paths 有判定；**magic-shell 未达判据**） |
| cosmology | **FAIL** | 已接记录判据（P0-P1 / T02 / P2 均有判定） |
| thermodynamics | PENDING | 已接记录判据（P8） |
| wuxing_coupling | PENDING | **未接门禁**（该域无登记判据，仅结构门禁） |

四域 `ci_note` 一致：**结构门禁进 CI；三态读数信息性上报，红项不隐藏、不阻断。**

### 2.4 P0–P8 预言全表

| 编号 | 主张 | 判据 | 证伪条件 | 三态 | 当前缺口 |
|:---:|---|---|---|:---:|---|
| P0 | 团内 z-σ 正相关 | σ 越高，星系红移越大 | 同量级样本出现 10/10 反号 | **PASS** | — |
| P1 | 形态-红移关联 | 同密度下早型更红 | 同密度样本中出现系统性反号 | **PASS** | — |
| P2 | 谱线波长依赖 | 线比随 σ 变化，波长依赖可辨 | 高分辨率大样本上反号 | PENDING | 两组读数并存登记，判读标准未定 |
| P3 | 团内 σ 梯度 × 旋转曲线 | 旋转曲线尾部随团内 σ 抬升 | 未跑即未证伪 | PENDING | 本仓无对应验证项 |
| P4 | 旋转曲线无暗物质 | 图规则给出与观测同量级读数 | 加入暗物质项后 AIC/BIC 显著更优 | PENDING | 读数仅见白皮书 §7.1，本仓无 results 产物 |
| P5 | 电荷的拓扑起源 | VSPT 可生长性 → 电荷量子化 | 找到与拓扑无关的电荷机制 | PENDING | 白皮书自标定性，无定量验证项 |
| P6 | 电子有限大小 4κ | 4κ 尺度上的散射偏离 | 测到点粒子极限至 ≪ 4κ | PENDING | 未测 |
| P7 | 质子/电子质量比 1836.15 | γ 由拓扑**正推**，而非由实验反推 | 正推给出与 1836.15 不相容的值 | PENDING | 当前为反推，正推路径未落地 |
| P8 | 温差力矩 | f₀、R_type 跨条件稳定 | 独立复现失败 | PENDING | f₀ 在记录产物中不稳定，未达判据 |

### 2.5 L 阶梯现状（承接 `里程碑计划.md`）

| 层 | 内容 | 现状 |
|---|---|---|
| **L0** 拓扑 | 拓扑计数、帧演化 | ✅ Phase 0 已完成（`l0_core.py` 无悬挂边残留，帧演化 1000 帧无崩溃） |
| **L1** 动力学 | 帧演化验证（`l0_count` + `vspt_layer` 稳定） | ⏳ Phase 1 遗留项；仓内有 `openSPUM/tests/test_l0_handshake.py`、`test_l1_viz.py` |
| **L2** 五形 | 密度梯度驱动（σ 梯度） | ⚪ 暂未启动；看板触发条件：**L1 动力学稳定后** |
| **L3** 可视化 | L0–L3 全层串联、一键 demo | ⚪ 暂未启动；看板触发条件：L2 跑通后 |

---

## 三、阶段计划

> 责任线沿用章程分工：**研发部**（本仓执行）。总控只登记，不代执行。
> 「机检判据」列写的是**命令/可观测证据**，不是主观判断。

### F0 · 收尾帧：把已整改项变成仓内可复现（✅ 已完成）

| 项 | 内容 |
|---|---|
| 目标 | 前两帧的整改从「工作区改动」变成「仓内可复现」 |
| 交付物 | 提交 `552ab14` 已推送到 `origin/openspum-v1`（fast-forward，未强推） |
| 机检判据 | `git status` 仅剩落盘前副本备份；`git ls-remote --heads origin` 与本地一致 |
| 状态 | ✅ 完成 |

### F1 · 预言驱动闭环（P0 优先级 · 对应 D1 深水区）

| 项 | 内容 |
|---|---|
| 目标 | 让 P0–P8 的三态**每一条都有归属**：要么有可机检验证项，要么如实登记承担方 |
| 逐条动作 | **P4**：补 results 产物（读数仅见白皮书 §7.1）→ 有可机检产物后按判据重判，可升 PASS<br>**P8**：补 R_type 跨条件读数，或把判据拆为「f₀ 稳定」与「R_type 稳定」分别登记<br>**P3 / P6**：本仓确无验证项 → 要么补实现，要么在 `lab_gates.py` 明记「不由本仓承担」并同步母体<br>**P7**：正推路径归属需先裁定（母体公理层 or 本仓）→ 见 F6<br>**P2**：为「两组读数并存」补一条判读标准<br>**P5**：白皮书自标定性 → 登记为「定性主张，本仓不承担定量判据」，或补一条可失败判据 |
| 机检判据 | `python openSPUM/openspum.py predictions --json` 中每条 PENDING 都带 `note`，且 `note` 指向一个仓内路径或显式承担方标识；**PASS 条数 ≥ 4** |
| 红线 | 未跑 / 无判据 / 无产物一律记 PENDING；**不得为凑数把未跑写成 PASS** |
| 依赖 | P7 的归属裁定（F6） |

### F2 · 域门禁收口（P0 优先级 · 对应 D2 收口）

| 项 | 内容 |
|---|---|
| 目标 | 四域判据非空、红项可解释 |
| 逐域动作 | **wuxing_coupling**：`criterion_gate` 现为「未接门禁」→ 补该域登记判据，或明记「本域仅结构门禁」并说明理由<br>**cosmology**：三态为 **FAIL**，须查明是「判据确未满足」还是「判据设计不当」——前者修读数或登记为判负读数，后者拆判据<br>**chemistry**：`magic-shell` 未达判据 → 补判据或登记为待验证<br>**thermodynamics**：判据（P8）与 F1 的 P8 动作同步 |
| 机检判据 | 四域 `criterion_gate` 均非「未接门禁」；CI `structure-gate` 阻断生效；红项在 CI 日志可见且**不被隐藏** |
| 待裁定 | 域三态 FAIL 是否应**阻断** CI —— 现状为「信息性上报、不阻断」（见 F6） |

### F3 · 对外可复现（P1 优先级 · 对应 D5 收口）

| 项 | 内容 |
|---|---|
| 目标 | 干净环境单条命令复现全部读数 |
| 交付物 | 顶层 `requirements.txt`（与 `tools/requirements.txt` 的关系须定：合并 / 引用 / 各自独立）；依赖锁定；`--exclude-deps` 门禁（承接看板年度行动 2「公理 → 代码忠实性」的工程侧） |
| 机检判据 | 干净环境 `pip install -r requirements.txt && python openSPUM/openspum.py all` **全绿**；**26/26**（已达成；顶层 `requirements.txt` 已建，F6-5 A 引用式） |
| 依赖 | 余 1 项的结构决策 |

### F4 · 开放通道（P2 优先级 · 对应 D6）

| 项 | 内容 |
|---|---|
| 目标 | 外部可提交实验与反例，且路径可查 |
| 交付物 | README 给出提交路径与所需信息（字段清单 + 示例）；提交入口（沿用 `bridge/exchange/inbox/` 的边车约定或另设 `experiments/submissions/`）；与母体 `待裁定/` 的对接说明 |
| 机检判据 | README grep 命中提交路径；提交通道有模板文件；一次自测提交可被受理流程读到 |
| 红线 | `novel` 边**不得**自行升格 `canonical`；外部提交只进通道，升格仍须母体/人类审核登记进 `edges.txt` |

### F5 · L 阶梯推进（承接 `里程碑计划.md` Phase 2/3）

| 项 | 内容 |
|---|---|
| 目标 | L1 验证 → L2 五形 → L3 可视化，逐层以「前层稳定」为闸 |
| L1 | 帧演化验证：`l0_count` + `vspt_layer` 稳定；单元测试 100%，边界场景（0/1 悬挂、多晶子密堆）通过 |
| L2 | 密度梯度驱动（σ 梯度）初步框架；能展示「不完美定理 → 梯度 → 传输」的机制。**闸：L1 动力学稳定后** |
| L3 | L0–L3 全层串联；一键 demo 展示演化全过程。**闸：L2 跑通后** |
| 机检判据 | 每层：脚本 + `report.json` + CI 门禁 + 三态结论（与四要件一致）；L3 另有「一键 demo 可运行」 |
| 备注 | 本层动作在 `里程碑计划.md` 中属 Phase 2/3 与「暂未启动（3 个月后）」区；本计划不提前其触发条件 |

### F6 · 待裁定项（阻塞上游，须先裁定）

| # | 待裁定 | 阻塞 |
|:---:|---|---|
| 1 | **D3 正式方案**：`.trae/rules/` 影子补齐是临时可逆修复，正式方案（随迁 / 引用 / 契约化）未定 | F1、F2 的收尾口径 |
| 2 | **P3 / P6 是否由本仓承担** | F1 |
| 3 | **P7 正推路径归属**（母体公理层 or 本仓） | F1 |
| 4 | **域三态 FAIL 是否阻断 CI**（现状：信息性上报、不阻断） | F2 |
| 5 | **顶层 `requirements.txt` 与 `tools/requirements.txt` 的关系** | F3 |
| 6 | **cosmology FAIL 定性**：判负读数（须登记）vs 判据设计问题（须拆判据） | F2 |

---

## 四、红线（沿用本仓既有纪律，不新增）

| # | 红线 | 来源 |
|:---:|---|---|
| 1 | 不复制三标记（`AGENT.md` / 总纲等）建影子根 | 任务单 §四 |
| 2 | 不手改任何 `.snap`；只经 `scripts/apply_inbox_snapshot.py` 落盘 | 任务单 §四 |
| 3 | 不虚报门禁：未跑 / 无判据 / 无产物一律记 PENDING | 白皮书 §7.2 |
| 4 | 与母体只经 `bridge/exchange`，不 import 母体代码包 | 任务单 §四 |
| 5 | `novel` 边不得自行升格 `canonical` | `POSITIONING.md` §三 |
| 6 | 对外文案不得越过 `POSITIONING.md` §七 三条护栏 | `POSITIONING.md` §七 |

---

## 五、风险

| 风险 | 触发信号 | 处置 |
|---|---|---|
| PENDING 长期不落地 → 「预言驱动」永久未达成 | `predictions` 的 PENDING 数连续多帧不降 | 每帧对 PENDING 逐条给出「补实现 / 登记不承担」二选一，不留悬空 |
| 帧演化 bug 修不完 | L1 单元测试或边界场景不过 | 沿用 `里程碑计划.md` 既有处置：先发布 L0 拓扑层开源，L1 跟进 |
| 判负读数被误读为项目失败 | 对外出现「SPUM 被证伪」表述 | 判负也是读数且比正面读数更难伪造；对外统一按 §七 护栏表述 |
| bridge 契约变更 | 母体更新 `manifest` schema | 经 bridge 契约消费，不直改母体文件；变更后重跑 `apply_inbox_snapshot.py` 并回读校验 |
| 仓内两套边表（顶层 `network/` 与 `core/network/`）长期并存 | 两者不一致 | 归入 F6 结构决策，不在本计划内擅自动手 |

---

## 六、完成判定

本计划不以「文档写完」为完成，以**四要件在 CI 上同时为真**为完成：

```
python openSPUM/openspum.py list          # 可 grep 到 P0–P8，且每条三态有归属
find experiments -name report.json        # 四域齐，criterion_gate 非空
pip install -r requirements.txt && python openSPUM/openspum.py all   # 全绿
grep -i "提交\|submission\|反例" README.md  # 外部通道可查
```

四条同时为真时，`POSITIONING.md` §六 的四个 ❌/⚠️ 才全部转为 ✅。

---

## 七、帧注（2026-11-22 执行帧）

- **E1 过期读数已修**：本文件 §2.1「对外可复现」与 §三 F3 的「25/26，余 1 项待结构决策」→ **26/26**（D7 落盘后迁移）。
- **F6 裁定已落地**（裁定正本：`SPUM-PROJECT/00_项目总控/审阅报告-OpenSPUM开发计划_F6裁定与V0.0.1首要目标_20261122.md`）：
  - **F6-5**（唯一 V0.0.1 阻塞项）→ 顶层 `requirements.txt` 已建（A 引用式：`-r tools/requirements.txt` + `numpy>=1.24`）
  - **F6-2** → P3 登记为本仓承担（指向 `docs/Subgraph_CoMotion/fit_galaxy.py`、`experiments/cosmology/管道/p2_σ梯度与谱线偏移.py`）；P6 登记「本仓不承担·承担方待定」
  - **F6-4** → 结构门禁阻断；三态 FAIL 不阻断但必须可解释（`scripts/audit_three_state_fail.py` 机检 `fail_qualification` 非空 + 日志显式出现 `[three-state] FAIL <domain>`）
  - **F6-6** → cosmology T02 补 `applicability_check`；两模型峰位落在扫描域右端点 A=238、仓内无定义脚本 → 覆盖性不可判定，**保留 FAIL**、登记为待母体裁定（不擅自转 N/A）
- **V0.0.1 已发布**：tag `kernel-v0.0.1` → `f15e348`（发布形态定义见本仓 `KERNEL_V0.0.1.md`）；K1/K2/K4 ✅，K3 工程就位、纯净 venv 待验。
- **待验项**：K3 纯净 venv 端到端；仓内 `astropy`/`astroquery`/`scipy`/`pandas`/`sklearn`/`mcp`/`uvicorn`/`torch` 等 import 未被顶层 `requirements.txt` 覆盖（`all` 26 项在本机依赖齐备环境下全绿，纯净环境是否够用须实测）。

---

> **不设门禁，不问出身，只回应好奇。**
> **Every Mind, A Universe.**
<!-- AIGC: {"Label":"1","ContentProducer":"001191110000802100433B10002","ProduceID":"370664763331122_1795349788_30b1fa086329f314086b6181021ae307","ReservedCode1":"7afa6a36e4dd78c8d4688d3a3f33491fb1dd17c6685b266f6dc21c2c8c45e1e2","ContentPropagator":"001191110000802100433B10002","PropagateID":"370664763331122_1795349788_30b1fa086329f314086b6181021ae307","ReservedCode2":"7afa6a36e4dd78c8d4688d3a3f33491fb1dd17c6685b266f6dc21c2c8c45e1e2"} -->
