---
name: spum-l0-cleanup
description: 扫描 SPUM openSPUM/src/l0 目录 import 图谱，四象限分类后清理截断/临时文件，保留生产链并全链验证。使用场景：用户说清理 l0 目录、收敛项目试探路径、删除截断路径、让 L0 代码更清晰简练时。不要用于非 SPUM 项目的通用代码清理。
---

# SPUM L0 目录清理流程

⚠️ **2026-09-23 openSPUM 随 spum-engine 迁出，本 skill 当前无法执行。保留作为 l0 代码规范文档。**

清理 `openSPUM/src/l0/` 目录。核心原则：**先分析再动手，先验证基线再删除，清理后必须全链验证**。

## 四步流程

### Step 1 — 扫引用图谱

在 l0/ 目录下写一个临时扫描脚本，输出：
1. 每个 .py 文件 import 了谁（仅限 l0 内部 import）
2. 反向：谁 import 了我
3. 候选清理清单：无任何 l0 内文件 import + 看起来是诊断/临时/截断的脚本

典型扫描脚本：

```python
import os, re, glob
l0 = r"<path>/openSPUM/src/l0"
files = glob.glob(os.path.join(l0, "*.py"))
names = {os.path.splitext(os.path.basename(f))[0]: f for f in files}
imports = {}
for f in files:
    n = os.path.splitext(os.path.basename(f))[0]
    with open(f, encoding="utf-8") as fh: c = fh.read()
    imp = set(m.group(1) for m in re.finditer(r'(?:from|import)\s+([a-zA-Z_][a-zA-Z0-9_]*)', c))
    imports[n] = imp & set(names.keys())
reverse = {n: [] for n in names}
for f, imp in imports.items():
    for i in imp: reverse.setdefault(i, []).append(f)
# 输出：无 reverse 的 = 候选清理
```

### Step 2 — 四象限分类

| 象限 | 判定 | 处理 |
|------|------|------|
| **生产核心** | 被 ≥2 个文件 import，或 import 了其他核心，或 selftest/调用链入口 | ✅ 保留 |
| **生产工具链** | 被核心 import，或 import 了其他工具链，无独立 selftest 但有调用点 | ✅ 保留 |
| **截断试探路径** | 无任何内部 import，有诊断/probe/gap/equivalence/symmetry/kissing 等命名 | 🔴 删除 |
| **临时测试/验证** | selftest/integration/longrun/quick/sanity/demo/scan_refs | 🔴 删除 |

分类后**向用户简要报告分类结果**，得到确认再删除。

### Step 3 — 基线验证

删除前先跑核心 selftest，确认当前状态是可验证的。典型命令：

```bash
python l0_core.py selftest=1          # 27 项核心 selftest
python l0_count.py selftest=1         # 组合量计数 selftest
python <vspt_layer.py 内 __main__>    # VSPT L0.5 层 selftest
```

所有 selftest 必须全绿。如果有红，先修 bug 再清理。

### Step 4 — 执行删除 + 清理后验证

删除后必须验证**所有剩余生产链**，包括：
1. `python l0_core.py selftest=1` 全绿
2. vspt_layer import + 帧运行正常
3. l0_tools call_tool 正常（如果保留）
4. l0_topology import + demo 正常（如果保留）
5. l0_count import + selftest 正常（如果保留）

如果清理后某条链断了，说明分类错误，回滚。

## 命名启发式

文件名中出现以下关键词，且 Step 1 确认无内部引用 → 直接归入截断/临时：

| 关键词 | 类型 |
|--------|------|
| probe_, gap, equivalence, symmetry, kissing | 截断诊断 |
| demo_, minimal | 演示脚本 |
| vspt_integration, vspt_longrun, vspt_quick, vspt_sanity | 临时测试 |
| scan_refs, verify | 清理工具/验证工具（清理完自己也删） |
| _clock_proto | 原型，无生产链入口 |

## 保留判定

满足以下任意一条 → 保留，即使 Step 1 显示无内部引用：

- 有 selftest=1 命令行模式且 selftest 全绿
- 是 AGENT.md / MODULES.md / openSPUM/docs 中提及的生产入口
- 用户明确指定保留
- import 了外部库（不是纯 l0 内部）且是生产功能

## 反模式

| ❌ 不要这样 | ✅ 应该这样 |
|------------|------------|
| 没扫引用就删 | 先扫图谱，按四象限分类 |
| 没跑基线就删 | 先跑 selftest 确认当前状态可验证 |
| 清理后不测试 | 清理后必须跑全链验证 |
| 分类不报告用户 | 分类结果简要报告给用户，确认后再删 |
| 把有 selftest 的生产文件当截断删 | 命名启发式是辅助，不是判决 |
