# -*- coding: utf-8 -*-
"""G4b 只对二十面体扫参数，找能收敛的配置"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ballgeom import adam, icosa

r, es = icosa()
n = len(r)
print("二十面体 V=%d E=%d" % (n, len(es)))
best = None
for steps in (6000, 20000):
    for lr in (0.005, 0.02, 0.08, 0.25):
        row = []
        for s in range(4):
            res = adam(es, n, r, steps=steps, seed=s, lr=lr)
            row.append((res["max_err"], res["pen"]))
            cur = (res["pen"], res["max_err"])
            if best is None or cur < (best[0], best[1]):
                best = (res["pen"], res["max_err"], steps, lr, s)
        okn = sum(1 for e, p in row if e < 0.05 and p == 0)
        print("  steps=%5d lr=%.3f  成功 %d/4  最好残差 %.3f  最少穿透 %d"
              % (steps, lr, okn, min(e for e, p in row), min(p for e, p in row)))
print("\n最优：穿透 %d 残差 %.4f @ steps=%d lr=%.3f seed=%d" % best)