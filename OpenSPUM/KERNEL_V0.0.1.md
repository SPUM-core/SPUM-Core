# Cosmic Kernel V0.0.1 · 发布形态定义

> **版本状态**：✅ **已发布 2026-11-22**（tag `kernel-v0.0.1` → commit `f15e348`）　|　**定义日期**：2026-11-22
> **K3 补丁**：总控独立纯净 venv 实测判负（24/26：缺 `pytest`/`scipy`）→ 顶层 `requirements.txt` 按 F6-5「必要补充」条款补齐 → 补丁后复验 26/26；补丁 commit 在发布 tag 之后，需另行同步远端。
> **目标来源**：用户指令「openspum 的首要目标是实现 Cosmic Kernel V0.0.1 初始版本」
> **裁定依据**：`SPUM-PROJECT/00_项目总控/审阅报告-OpenSPUM开发计划_F6裁定与V0.0.1首要目标_20261122.md`
> **本文件不是理论文档**——Cosmic Kernel 的理论/图谱权威唯一在母体 `spum-core`，本仓不得修改。

---

## 一、这是什么

**Cosmic Kernel V0.0.1 = 母体内核经 bridge 契约消费后，在本仓形成的可复现、可验真、可定位的初始发布形态。**

三层架构中的归属：`Cosmic Kernel`（母体 spum-core，权威）→ 经 bridge 消费 → 本仓 `Domain Labs`（实验层）产出读数 → 本仓发布形态 V0.0.1 把这些读数封成可定位的版本。

**三条红线**：
1. 不改内核——不复制 `AGENT.md`/总纲/`edges.txt` 建影子根，不修改母体任何公理层文件。
2. 不造新理论——V0.0.1 是**产品发布序号**（发布序列），不承载内容指纹版本号；内容文件的版本号审核判据归总控层规范管辖（`00_项目总控/规范-SPUM_版本号生成与审核_v6.0.md`，总控层消费副本），两者不冲突。
3. 以可机检为完成——文档写完不算发布。

---

## 二、完成判据（四条同时为真）

| # | 判据 | 机检命令 | 当前实测（2026-11-22 20:54） | 状态 |
|:--:|---|---|---|:--:|
| K1 | 内核消费一致 | `python openSPUM/openspum.py bridge --verify` | 4 边车校验通过，消费副本 `current.snap` 256 边 sha `785e75c4…` 与母体下传一致 | ✅ |
| K2 | 全验证项绿 | `python openSPUM/openspum.py all` | **26/26 通过，0 失败，0 跳过** | ✅ |
| K3 | 干净环境可复现 | `pip install -r requirements.txt && python openSPUM/openspum.py all` | **总控独立实测**：初版清单在全新 venv 得 **24/26**（`unit:engine-tests` 缺 pytest、`l0_project.solve` 缺 scipy）→ 按 F6-5「必要补充」补两依赖 → 全新 venv 复验 **26/26**（复验输出见总控验收报告） | ✅ 修复后通过 / ⚠️ 补丁 commit 待推送 |
| K4 | 版本可定位 | `git tag kernel-v0.0.1` 指向确定 commit + 本文件 sha256 登记进总控指针 | tag `kernel-v0.0.1` → `f15e348`（已公开于 `origin/openspum-v1`）；`git describe` = `kernel-v0.0.1` | ✅ |

> **结论**：V0.0.1 **已发布**（K1/K2/K4 ✅；K3 初验判负已修复、补丁后复验全绿，待同步远端）。F6 其余五项不在关键路径。
>
> **发布 commit**：`f15e348a092688b14a35af224bf044d9ef5b9287`（1 file changed, +6 −4，版本指纹标记）；前置发布定义 `d1be1dbba480114dc4e6b5df70beba98bb32caa1`（4 files changed, +277 −1）。**K3 补丁 commit 在 tag 之后**，不移动已公开 tag，按 `kernel-v0.0.1-p1` 另记补丁。

---

## 三、K3 执行口径（唯一技术动作）

- **动作**：顶层新建 `requirements.txt`，内容为 `-r tools/requirements.txt` + 必要补充（若有）。
- **判据来源**：F6-5 裁定「采纳 A 引用式」——单一依赖源，避免双份漂移。
- **红线**：不改 `tools/requirements.txt` 既有内容；不复制全量依赖到顶层。
- **验收**：干净环境（无本仓缓存）执行 K3 命令 → 26/26。

---

## 四、K4 发布口径

- **动作**：在 K1–K3 全绿后，打轻量 tag `kernel-v0.0.1` 指向当时的 HEAD。
- **登记**：tag 指向的 commit sha256、本文件 sha256、K1–K3 的实测输出，回写 `SPUM-PROJECT/00_项目总控/指针-OpenSPUM项目开发计划.md` 与 `变更管理.md`。
- **红线**：tag 只在全绿后打；不为凑版本在红项未解时打 tag。

---

## 五、这不是什么

- 不是 P0–P8 全达成（那是 Domain Labs 的长期目标，8 条中当前 PASS 2 / PENDING 7）。
- 不是四域三态全绿（cosmology 当前 FAIL，属 F6-6 独立处置）。
- 不是开放通道建成（README 提交路径属 F4，P2 优先级，不阻塞 V0.0.1）。
- 不是理论版本 v5.0 的替代——两者层级不同。
