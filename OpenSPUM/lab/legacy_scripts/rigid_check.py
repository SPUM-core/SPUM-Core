# -*- coding: utf-8 -*-
"""
rigid_check.py —— 为什么走不动？直接数"还能被裂开的块"剩几个

猜测：守恒的裂解总在"最松处"下刀，最松处被剪光之后，
剩下的块全是 2-连通刚体，没有桥，于是再也裂不开，动力学自己停摆。
同时那些没被剪的块一直在吞并，于是出现一个巨块 + 一堆刚体碎片。

这个猜测要么被数出来，要么被推翻。
"""
import json
from collections import Counter, defaultdict
from openspum_engine import SPUM
from fuse2_run import live_blocks, bridges_all, seams, step

N = 500
SEED = 20261208
BURN = 3000


def run(steps=6000, tag=""):
    e = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
    for _ in range(BURN):
        e.step()

    E0, B0 = len(e.edges()), len(live_blocks(e))
    print(f"\n  {tag}  初始 边 {E0} 块 {B0}")
    print("     步     块数  有桥的块  刚体块  桥数  max  p50  空步率")
    ok = 0
    window = 500
    for f in range(1, steps + 1):
        if step(e):
            ok += 1
        if f % window == 0:
            bl = live_blocks(e)
            br = bridges_all(e)
            has = set()
            for x, y in br:
                for g in bl:
                    if x in g:
                        has.add(id(g))
                        break
            sz = sorted(len(g) for g in bl)
            print(f"     {f:>5}  {len(bl):>5}  {len(has):>8}  "
                  f"{len(bl) - len(has):>6}  {len(br):>5}  {sz[-1]:>3}"
                  f"  {sz[len(sz) // 2]:>3}   {100 * (1 - ok / window):>4.0f}%")
            ok = 0
    print(f"     末：边 {len(e.edges())} 块 {len(live_blocks(e))}"
          f" 接缝 {seams(e)}（初始 {E0}/{B0}）")


if __name__ == "__main__":
    print("=" * 92)
    print("刚体化过程（只挑有桥的块，裂在最松处）")
    print("=" * 92)
    run(6000, "裂在最松处")