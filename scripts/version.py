#!/usr/bin/env python3
"""SPUM 版本号生成器 — 唯一真源：bridge/manifest.json.self.version

用法：
    python scripts/version.py              # 输出完整版本字符串
    python scripts/version.py --semver     # 只输出 semver（如 "4.1.0"）
    python scripts/version.py --git        # 只输出 git 短哈希（如 "05777ac"）
    python scripts/version.py --full       # 输出 JSON 结构化版本
    python scripts/version.py --md-header  # 输出母体 .md 文件头部格式
    python scripts/version.py --repo-json  # 更新 repo.json 的 version 字段（自动同步）

纪律：
    - **唯一真源**是 bridge/manifest.json.self.version.semver
    - 母体 .md 文件头部的 > **版本**：vX.Y.Z 字样 = 引用本值，不再手写
    - repo.json 的 "version" 字段由 --repo-json 命令自动同步
    - 每次 git commit 后，建议跑一次 `python scripts/version.py --repo-json`
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "bridge" / "manifest.json"
REPO_JSON = REPO_ROOT / "repo.json"


def load_manifest() -> dict:
    """读取真源 manifest.json"""
    with open(MANIFEST, encoding="utf-8") as f:
        return json.load(f)


def get_git_hash(short: bool = True) -> str:
    """取当前 git HEAD 的短/完整哈希"""
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=str(REPO_ROOT),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if short:
            return out[:7]
        return out
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def get_git_branch() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(REPO_ROOT),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def get_git_commit_count() -> int:
    try:
        return int(
            subprocess.check_output(
                ["git", "rev-list", "--count", "HEAD"],
                cwd=str(REPO_ROOT),
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return -1


def get_semver() -> str:
    manifest = load_manifest()
    return manifest["self"]["version"]["semver"]


def get_full_dict() -> dict:
    manifest = load_manifest()
    v = manifest["self"]["version"]
    return {
        "semver": v["semver"],
        "generated_at": v["generated_at"],
        "git_hash": get_git_hash(False),
        "git_hash_short": get_git_hash(True),
        "git_branch": get_git_branch(),
        "git_commit_count": get_git_commit_count(),
        "source": str(MANIFEST.relative_to(REPO_ROOT)).replace("\\", "/"),
    }


def format_md_header() -> str:
    """母体 .md 文件头部引用格式，自动生成"""
    d = get_full_dict()
    return f"> **版本**：v{d['semver']}（{d['generated_at']} · {d['git_hash_short']}）"


def format_default() -> str:
    d = get_full_dict()
    return f"v{d['semver']} ({d['generated_at']}, git {d['git_hash_short']}, {d['git_branch']})"


def sync_repo_json() -> bool:
    """从 manifest.json 同步 semver 到 repo.json，原地写回"""
    semver = get_semver()
    try:
        with open(REPO_JSON, encoding="utf-8-sig") as f:
            repo = json.load(f)
        old = repo.get("version")
        repo["version"] = semver
        with open(REPO_JSON, "w", encoding="utf-8") as f:
            json.dump(repo, f, ensure_ascii=False, indent=2)
            f.write("\n")
        if old != semver:
            print(f"repo.json version: {old} → {semver}  ✓ 已同步")
        else:
            print(f"repo.json version: {semver} 已是最新，无需同步")
        return True
    except Exception as e:
        print(f"ERROR: 无法同步 repo.json — {e}", file=sys.stderr)
        return False


def bump(patch: bool = False, minor: bool = False, major: bool = False) -> bool:
    """版本号 +1，写回 manifest.json.self.version.semver"""
    manifest = load_manifest()
    current = manifest["self"]["version"]["semver"]
    parts = [int(p) for p in current.split(".")]
    if major:
        parts[0] += 1; parts[1] = 0; parts[2] = 0
    elif minor:
        parts[1] += 1; parts[2] = 0
    else:
        parts[2] += 1
    new = ".".join(str(p) for p in parts)
    manifest["self"]["version"]["semver"] = new

    from datetime import date
    manifest["self"]["version"]["generated_at"] = date.today().isoformat()

    try:
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"版本号 {current} → {new}，已写回 manifest.json")
        print(f"下一步：git add bridge/manifest.json && git commit")
        return True
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return False


def main():
    args = set(sys.argv[1:])

    if "--bump-major" in args:
        return 0 if bump(major=True) else 1
    if "--bump-minor" in args:
        return 0 if bump(minor=True) else 1
    if "--bump-patch" in args or "--bump" in args:
        return 0 if bump(patch=True) else 1

    if "--repo-json" in args:
        return 0 if sync_repo_json() else 1

    if "--semver" in args:
        print(get_semver())
    elif "--git" in args:
        print(get_git_hash(True))
    elif "--full" in args:
        print(json.dumps(get_full_dict(), ensure_ascii=False, indent=2))
    elif "--md-header" in args:
        print(format_md_header())
    elif "--sync" in args:
        return 0 if sync_repo_json() else 1
    else:
        print(format_default())
    return 0


if __name__ == "__main__":
    sys.exit(main())
