#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三态 FAIL 定性审计（F6-4 裁定 C 分级）

裁定来源：SPUM-PROJECT/00_项目总控/审阅报告-OpenSPUM开发计划_F6裁定与V0.0.1首要目标_20261122.md §F6-4
  结构门禁        —— 阻断（见 .github/workflows/experiments.yml#structure-gate）
  三态 FAIL       —— 不阻断（不允许证伪读数入库）
  FAIL 可解释性   —— 机检：FAIL 域必须带非空 fail_qualification，并在日志显式出现

退出码：0 = 无 FAIL，或全部 FAIL 均有非空定性；1 = 存在 FAIL 但缺定性。
红线：只读，不改读数、不隐藏 FAIL。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = ["chemistry", "cosmology", "thermodynamics", "wuxing_coupling"]


def main() -> int:
    fails, unexplained = [], []
    for dom in DOMAINS:
        p = ROOT / "experiments" / dom / "report.json"
        if not p.exists():
            continue
        rep = json.loads(p.read_text(encoding="utf-8"))
        if rep.get("three_state") != "FAIL":
            continue
        fails.append(dom)
        q = (rep.get("fail_qualification") or "").strip()
        print("[three-state] FAIL %s: %s" % (dom, q if q else "<缺定性说明>"))
        if not q:
            unexplained.append(dom)
    print("----- FAIL 域 %d 个；缺定性 %d 个 -----" % (len(fails), len(unexplained)))
    if unexplained:
        print("F6-4：FAIL 不阻断，但必须可解释。以下域缺 fail_qualification：%s"
              % ", ".join(unexplained))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
