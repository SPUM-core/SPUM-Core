#!/usr/bin/env python3
"""GitHub 发布推送脚本 — 从本地母体工作树剥离工作文件后推送到 GitHub

用法：
    python scripts/publish_github.py          # 标准发布
    python scripts/publish_github.py --dry    # 只看过滤清单，不推送

纪律：
    - GitHub 是**发布性质**仓库，工作文件（.trae/ .workbuddy/ 临时草稿）不推
    - 本地 spum-core 是**唯一权威母体**，GitHub 从母体派生，不从它拉
    - 本脚本 **不做翻译**（翻译镜像未建设到那步），只做工作文件剥离
    - 日常推送默认走 Gitee（origin），GitHub 必须显式跑本脚本

工作文件过滤清单（完整目录，相对仓库根）：
    .trae/                AI 规则与工具配置（母体自用，不放发布仓）
    .workbuddy/           会话记忆与草稿（运行时产物）
    bridge/exchange/      交换区 inbox/outbox（运行时）
    scripts/              工具脚本（工作文件）
    .gitignore            仓库维护配置
    .gitattributes        仓库维护配置
    repo.json             本地工具元数据
    bridge/manifest.json  本地工具元数据（peer 配置）
    范式错误自查_*.md      本地工作草稿
    审阅_*.md             本地工作草稿
    审阅裁定_*.md          本地工作草稿
    阻塞项诊断_*.md         本地工作草稿
    定位_*.md             本地工作草稿
    README-σ*.md           本地实验草稿
    README-三维*.md        本地实验草稿
    README-设想*.md        本地实验草稿
    README-轨道*.md        本地实验草稿
    sim/*_backup.py       历史备份代码
    sim/*.pyc              编译产物
    物理学/相对论与宇宙学/sim/l0_closure.py  实验脚本
    sim/sigma_*.py          实验脚本
    sim/orbit3d_*.py        实验脚本（除 l05/solar_l05 主程序外）
    core/network/protocol/  协议层自动产物
    .workbuddy/**           工作记忆

推送方式：
    1. 本地母体先 commit + push 到 Gitee（origin）
    2. 本脚本从 Gitee 镜像仓 clone 到临时目录
    3. 临时目录删除所有工作文件 + 清理 .gitignore
    4. force push 到 GitHub（github remote）
    5. 删除临时目录
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = REPO_ROOT / ".github_publish_tmp"

# ===== 工作文件过滤清单 =====
# 绝对排除（不在 GitHub 发布仓）
EXCLUDE_DIRS = {
    ".trae",
    ".workbuddy",
    "bridge/exchange",
    "scripts",
    "core/network/protocol",
    ".git",
}

# 绝对排除的文件（根目录 + 各层）
EXCLUDE_FILES_GLOB = [
    "范式错误自查_*.md",
    "审阅_*.md",
    "审阅裁定_*.md",
    "阻塞项诊断_*.md",
    "定位_*.md",
    "README-σ*.md",
    "README-三维*.md",
    "README-设想*.md",
    "README-轨道*.md",
    "*_backup.py",
    "sigma_*.py",
    "orbit3d_*.py",
    "l0_closure.py",
    "sigma_gen.py",
    "sigma_verdict.py",
    "src_spum.py",
    ".gitignore",
    ".gitattributes",
    "repo.json",
    "bridge/manifest.json",
    "bridge/protocol.json",
    "bridge/peers.json",
    # 母体公理层文档（SPUM2610/2611 等）**保留**——不过滤
    # SPUM认知投影论.md **保留**——理论文档
]


def list_work_files(dry: bool = False) -> list:
    """列出仓库内将被排除的工作文件"""
    excluded = []

    for p in REPO_ROOT.rglob("*"):
        rel = p.relative_to(REPO_ROOT)
        rel_str = str(rel).replace("\\", "/")

        # 跳过 .git 自身
        if p.is_dir() and p.name == ".git":
            continue

        # 排除目录
        skip = False
        for excl_dir in EXCLUDE_DIRS:
            if rel_str.startswith(excl_dir + "/") or rel_str == excl_dir:
                skip = True
                break
        if skip:
            continue

        # 排除 glob 文件
        import fnmatch
        for pattern in EXCLUDE_FILES_GLOB:
            if fnmatch.fnmatch(rel.name, pattern) or fnmatch.fnmatch(rel_str, pattern):
                excluded.append(rel_str)
                break

    return sorted(excluded)


def main():
    parser = argparse.ArgumentParser(description="GitHub 发布推送脚本")
    parser.add_argument("--dry", action="store_true", help="只看过滤清单，不推送")
    args = parser.parse_args()

    # 1. 列出将被排除的工作文件
    work_files = list_work_files()
    print(f"将排除 {len(work_files)} 个工作文件：")
    for f in work_files:
        print(f"  [DEL] {f}")
    print()

    if args.dry:
        print("=== DRY RUN 完成，未执行任何推送 ===")
        return 0

    # 2. 确保本地已 commit 干净
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(REPO_ROOT), capture_output=True, text=True,
    )
    if result.stdout.strip():
        print("❌ 本地有未提交改动，先 commit 再发布！")
        print(result.stdout.strip()[:500])
        return 1

    # 3. 先 push 到 origin（Gitee）——GitHub 从 Gitee 派生
    print("=== 步骤 1: push 到 Gitee (origin) ===")
    r = subprocess.run(["git", "push", "origin", "master"], cwd=str(REPO_ROOT))
    if r.returncode != 0:
        print("❌ Gitee push 失败，中止发布")
        return 1

    # 4. clone Gitee 到临时目录
    print("=== 步骤 2: clone Gitee 到临时目录 ===")
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR)
    subprocess.run(
        ["git", "clone", "--depth", "1", "--branch", "master",
         "https://gitee.com/space-particle-universe-model/spum-core.git",
         str(TMP_DIR)],
        check=True,
    )

    # 5. 删除工作文件
    print("=== 步骤 3: 删除工作文件 ===")
    import fnmatch
    for p in list(TMP_DIR.rglob("*")):
        if ".git" in p.parts:
            continue
        rel = p.relative_to(TMP_DIR)
        rel_str = str(rel).replace("\\", "/")

        skip = False
        for excl_dir in EXCLUDE_DIRS:
            if rel_str.startswith(excl_dir + "/") or rel_str == excl_dir:
                skip = True
                break
        if skip and p.exists():
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
            print(f"  [DEL] {rel_str}")
            continue

        if p.is_file():
            for pattern in EXCLUDE_FILES_GLOB:
                if fnmatch.fnmatch(rel.name, pattern) or fnmatch.fnmatch(rel_str, pattern):
                    p.unlink()
                    print(f"  [DEL] {rel_str}")
                    break

    # 6. commit + push 到 GitHub
    print("=== 步骤 4: commit 清理 + force push 到 GitHub ===")
    subprocess.run(["git", "add", "-A"], cwd=str(TMP_DIR), check=True)
    subprocess.run(
        ["git", "commit", "-m", "chore: GitHub release — strip working files"],
        cwd=str(TMP_DIR), capture_output=True,
    )
    r = subprocess.run(
        ["git", "push", "--force", "git@github.com:SPUM-core/SPUM-Core.git", "master"],
        cwd=str(TMP_DIR),
    )

    # 7. 清理临时目录
    shutil.rmtree(TMP_DIR)

    if r.returncode == 0:
        print("✅ GitHub 发布推送成功！")
        return 0
    else:
        print("❌ GitHub 推送失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
