---
name: spum-code-review
description: 基于 SPUM 青囊中医本体论审阅体质曲线可视化代码。适用场景：审阅 tizhi-curve/index.html、DriftChart.vue、algorithm.md 等推演实现；代码实现与 SPUM 理论冲突的对照审计；大运/流年/边界判定等中医推演模块的纯 bug 修复与理论冲突清单生成。不适用场景：一般前端重构、纯视觉调优、非 SPUM 体系的中医项目。
---

# SPUM 代码审阅 Skill

## 触发条件

当出现以下意图时触发本 skill：
- 审阅 tizhi-curve 或 qingnang-APP 中"基于八字/PPG 推演体质曲线"的代码
- 代码公式与 SPUM 青囊中医本体论可能冲突，需要对照审计
- 大运/流年/边界判定/出界检测等推演逻辑出现数值错误或视觉伪影
- 新增或修改体质推演模块，需要先确认底层公式是否站得住脚

## 审阅前必读（SPUM 三条底线）

这三条是不可让步的本体论锚点。任何公式踩了其中之一，必须修正或重构。

**L1 · 阴阳不是两种东西，是同一关系的有/无**
- 出处：`东方象数/README.md` §阴阳本质补充
- 阳 = 已实现的边（显式测地线）；阴 = 未实现的边法向（互补测地线）
- 不存在两个独立可加的"阳浓度/阴浓度"，任何声称 Y+X≈100 的公式要么 Y 要么 X 方向错了

**L2 · 健康判定必须用 S_effective，不是绝对 S**
- 出处：`东方象数/人元/spum-青囊（中医）总纲.md` §2.3.2
- `S_eff = S_current − (S₀ − H_centroid)`
- 绘图坐标 = `S(t) − S₀`，0 = 先天驻点（不是含糊的"中庸"）
- 同一个 S 值，对先天偏虚者健康、对先天实者病态

**L3 · H 是 10 个半空间约束的凸多面体，不是两条标量线**
- 出处：`东方象数/人元/spum-病机五形失衡检测.md` §2.1
- 辨证 = 逐面余量 `margin_i = b_i − a_i·S_eff`
- `status ∈ {IN, ON, OUT}`；OUT 面按 `depth_i = −margin_i / ‖a_i‖` 降序 = 病机链

## 审阅流程（四步法）

### Step 1：定位代码与理论基准

```
代码文件：
  tizhi-curve/index.html      — 沙盒（主要迭代区）
  tizhi-curve/algorithm.md   — 算法设计文档
  qingnang-APP/frontend/...  — 生产代码（同步对象）

理论基准（按优先级）：
  1. 东方象数/README.md （阴阳本质）
  2. .trae/rules/spum-wuxing.md （五形唯一定义）
  3. 东方象数/人元/spum-青囊（中医）总纲.md §2.3 （S₀ 与 S_eff）
  4. 东方象数/人元/spum-病机五形失衡检测.md （H 十面触碰）
  5. 东方象数/人元/颜色材质五形映射.md （颜色→ΔS）
```

### Step 2：区分纯 Bug vs 理论冲突

**纯 Bug（直接修，无需理论争议）：**

| 类型 | 排查清单 |
|------|----------|
| 字段名拼写 | `recoveryDays` vs `days`、`yangTop` vs `yinTop`、旧变量残留 |
| 跳变不连续 | metalElasticity 外层 if、大运边界从 35→12、年视图 age=0 fallback |
| 越界 | LIUNIAN_TABLE 只到 2038、数组查找返回 -1、边界 clamp |
| 静默错误 | 中性大运戊辰实际是土壅、event shock 全回落 540 天、calib 缺失回 0 |
| 数值漂移 | 权重两套（0.55/0.45 vs 0.4/0.2）未统一、norm 区间与 H 不匹配 |

**理论冲突（整理清单，附实测数据，请产品 owner 决策）：**

| 冲突类型 | 标志 | 处理方式 |
|----------|------|----------|
| 违反 L1 | 代码里出现"阳浓度/阴浓度""Y+X≈100" | 实测 Y+X 分布（病历抽样），若区间远非 100 则概念不成立 |
| 违反 L2 | computeYX/computeOffset 吃绝对 S，S₀ 只在 tooltip 出现 | 给实测点算 `S_plot = S − S₀`，展示"同一个 S 对不同人含义不同" |
| 违反 L3 | 出界判定用 magic number 0.5/1.5、两侧量纲不一致 | 列出 margin_i 公式 vs 代码 if，展示 H 多面体 vs 标量线的差 |
| 五形语义贴错 | 代码注释"火=活跃度""木=生长"，SPUM 定义是场/梯度/环路 | 逐行对照 spum-wuxing.md，列出错位映射 |

### Step 3：纯 Bug 修复模式

每类 bug 有固定修法：

**跳变不连续** → smoothstep/linearGradient/单边过渡

```js
// 大运过渡（单边，保证边界零跳变）
const TRANSITION_YEARS = 5;
const smoothstep = (t) => t * t * (3 - 2 * t);
// 每个大运只在前 TRANSITION_YEARS 年从上一个大运过渡过来
if (idx > 0 && ageInDy < TRANSITION_YEARS) {
  const t = smoothstep(ageInDy / TRANSITION_YEARS);
  curDelta = lerp(prevDelta, curDelta, t);
}
```

**流年跳变** → 公式生成 + 5年滑动平均

```js
// 流年干支用公式生成，消除查表越界
function getLiunian(year) {
  return { g: GAN_CHARS[(year-4+1200)%10], z: ZHI_CHARS[(year-4+1200)%12] };
}
// 流年增量用 smooth5(前后各2年加权)消年际锯齿
```

**边界 fallback** → 明确处理 age<第一个大运 和 age>=最后一个大运

```js
let idx = dayun.findIndex(d => age >= d.start && age < d.end);
if (idx < 0) idx = age < dayun[0].start ? 0 : dayun.length - 1;
```

### Step 4：验证与回归

每次修改后必须做：

1. **数值验证**：跑实测数据（胡运涛/曾银鸾/曾菊心病历），对比修改前后 Y+X、margin、depth 分布
2. **视觉验证**：硬刷新 `?t=timestamp` 防缓存，截图对比大运边界跳变、流年锯齿、事件窗口天数
3. **零跳变检查**：`Math.abs(elems[i].fire − elems[i-1].fire)` 最大值应 < 3（大运过渡区）或 < 2（大运内部）
4. **事件窗口检查**：手术事件后 fire 是否渐进下降再渐进恢复（不是瞬间跳变）

## 提交理论冲突清单的格式

```markdown
## P0 冲突清单（需要 owner 决策）

### 冲突 1：Y+X≈100 不成立
**位置**：index.html computeYX() + params 面板
**实测数据**：[病历抽样表格]
**理论依据**：L1 阴阳是关系的有/无，不是两个独立浓度
**修复路径**：
  - A（最小改动）：保留三线视觉，但删除 Y/X 术语 → 改名为"关系显化度""基线偏移"，底层改用 S_eff 投影
  - B（理论最自洽）：按 SPUM 组装/拆解方向重构 → 阳轴=土∧水∧火（几何平均），阴轴=木∧金
  - C（保守）：先落地 margin/depth 病机链（L3），视觉暂不碰

### 冲突 2：缺 S₀ 归一化
...
```

## 经验规则（踩过的坑）

1. **smoothstep 比 sigmoid 好** — 大运边界过渡要用单边 smoothstep 而不是双边 sigmoid，后者在重叠区有伪影
2. **ECharts smooth 参数要明确传数值** — `smooth: 0.6` 比 `smooth: true`（默认 0.3）曲线更圆润
3. **大运+流年要分离** — 大运是长期相位（用 smoothstep 过渡），流年是单年扰动（用 smooth5 消锯齿），不能混在一个函数里乘同一个权重
4. **先修纯 bug 再碰理论** — 理论冲突涉及概念选择，纯 bug 不涉及争议，先修了再说
5. **缓存是最大敌人** — 改 HTML 后必须 `?t=timestamp` 硬刷新，否则看到的是旧代码表现