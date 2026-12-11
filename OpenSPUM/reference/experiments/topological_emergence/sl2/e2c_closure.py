import json

from observe import bridges, components
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from openspum_engine import SPUM

N, SEED = 500, 20261208
g = SPUM(n=N, seed=SEED, beta=0.004, mode="closure")
for _ in range(7000):
    g.step()

comps = [c for c in components(g) if len(c) > 2]
br = bridges(g)
rows = []
for c in comps:
    eb = [(x, y) for x, y in br if x in c]
    leaf = sum(1 for x in c if len(g.adj[x]) == 1)
    rows.append((len(c), len(eb), leaf))
rows.sort(reverse=True)

print("最大的十五个岛：")
print("  V   内部桥  度为1的节点")
for V, eb, leaf in rows[:15]:
    print("  %3d   %3d        %2d" % (V, eb, leaf))

nobr = sum(1 for _, eb, _ in rows if eb == 0)
noleaf = sum(1 for _, _, leaf in rows if leaf == 0)
print("\n岛数 %d；无内部桥 %d；无悬挂端 %d" % (len(rows), nobr, noleaf))
json.dump([[V, eb, leaf] for V, eb, leaf in rows],
          open("e2c_closure.json", "w", encoding="utf-8"))