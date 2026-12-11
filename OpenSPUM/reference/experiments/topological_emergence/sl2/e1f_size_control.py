# -*- coding: utf-8 -*-
"""E1f 控制尺寸：外连少是因为活得久，还是因为它大？

E1e 给出强负相关（短命簇外连 0.51，长存簇 0.14）。但短命簇平均 4 个顶点、
长存簇 7.5 个——大簇的对外边占比天然更低。所以相关可能是尺寸的假象。

本实验在固定尺寸带内部分位，看外连是否仍预测寿命。另查长存簇的刚性：
它们是不是"没有割点"的块，对外靠桥梁挂几根线。
"""

import json
from collections import defaultdict

from observe import blocks, bridges, cut_vertices, face_clusters
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N = 500
SEED = 20261208
BURN = 3000
STEPS = 16000
SAMPLE = 25
MATCH = 0.5
BANDS = ((1, 4), (5, 9), (10, 99))


def vset(c):
    v = set()
    for f in c:
        v |= set(f)
    return frozenset(v)


def prof(g, v):
    inside = set()
    for x in v:
        for y in g.adj[x]:
            if y in v and x < y:
                inside.add((x, y))
    ext = 0
    for x in v:
        for y in g.adj[x]:
            if y not in v:
                ext += 1
    touch = len(inside) + ext
    return (ext / touch if touch else 0.0), len(inside), ext


def main():
    print("=" * 78)
    print("E1f 控制尺寸后的 外连 -> 寿命")
    print("=" * 78)

    g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        g.step()

    tracks, done, nid = [], [], 0
    for f in range(1, STEPS + 1):
        g.step()
        if f % SAMPLE:
            continue
        cur = []
        for c in face_clusters(g):
            v = vset(c)
            er, ni, ne = prof(g, v)
            cur.append((v, er, ni))
        used = set()
        for v, er, ni in cur:
            best, bv = None, 0.0
            for i, tr in enumerate(tracks):
                if i in used:
                    continue
                un = len(v | tr["v"])
                sc = len(v & tr["v"]) / un if un else 0.0
                if sc > bv:
                    best, bv = i, sc
            if best is not None and bv >= MATCH:
                used.add(best)
                tr = tracks[best]
                tr["v"] = v
                tr["last"] = f
                tr["er"].append(er)
                tr["k"].append(len(v))
            else:
                nid += 1
                tracks.append({"id": nid, "v": v, "birth": f, "last": f,
                               "er": [er], "k": [len(v)]})
        done.extend(tr for tr in tracks if tr["last"] != f)
        tracks = [tr for tr in tracks if tr["last"] == f]
    done.extend(tracks)

    for tr in done:
        tr["life"] = tr["last"] - tr["birth"]
        tr["m_er"] = sum(tr["er"]) / len(tr["er"])
        tr["m_k"] = round(sum(tr["k"]) / len(tr["k"]))

    print(f"\n  轨道 {len(done)}")
    print(f"\n  {'尺寸带':<9}{'档':<12}{'条数':>7}{'寿命中位':>10}{'>2000占比':>11}")
    out = {}
    for lo, hi in BANDS:
        sel = [t for t in done if lo <= t["m_k"] <= hi]
        if len(sel) < 40:
            continue
        sel.sort(key=lambda t: t["m_er"])
        q = len(sel) // 4
        parts = [sel[:q], sel[q:2 * q], sel[2 * q:3 * q], sel[3 * q:]]
        names = ["外连 Q1(最低)", "Q2", "Q3", "Q4(最高)"]
        for nm, part in zip(names, parts):
            if not part:
                continue
            ls = sorted(t["life"] for t in part)
            longr = sum(1 for t in part if t["life"] > 2000) / len(part)
            er = sum(t["m_er"] for t in part) / len(part)
            print(f"  {f'{lo}-{hi}':<9}{nm + f'({er:.2f})':<12}{len(part):>7}"
                  f"{ls[len(ls)//2]:>10}{100*longr:>10.0f}%")
            out[f"{lo}-{hi}|{nm}"] = {"n": len(part), "life": ls[len(ls) // 2],
                                      "er": er, "long": longr}
        print()

    # 长存簇的刚性
    bl = blocks(g)
    cv = cut_vertices(g)
    br = set(bridges(g))
    long_sel = [t for t in done if t["life"] > 2000]
    print(f"  长存簇 {len(long_sel)} 条，检查它们此刻的刚性：")
    inblock = hascut = 0
    for t in long_sel:
        v = set(t["v"])
        part = next((b for b in bl if v <= b), None)
        if part:
            inblock += 1
        if v & cv:
            hascut += 1
        extb = 0
        for x in v:
            for y in g.adj[x]:
                if y not in v and (min(x, y), max(x, y)) in br:
                    extb += 1
        print(f"    寿命{t['life']:>5} 顶点{len(v):>3} "
              f"落在块内{'是' if part else '否'} "
              f"含割点{'是' if v & cv else '否'} 对外桥边{extb:>2} "
              f"块尺寸{len(part) if part else 0}")

    print(f"\n  长存簇：{inblock}/{len(long_sel)} 完全落在某个块内，"
          f"{hascut}/{len(long_sel)} 含割点")

    json.dump({"tracks": len(done), "bands": out,
               "long": len(long_sel), "in_block": inblock,
               "with_cut": hascut},
              open("e1f_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n  e1f_report.json 已写")


if __name__ == "__main__":
    main()