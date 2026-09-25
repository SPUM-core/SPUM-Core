# -*- coding: utf-8 -*-
"""一次性迁移脚本：元素化学物理分层重构 + 跨目录链接重写。

用法：
    python _migrate_layers.py --dry     # 只报告，不动文件
    python _migrate_layers.py --apply   # 执行

做完即删。
"""
import os
import posixpath
import re
import shutil
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
MOD = "元素化学"

# ---- 1. 映射：旧相对路径 -> 新相对路径（目录条目用于目录级链接） ----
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
    f"{MOD}/元素耦合参数推导：壳层透射p与温度偏差δ.md":
        f"{MOD}/L3-动力学/元素耦合参数推导：壳层透射p与温度偏差δ.md",
    f"{MOD}/水的三相态几何推演.md": f"{MOD}/L3-动力学/水的三相态几何推演.md",
    f"{MOD}/力学参数推导.md": f"{MOD}/L4-工程/力学参数推导.md",
    f"{MOD}/openspum_vspt运行报告_v1.md": f"{MOD}/L4-工程/openspum_vspt运行报告_v1.md",
}

MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
TEXT_EXT = (".md", ".py", ".json", ".txt")


def read_text(path):
    """返回 (text, encoding)；读不出则 (None, None)。"""
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8", "utf-16", "gbk"):
        try:
            return raw.decode(enc), enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    return None, None



def build_map():
    """展开目录，得到 全部 old_rel -> new_rel（含目录）。"""
    m = dict(DIR_MOVES)
    for sub in DIR_MOVES:
        old_dir_abs = os.path.join(REPO, sub.replace("/", os.sep))
        for root, _dirs, files in os.walk(old_dir_abs):
            for fn in files:
                old_abs = os.path.join(root, fn)
                old_rel = os.path.relpath(old_abs, REPO).replace(os.sep, "/")
                tail = old_rel[len(sub):].lstrip("/")
                m[old_rel] = f"{DIR_MOVES[sub]}/{tail}"
    m.update(FILE_MOVES)
    return m


def split_anchor(target):
    if "#" in target:
        i = target.index("#")
        return target[:i], target[i:]
    return target, ""


def is_external(target):
    return (
        target.startswith(("http://", "https://", "mailto:", "ftp://"))
        or target.startswith("/")
        or target.startswith("#")
    )


def rewrite_file(path, old_rel, new_rel, move_map, dry):
    """把 path 内所有能解析到 move_map 的 md 链接重写为从新位置出发的相对路径。"""
    text, enc = read_text(path)
    if text is None:
        return []

    old_dir = posixpath.dirname(old_rel)
    new_dir = posixpath.dirname(new_rel)
    hits = []

    def repl(mo):
        raw = mo.group(1)
        body, anchor = split_anchor(raw)
        if not body or is_external(body):
            return mo.group(0)
        resolved = posixpath.normpath(posixpath.join(old_dir, body))
        new_target = move_map.get(resolved)
        if new_target is None:
            return mo.group(0)
        new_link = posixpath.relpath(new_target, new_dir)
        hits.append((raw, new_link + anchor))
        return "](" + new_link + anchor + ")"

    new_text = MD_LINK.sub(repl, text)

    if hits and not dry:
        with open(path, "w", encoding=enc, newline="") as f:
            f.write(new_text)
    return hits


def rewrite_plain(text, move_map):
    """非链接的纯文本/反引号路径：元素化学/<name> -> 元素化学/<layer>/<name>。"""
    # 长键优先，避免 p0_gate 被文件名规则先吃掉
    for old_rel in sorted(move_map, key=len, reverse=True):
        if not old_rel.startswith(MOD + "/"):
            continue
        new_rel = move_map[old_rel]
        if old_rel == new_rel:
            continue
        text = text.replace("`" + old_rel, "`" + new_rel)
    return text


def main():
    dry = "--apply" not in sys.argv
    move_map = build_map()

    print("=" * 70)
    print("模式:", "DRY-RUN（不动文件）" if dry else "APPLY（执行）")
    print("迁移条目:", len(move_map))
    print("=" * 70)

    if not dry:
        for old_rel, new_rel in sorted(move_map.items()):
            old_abs = os.path.join(REPO, old_rel.replace("/", os.sep))
            new_abs = os.path.join(REPO, new_rel.replace("/", os.sep))
            if os.path.isdir(old_abs):
                os.makedirs(new_abs, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(new_abs), exist_ok=True)
                shutil.move(old_abs, new_abs)
        # 清掉空的 p0_gate 目录
        leftover = os.path.join(REPO, MOD, "p0_gate")
        if os.path.isdir(leftover) and not os.listdir(leftover):
            os.rmdir(leftover)

    # 反向表：新路径 -> 旧路径（含目录派生的全部文件）
    new2old = {}
    for old_rel, new_rel in move_map.items():
        new2old[new_rel] = old_rel
    for sub, newsub in DIR_MOVES.items():
        for old_rel, new_rel in move_map.items():
            if old_rel.startswith(sub + "/"):
                new2old[new_rel] = old_rel

    total_hits = 0
    touched = []
    for root, _dirs, files in os.walk(REPO):
        if os.sep + ".git" in root:
            continue
        for fn in files:
            if not fn.endswith(TEXT_EXT):
                continue
            abs_p = os.path.join(root, fn)
            cur_rel = os.path.relpath(abs_p, REPO).replace(os.sep, "/")
            if cur_rel in move_map:          # DRY：文件仍在旧位置
                old_rel, new_rel = cur_rel, move_map[cur_rel]
            elif cur_rel in new2old:          # APPLY：文件已在目标位置
                old_rel, new_rel = new2old[cur_rel], cur_rel
            else:                             # 未移动
                old_rel = new_rel = cur_rel
            hits = rewrite_file(abs_p, old_rel, new_rel, move_map, dry)
            if hits:
                total_hits += len(hits)
                touched.append((new_rel, hits))

    # 纯文本路径（反引号里的）批量替换
    plain_changed = 0
    for root, _dirs, files in os.walk(REPO):
        if os.sep + ".git" in root:
            continue
        for fn in files:
            if not fn.endswith(TEXT_EXT):
                continue
            abs_p = os.path.join(root, fn)
            before, enc = read_text(abs_p)
            if before is None:
                continue
            after = rewrite_plain(before, move_map)
            if after != before:
                plain_changed += 1
                if not dry:
                    with open(abs_p, "w", encoding=enc, newline="") as f:
                        f.write(after)

    print("\n-- 链接重写 --")
    for rel, hits in touched:
        print(f"  {rel}  ({len(hits)} 处)")
        for a, b in hits:
            print(f"      {a}  ->  {b}")
    print(f"\n链接命中合计: {total_hits}，涉及文件: {len(touched)}")
    print(f"纯文本路径重写文件数: {plain_changed}")
    print("\n完成。" + ("" if not dry else "（DRY-RUN，未改动任何文件）"))


if __name__ == "__main__":
    main()
