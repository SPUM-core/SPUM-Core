# -*- coding: utf-8 -*-
"""修复：被移动文件的**出向**链接（深度 +1）。

与 _migrate_layers.py 的分工：
    _migrate_layers.py  只重写"**指向**被移动文件"的链接（入向）
    本脚本              重写"被移动文件**自身发出**"的链接（出向）

算法（基于**存在性**，只修真正断掉的链接，天然幂等）：
    对 `元素化学/L<k>-*/` 下每个 .md 文件 F：
        new_dir = F 的现目录；old_dir = 去掉层目录后的原目录
        对每条相对链接 L：
            R_new = normpath(join(new_dir, L))
            若 exists(R_new)            → 已正确，跳过
            否则：
                R_old = normpath(join(old_dir, L))
                R_tgt = forward(R_old)          # 旧路径 → 新路径
                若 exists(R_tgt) → L := relpath(R_tgt, new_dir)
                否则            → 保留（迁移前就断的历史链，不碰）

用法：python _repair_links.py            # DRY-RUN
      python _repair_links.py --apply    # 写入
"""
import os
import posixpath
import re
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
MOD = "元素化学"
LAYER_PREFIXES = ("L0-关系本体/", "L1-闭锁账本/", "L2-度量/", "L3-动力学/", "L4-工程/")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")

# --- 迁移表（与 _migrate_layers.py 一致）---
DIR_MOVES = {
    f"{MOD}/p0_gate": f"{MOD}/L1-闭锁账本/p0_gate",
}
FILE_MOVES = {
    f"{MOD}/证明.md": f"{MOD}/L0-关系本体/证明.md",
    f"{MOD}/SPUM-VSPT.md": f"{MOD}/L0-关系本体/SPUM-VSPT.md",
    f"{MOD}/核素闭锁账本.md": f"{MOD}/L1-闭锁账本/核素闭锁账本.md",
    f"{MOD}/碳元素与碳12结合能推演.md": f"{MOD}/L1-闭锁账本/碳元素与碳12结合能推演.md",
    f"{MOD}/帧迭代-VSPT第三律修订.md": f"{MOD}/L3-动力学/帧迭代-VSPT第三律修订.md",
    f"{MOD}/帧迭代-自抑制几何基础.md": f"{MOD}/L3-动力学/帧迭代-自抑制几何基础.md",
    f"{MOD}/元素耦合参数推导：壳层透射p与温度偏差δ.md": f"{MOD}/L3-动力学/元素耦合参数推导：壳层透射p与温度偏差δ.md",
    f"{MOD}/水的三相态几何推演.md": f"{MOD}/L3-动力学/水的三相态几何推演.md",
    f"{MOD}/力学参数推导.md": f"{MOD}/L4-工程/力学参数推导.md",
    f"{MOD}/openspum_vspt运行报告_v1.md": f"{MOD}/L4-工程/openspum_vspt运行报告_v1.md",
}


def forward(rel):
    """旧相对路径 → 新相对路径（未移动则原样返回）。"""
    rel = rel.replace("\\", "/")
    if rel in FILE_MOVES:
        return FILE_MOVES[rel]
    for old_d, new_d in DIR_MOVES.items():
        if rel == old_d or rel.startswith(old_d + "/"):
            return new_d + rel[len(old_d):]
    return rel


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "utf-8", "utf-16", "gbk"):
        try:
            return raw.decode(enc), enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    return None, None


def is_external(t):
    return t.startswith(("http://", "https://", "mailto:", "ftp://", "/", "#", "file:", "<"))


def old_dir_of(new_rel):
    """元素化学/L1-闭锁账本/p0_gate/x.md -> 元素化学/p0_gate"""
    parts = new_rel.split("/")
    rest = "/".join(parts[2:])
    return posixpath.join(MOD, posixpath.dirname(rest))


def exists(rel_posix):
    return os.path.exists(os.path.join(REPO, rel_posix.replace("/", os.sep)))


def fix(path, new_rel, dry):
    text, enc = read_text(path)
    if text is None:
        return []
    new_dir = posixpath.dirname(new_rel)
    old_dir = old_dir_of(new_rel)
    hits = []

    def repl(mo):
        raw = mo.group(1)
        if "#" in raw:
            i = raw.index("#")
            body, anchor = raw[:i], raw[i:]
        else:
            body, anchor = raw, ""
        if not body or is_external(body):
            return mo.group(0)

        r_new = posixpath.normpath(posixpath.join(new_dir, body))
        if exists(r_new):                       # 已正确
            return mo.group(0)

        r_old = posixpath.normpath(posixpath.join(old_dir, body))
        for cand in (forward(r_old), r_old):
            if exists(cand):
                new_link = posixpath.relpath(cand, new_dir)
                if new_link != body:
                    hits.append((raw, new_link + anchor))
                    return "](" + new_link + anchor + ")"
                return mo.group(0)
        return mo.group(0)                      # 历史断链，不碰

    new_text = MD_LINK.sub(repl, text)
    if hits and not dry:
        with open(path, "w", encoding=enc, newline="") as f:
            f.write(new_text)
    return hits


def main():
    dry = "--apply" not in sys.argv
    print("模式:", "DRY-RUN" if dry else "APPLY")
    total = 0
    for root, dirs, files in os.walk(os.path.join(REPO, MOD)):
        rel_dir = os.path.relpath(root, REPO).replace(os.sep, "/")
        tail = rel_dir[len(MOD) + 1:] if rel_dir != MOD else ""
        if not any(tail == p.rstrip("/") or tail.startswith(p) for p in LAYER_PREFIXES):
            continue
        for fn in files:
            if not fn.endswith(".md"):
                continue
            new_rel = posixpath.join(rel_dir, fn)
            hits = fix(os.path.join(root, fn), new_rel, dry)
            if hits:
                total += len(hits)
                print(f"  {new_rel}  ({len(hits)} 处)")
                for a, b in hits:
                    print(f"      {a}  ->  {b}")
    print(f"\n修复链接合计: {total}")


if __name__ == "__main__":
    main()
