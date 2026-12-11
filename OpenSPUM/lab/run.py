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


if __name__ == "__main__":
    main()
