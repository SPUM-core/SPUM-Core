# -*- coding: utf-8 -*-
"""全仓 Markdown 相对链接检查器（一次性）。用法：python _check_links.py [根目录]"""
import os
import posixpath
import re
import sys

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "_archive_v1"}


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8", "utf-16", "gbk"):
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return None


def is_external(t):
    return t.startswith(("http://", "https://", "mailto:", "ftp://", "/", "#"))


def main():
    broken = []
    checked = 0
    total = 0
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if not fn.endswith(".md"):
                continue
            abs_p = os.path.join(root, fn)
            rel = os.path.relpath(abs_p, REPO).replace(os.sep, "/")
            text = read_text(abs_p)
            if text is None:
                continue
            d = posixpath.dirname(rel)
            for mo in MD_LINK.finditer(text):
                raw = mo.group(1)
                body = raw.split("#", 1)[0]
                if not body or is_external(body):
                    continue
                total += 1
                target = posixpath.normpath(posixpath.join(d, body))
                abs_t = os.path.join(REPO, target.replace("/", os.sep))
                checked += 1
                if not os.path.exists(abs_t):
                    line = text[: mo.start()].count("\n") + 1
                    broken.append((rel, line, raw, target))

    print("扫描 .md 相对链接: %d，已检查: %d，断链: %d" % (total, checked, len(broken)))
    print("=" * 78)
    for rel, line, raw, target in broken:
        print("%s:%d" % (rel, line))
        print("    链接 %r" % raw)
        print("  → 解析到 %s  （不存在）" % target)


if __name__ == "__main__":
    main()
