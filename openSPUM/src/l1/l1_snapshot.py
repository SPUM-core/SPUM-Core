# -*- coding: utf-8 -*-
"""l1_snapshot.py — 第一阶段模块②：帧快照渲染器（纯 Python 生成 SVG 静态图）。

方法论基准（OpenSPUM 开发计划书 · 第一阶段「离散快照可视化」）：
  · stop-motion 离散快照：每帧一张静态 SVG，帧编号明示 "Frame #N"，
    帧与帧之间无中间态（禁忌 2）。
  · 坐标由 l1_topology_layout.layout 的拓扑不变量直接计算（禁忌 1）。
  · 不引入任何外部布局/绘图库（stdlib 即可，禁忌 10/11）。
  · 面板读数由 l1_topology_panel.frame_metrics 提供（L3 口径，无几何常数）。

每张 SVG 自包含：标题、边线、节点（id 明示 + 悬停 title 给出 deg / sigma /
betweenness / depth）、左上角拓扑量面板、闭合标签 ⇒ 可独立检查。

用法:
  python l1_snapshot.py seed=icosa nframes=10 cap=8 out=DIR
"""

import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.dirname(_HERE)
for _d in ("l0", "l1"):
    _p = os.path.join(_SRC, _d)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from combinatorial_proto import RotNet, SEEDS  # noqa: E402
from l0_core import L0Core  # noqa: E402
from l1_topology_layout import layout, root_of  # noqa: E402
from l1_topology_panel import frame_metrics, panel_text_lines  # noqa: E402


def _snap(net):
    c = RotNet({v: list(r) for v, r in net.rot.items()})
    c.nid = net.nid
    return c


def _node_fill(deg):
    """节点灰度：deg 低（σ 高）→ 亮，deg 高（σ 低）→ 深。整数映射，确定性。"""
    t = max(0.0, min(1.0, (deg - 2) / 10.0))
    g = int(232 - 130 * t)
    return f"rgb({g},{g},{g})"


def render_frame_svg(net, coords, metrics, frame_no, seed, out_path):
    """把一帧渲染为自包含 SVG 写入 out_path。返回 out_path。"""
    xs = [c["x"] for c in coords.values()] or [0.0]
    ys = [c["y"] for c in coords.values()] or [0.0]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    pad = 56.0
    x0, y0 = minx - pad, miny - pad
    w = max((maxx - minx) + 2 * pad, 220.0)
    h = max((maxy - miny) + 2 * pad, 140.0)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" font-family="Consolas, monospace">',
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#fbfcfe"/>',
    ]
    # 边（确定性：无向边规范化排序）
    edges = sorted({(v, w) if v < w else (w, v)
                    for v in coords for w in net.rot[v] if w in coords})
    for (a, b) in edges:
        ca, cb = coords[a], coords[b]
        lines.append(f'<line x1="{ca["x"]:.1f}" y1="{ca["y"]:.1f}" '
                     f'x2="{cb["x"]:.1f}" y2="{cb["y"]:.1f}" '
                     'stroke="#b9c6d1" stroke-width="1.5"/>')
    # 节点
    for v in sorted(coords):
        c = coords[v]
        fill = _node_fill(c["deg"])
        txt = "#1d2b33" if c["deg"] < 7 else "#ffffff"
        lines.append(
            f'<g><circle cx="{c["x"]:.1f}" cy="{c["y"]:.1f}" r="10" '
            f'fill="{fill}" stroke="#24313b" stroke-width="1"/>'
            f'<title>id={v} deg={c["deg"]} sigma={c["sigma"]:.4f} '
            f'betweenness={c["betweenness"]:.4f} depth={c["depth"]}</title>'
            f'<text x="{c["x"]:.1f}" y="{c["y"] + 3.5:.1f}" font-size="10" '
            f'text-anchor="middle" fill="{txt}">{v}</text></g>')
    # 面板
    px, py = x0 + 12, y0 + 24
    lines.append(f'<text x="{px:.1f}" y="{py:.1f}" font-size="15" font-weight="bold" '
                 f'fill="#1d2b33">Frame #{frame_no} · seed={seed}</text>')
    for i, ln in enumerate(panel_text_lines(metrics), start=1):
        lines.append(f'<text x="{px:.1f}" y="{py + i * 17:.1f}" font-size="12" '
                     f'fill="#33424d">{ln}</text>')
    lines.append("</svg>")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def render_sequence(seed, nframes=100, cap=8, out_dir=None, dmin=3,
                    vminus="dangling", vplus="any", kappa=6, viewer=True,
                    quiet=False):
    """跑 L0 帧序列并逐帧输出可独立检查的 SVG 快照 + manifest.json。

    cap 默认 8：三种子（icosa/tetra/patch）在该容量下 100 帧内饱和稳定
    （实测 V 分别封顶 23/12/85），每帧可独立检查且首段帧间演化可见；
    不设默认 cap=12 是因为开放种子 patch 在 cap=12 下 V 无界增长，
    100 帧不可行（详见 l0_core 模块头「锥化创生与悬挂修剪精确互逆」对照）。

    返回 dict：{seed, nframes, cap, out_dir, manifest, viewer, frames}。
    frames[k] 为第 k 帧的读数（t 从 0 到 nframes，共 nframes+1 张快照）。
    """
    if seed not in SEEDS:
        raise ValueError(f"未知种子 {seed}，可选 {sorted(SEEDS)}")
    if out_dir is None:
        out_dir = os.path.join(_SRC, "..", "docs", "figures", f"phase1_{seed}")
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    core = L0Core(RotNet(SEEDS[seed]()), cap=cap, dmin=dmin,
                  vminus=vminus, vplus=vplus, kappa=kappa)
    prev_root, prev_net = None, None
    frames = []
    for t in range(nframes + 1):
        coords = layout(core.net, root=prev_root)
        prev_root = root_of(core.net)
        m = frame_metrics(prev_net, core.net, kappa=kappa)
        fn = f"frame_{t:03d}.svg"
        render_frame_svg(core.net, coords, m, t, seed,
                         os.path.join(out_dir, fn))
        frames.append({
            "t": t, "file": fn, "V": m["V"], "E": m["E"], "chi": m["chi"],
            "holes": m["holes"], "deficit": m["deficit"],
            "sigma": round(m["sigma"], 6),
            "delta_kappa": round(m["delta_kappa"], 6),
            "dmu": None if m["dmu"] is None else round(m["dmu"], 6),
            "churn": None if m["churn"] is None else round(m["churn"], 6),
            "d_topo": None if m["d_topo"] is None else round(m["d_topo"], 6),
        })
        prev_net = _snap(core.net)
        if not quiet and (t % 25 == 0 or t == nframes):
            print(f"  ... frame {t}/{nframes} V={m['V']} E={m['E']} "
                  f"sigma={m['sigma']:.4f}")
        if t < nframes:
            core.frame()

    manifest = {"seed": seed, "nframes": nframes, "cap": cap, "dmin": dmin,
                "vminus": vminus, "vplus": vplus, "kappa": kappa,
                "frames": frames}
    mpath = os.path.join(out_dir, "manifest.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    vpath = None
    if viewer:
        vpath = build_html_viewer(out_dir, frames, seed)
    return {"seed": seed, "nframes": nframes, "cap": cap, "out_dir": out_dir,
            "manifest": mpath, "viewer": vpath, "frames": frames}


def build_html_viewer(out_dir, frames, seed):
    """生成 viewer.html：上一帧 / 下一帧 / 跳转，img 直接切换，无过渡。

    纯离散切换（禁忌 2）：JS 只替换 img.src 与帧号文本，不用任何连续帧
    接口；页面无 CSS 过渡规则。
    """
    light = [{"f": fr["file"], "t": fr["t"], "V": fr["V"], "E": fr["E"],
              "s": fr["sigma"]} for fr in frames]
    data = json.dumps(light, ensure_ascii=False)
    n = len(frames) - 1
    html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<title>SPUM L1 离散快照 · {seed}</title>
<style>
body{{font-family:Consolas,monospace;background:#f4f6f8;margin:0;padding:16px;color:#1d2b33}}
h3{{margin:0 0 6px 0}} img{{max-width:94vw;border:1px solid #ccd6dd;background:#fff}}
button{{margin:2px;padding:4px 12px}} #info{{margin:6px 0}}
</style></head><body>
<h3>SPUM L1 离散快照 · seed={seed} · {len(frames)} 帧</h3>
<div id="info">Frame #<span id="cur">0</span> / {n}</div>
<div><img id="shot" alt="frame" src=""></div>
<div style="margin-top:8px">
<button onclick="step(-1)">上一帧</button>
<button onclick="step(1)">下一帧</button>
<input id="jump" type="number" min="0" max="{n}" value="0" style="width:70px">
<button onclick="go()">跳转</button>
</div>
<script>
var F = {data};
var i = 0;
function show(k) {{
  i = Math.max(0, Math.min(F.length - 1, k));
  var o = F[i];
  document.getElementById('shot').src = o.f;
  document.getElementById('cur').textContent = o.t;
}}
function step(d) {{ show(i + d); }}
function go() {{ show(parseInt(document.getElementById('jump').value, 10) || 0); }}
show(0);
</script></body></html>
"""
    vpath = os.path.join(out_dir, "viewer.html")
    with open(vpath, "w", encoding="utf-8") as f:
        f.write(html)
    return vpath


def main(argv):
    kv = {}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1)
            kv[k] = v
    seed = kv.get("seed", "icosa")
    nframes = int(kv.get("nframes", "10"))
    cap = int(kv.get("cap", "12"))
    out = kv.get("out")
    res = render_sequence(seed, nframes=nframes, cap=cap, out_dir=out,
                          viewer=kv.get("viewer", "1") == "1")
    print(f"已渲染 {len(res['frames'])} 张快照到 {res['out_dir']}")
    if res["viewer"]:
        print(f"播放器: {res['viewer']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
