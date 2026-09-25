# -*- coding: utf-8 -*-
"""SPUM 自旋/宇称 J^pi 候选拓扑定义审计模块（增量 F）

上承: 角向增量拓扑定义.md (增量 D) · 核物理链接路径枚举.md (增量 C)
目标: 对 J=w/chi 与 pi=(-1)^v_out 等候选公式做三条判据审计 + 夹具验证
判据: ① 无单位 ② 判别力 ③ 出处内部
"""

import numpy as np


# --- S1: 欧拉特征 ---

def chi_sphere():
    """返回球面 S^2 的欧拉特征数 chi = V - E + F = 12 - 30 + 20 = 2"""
    return 2


# --- S2: 自旋公式 J = w / chi ---

def J_from_winding(w, chi=2):
    """从缠绕数 w 和欧拉特征 chi 计算自旋 J = w / chi

    参数:
        w (int): 内部关系流循环的缠绕数
        chi (int): 欧拉特征，默认 2（球面）
    返回:
        float: J 值；chi<=0 时返回 nan
    """
    if chi <= 0:
        return float('nan')
    return w / chi


# --- S3: 奇点指标 ---

def singularity_index(sing_type):
    """返回球面向量场奇点的 Poincare-Hopf 指标

    参数:
        sing_type (str): 奇点类型
    返回:
        float: 指标值；未知类型返回 nan
    """
    index_map = {
        'source': 1.0,
        'sink': 1.0,
        'spiral_cw': 0.5,
        'spiral_ccw': 0.5,
        'dipole': 2.0,
        'saddle': -1.0,
    }
    if sing_type not in index_map:
        return float('nan')
    return index_map[sing_type]


# --- S4: Poincare-Hopf 定理检验 ---

def poincare_hopf_sum(indices, chi=2):
    """给定奇点指标列表，返回其和，并判断是否等于 chi

    参数:
        indices (list/np.array): 奇点指标列表
        chi (int): 欧拉特征，默认 2
    返回:
        dict: total (float), equals_chi (bool), chi (int)
    """
    if not indices:
        return {'total': 0.0, 'equals_chi': (0 == chi), 'chi': chi}
    arr = np.asarray(indices, dtype=float)
    total = float(arr.sum())
    equals_chi = abs(total - chi) < 1e-10
    return {'total': total, 'equals_chi': equals_chi, 'chi': chi}


# --- S5: 内禀宇称 ---

def parity_intrinsic(v_out):
    """从朝外虚面数 v_out 计算内禀宇称 pi = (-1)^v_out

    参数:
        v_out (int): 朝外虚面数
    返回:
        int: +1 或 -1；v_out<0 时返回 0
    """
    if v_out < 0:
        return 0
    return (-1) ** v_out


# --- S6: 核物理 J^pi 事实库 ---

def nuclear_facts():
    """返回已知核物理 J^pi 事实库

    返回:
        list of dict: 每条含 name, J, pi, v_out, note
    """
    return [
        {'name': '中子', 'J': 0.5, 'pi': +1, 'v_out': 0, 'note': '12永恒粒子全朝内'},
        {'name': '质子', 'J': 0.5, 'pi': +1, 'v_out': 2, 'note': '10内2外'},
        {'name': 'He4基态', 'J': 0.0, 'pi': +1, 'v_out': 0, 'note': '偶偶核基态'},
        {'name': 'C12基态', 'J': 0.0, 'pi': +1, 'v_out': 0, 'note': '偶偶核基态'},
        {'name': '光子', 'J': 1.0, 'pi': -1, 'v_out': 1, 'note': '13+晶子缺口'},
        {'name': '电子', 'J': 0.5, 'pi': +1, 'v_out': 1, 'note': '小开口互锁（内禀宇称约定+1）'},
    ]


# --- S7: 三条判据审计 ---

def audit_three_criteria(candidate_name):
    """对给定候选 J 或 pi 公式，审计三条判据

    参数:
        candidate_name (str): 候选名（J1/J2/J3/J4/P1/P3）
    返回:
        dict: name, criterion_1, criterion_2, criterion_3, verdict
    """
    audit_results = {
        'J1': {'criterion_1': '通过(无单位)', 'criterion_2': '条件性(w无约束则退化为翻译)', 'criterion_3': '通过(chi与w均在SPUM内)', 'verdict': '条件通过'},
        'J2': {'criterion_1': '通过(拓扑不变量)', 'criterion_2': '通过(标准模型用SU2群论不用向量场奇点)', 'criterion_3': '部分(毛球定理在语料内指标需补形式化)', 'verdict': '最强候选'},
        'J3': {'criterion_1': '通过', 'criterion_2': '不通过(2态到1/2缺中间推导)', 'criterion_3': '通过', 'verdict': '不通过'},
        'J4': {'criterion_1': '通过', 'criterion_2': '不通过(质子不成立)', 'criterion_3': '通过', 'verdict': '不通过'},
        'P1': {'criterion_1': '通过', 'criterion_2': '部分(只给内禀宇称)', 'criterion_3': '通过', 'verdict': '内禀宇称通过空间宇称待补'},
        'P3': {'criterion_1': '通过', 'criterion_2': '不通过(质子证伪)', 'criterion_3': '通过', 'verdict': '不通过'},
    }
    if candidate_name not in audit_results:
        return {'name': 'unknown', 'criterion_1': 'unknown', 'criterion_2': 'unknown', 'criterion_3': 'unknown', 'verdict': 'unknown'}
    result = dict(audit_results[candidate_name])
    result['name'] = candidate_name
    return result


# --- S8: 夹具验证 ---

def verify_fixtures():
    """运行全部夹具，逐条断言"""
    # F1: 欧拉特征
    assert chi_sphere() == 2, 'F1 chi_sphere'

    # F2-F4: J = w/chi
    assert J_from_winding(1, 2) == 0.5, 'F2 J=1/2'
    assert J_from_winding(0, 2) == 0.0, 'F3 J=0'
    assert J_from_winding(2, 2) == 1.0, 'F4 J=1'

    # F5-F7: 内禀宇称
    assert parity_intrinsic(0) == 1, 'F5 中子 pi=+1'
    assert parity_intrinsic(2) == 1, 'F6 质子 pi=+1'
    assert parity_intrinsic(1) == -1, 'F7 光子 pi=-1'

    # F8: Poincare-Hopf 四螺旋
    r = poincare_hopf_sum([0.5, 0.5, 0.5, 0.5])
    assert r['total'] == 2.0 and r['equals_chi'] == True, 'F8 四螺旋 sum=2'

    # F9: Poincare-Hopf 源+汇
    r = poincare_hopf_sum([1.0, 1.0])
    assert r['total'] == 2.0 and r['equals_chi'] == True, 'F9 源+汇 sum=2'

    # F10: 核物理事实库
    assert len(nuclear_facts()) == 6, 'F10 事实库长度=6'

    # F11: 空输入不抛异常
    r = poincare_hopf_sum([])
    assert r['total'] == 0.0 and r['equals_chi'] == False, 'F11 空输入 total=0'

    # F12: 守卫 chi<=0
    assert np.isnan(J_from_winding(1, 0)), 'F12 chi=0 守卫'

    # F13: 守卫未知奇点
    assert np.isnan(singularity_index('unknown')), 'F13 未知奇点守卫'

    print('verify_fixtures: 全部 13 条通过')


if __name__ == '__main__':
    verify_fixtures()
    print()
    print('=== 三条判据审计 ===')
    for name in ['J1', 'J2', 'J3', 'J4', 'P1', 'P3']:
        r = audit_three_criteria(name)
        print('%s: %s | %s | %s | %s' % (r['name'], r['criterion_1'], r['criterion_2'], r['criterion_3'], r['verdict']))
    print()
    print('=== 核物理 J^pi 事实 ===')
    for f in nuclear_facts():
        print('%s: J=%s pi=%s v_out=%s (%s)' % (f['name'], f['J'], f['pi'], f['v_out'], f['note']))
