# -*- coding: utf-8 -*-
"""E0 五态判定。

实验室需要区分三类以前混在"被推翻"里的东西：
    deadlock  规则在可达构型上没有定义（模型停摆）
    artifact  坐标太细导致的读数（换个粒度就没了）
    trivial   结论写在规则里，不是跑出来的
这三类都不是"理论错了"，不能与 refuted 混列。
"""

ESTABLISHED = "established"   # 消融后结论仍在
TRIVIAL = "trivial"           # 结论由规则构造直接给出
DEADLOCK = "deadlock"         # 规则在该构型上无可执行操作
ARTIFACT = "artifact"         # 换观测粒度即消失
REFUTED = "refuted"           # 消融后结论翻转
PARTIAL = "partial"           # 机制存在但不守恒（如对偶修剪不足）


def table(rows, title=""):
    if title:
        print("\n" + title)
    head = f"  {'实验':<20}{'读数':<40}{'判定':<12}备注"
    print(head)
    print("  " + "-" * (len(head) - 2))
    for r in rows:
        print(f"  {r['name']:<20}{r['metric']:<40}{r['verdict']:<12}{r.get('note', '')}")
    return rows


def row(name, metric, verdict, note=""):
    return {"name": name, "metric": metric, "verdict": verdict, "note": note}
