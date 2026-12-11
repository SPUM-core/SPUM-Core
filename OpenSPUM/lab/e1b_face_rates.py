# -*- coding: utf-8 -*-
"""E1b 面簇生死速率：面是独立快变量，还是边替换的线性映射？

同一段 closure 动力学（不改规则），同时记两本账：
    边：每千步出生 / 死亡
    面：每千步出生 / 死亡 / 净差 / 总数 / 面簇数

判据：
    面死亡速率 ≈ 边死亡速率 × 近似常数，且比值稳定
        → 面的"活"只是边换手的线性映射 = ARTIFACT（坐标粒度伪影）
    面死亡速率与边死亡速率脱钩（比值大幅漂移）
        → 面是独立快变量 = ESTABLISHED

另附：同一张图上块坐标与面坐标的簇数/尺寸，用于 E0 对数。
"""

import json

from observe import blocks, face_clusters, sizes, triangles
from verdict import ARTIFACT, ESTABLISHED, row, table
from legacy_scripts.openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 8000
SAMPLE = 250


def main():
    print("=" * 78)
    print("E1b 面簇生死速率 vs 边替换速率")
    print("=" * 78)
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    prev_e = set(e.edges())
    prev_f = set(triangles(e))
    be = de = bf = df = 0
    trace = []

    for f in range(1, STEPS + 1):
        e.step()
        cur_e = set(e.edges())
        cur_f = set(triangles(e))
        be += len(cur_e - prev_e)
        de += len(prev_e - cur_e)
        bf += len(cur_f - prev_f)
        df += len(prev_f - cur_f)
        prev_e, prev_f = cur_e, cur_f
        if f % SAMPLE == 0:
            cl = face_clusters(e)
            trace.append({"step": f, "E": len(cur_e), "F": len(cur_f),
                          "clusters": len(cl), "max_cluster": sizes(cl)[0] if cl else 0,
                          "born_e": be, "dead_e": de, "born_f": bf, "dead_f": df})
            be = de = bf = df = 0

    # E0 对数：同一张图上两个坐标的簇数
    bl = blocks(e)
    print(f"\n  同一张图：E={len(e.edges())}  F={len(triangles(e))}")
    print(f"  顶点块 {len(bl)} 个，尺寸前八 {sizes(bl)[:8]}")
    cl = face_clusters(e)
    print(f"  面簇   {len(cl)} 个，尺寸前八 {sizes(cl)[:8]}")

    print("\n  步      E     F   面簇  max   边生 边死  面生 面死  面死/边死")
    ratios = []
    for t in trace:
        r = (t["dead_f"] / t["dead_e"]) if t["dead_e"] else float("nan")
        ratios.append(r)
        print(f"  {t['step']:>5} {t['E']:>5} {t['F']:>5} {t['clusters']:>4} "
              f"{t['max_cluster']:>4}  {t['born_e']:>4} {t['dead_e']:>4} "
              f"{t['born_f']:>4} {t['dead_f']:>4}   {r:>6.2f}")

    valid = [x for x in ratios if x == x]
    spread = (max(valid) - min(valid)) / (sum(valid) / len(valid)) if valid else 0
    net_f = [t["born_f"] - t["dead_f"] for t in trace]
    verdict = ARTIFACT if spread < 0.5 else ESTABLISHED

    rows = [
        row("面死/边死 比值", f"min {min(valid):.2f} max {max(valid):.2f}",
            "stable" if spread < 0.5 else "drifts"),
        row("面净差（生−死）", f"min {min(net_f)} max {max(net_f)}",
            "balanced" if abs(sum(net_f)) < 50 else "biased"),
        row("面是否独立快变量", f"比值离散度 {spread:.2f}", verdict,
            "线性映射=粒度伪影" if verdict == ARTIFACT else "与边换手脱钩"),
    ]
    table(rows, "\n判决")

    json.dump({"trace": trace, "ratios": ratios, "verdict": verdict},
              open("e1b_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1b_report.json 已写")
    return verdict


if __name__ == "__main__":
    main()
