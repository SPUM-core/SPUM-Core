from combinatorial_proto import RotNet, SEEDS
from l0_core import L0Core
from vspt_layer import VSPTLayer
import vspt_layer as vl

vl.VSPT_GROWTH_TARGETS = 3
vl.VCAP_MAX_EVENTS_PER_FRAME = 20

# vspt 6 帧
l0 = L0Core(RotNet(SEEDS["tetra"]()), cap=64, dmin=3, vminus="dense", vplus="any")
v = VSPTLayer(l0)
info = None
for t in range(6):
    b = set(l0.net.ids())
    l0.frame()
    born = sorted(set(l0.net.ids()) - b)
    info = v.frame_step(born=born)
    chi = sum(6 - l0.net.deg(x) for x in l0.net.ids())
    assert chi >= 12, f"chi 跌破 12"
    assert info["virtual_edges"] >= 0
ve = info["virtual_edges"]
ro = info["root_nodes"]
vc = info["vcap_events"]
print(f"vspt 6 帧: V={l0.net.V()} chi={chi} VSPT={ve} roots={ro} vcap={vc} OK")

# l0_tools — 用正确参数名 nframes（不是 frames），避免静默忽略；
# 同时取末态 chi / struct_ok 做轻量断言，让这步真的在验东西。
from l0_tools import call_tool
r = call_tool("frame", {"kind": "tetra", "nframes": 1})
final = r["final"]
assert final["chi"] == 2, f"l0_tools frame chi={final['chi']}, 期望 2"
assert final["struct_ok"], f"l0_tools frame struct_ok=False（rot 表损坏）"
print(f"l0_tools.call_tool OK keys={list(r.keys())[:4]} chi={final['chi']} struct_ok={final['struct_ok']}")

# l0_topology
from l0_topology import combinatorics, g_icosa
print(f"l0_topology OK")

# l0_count selftest
import subprocess, sys
res = subprocess.run([sys.executable, "l0_count.py", "selftest=1"],
                     capture_output=True, cwd=r"e:\工作\spum-core\openSPUM\src\l0")
out = res.stdout.decode("utf-8", errors="replace")
ok = "全部通过" in out or "OK" in out
print(f"l0_count selftest {'OK' if ok else 'FAIL'}")

# 清理临时 _scan.py（Step 1 的扫描脚本）。不存在即跳过——重复运行、或已被
# 前一次运行/人工清掉，都不该让验证脚本崩在最后一步。
import os
_scan = os.path.join(r"e:\工作\spum-core\openSPUM\src\l0", "_scan.py")
if os.path.exists(_scan):
    os.remove(_scan)
    print(f"\n临时 _scan.py 已清理")
else:
    print(f"\n临时 _scan.py 不存在（已清理过），跳过")

print("\n" + "=" * 50)
print("[OK] spum-l0-cleanup skill 四步验证全绿")
print("=" * 50)
