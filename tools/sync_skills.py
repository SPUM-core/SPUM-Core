#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_skills.py —— SPUM skill 资产单一真源同步器

背景
----
SPUM 的skill 曾同时部署在 5 处（workspace / GitHub_spum-core / spum-engine /
qingnang / qingnang-APP / SPUM-PROJECT），全部靠人手同步，已实测出现 5 个内容漂移。
本工具把 `spum-skills/_registry.yaml` 作为唯一真源声明，用 --check 做只读校验，
可在 CI 中拦截漂移；--sync 才写入部署点。

用法
----
    python tools/sync_skills.py --check        # 只读校验，退出码 1 = 有漂移（CI 用）
    python tools/sync_skills.py --status       # 人类可读的部署矩阵
    python tools/sync_skills.py --sync         # 默认 dry-run，只打印将发生的变更
    python tools/sync_skills.py --sync --write # 真正写入部署点

设计约束
--------
1. **不删任何文件。** registry 未列出的部署点文件只报告、不触碰。
2. **默认 dry-run。** --write 是唯一开关，避免误改他人资产。
3. **哈希忽略 BOM/CRLF。** Windows 盘上 skill.md 有 UTF-8 BOM + CRLF，
   直接比对字节会全量误报漂移。
4. **不移动文件。** 真源 -> 部署点是「复制」，不是「搬家」，原资产保留。
"""

import argparse
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)                      # spum-core/
REGISTRY = os.path.join(REPO, 'spum-skills', '_registry.yaml')
SKILLS_DIR = os.path.join(REPO, 'spum-skills')

# skill 文件名大小写：Windows 不敏感，git 里是小写 skill.md
SKILL_FILENAMES = ('skill.md', 'SKILL.md')


# ---------------------------------------------------------------- 基础工具

def read_text(path):
    """统一读取：去BOM、统一 CRLF->LF、去尾部空行。"""
    with open(path, 'rb') as fh:
        raw = fh.read()
    return raw.decode('utf-8-sig').replace('\r\n', '\n').rstrip('\n') + '\n'


def content_hash(path):
    """内容哈希（忽略 BOM / CRLF / 尾部空行）。"""
    return hashlib.sha256(read_text(path).encode('utf-8')).hexdigest()[:12]


def line_count(path):
    return len(read_text(path).splitlines())


def find_skill_file(directory):
    """在目录里找 skill 文件，容忍大小写。"""
    for name in SKILL_FILENAMES:
        p = os.path.join(directory, name)
        if os.path.isfile(p):
            return p
    return None


# ------------------------------------------------------------ YAML 极简解析
# _registry.yaml 只用「嵌套 map + 标量列表」这一种子集，
# 不引入 PyYAML 依赖（各仓环境不一定装了），也便于零依赖在 CI 跑。

def parse_registry(path):
    """
    解析受限 YAML 子集，返回 {skill_name: {...}}。

    支持的形态：
        name: <skill 名>
        source: <相对 spum-skills/ 的路径>
        canonical: <真源文件名>
        note: <说明>
        deploy:
          - repo: <仓名>
            path: <相对工作区根的路径>
            enabled: true
    """
    if not os.path.isfile(path):
        sys.exit('ERROR: registry 不存在: %s' % path)

    with open(path, encoding='utf-8-sig') as fh:
        lines = fh.read().replace('\r\n', '\n').split('\n')

    skills = {}
    cur = None
    in_deploy = False
    cur_deploy = None

    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        indent = len(raw) - len(raw.lstrip(' '))
        line = raw.strip()

        # "- repo: x"  —— deploy 列表项
        if line.startswith('- '):
            in_deploy = True
            if cur is None:
                continue
            cur_deploy = {}
            cur.setdefault('deploy', []).append(cur_deploy)
            kv = _kv(line[2:])
            if kv:
                k, v = kv
                cur_deploy[k] = v
            continue

        kv = _kv(line)
        if not kv:
            continue
        key, val = kv

        if indent == 0:
            # 新的 skill 块
            cur = {'name': key, 'deploy': []}
            skills[key] = cur
            in_deploy = False
            cur_deploy = None
            continue

        if cur is None:
            continue

        if key == 'deploy' and not val:
            in_deploy = True
            cur_deploy = None
            continue

        if in_deploy and cur_deploy is not None:
            cur_deploy[key] = val
        elif in_deploy and not cur['deploy']:
            # "deploy: []" —— 空列表，块内不再有内容
            in_deploy = False
        else:
            cur[key] = val
            in_deploy = False

    # 清掉字符串形态的 deploy（"deploy: []" 被当作标量的情形）
    for entry in skills.values():
        if isinstance(entry.get('deploy'), str):
            entry['deploy'] = []

    return skills


def _kv(line):
    if ':' not in line:
        return None
    k, v = line.split(':', 1)
    k = k.strip()
    v = v.strip().strip('"').strip("'")
    # YAML 折叠块标量记号不是值的一部分
    if v in ('>-', '>', '|', '|-', '|+'):
        v = ''
    if not k or k.startswith('-'):
        return None
    return k, v


def as_bool(v, default=True):
    if v is None:
        return default
    return str(v).strip().lower() in ('1', 'true', 'yes', 'on', '是')


# ------------------------------------------------------------------ 校验

def resolve(path_from_workspace):
    return os.path.normpath(os.path.join(WORKSPACE, path_from_workspace))


def collect(skills):
    """遍历 registry，产出每条部署点的实测状态。"""
    report = []
    for name in sorted(skills):
        entry = skills[name]
        src_rel = entry.get('source')
        if not src_rel:
            report.append({'skill': name, 'error': 'registry 未声明 source'})
            continue
        src = os.path.join(SKILLS_DIR, src_rel)
        if not os.path.isfile(src):
            # 真源缺失：标记为 PENDING 而非 ERROR。
            # 这类skill 可能仍在规划中（空目录占位），不应让 --check 失败。
            report.append({
                'skill': name, 'source': src_rel,
                'status': 'PENDING',
                'note': entry.get('note', ''),
                'deploys': [{'repo': d.get('repo', '?'), 'path': d.get('path', ''),
                             'status': 'NO_SOURCE', 'enabled': as_bool(d.get('enabled'), True)}
                            for d in entry.get('deploy', [])],
            })
            continue

        src_hash = content_hash(src)
        item = {
            'skill': name,
            'source': src_rel,
            'source_hash': src_hash,
            'source_lines': line_count(src),
            'note': entry.get('note', ''),
            'deploys': [],
        }

        for d in entry.get('deploy', []):
            repo = d.get('repo', '?')
            rel = d.get('path')
            if not rel:
                item['deploys'].append(
                    {'repo': repo, 'status': 'NO_PATH', 'enabled': False})
                continue
            if not as_bool(d.get('enabled'), True):
                item['deploys'].append(
                    {'repo': repo, 'path': rel, 'status': 'DISABLED',
                     'enabled': False})
                continue

            target_dir = resolve(rel)
            existing = find_skill_file(target_dir) if os.path.isdir(target_dir) else None

            if existing is None:
                if os.path.isdir(target_dir):
                    st = 'EMPTY_DIR'          # 目录在但没有 skill 文件
                elif os.path.isdir(os.path.dirname(target_dir)):
                    st = 'MISSING_DIR'        # 仓在但 skills 目录都没有
                else:
                    st = 'MISSING_REPO'       # 仓都不在
                item['deploys'].append({'repo': repo, 'path': rel, 'status': st,
                                        'enabled': True})
            else:
                h = content_hash(existing)
                item['deploys'].append({
                    'repo': repo, 'path': rel, 'status': 'OK' if h == src_hash else 'DRIFT',
                    'enabled': True, 'hash': h, 'file': existing,
                    'lines': line_count(existing),
                    'drift_lines': (line_count(existing) != item['source_lines']),
                })
        report.append(item)
    return report


# ------------------------------------------------------------------ 输出

C_RESET = '\033[0m'
C_RED = '\033[31m'
C_GREEN = '\033[32m'
C_YELLOW = '\033[33m'
C_DIM = '\033[2m'
COLOR = sys.stdout.isatty()


def c(text, color):
    return '%s%s%s' % (color, text, C_RESET) if COLOR else text


def print_status(report):
    print('=' * 74)
    print('SPUM skill 部署矩阵   真源: spum-skills/   哈希忽略 BOM/CRLF')
    print('=' * 74)
    for it in report:
        if it.get('status') == 'PENDING':
            print('\n%s  %s' % (c('~~', C_YELLOW), it['skill']))
            print('   %s' % c('真源未建立: %s' % it['source'], C_YELLOW))
            if it.get('note'):
                print('   %s' % c('注: ' + it['note'].split('\n')[0], C_DIM))
            for d in it['deploys']:
                if d.get('path'):
                    print('   %-18s %-8s %s' % (d['repo'], c('占位', C_DIM), d['path']))
            continue
        if 'error' in it:
            print('\n%s  %s' % (c('!!', C_RED), it['skill']))
            print('     %s' % c(it['error'], C_RED))
            continue
        print('\n%s  %s' % (c(it['skill'], C_GREEN),
                            c('(源 %s, %d 行)' % (it['source_hash'], it['source_lines']), C_DIM)))
        if it.get('note'):
            print('   %s' % c('注: ' + it['note'], C_DIM))
        for d in it['deploys']:
            st = d['status']
            mark = {'OK': c('OK  ', C_GREEN), 'DRIFT': c('DRIFT', C_RED),
                    'EMPTY_DIR': c('空目录', C_YELLOW),
                    'MISSING_DIR': c('缺目录', C_YELLOW),
                    'MISSING_REPO': c('缺仓库', C_YELLOW),
                    'DISABLED': c('停用', C_DIM), 'NO_PATH': c('无路径', C_RED),
                    }.get(st, st)
            extra = ''
            if st == 'DRIFT':
                extra = '部署=%s(%d行)%s' % (
                    d.get('hash'), d.get('lines'),
                    ' 行数也不同' if d.get('drift_lines') else '')
            print('   %-18s %-8s %s%s' % (d['repo'], mark, d.get('path', ''), extra))


def summarize(report):
    drift, empty, missing, ok, disabled, pending = [], [], [], [], [], []
    for it in report:
        if it.get('status') == 'PENDING':
            pending.append(it['skill'])
            continue
        if 'error' in it:
            missing.append(it['skill'])
            continue
        for d in it['deploys']:
            tgt = '%s/%s' % (it['skill'], d['repo'])
            if d['status'] == 'OK':
                ok.append(tgt)
            elif d['status'] == 'DRIFT':
                drift.append(tgt)
            elif d['status'] == 'DISABLED':
                disabled.append(tgt)
            elif d['status'] in ('EMPTY_DIR', 'MISSING_DIR'):
                empty.append('%s (%s)' % (tgt, d['status']))
            elif d['status'] == 'MISSING_REPO':
                # 仓不在当前环境（典型场景：CI 只检出本仓）。
                # 单列，不计入失败——详见 --ci 说明。
                missing.append('%s (%s)' % (tgt, d['status']))
            else:
                missing.append('%s (%s)' % (tgt, d['status']))
    return ok, drift, empty, missing, disabled, pending


def print_summary(ok, drift, empty, missing, disabled, pending, ci=False):
    print()
    print('-' * 74)
    print('一致 %d' % len(ok))
    if drift:
        print(c('漂移 %d   <- 需处理' % len(drift), C_RED))
        for x in drift:
            print('     - %s' % x)
    if empty:
        print(c('空目录 %d' % len(empty), C_YELLOW))
        for x in empty:
            print('     - %s' % x)

    # CI 环境下「其他仓不存在」是预期状态，不该让闸门变红
    repo_absent = [x for x in missing if 'MISSING_REPO' in x]
    real_missing = [x for x in missing if 'MISSING_REPO' not in x]

    if repo_absent:
        label = '仓不在本环境 %d' % len(repo_absent)
        print(c('%s%s' % (label, '（CI 模式，已忽略）' if ci else '  <- 本地环境下需检查'), C_DIM))
        for x in (repo_absent if ci else repo_absent[:6]):
            print('     - %s' % x)
        if not ci and len(repo_absent) > 6:
            print('     ... 另有 %d 条' % (len(repo_absent) - 6))
    if real_missing:
        print(c('缺失 %d' % len(real_missing), C_RED))
        for x in real_missing:
            print('     - %s' % x)
    if pending:
        print(c('待建真源 %d' % len(pending), C_YELLOW))
        for x in pending:
            print('     - %s' % x)
    if disabled:
        print(c('停用(已冻结) %d' % len(disabled), C_DIM))
        for x in disabled:
            print('     - %s' % x)
    print('-' * 74)
    if ci:
        print(c('CI 模式：仅「漂移」与「真实缺失」判为失败；跨仓漂移需本地运行。', C_DIM))
    print('-' * 74)


# ------------------------------------------------------------------ 同步

def do_sync(report, write):
    """把真源复制到各部署点。默认 dry-run。"""
    changed, would = [], []
    for it in report:
        if 'error' in it or it.get('status') == 'PENDING':
            continue
        src = os.path.join(SKILLS_DIR, it['source'])
        for d in it['deploys']:
            if d['status'] not in ('DRIFT', 'EMPTY_DIR', 'MISSING_DIR'):
                continue
            target_dir = resolve(d['path'])
            label = '%s -> %s' % (it['skill'], d['repo'])
            if not write:
                would.append((label, target_dir, src, d['status']))
                continue
            os.makedirs(target_dir, exist_ok=True)
            dst = find_skill_file(target_dir) or os.path.join(target_dir, 'skill.md')
            with open(dst, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(read_text(src))
            changed.append((label, dst))

    if write:
        if not changed:
            print('无需写入：所有部署点已与真源一致。')
        for label, dst in changed:
            print('%s %s  ->  %s' % (c('已写入', C_GREEN), label, dst))
        return 0

    if not would:
        print('无需同步：所有部署点已与真源一致。')
    else:
        print('%s 以下部署点将写入真源内容（dry-run，未实际改动）：\n'
              % c('DRY-RUN', C_YELLOW))
        for label, target_dir, src, st in would:
            print('  %-44s %s' % (label, c('[%s]' % st, C_YELLOW)))
            print('      %s' % target_dir)
        print('\n加--write 执行实际写入。')
    return 0


# ------------------------------------------------------------------ main

def main():
    global WORKSPACE

    ap = argparse.ArgumentParser(
        description='SPUM skill 单一真源同步器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__)
    ap.add_argument('--check', action='store_true',
                    help='只读校验；有漂移时退出码 1（供 CI 使用）')
    ap.add_argument('--status', action='store_true', help='打印部署矩阵')
    ap.add_argument('--sync', action='store_true',
                    help='同步到各部署点（默认 dry-run，需配合 --write）')
    ap.add_argument('--write', action='store_true',
                    help='真正写入（--sync 的开关）')
    ap.add_argument('--workspace', default=None,
                    help='工作区根目录，默认为 spum-core 的上级目录')
    ap.add_argument('--ci', action='store_true',
                    help='CI 模式：把「其他仓不在本环境」视为正常，不计入失败')
    args = ap.parse_args()

    WORKSPACE = os.path.normpath(
        args.workspace if args.workspace else os.path.dirname(REPO))

    if not args.check and not args.status and not args.sync:
        ap.print_help()
        return 0

    skills = parse_registry(REGISTRY)
    report = collect(skills)

    if args.sync:
        return do_sync(report, args.write)

    print_status(report)
    ok, drift, empty, missing, disabled, pending = summarize(report)
    print_summary(ok, drift, empty, missing, disabled, pending, ci=args.ci)

    if args.check:
        if args.ci:
            # CI 只保证「本仓真源 + registry 可解析」。
            # 跨仓漂移在 CI 里检测不了（其他仓未检出），必须本地跑。
            real_missing = [x for x in missing if 'MISSING_REPO' not in x]
            return 1 if (drift or real_missing) else 0
        # 本地：空目录不算失败（可能是规划中的部署点），漂移和缺失才算
        return 1 if (drift or missing) else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
