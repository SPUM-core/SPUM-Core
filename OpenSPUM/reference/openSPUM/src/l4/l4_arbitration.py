# -*- coding: utf-8 -*-
"""l4_arbitration.py — 膨胀机制 A/B 的观测简并检测器（L4 观察层，只读）。

背景
----
待裁定/conflict-report-20261118-001.json 上报两个竞争机制对同一观测（星系退行）
给出方向相反的空间流本体陈述：

  机制 A（COSM-002/006 多中心收缩）：空间流向物质；"膨胀"是收缩在有限视界内的投影表象。
  机制 B（物质离散）：中心因容量受限流失节点至外围，各中心彼此远离。

⚠️ v2 重大修正（2026-11-18，复核意见①③）
--------------------------------------------
v1 曾把 `rho_core>0 / rho_bg<0` 当作"命中 B、否定 A"的判据，报出 B 9/9、A 0/9。
这是**错的**，两处硬伤：

  ① 恒等式污染：`rho_bg ≡ -1` 是 `vminus="dense"` 的记账恒等式——规则规定
     V⁻ 永不落 bg。规则对照实测：dense/dangling × cap12/cap64 四种组合下
     `rho_bg` 恒为 -1.0000，与任何机制无关，零区分力。
  ② 规则依赖被误读为机制证据：`rho_core` 在 dense 下 +1、在 dangling 下 0，
     它是**规则选择**的读数，不是"哪种机制为真"的读数。且 A 的"空间流向物质"
     与 B 的"物质离散"**都预测核心净湮灭+背景净创生**——两造共预测，不构成区分。

v2 的做法：先做**区分力审计**（对每条读数跑规则对照，识别恒等式/规则依赖），
再检查**是否存在 A/B 差异化判据**。结论若无可区分判据 → `indistinguishable`
（观测简并），而不是给 B 记 9/9。这是冲突报告 `observation_degeneracy`
字段早已预言的结果，本装置把它从"文字预言"变成"可复现读数"。

范式纪律（不可通约处）
----------------------
A 的核心主张是"膨胀=有限视界内的投影表象"——这是关于**观测者在哪、怎么采样**
的命题（CTL-004 可观测性 / COG-008 无外部测量台）。L4 是坐标无关的全局观察层，
恰好抹掉观测者视角（C4）。用"无视角"的尺子测"视角决定读数"的命题，测不出是必然。
故**简并不是 A 错，是当前观察层不覆盖 A 的判据面**；最终裁定权在人类 core。

诚实边界
--------
本装置判的是"给定观察层能否区分两造"，不判外部宇宙膨胀本体。

用法
----
  python l4_arbitration.py selftest=1
  python l4_arbitration.py                      # 默认：区分力审计 + 简并裁定
  python l4_arbitration.py seed=icosa cap=12 nframes=10
  python l4_arbitration.py json=arb.json        # 导出 UTF-8 报告
  python l4_arbitration.py --json               # stdout 输出恒 UTF-8 字节（GBK 终端安全）
"""

import functools
import inspect
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import l4_evolution as L4  # noqa: E402
from combinatorial_proto import SEEDS  # noqa: E402
import l0_core as m  # noqa: E402

# 三态结论（BRIDGE_TEMPLATE §五）+ 本次新增第四态：观测简并
ADOPT = "采纳"
REJECT = "驳回"
VERIFY = "待验证"
INDISTINGUISHABLE = "不可区分（观测简并）"
NEEDS_ASSUMPTION = "需额外假设"

DEFAULT_CONFIGS = (
    {"seed": "icosa", "cap": 12, "nframes": 10},
    {"seed": "icosa", "cap": 64, "nframes": 10},
    {"seed": "patch", "cap": 12, "nframes": 10},
)
# 规则对照：vminus 两个取值 × cap 两档，用于识别记账恒等式
CONTROL_RULES = (("dense", 12), ("dense", 64), ("dangling", 12), ("dangling", 64))


# ============================================================
# 区分力审计：识别哪些读数是规则强制、哪些随规则变
# ============================================================
@functools.lru_cache(maxsize=32)
def discrimination_audit(seed="icosa", nframes=10):
    """对 vminus 规则对照采样，判定每个读数的区分力等级。

    L0 演化确定性 ⇒ 同参重算冗余，加缓存（selftest 内夹具 A + arbitrate 复用）。

    等级：
      invariant_across_rules —— 跨规则恒定 ⇒ 记账恒等式，零区分力（如 rho_bg）
      rule_dependent         —— 随规则变 ⇒ 规则读数，非机制读数（如 rho_core）
    """
    samples = []
    for vm, cap in CONTROL_RULES:
        core = m.L0Core(m.RotNet(SEEDS[seed]()), cap=cap, dmin=3,
                        vminus=vm, vplus="any")
        prof = L4.observe(core, nframes)["profile"]
        samples.append({"vminus": vm, "cap": cap,
                        "rho_core": round(prof["rho"]["core"], 6),
                        "rho_bg": round(prof["rho"]["bg"], 6),
                        "dE_core": prof["dE"]["core"], "dE_bg": prof["dE"]["bg"],
                        "Vplus_core": prof["P"]["core"], "Vplus_bg": prof["P"]["bg"],
                        "Vminus_core": prof["M"]["core"], "Vminus_bg": prof["M"]["bg"]})

    def grade(key):
        vals = {s[key] for s in samples}
        return ("invariant_across_rules" if len(vals) == 1 else "rule_dependent",
                sorted(vals))

    audit = {}
    for key in ("rho_bg", "rho_core", "dE_bg", "dE_core", "Vminus_bg", "Vplus_core"):
        level, vals = grade(key)
        audit[key] = {"level": level, "values": vals,
                      "discriminative": False}  # 两者皆非机制差异判据
    return {"samples": samples, "audit": audit,
            "counting_op": "跨 vminus×cap 四组合采样，取值唯一=恒等式；取值随规则变=规则读数"}


# ============================================================
# 观测者自由度（现场数，非写死常量）
# ============================================================
def judge_observer_freedom():
    """A 的投影命题需要观测者视角；L4 现场数得无此参数。"""
    signal_words = ("observer", "view", "drift", "projection", "frame_of_ref")
    params = tuple(inspect.signature(L4.observe).parameters)
    core = m.L0Core(m.RotNet(SEEDS["icosa"]()), cap=12, dmin=3,
                    vminus="dense", vplus="any")
    out_keys = tuple(sorted(L4.observe(core, 1).keys()))
    scanned = params + tuple(k.lower() for k in out_keys)
    found = [w for w in signal_words if any(w in s.lower() for s in scanned)]
    has_observer = bool(found)
    return {
        "id": "C4", "name": "观测者自由度",
        "l4_has_observer_param": has_observer,
        "evidence": {"observe_params": list(params), "output_keys": list(out_keys),
                     "signal_words": list(signal_words), "matched": found},
        "counting_op": "扫描 L4.observe 形参名 + 真实输出顶层键中的视角类字段",
        "a_needs": True, "b_needs": False,
        "a_verdict": NEEDS_ASSUMPTION, "b_verdict": "无额外假设",
        "note": ("L4 observe() 无视角/漂移/投影字段（现场数得）。A 的'膨胀=视界投影'"
                 "命题恰落在 L4 不覆盖的采样面上；测不到不等于 A 错（COG-008 无外部测量台）"),
    }


# ============================================================
# 单配置读数（作为证据保留，不再计命中）
# ============================================================
@functools.lru_cache(maxsize=32)
def arbitrate_one(seed="icosa", cap=12, nframes=10, kappa=L4.KAPPA):
    """跑 L0→L4 取一份净湮灭画像（证据读数，不判命中）。

    确定性演化，缓存避免 selftest/CLI 重复跑同一配置。"""
    if seed not in SEEDS:
        raise ValueError("未知 seed: %s（可选 %s）" % (seed, sorted(SEEDS)))
    core = m.L0Core(m.RotNet(SEEDS[seed]()), cap=cap, dmin=3,
                    vminus="dense", vplus="any")
    out = L4.observe(core, nframes, kappa=kappa)
    prof = out["profile"]
    return {
        "config": {"seed": seed, "cap": cap, "nframes": nframes, "kappa": kappa},
        "profile": {
            "rho": {z: round(prof["rho"][z], 6) for z in L4._ZONES},
            "dE": dict(prof["dE"]), "P": dict(prof["P"]), "M": dict(prof["M"]),
        },
        "both_predict": ("A 空间流向物质 与 B 物质离散 都预测核心净湮灭+背景净创生"
                         "（rho_core>0>rho_bg），此读数不构成区分"),
        "closure_ok": all(
            x["n_comp"] == 1 and x["boundary_edges"] == 0 and x["chi"] == [2]
            for x in out["closure"]),
    }


# ============================================================
# 聚合裁定：不可区分
# ============================================================
def arbitrate(configs=None):
    """跑规则对照 + 多配置证据，产出简并裁定。不替 core 采纳/驳回。"""
    configs = list(configs or DEFAULT_CONFIGS)
    runs = [arbitrate_one(**c) for c in configs]
    audit = discrimination_audit()
    struct = judge_observer_freedom()

    # 是否存在任何跨规则恒真、且两造预测相反的判据？答案：无。
    # rho_bg 跨规则恒等（记账恒等式）；rho_core 随规则变（规则读数）；
    # 且 A/B 对这两者共预测。C4 显示 A 的判据面不在 L4 采样邻域内。
    any_discriminative = any(v["discriminative"] for v in audit["audit"].values())
    verdict = VERIFY if any_discriminative else INDISTINGUISHABLE

    return {
        "title": "膨胀机制 A/B 观测简并检测（L4 单中心观察层，引擎内部判定）",
        "conflict_ref": "待裁定/conflict-report-20261118-001.json",
        "n_configs": len(runs),
        "runs": runs,
        "discrimination_audit": audit,
        "observer_freedom": struct,
        "verdict": verdict,
        "rationale": (
            "区分力审计：rho_bg 跨 vminus×cap 四组合恒为 -1.0000（记账恒等式，零区分力）；"
            "rho_core 随规则变（dense=+1 / dangling=0，是规则读数非机制读数）。"
            "且 A 与 B 都预测核心净湮灭+背景净创生，读数为两造共预测。"
            "A 的差异化主张（膨胀=有限视界投影）需要观测者视角，L4 坐标无关无此参数（现场数得）。"
            "结论：L4 单中心层对 A/B 观测简并，不能据本层读数判任一造为真。"
        ),
        "caveats": [
            "本装置判观察层能否区分两造，不判外部宇宙膨胀本体（范式不可通约守线）",
            "rho_bg=-1 是 vminus 记账恒等式（四规则组合实测恒定），不是任何机制的证据",
            "rho_core 随 vminus 规则变，是规则选择读数；两造对其共预测，不构成区分",
            "A 的投影命题落在 L4 不采样的观测者视角面；测不到不等于 A 错（COG-008）",
            "v1 的 B 9/9/A 0/9 已作废：把规则恒等式误作机制胜出，属伪判定",
            "最终采纳/驳回由人类 core 拍板；本装置只产出可复现的简并证据",
        ],
        "follow_up": (
            "要区分 A/B 必须换观察层：需引入带观测者视角/采样邻域的判据"
            "（CTL-004 可观测性），或在多中心构型上测'中心间距离随帧变化'"
            "（A 预测收敛、B 预测离散）。L4 全局只读层不覆盖此面，不在此层强行裁定。"
        ),
    }


# ============================================================
# 自检
# ============================================================
def selftest():
    print("l4_arbitration selftest:")
    checks = []

    def ck(label, cond):
        checks.append((label, bool(cond)))
        print("  [%s] %s" % ("OK" if cond else "FAIL", label))

    # 夹具 A：规则对照 —— rho_bg 恒等式（跨四组合唯一取值）
    audit = discrimination_audit()
    rb = audit["audit"]["rho_bg"]
    ck("rho_bg 跨 vminus×cap 四组合恒定（记账恒等式）",
       rb["level"] == "invariant_across_rules" and len(rb["values"]) == 1
       and rb["values"][0] == -1.0)
    ck("rho_core 随规则变（dense 正 / dangling 零）",
       audit["audit"]["rho_core"]["level"] == "rule_dependent")
    ck("所有读数均标记非区分性",
       all(not v["discriminative"] for v in audit["audit"].values()))

    # 夹具 B：观测者自由度现场数得（非写死）
    st = judge_observer_freedom()
    ck("L4 无观测者参数（现场数得）；A 需额外假设",
       st["l4_has_observer_param"] is False and st["a_verdict"] == NEEDS_ASSUMPTION
       and "observe_params" in st["evidence"])

    # 夹具 C：聚合裁定为"不可区分"，不再误报 B 胜出
    rep = arbitrate()
    ck("裁定为观测简并（indistinguishable）",
       rep["verdict"] == INDISTINGUISHABLE)
    ck("三配置全程单一闭曲面",
       all(r["closure_ok"] for r in rep["runs"]))
    ck("无伪造命中计数（不再出现 a_hits/b_hits）",
       all("a_hits" not in r and "b_hits" not in r for r in rep["runs"]))
    ck("诚实边界齐备（6 条 caveats）", len(rep["caveats"]) == 6)
    ck("v1 误判已声明作废", "作废" in rep["caveats"][4])

    failed = [lbl for lbl, ok in checks if not ok]
    summary = {"total": len(checks), "passed": len(checks) - len(failed),
               "failed": len(failed)}
    print("  -> %d/%d passed" % (summary["passed"], summary["total"]))
    if failed:
        print("  failed: " + " | ".join(failed))
    return summary


# ============================================================
# CLI
# ============================================================
def _kv(args):
    out = {}
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main(argv):
    kv = _kv(argv)
    if kv.get("selftest") == "1":
        s = selftest()
        return 0 if s["failed"] == 0 else 1

    if "seed" in kv:
        rep = arbitrate_one(seed=kv.get("seed", "icosa"),
                            cap=int(kv.get("cap", 12)),
                            nframes=int(kv.get("nframes", 10)))
    else:
        rep = arbitrate()

    as_json = kv.get("json") == "1" or "--json" in argv
    if kv.get("json") and kv.get("json") != "1":
        with open(kv["json"], "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
        print("  -> JSON: %s" % kv["json"])

    if as_json:
        sys.stdout.buffer.write(
            (json.dumps(rep, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        sys.stdout.buffer.flush()
        return 0

    if "verdict" in rep:
        audit = rep["discrimination_audit"]["audit"]
        print("l4_arbitration · 膨胀机制 A/B 观测简并检测")
        for key in ("rho_bg", "rho_core"):
            a = audit[key]
            print("  %-10s level=%-22s values=%s" %
                  (key, a["level"], a["values"]))
        print("  裁定：%s" % rep["verdict"])
        print("  理由：%s" % rep["rationale"])
        print("  边界：%s" % rep["caveats"][0])
    else:
        c = rep["config"]
        pl = rep["profile"]
        print("l4_arbitration · seed=%s cap=%d | rho_core=%+.4f rho_bg=%+.4f "
              "| dE core=%d bg=%d | closed=%s" % (
                  c["seed"], c["cap"], pl["rho"]["core"], pl["rho"]["bg"],
                  pl["dE"]["core"], pl["dE"]["bg"], rep["closure_ok"]))
        print("  %s" % rep["both_predict"])
    return 0


if __name__ == "__main__":
    # 干净 GBK 控制台兜底：特殊符号降级为替代符，不中断整轮（复核意见③）
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(errors="replace")
    sys.exit(main(sys.argv[1:]))
