import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from observe import bridges, components
from openspum_engine import SPUM
from m4_merge_channel import Merge4, label_map

g = Merge4(n=500, seed=20261208, beta=0.004, mode="closure")
for _ in range(3000):
    g.step()

print("起始 边", len(g.edges()), "分量", len(components(g)))
for i in range(6):
    br = set(bridges(g))
    inner = [(x, y) for x, y in g.edges() if (min(x, y), max(x, y)) not in br]
    lab, k = label_map(g)
    best = g._loose(lab)
    picks = sorted((d, x, L) for L, (d, x) in best.items())
    print(f"step{i} cut={g.stats.get('cut',0)} 桥={len(br)} 非桥边={len(inner)} "
          f"分量={k} 可落岛={len(picks)} 前3={picks[:3]}")
    ok = g.merge_step()
    print("   结果", ok, "fail", g.stats.get("fail", 0),
          "分量", len(components(g)), "边", len(g.edges()))