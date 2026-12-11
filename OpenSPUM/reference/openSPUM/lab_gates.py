# -*- coding: utf-8 -*-
"""lab_gates.py — OpenSPUM 实验室门禁：P0–P8 预言入口、四域实验门禁、bridge 边车校验。

设计纪律（与 openspum.py 一致）：
  1. 只编排与只读校验，不重复实现任何验证逻辑。
  2. 纯标准库，零新依赖。
  3. 三态只如实转述记录产物：未跑 / 无判据 / 无可复现产物一律记 PENDING，
     不虚报 PASS（对齐白皮书 §7.2「判据先于数据」与证据台账判读标准）。

三态口径：
  PASS    本仓有可复现入口，且记录产物明确满足判据
  FAIL    记录产物明确判据未满足（证伪条件出现）
  PENDING 未跑 / 未测 / 无判定判据 / 无可复现产物 —— 未证伪，登记为待验证
"""

from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- P0–P8 预言

# 判据与读数来源：spum-core/SPUM_2027白皮书.md §7.1 预言清单（母体权威）
PREDICTIONS = [
    {
        "id": "P0",
        "claim": "团内 z-σ 正相关",
        "criterion": "σ 越高，星系红移越大",
        "falsifier": "同量级样本出现 10/10 反号",
        "status": "PASS",
        "implementation": "experiments/cosmology/redshift_verification/run.py",
        "runner": "python experiments/cosmology/redshift_verification/run.py",
        "evidence": "experiments/cosmology/redshift_verification/results/results.json",
        "reading": "10 团 2090 星系，spearman_rho 全部为正（0.17–0.46）",
    },
    {
        "id": "P1",
        "claim": "形态-红移关联",
        "criterion": "同密度下早型更红",
        "falsifier": "同密度样本中出现系统性反号",
        "status": "PASS",
        "implementation": "experiments/cosmology/redshift_verification/{cluster,density,verify}.py",
        "runner": "python experiments/cosmology/redshift_verification/run.py",
        "evidence": "experiments/cosmology/redshift_verification/results/results.json",
        "reading": "10/10 团支持（白皮书 §7.1 登记读数）",
    },
    {
        "id": "P2",
        "claim": "谱线波长依赖",
        "criterion": "线比随 σ 变化，波长依赖可辨",
        "falsifier": "高分辨率大样本上反号",
        "status": "PENDING",
        "implementation": "experiments/cosmology/管道/p1_光谱指纹子网.py / p2_σ梯度与谱线偏移.py",
        "runner": "python experiments/cosmology/管道/p2_σ梯度与谱线偏移.py",
        "evidence": "experiments/cosmology/验证/p1_结果.json / p2_结果.json",
        "reading": "模拟 ρ = +0.126（p = 0.005）；真实样本 n = 13，Hα/Hβ 均未显著（p > 0.25）",
        "note": "两组读数并存登记；未达判据亦未证伪 → PENDING。",
    },
    {
        "id": "P3",
        "claim": "团内 σ 梯度 × 旋转曲线",
        "criterion": "旋转曲线尾部随团内 σ 抬升",
        "falsifier": "未跑即未证伪，登记为待验证",
        "status": "PENDING",
        "implementation": "docs/Subgraph_CoMotion/fit_galaxy.py + experiments/cosmology/管道/p2_σ梯度与谱线偏移.py",
        "runner": "python docs/Subgraph_CoMotion/fit_galaxy.py --nfw ; python experiments/cosmology/管道/p2_σ梯度与谱线偏移.py",
        "evidence": None,
        "reading": "未跑（管线已在仓内，尚未产出记录产物）",
        "note": "本仓承担（F6-2 裁定：P3 由本仓承担）。复用 docs/Subgraph_CoMotion/fit_galaxy.py 与 experiments/cosmology/管道/p2_σ梯度与谱线偏移.py 既有管线；尚无 results 产物 → 如实记 PENDING，待跑出产物后再判三态。",
    },
    {
        "id": "P4",
        "claim": "旋转曲线无暗物质",
        "criterion": "图规则给出与观测同量级读数",
        "falsifier": "加入暗物质项后 AIC/BIC 显著更优",
        "status": "PENDING",
        "implementation": "docs/Subgraph_CoMotion/fit_galaxy.py",
        "runner": "python docs/Subgraph_CoMotion/fit_galaxy.py --nfw",
        "evidence": None,
        "reading": "白皮书 §7.1 登记：SPARC 175，94.3% 有效，AIC/BIC 优于 NFW",
        "note": "读数仅见白皮书 §7.1，本仓未留存可机检产物（无 results 文件）→ 记 PENDING，待补产物后再升 PASS。",
    },
    {
        "id": "P5",
        "claim": "电荷的拓扑起源",
        "criterion": "VSPT 可生长性 → 电荷量子化",
        "falsifier": "找到与拓扑无关的电荷机制",
        "status": "PENDING",
        "implementation": None,
        "runner": None,
        "evidence": None,
        "reading": "定性（A4）",
        "note": "白皮书自标定性，无定量验证项 → PENDING。",
    },
    {
        "id": "P6",
        "claim": "电子有限大小 4κ",
        "criterion": "4κ 尺度上的散射偏离",
        "falsifier": "测到点粒子极限至 ≪ 4κ",
        "status": "PENDING",
        "implementation": None,
        "runner": None,
        "evidence": None,
        "reading": "未测",
        "note": "本仓不承担、承担方待定（F6-2 裁定：本仓无散射产物，诚实登记不承担，不留空 PENDING）。判据「4κ 尺度上的散射偏离」需散射实验数据，非本仓能力范围。",
    },
    {
        "id": "P7",
        "claim": "质子/电子质量比 1836.15",
        "criterion": "γ 由拓扑正推，而非由实验反推",
        "falsifier": "正推给出与 1836.15 不相容的值",
        "status": "PENDING",
        "implementation": None,
        "runner": None,
        "evidence": None,
        "reading": "γ ≈ 153 反推",
        "note": "当前为反推，正推路径未落地 → PENDING。",
    },
    {
        "id": "P8",
        "claim": "温差力矩",
        "criterion": "f₀、R_type 跨条件稳定",
        "falsifier": "独立复现失败",
        "status": "PENDING",
        "implementation": "experiments/thermodynamics/invert_competition.py",
        "runner": "python experiments/thermodynamics/invert_competition.py",
        "evidence": "experiments/thermodynamics/analysis_output/competition_summary.json",
        "reading": "记录产物 3 组：R_type = 2.21/2.40/2.46（一致）；f₀ = 0.236/0.761/0.997 Hz（跨条件不一致，极差 > 10%）",
        "note": "判据为「f₀、R_type 跨条件稳定」；f₀ 在记录产物中不稳定 → 未达判据，记 PENDING 而非 PASS。",
    },
]

DOMAINS = ["chemistry", "cosmology", "thermodynamics", "wuxing_coupling"]


def _write(payload, output, label):
    data = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if output:
        p = Path(output)
        if not p.is_absolute():
            p = ROOT / p
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        print("[%s] JSON 报告已写入 %s" % (label, p))
    else:
        import sys
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()


def cmd_predictions(pid=None, as_json=False, output=None):
    """P0–P8 预言三态结论（信息性；PENDING 不算失败）。"""
    items = PREDICTIONS
    if pid:
        items = [p for p in PREDICTIONS if p["id"].lower() == str(pid).lower()]
        if not items:
            print("[predictions] 未知预言标识: %s（可选 P0–P8）" % pid)
            return 1
    summary = {s: sum(1 for p in items if p["status"] == s)
               for s in ("PASS", "FAIL", "PENDING")}
    report = {
        "title": "P0–P8 预言验证（三态）",
        "criterion_source": "spum-core/SPUM_2027白皮书.md §7.1 预言清单",
        "ok": summary["FAIL"] == 0,
        "summary": summary,
        "predictions": items,
    }
    if as_json:
        _write(report, output, "predictions")
    else:
        print("===== P0–P8 预言验证（三态）=====")
        for p in items:
            print("  [%-7s] %-4s %s" % (p["status"], p["id"], p["claim"]))
            print("           判据: %s" % p["criterion"])
            print("           读数: %s" % p["reading"])
            if p["runner"]:
                print("           复现: %s" % p["runner"])
        print("----- PASS %d / FAIL %d / PENDING %d -----"
              % (summary["PASS"], summary["FAIL"], summary["PENDING"]))
        print("说明: PENDING = 未跑/未测/无判定判据/无可机检产物；未证伪，登记为待验证。")
    return 1 if summary["FAIL"] else 0


def _load_domain(d):
    p = ROOT / "experiments" / d / "report.json"
    if not p.exists():
        return None, "缺 report.json: experiments/%s/report.json" % d
    try:
        r = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return None, "report.json 解析失败: experiments/%s/report.json (%s)" % (d, type(e).__name__)
    miss = [k for k in ("domain", "three_state", "gates") if k not in r]
    if miss:
        return r, "report.json 缺字段 %s: experiments/%s/report.json" % (",".join(miss), d)
    return r, None


def cmd_experiments(domain=None, check=False, summary=False, as_json=False, output=None):
    """实验域门禁：结构校验（阻断）与三态汇总（信息性）。"""
    targets = [domain] if domain else DOMAINS
    reports, problems = {}, []
    for d in targets:
        r, err = _load_domain(d)
        if err:
            problems.append(err)
        if r is not None:
            reports[d] = r

    if check:
        if problems:
            print("[experiments] 结构门禁未通过：")
            for e in problems:
                print("  FAIL " + e)
            return 1
        print("[experiments] 结构门禁通过：%d/%d 域 report.json 齐备且可解析" % (len(reports), len(targets)))
        return 0

    if as_json:
        payload = {
            "title": "实验域三态汇总",
            "ok": not problems,
            "problems": problems,
            "domains": {d: {"three_state": r.get("three_state"),
                            "gate": r.get("gate"),
                            "gates": [{k: g.get(k) for k in ("id", "name", "three_state")}
                                      for g in r.get("gates", [])]}
                        for d, r in reports.items()},
        }
        _write(payload, output, "experiments")
        return 1 if problems else 0

    print("===== 实验域三态汇总（信息性）=====")
    for d, r in reports.items():
        print("  [%-7s] %s  (%s)" % (r.get("three_state"), d, r.get("title", "")))
        for g in r.get("gates", []):
            print("       - [%-7s] %s %s" % (g.get("three_state"), g.get("id"), g.get("name")))
    for e in problems:
        print("  FAIL " + e)
    print("----- %d 域；结构异常 %d 项 -----" % (len(reports), len(problems)))
    return 1 if problems else 0


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cmd_bridge(verify=False, as_json=False, output=None):
    """bridge 通道校验：inbox/outbox 边车 sha256 一致性。"""
    base = ROOT.parent / "bridge"   # bridge 留在仓库根（reference 的上一级）
    manifest = base / "manifest.json"
    problems, checked, skipped = [], 0, 0

    if not manifest.exists():
        problems.append("缺 bridge/manifest.json")
    else:
        try:
            m = json.loads(manifest.read_text(encoding="utf-8"))
            if m.get("schema") != "spum-bridge/2.0":
                problems.append("manifest.json schema 非 spum-bridge/2.0")
            for k in ("self", "peers", "exchange"):
                if k not in m:
                    problems.append("manifest.json 缺字段 %s" % k)
        except Exception as e:
            problems.append("manifest.json 解析失败 (%s)" % type(e).__name__)

    for d in ("inbox", "outbox"):
        dd = base / "exchange" / d
        if not dd.is_dir():
            problems.append("缺目录 bridge/exchange/%s" % d)
            continue
        for sc in sorted(dd.rglob("*.manifest.json")):
            payload = sc.parent / sc.name[: -len(".manifest.json")]
            if not payload.exists():
                problems.append("边车孤儿（无载荷）: %s" % sc.relative_to(ROOT.parent).as_posix())
                continue
            try:
                meta = json.loads(sc.read_text(encoding="utf-8"))
            except Exception as e:
                problems.append("边车解析失败 %s (%s)" % (sc.name, type(e).__name__))
                continue
            if "sha256" not in meta:
                skipped += 1
                continue
            if _sha256(payload) != meta["sha256"]:
                problems.append("sha256 不一致: %s" % payload.relative_to(ROOT.parent).as_posix())
            checked += 1

    # 消费副本同步状态（G3）：经协议层读取，导入失败则如实标注
    try:
        import sys as _sys
        if str(ROOT) not in _sys.path:
            _sys.path.insert(0, str(ROOT))
        from core.network.protocol.protocol_integration import consumption_sync_note
        sync = consumption_sync_note()
    except Exception as e:
        sync = "未能读取（%s）" % type(e).__name__

    payload = {"title": "bridge 通道校验", "ok": not problems,
               "consumption_copy": sync,
               "checked": checked, "skipped_no_sha256": skipped, "problems": problems}
    if as_json:
        _write(payload, output, "bridge")
    else:
        print("===== bridge 通道校验 =====")
        print("  inbox/outbox 边车校验 %d 个（无 sha256 跳过 %d 个）" % (checked, skipped))
        print("  消费副本: %s" % sync)
        for p in problems:
            print("  FAIL " + p)
        print("----- %s -----" % ("通过" if not problems else "未通过"))
    return 1 if problems else 0
