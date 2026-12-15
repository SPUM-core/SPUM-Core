# -*- coding: utf-8 -*-
"""E0 统一驱动。

    python run.py e0        # 观测层自检
    python run.py e1a       # 守恒消融
    python run.py e1b       # 面簇生死速率
    python run.py all
"""

import sys

from graph import Graph
import observe


def e0():
    """观测层自检：同一张图，两个入口算出的量必须一致。"""
    g = Graph(6)
    for a, b in [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (4, 5), (3, 5)]:
        g.add(a, b)
    ok = True
    checks = [
        ("块数 = 1", len(observe.blocks(g)) == 1),
        ("三角面 = 2", len(observe.triangles(g)) == 2),
        ("面簇 = 2（两面不共边）", len(observe.face_clusters(g)) == 2),
        ("接缝 = 1（两三角只由 2—3 相连）", len(observe.seams(g)) == 1),
        ("桥 = 1（2—3 是唯一桥）", len(observe.bridges(g)) == 1),
    ]
    for name, good in checks:
        print(f"  {name:<28}{'PASS' if good else 'FAIL'}")
        ok &= good
    print(f"  E0 观测层：{'全部通过' if ok else '有失败项'}")
    return ok


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("e0", "all"):
        if not e0():
            raise SystemExit(1)
    if which in ("e1a", "all"):
        import e1a_conservation
        e1a_conservation.main()
    if which in ("e1b", "all"):
        import e1b_face_rates
        e1b_face_rates.main()
    if which in ("e2", "all"):
        import e2_completeness
        e2_completeness.main()
    if which in ("e2b", "all"):
        import e2b_growth
        e2b_growth.main()
    if which in ("e2c", "all"):
        import e2c_duality
        e2c_duality.main()
    if which in ("e2d", "all"):
        import e2d_slide
        e2d_slide.main()
    if which in ("e2e", "all"):
        import e2e_minimal
        e2e_minimal.main()
    if which in ("e2f", "all"):
        import e2f_persist
        e2f_persist.main()
    if which in ("e3", "all"):
        import e3_emergence
        e3_emergence.main()
    if which in ("e3b", "all"):
        import e3b_null
        e3b_null.main()
    if which in ("e3c", "all"):
        import e3c_flow
        e3c_flow.main()
    if which in ("e3d", "all"):
        import e3d_limit
        e3d_limit.main()
    if which in ("e4", "all"):
        import e4_paradigm
        e4_paradigm.main()
    if which in ("e5", "all"):
        import e5_tension
        e5_tension.main()
    if which in ("e6", "all"):
        import e6_axiom_status
        e6_axiom_status.main()
    if which in ("e7", "all"):
        import e7_joint_arbitration
        e7_joint_arbitration.main()
    if which in ("e26", "all"):
        import e26_partial_order
        e26_partial_order.main()
    if which in ("e28", "all"):
        import e28_order_vs_equivalence
        e28_order_vs_equivalence.main()
    if which in ("e30", "all"):
        import e30_recheck_e29
        e30_recheck_e29.main()
    if which in ("e39", "all"):
        # E39 静态层：边界定在 ∂2，体定在 ∂3（快，几秒）
        import e39_boundary_layer
        e39_boundary_layer.main()
    if which in ("e39b",):
        # E39 动态层：β2(t) 轨迹与 K4 壳张成秩（慢，约数分钟；见实验报告-E39）
        import e39_cavity_dynamics
        e39_cavity_dynamics.main()
    if which in ("e41",):
        # E41 空腔的型：结构给型不给个体（慢，约数分钟）
        import e41_cavity_type
        e41_cavity_type.main()
    if which in ("e45",):
        # E45 型的复用性 ↔ 局部自同构群：否掉 |Aut| 解释，改为型谱参数族维数（慢，约三分钟）
        import e45_symmetry_multiplicity
        e45_symmetry_multiplicity.main()
    if which in ("e46",):
        # E46 型谱的基底稳健性：随机面序基底会改型谱（N2 第五类旋钮，慢，约两分钟）
        import e46_basis_invariance
        e46_basis_invariance.main()
    if which in ("e47",):
        # E47 壳基底下的型谱不变性 + m = 分量数 × β2(K_n)（慢，约三分钟）
        import e47_shell_basis
        e47_shell_basis.main()
    if which in ("e48",):
        # E48 quantum 团化的机制消融 + 冻结时刻（慢，约四分钟）
        import e48_quantum_cliquing
        e48_quantum_cliquing.main()
    if which in ("e49",):
        # E49 冻结的真实性：边集比规模谱更严（慢，约四分钟）
        import e49_freeze_check
        e49_freeze_check.main()
    if which in ("e50",):
        # E50 规则账回溯：死参数 / 死读数 / 刷新率口径（慢，约三分钟）
        import e50_rule_audit
        e50_rule_audit.main()
    if which in ("e51",):
        # E51 装置参数台账：四元组 + 证据串校验 + place 重复倍数
        import e51_device_ledger
    if which in ("e52",):
        # E52 把 e26 的 190 逐条落盘并按运行身份去重（约 15 秒）
        import e52_denoise_190
        e52_denoise_190.main()

    if which in ("e53",):
        # E53 可识别度 R 的精确化（约 1–2 分钟）
        import e53_exact_types
        e53_exact_types.main()

    if which in ("e54",):
        # E54 闭合强度扫描（约 4 分钟）
        import e54_close_scan
        e54_close_scan.main()

    if which in ("e54b",):
        # E54b close=30 的代表元（约 1 分钟）
        import e54b_reps
        e54b_reps.main()

    if which in ("e55",):
        # E55 型只取 supp 诱导的 2-复形（约 4 分钟）
        import e55_surface_types
        e55_surface_types.main()

    if which in ("e56",):
        # E56 密度集中区（判据 13，约 1 分钟）
        import e56_density_clusters
        e56_density_clusters.main()

    if which in ("e57",):
        # E57 集中区 × 腔支撑对账（约 2 分钟）
        import e57_regions_vs_cavities
        e57_regions_vs_cavities.main()

    if which in ("e58",):
        # E58 开口仪器：link 拓扑（约 2 分钟）
        import e58_openings
        e58_openings.main()

    if which in ("e59",):
        # E59 十万步超长跑（约 3 分钟）
        import e59_longrun
        e59_longrun.main()

    if which in ("e60",):
        # E60 四十万步（约 13 分钟）
        import e60_longrun400k
        e60_longrun400k.main()

    if which in ("e61",):
        # E61 close 路径扫描（约 11 分钟）
        import e61_close_path
        e61_close_path.main()

    if which in ("e62",):
        # E62 十档自适应跑到收敛（约 25 分钟）
        import e62_path_converged
        e62_path_converged.main()

    if which in ("e63",):
        # E63 终态存档热启动 + 闭合核贯穿（约 30 分钟）
        import e63_core_percolation
        e63_core_percolation.main()

    if which in ("e64",):
        # E64 等距基线（秒级，读存档状态）
        import e64_equidistance
        e64_equidistance.main()

    if which in ("e65",):
        # E65 三角化环面 + 各向同性算子（约 7 分钟）
        import e65_sphere_lattice
        e65_sphere_lattice.main()

    if which in ("e66",):
        # E66 有偏翻转：回复力只用四点度数（约 8 分钟）
        import e66_gradient_flip
        e66_gradient_flip.run()

    if which in ("e66b",):
        # E66b 冻结态诊断（约 8 分钟）
        import e66b_frozen_diag
        e66b_frozen_diag.run()

    if which in ("e67",):
        # E67 可上坡的度偏好：球上恒 1/2（约 12 分钟）
        import e67_uphill
        e67_uphill.run()

    if which in ("e68",):
        # E68 失衡的配对距离（约 8 分钟）
        import e68_imbalance
        e68_imbalance.run()

    if which in ("e69",):
        # E69 定向搜索：能不能把配对距离拉开（约 10 分钟）
        import e69_separation
        e69_separation.run()

    if which in ("e70",):
        # E70 五边形翻转图的符号 holonomy（秒级）
        import e70_sign_holonomy
        e70_sign_holonomy.run()

    if which in ("e69b",):
        # E69b 换尺寸：二跳外必有负 κ 吗（约 6 分钟）
        import e69b_size
        e69b_size.run()

if __name__ == "__main__":
    main()

