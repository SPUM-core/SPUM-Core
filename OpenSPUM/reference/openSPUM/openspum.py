#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
openspum.py — OpenSPUM 统一工程入口（一个命令跑通全仓验证）

设计纪律：
  1. 不重复实现任何验证逻辑——只封装既有脚本，保持单一事实源。
  2. 纯标准库，零新依赖；子进程隔离，单个失败不影响其余。
  3. 退出码聚合：任一必跑项失败 → 非零退出；交互模块默认跳过。
  4. 报告可机读（--json），供 CI 消费。

用法（OpenSPUM 仓库根目录下执行）：
  python openSPUM/openspum.py list
  python openSPUM/openspum.py selftest             # 全量（跳过交互）
  python openSPUM/openspum.py selftest l1          # 单层
  python openSPUM/openspum.py selftest l1_kissing  # 单模块
  python openSPUM/openspum.py verify               # 四项核心不变量
  python openSPUM/openspum.py unit                 # engine 单元测试套件
  python openSPUM/openspum.py readout              # icosa12 三层读数
  python openSPUM/openspum.py readout cubic14 54   # 反向控制
  python openSPUM/openspum.py photon               # 大开口自持位移（定理5.1）
  python openSPUM/openspum.py photon closed        # 反向控制：闭合零位移
  python openSPUM/openspum.py all                  # 一键全量
  python openSPUM/openspum.py --json all           # 机器可读报告
  python openSPUM/openspum.py predictions          # P0–P8 预言三态结论
  python openSPUM/openspum.py experiments --check  # 四域 report.json 结构门禁
  python openSPUM/openspum.py bridge --verify      # bridge 边车 sha256 校验
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

try:
    from lab_gates import PREDICTIONS, cmd_predictions, cmd_experiments, cmd_bridge
except ImportError:  # 以文件路径直接执行时补齐脚本目录
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from lab_gates import PREDICTIONS, cmd_predictions, cmd_experiments, cmd_bridge

# ---------------------------------------------------------------- 路径与清单

ROOT = Path(__file__).resolve().parents[1]         # OpenSPUM repo root（分离后自洽）
SRC = ROOT / "openSPUM" / "src"
CORE_SRC = ROOT / "core" / "src"
CORE = ROOT / "core"
TOOLS = ROOT / "tools"

# 各层 selftest 模块（不在清单内的模块 = 没有独立 selftest 入口）
SELFTESTS = {
    "l0": [
        "l0/combinatorial_proto.py",
        "l0/l0_core.py",
        "l0/l0_count.py",
        "l0/l0_discrete_reasoning.py",
        "l0/l0_gpu.py",
        "l0/l0_handshake.py",
        "l0/l0_locality.py",
        "l0/l0_math_t12.py",
        "l0/l0_nt1_prime.py",
        "l0/l0_nt2_diophantine.py",
        "l0/l0_project.py",
        "l0/l0_t12_lock.py",
        "l0/l0_topology.py",
    ],
    "l1": [
        "l1/l1_kissing.py",
        "l1/l1_photon.py",
        "l1/l1_projection.py",
        "l1/l1_topology_layout.py",
        "l1/l1_topology_panel.py",
        "l1/l1_viz.py",
    ],
    "l2": ["l2/l2_projection.py"],
    "l3": ["l3/l3_projection.py"],
    "l4": ["l4/l4_arbitration.py", "l4/l4_evolution.py"],
    "core": ["mcp_server.py"],
}
# 交互式播放器：需等待回车，默认跳过，仅 --include-interactive 纳入
INTERACTIVE = ["l1/l1_frame_player.py"]
# 分离后 OpenSPUM 不再硬引用 spum-core 的 SPUM_系统总纲.md
# 可以指向本地 docs/ 下的理论文档，或 spum-core 的公理文件（绝对路径）


def base_env():
    """构造子进程环境：注入 PYTHONPATH + 强制 UTF-8 管道。

    编码纪律：Windows 默认 locale 为 cp936，子进程的 stdout 管道按 locale 编码，
    而 run() 以 utf-8 解码 → 中文变 U+FFFD，再往 GBK 控制台打印即崩。
    统一在环境层锁定 UTF-8，使解码端与编码端口径一致（单一事实源）。
    """
    env = os.environ.copy()
    parts = [str(SRC), str(CORE_SRC), str(CORE)]
    old = env.get("PYTHONPATH")
    if old:
        parts.append(old)
    env["PYTHONPATH"] = os.pathsep.join(parts)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def run(cmd, cwd, timeout, label):
    """跑一个子进程，返回结构化结果（永不抛异常）。"""
    started = time.time()
    try:
        p = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=base_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,  # 任何子进程都不得等待交互输入
            timeout=timeout,
        )
        out = (p.stdout or "") + (p.stderr or "")
        rc = p.returncode
    except subprocess.TimeoutExpired as e:
        out = ((e.stdout or "") + (e.stderr or "")) if isinstance(e.stdout, str) else ""
        out += f"\n[openspum] 超时 {timeout}s"
        rc = 124
    except Exception as e:  # noqa: BLE001 - 统一入口需吞掉任何子进程异常
        out = f"[openspum] 启动失败: {e}"
        rc = 125
    return {
        "name": label,
        "ok": rc == 0,
        "exit": rc,
        "seconds": round(time.time() - started, 2),
        "tail": out.strip().splitlines()[-8:],
        "stdout": out,
    }


# ---------------------------------------------------------------- 各项验证

def cmd_selftest(target, include_interactive, timeout):
    modules = []
    if target in (None, "all"):
        for group in ("l0", "l1", "l2", "l3", "l4", "core"):
            modules.extend(SELFTESTS[group])
    elif target in SELFTESTS:
        modules.extend(SELFTESTS[target])
    else:
        # 允许按模块名或相对路径单独指定
        for group, mods in SELFTESTS.items():
            for m in mods:
                if m == target or Path(m).stem == target or m.endswith(target):
                    modules.append(m)
        if not modules:
            return None, [f"[openspum] 未知 selftest 目标: {target}"]

    results = []
    for m in modules:
        r = run([sys.executable, m, "selftest=1"], SRC, timeout, f"selftest:{m}")
        results.append(r)
    if include_interactive:
        for m in INTERACTIVE:
            results.append(
                run([sys.executable, m, "selftest=1"], SRC, timeout, f"selftest:{m}")
            )
    return results, []


def cmd_verify(timeout):
    r = run(
        [sys.executable, str(TOOLS / "repro_core_invariants.py")],
        ROOT,
        timeout,
        "verify:四不变量",
    )
    # 脚本自身退出码即裁决（0=4/4 通过）
    return [r], []


def cmd_unit(timeout):
    r"""引擎单元测试套件。

    ⚠ 2026-12-10 修正：`discover -s tests` 在 Python 3.13 下报
    "Start directory is not importable: 'tests'"——3.13 的 discover
    对顶层目录推断更严，必须用 `-t .` 显式指定（tests/ 有 __init__.py，
    但未指定 top_level 时 3.13 仍拒绝从该目录起步）。
    补 `-t .` 后 213 项全绿。
    """
    r = run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
        ROOT,
        timeout,
        "unit:engine-tests",
    )
    return [r], []




def cmd_readout(config, angle, timeout):
    cmd = [sys.executable, "l1/l1_kissing.py", f"config={config}"]
    if angle is not None:
        cmd.append(f"angle={angle}")
    r = run(cmd, SRC, timeout, f"readout:{config}")
    return [r], []


def cmd_photon(config, timeout):
    """自持移动光子结构读数（定理5.1 前吞后排，只读、不写引擎状态）。"""
    if config not in ("large", "small", "closed"):
        return None, [f"[openspum] 未知 photon 构型: {config}（可选 large/small/closed）"]
    r = run([sys.executable, "l1/l1_photon.py", f"config={config}"],
            SRC, timeout, f"photon:{config}")
    return [r], []


def cmd_arbitrate(timeout):
    """膨胀机制 A/B 净湮灭对照裁定（只读观察，不改引擎状态）。"""
    r = run([sys.executable, "l4/l4_arbitration.py"], SRC, timeout,
            "arbitrate:expansion-A/B")
    return [r], []


# ---------------------------------------------------------------- 报告输出

def emit(results, notes, as_json, title, output=None):
    passed = sum(1 for r in results if r["ok"])
    failed = len(results) - passed
    skipped = len(notes)  # 目标未找到等，不算失败但需显式记录
    report = {
        "title": title,
        "ok": failed == 0,
        "summary": {"total": len(results), "passed": passed, "failed": failed, "skipped": skipped},
        "results": [
            {k: r[k] for k in ("name", "ok", "exit", "seconds", "tail")}
            | ({"verdict": r["verdict"]} if "verdict" in r else {})
            for r in results
        ],
        "notes": notes,
    }
    if as_json:
        # 机器读路径：报告恒定 UTF-8，不依赖 shell 控制台编码。
        # 两条通道：
        #   --output <path> → CLI 自己以二进制写文件（推荐，全平台可靠）
        #   否则           → stdout.buffer 直写字节（Bash/cmd 重定向透传为 UTF-8）
        # 注意 PowerShell 的 `>` 会在宿主层把 stdout 重编码为 UTF-16LE BOM，
        # 该行为 Python 侧无法覆盖——PowerShell 下务必用 --output。
        payload = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if output:
            out_path = Path(output)
            if not out_path.is_absolute():
                out_path = ROOT / out_path
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(payload)
            print(f"[openspum] JSON 报告已写入 {out_path}")
        else:
            sys.stdout.buffer.write(payload)
            sys.stdout.buffer.flush()
    else:
        print(f"===== {title} =====")
        for r in results:
            mark = "OK  " if r["ok"] else "FAIL"
            extra = f"  [{r['verdict']}]" if "verdict" in r else ""
            print(f"  {mark} {r['name']:<40} {r['seconds']:>6.2f}s{extra}")
            if not r["ok"]:
                for line in r["tail"]:
                    print(f"       | {line}")
        for n in notes:
            print(f"  SKIP {n}")
        s = report["summary"]
        print(f"----- {s['passed']}/{s['total']} 通过，{s['failed']} 失败，{s['skipped']} 跳过 -----")
    return report["ok"]


def _common_args(sp):
    """让 --json / --output 也可写在子命令之后（默认值 SUPPRESS，不覆盖顶层取值）。"""
    import argparse as _ap
    sp.add_argument("--json", action="store_true", default=_ap.SUPPRESS,
                    help="输出 JSON 报告（等价于顶层 --json）")
    sp.add_argument("--output", default=_ap.SUPPRESS,
                    help="JSON 报告落盘路径（等价于顶层 --output）")


def build_parser():
    p = argparse.ArgumentParser(
        prog="openspum",
        description="OpenSPUM 统一工程入口：一个命令跑通全仓验证",
    )
    p.add_argument("--json", action="store_true", help="输出机器可读 JSON 报告")
    p.add_argument("--output", help="--json 时将报告写入指定文件（UTF-8，PowerShell 下推荐）")
    p.add_argument("--timeout", type=int, default=180, help="单个子进程超时秒数（默认 180）")
    sub = p.add_subparsers(dest="cmd")

    sp = sub.add_parser("list", help="列出所有注册的验证项")
    sp.add_argument("target", nargs="?")

    sp = sub.add_parser("selftest", help="跑各层 selftest（默认全量，跳过交互模块）")
    sp.add_argument("target", nargs="?", help="all/l0/l1/l2/l3/l4/core 或模块名")
    sp.add_argument("--include-interactive", action="store_true", help="纳入交互式播放器")

    sub.add_parser("verify", help="四项核心不变量复现")

    sub.add_parser("unit", help="engine 单元测试套件")

    sp = sub.add_parser("readout", help="场景读数（l1_kissing 三层）")
    sp.add_argument("config", nargs="?", default="icosa12")
    sp.add_argument("angle", nargs="?", type=int)

    sp = sub.add_parser("photon", help="自持移动光子结构读数（定理5.1）")
    sp.add_argument("config", nargs="?", default="large",
                    help="large/small/closed，默认 large")

    sub.add_parser("arbitrate", help="膨胀机制 A/B 净湮灭对照裁定（只读观察）")

    sp = sub.add_parser("predictions", help="P0–P8 预言验证入口（三态结论）")
    sp.add_argument("pid", nargs="?", help="单条预言标识（P0–P8），省略则全跑")
    _common_args(sp)

    sp = sub.add_parser("experiments", help="实验域门禁：report.json 结构校验与三态汇总")
    sp.add_argument("domain", nargs="?",
                    help="chemistry/cosmology/thermodynamics/wuxing_coupling")
    sp.add_argument("--check", action="store_true",
                    help="结构门禁：四域 report.json 齐备且可解析")
    sp.add_argument("--summary", action="store_true", help="三态读数汇总（信息性）")
    _common_args(sp)

    sp = sub.add_parser("bridge", help="bridge 通道校验")
    sp.add_argument("--verify", action="store_true", help="校验 inbox/outbox 全部边车 sha256")
    _common_args(sp)

    sub.add_parser("all", help="一键：四不变量 + 全量 selftest + 单元测试")
    return p


def main(argv=None):
    # 控制台兜底：GBK 终端遇到 U+FFFD/✓/− 等字符时降级为替代符，而不是抛
    # UnicodeEncodeError 中断整轮验证。旧 Python 无 reconfigure 则跳过（3.7+ 才有）。
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    args = build_parser().parse_args(argv)
    out = getattr(args, "output", None)
    if args.cmd is None or args.cmd == "list":
        target = getattr(args, "target", None)
        if args.cmd == "list" and target and target in SELFTESTS:
            print(f"[{target}]")
            for m in SELFTESTS[target]:
                print(f"  {m}")
        else:
            print("OpenSPUM 验证项：")
            for group, mods in SELFTESTS.items():
                print(f"  {group:<6} {len(mods):>2} 项")
            print(f"  交互   {len(INTERACTIVE):>2} 项（默认跳过，--include-interactive 纳入）")
            print("  ---- P0–P8 预言（可 grep 标识）----")
            for _p in PREDICTIONS:
                print("  %-4s [%-7s] %s" % (_p["id"], _p["status"], _p["claim"]))
            print("命令: selftest | verify | unit | readout | photon | arbitrate | "
                  "predictions | experiments | bridge | all")
        return 0

    if args.cmd == "selftest":
        results, notes = cmd_selftest(args.target, args.include_interactive, args.timeout)
        if results is None:
            print("\n".join(notes))
            return 1
        return 0 if emit(results, notes, args.json, "各层 selftest", out) else 1

    if args.cmd == "verify":
        results, notes = cmd_verify(args.timeout)
        return 0 if emit(results, notes, args.json, "四项核心不变量", out) else 1

    if args.cmd == "unit":
        results, notes = cmd_unit(args.timeout)
        return 0 if emit(results, notes, args.json, "engine 单元测试", out) else 1

    if args.cmd == "readout":
        results, notes = cmd_readout(args.config, args.angle, args.timeout)
        if args.json:
            return 0 if emit(results, notes, True, f"场景读数 {args.config}", out) else 1
        # 人类可读：直接透传算子输出，保留三层读数的完整信息
        for r in results:
            print("\n".join(r["tail"]))
            if not r["ok"]:
                print(f"[openspum] 读数失败，exit={r['exit']}")
                return 1
        return 0

    if args.cmd == "photon":
        results, notes = cmd_photon(args.config, args.timeout)
        if results is None:
            print("\n".join(notes))
            return 1
        if args.json:
            return 0 if emit(results, notes, True, f"光子结构读数 {args.config}", out) else 1
        for r in results:
            print("\n".join(r["tail"]))
            if not r["ok"]:
                print(f"[openspum] 光子结构读数失败，exit={r['exit']}")
                return 1
        return 0

    if args.cmd == "arbitrate":
        results, notes = cmd_arbitrate(args.timeout)
        if args.json:
            return 0 if emit(results, notes, True, "膨胀机制 A/B 裁定", out) else 1
        # 人类可读：透传对照表与三态结论
        for r in results:
            print("\n".join(r["tail"]))
            if not r["ok"]:
                print(f"[openspum] 裁定装置失败，exit={r['exit']}")
                return 1
        return 0

    if args.cmd == "predictions":
        return cmd_predictions(getattr(args, "pid", None), args.json, out)

    if args.cmd == "experiments":
        return cmd_experiments(getattr(args, "domain", None),
                               getattr(args, "check", False),
                               getattr(args, "summary", False), args.json, out)

    if args.cmd == "bridge":
        return cmd_bridge(getattr(args, "verify", False), args.json, out)

    if args.cmd == "all":
        all_results, all_notes = [], []
        for label, fn in (
            ("四不变量", cmd_verify),
            ("单元测试", cmd_unit),
        ):
            rs, ns = fn(args.timeout)
            all_results.extend(rs)
            all_notes.extend(ns)
        rs, ns = cmd_selftest("all", False, args.timeout)
        all_results.extend(rs)
        all_notes.extend(ns)
        return 0 if emit(all_results, all_notes, args.json, "OpenSPUM 一键全量验证", out) else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
