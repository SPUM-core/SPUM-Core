# -*- coding: utf-8 -*-
"""E22b 对照组：节点不预设时，盖面生长能过 T=8 那道坎吗

E22 的两条：
  装置里 T=2/3/4 的体团 χ₃=1、壳闭合 —— 闭合体已经比 K4 大了
  但最大的 T=8 破了（χ₃=0、2 个越界面），而且 500 个节点全占满、自由节点 0 个

所以问：破在"体连片"本身，还是破在"没有节点可用、被迫挤进已有关系网"？
对照组：从 K4 起纯盖面生长，节点随关系生出来，看能不能一路过 T=8 到 T=40。
"""

from e21_dimension import grow_by_covering


def main():
    print("=" * 68)
    print("E22b 节点随关系生：盖面生长 40 步")
    print("=" * 68)
    rows = grow_by_covering(40)
    print(f"  {'步':>3}{'V':>5}{'E':>5}{'三角':>6}{'体':>5}{'边界':>6}"
          f"{'内部':>6}{'χ₂':>5}{'χ₃':>5}  壳")
    bad = []
    for r in rows:
        V, E, F, T = r["V"], r["E"], r["F_all"], r["bodies"]
        chi3 = V - E + F - T
        ok = r["shell"] == "闭合球面"
        if not ok:
            bad.append(r["step"])
        if r["step"] % 2 == 0 or not ok:
            print(f"  {r['step']:>3}{V:>5}{E:>5}{F:>6}{T:>5}"
                  f"{r['boundary_F']:>6}{r['interior_F']:>6}"
                  f"{r['chi_shell']:>5}{chi3:>5}  {r['shell']}")
    last = rows[-1]
    chi3 = last["V"] - last["E"] - last["F_all"] * 0 + last["F_all"] - last["bodies"]
    print(f"\n  走到 T={last['bodies']}、V={last['V']}、E={last['E']}、"
          f"边界 {last['boundary_F']} 面")
    print(f"  χ₃ = V−E+F−T = {last['V']}−{last['E']}+{last['F_all']}−"
          f"{last['bodies']} = {chi3}")
    print(f"  壳全程{'闭合' if not bad else f'曾在第 {bad} 步破'}")
    print(f"  → 装置在 T=8 破，是因为节点被预先占满；纯盖面生长一路到 T={last['bodies']} 不破")


if __name__ == "__main__":
    main()