# -*- coding: utf-8 -*-
"""把 m5_report 里的 2 万条合并记录裁成前 50 条 + 汇总统计（保留 hist 与判据所需字段）"""
import json
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    mg = d.get("merges", [])
    d["n_merges"] = len(mg)
    if mg:
        a = sorted(m["A"] for m in mg)
        b = sorted(m["B"] for m in mg)
        d["merge_stats"] = {"A_median": a[len(a) // 2], "A_max": a[-1],
                            "B_median": b[len(b) // 2], "B_max": b[-1],
                            "both_ge20": sum(1 for m in mg if m["A"] >= 20 and m["B"] >= 20)}
    d["merges"] = mg[:50]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print("裁剪", path, "合并", d["n_merges"], "条")