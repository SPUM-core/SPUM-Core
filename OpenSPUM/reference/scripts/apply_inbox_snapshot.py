# -*- coding: utf-8 -*-
"""apply_inbox_snapshot.py — 把母体经 bridge 下传的记忆器官快照落为本仓消费副本。

依据：`任务单-母体分离协调-OpenSPUM配合.md` §S2。

纪律：
  1. 只消费不生产权威 —— 落盘目标是本仓 `core/network/protocol/merged/current.snap`，
     作为**消费副本**；权威在母体 `network/edges.txt`。
  2. 不手改 .snap —— 本脚本只做整份替换，不逐行改写；轨迹回写一律经协议层 API。
  3. sha256 与边车不一致 → 拒绝；边数少于母体下传值 → 拒绝。

用法：
  python scripts/apply_inbox_snapshot.py --dry-run                  # 只校验、不落盘
  python scripts/apply_inbox_snapshot.py --payload <inbox>/x.snap
  python scripts/apply_inbox_snapshot.py --expect-edges 254         # 母体下传边数下限
"""

from __future__ import annotations
import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INBOX = REPO / "bridge" / "exchange" / "inbox"
TARGET = REPO / "core" / "network" / "protocol" / "merged" / "current.snap"


def sha256_of(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def count_edges(p: Path) -> tuple[int, int | None]:
    """返回 (非注释非空行数, 头部声明的边数或 None)。"""
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.split("\n")
    body = [l for l in lines if l.strip() and not l.lstrip().startswith("#")]
    m = re.search(r"(\d+)\s*(?:条)?\s*边", text[:2000])
    return len(body), (int(m.group(1)) if m else None)


def find_payload(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        return p if p.is_absolute() else REPO / p
    cands = sorted(INBOX.glob("*.snap")) if INBOX.is_dir() else []
    if len(cands) == 1:
        return cands[0]
    if not cands:
        sys.exit("[apply] inbox 无 *.snap：母体尚未投递（任务单 §S2 待接收）")
    sys.exit("[apply] inbox 有多个 *.snap，请用 --payload 指定：%s"
             % ", ".join(c.name for c in cands))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--payload", default=None, help="inbox 下传快照路径（缺省自动取唯一 *.snap）")
    ap.add_argument("--expect-edges", type=int, default=None, help="母体下传边数下限")
    ap.add_argument("--dry-run", action="store_true", help="只校验，不落盘")
    args = ap.parse_args()

    payload = find_payload(args.payload)
    if not payload.is_file():
        sys.exit("[apply] 载荷不存在：%s" % payload)

    sidecar = payload.parent / (payload.name + ".manifest.json")
    if not sidecar.is_file():
        sys.exit("[apply] 缺边车：%s（契约要求 payload + 同名 .manifest.json）" % sidecar)
    meta = json.loads(sidecar.read_text(encoding="utf-8"))
    for k in ("artifact", "producer", "generated_at", "sha256"):
        if k not in meta:
            sys.exit("[apply] 边车缺字段 %s：%s" % (k, sidecar.name))

    digest = sha256_of(payload)
    if digest != meta["sha256"]:
        sys.exit("[apply] sha256 不一致，拒绝落盘\n  载荷 %s\n  边车 %s"
                 % (digest, meta["sha256"]))

    n_edges, declared = count_edges(payload)
    if args.expect_edges is not None and n_edges < args.expect_edges:
        sys.exit("[apply] 边数回退，拒绝落盘：实测 %d < 母体下传 %d"
                 % (n_edges, args.expect_edges))

    print("[apply] 载荷   : %s" % payload)
    print("[apply] producer: %s  generated_at: %s" % (meta.get("producer"), meta.get("generated_at")))
    print("[apply] sha256 : %s  (一致)" % digest)
    print("[apply] 边数   : 实测 %d%s" % (n_edges, "" if declared is None else "，头部声明 %d" % declared))

    if args.dry_run:
        print("[apply] dry-run：未落盘")
        return 0

    if not TARGET.exists():
        sys.exit("[apply] 目标不存在，拒绝覆盖：%s" % TARGET)
    backup = TARGET.with_suffix(".snap.bak-%s" % datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"))
    shutil.copy2(TARGET, backup)
    shutil.copy2(payload, TARGET)
    if sha256_of(TARGET) != digest:
        shutil.copy2(backup, TARGET)
        sys.exit("[apply] 落盘后回读不一致，已回滚")
    print("[apply] 已落为消费副本：%s" % TARGET.relative_to(REPO).as_posix())
    print("[apply] 原副本备份    ：%s" % backup.relative_to(REPO).as_posix())
    print("[apply] 纪律提醒：副本只消费不生产权威；novel 边不自动升 canonical。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
