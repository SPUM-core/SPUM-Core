# -*- coding: utf-8 -*-
"""
ringlaw.py —— "要有几个面才闭合"决定了大小比。

命题（你的那句话的形式化）：
    d 个球围着一个中心球，全部与中心相切；
    相邻的外围球也相切 —— 于是它们闭成一个环，正好 d 个三角面把中心截断。

要满足这个，半径比只能是：
    (1+R) sin(pi/d) = R     =>     R/r = s/(1-s),  s = sin(pi/d)

本文件把这个构型真实造出来，量相切误差，并列出 d <-> R/r 的对应表。
"""

import math

SQ = math.sqrt


def ring_config(d, R, r=1.0):
    """中心在原点半径 r，d 个外围球半径 R，均匀分布在与中心相切的圆上。"""
    pts = [(0.0, 0.0, 0.0)]
    rad = r + R
    for k in range(d):
        t = 2 * math.pi * k / d
        pts.append((rad * math.cos(t), rad * math.sin(t), 0.0))
    return pts


def dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2)


def check(d):
    s = math.sin(math.pi / d)
    R = s / (1.0 - s)
    r = 1.0
    pts = ring_config(d, R, r)
    # 中心到外围
    err_c = max(abs(dist(pts[0], pts[i+1]) - (r + R)) for i in range(d))
    # 相邻外围
    err_r = max(abs(dist(pts[i+1], pts[(i+1) % d + 1]) - 2 * R) for i in range(d))
    # 非相邻外围（应该更远，不能重叠）
    worst_gap = 1e9
    for i in range(d):
        for j in range(i + 1, d):
            step = min(abs(i - j), d - abs(i - j))
            if step == 1:
                continue                      # 相邻的就是要相切的
            gap = dist(pts[i+1], pts[j+1]) - 2 * R
            worst_gap = min(worst_gap, gap)
            
    return R, err_c, err_r, worst_gap


def main():
    print("=" * 74)
    print("闭合一个环，需要多大的半径比")
    print("=" * 74)
    print("""
  d 个外围球围着中心球，都与中心相切；相邻外围球也相切。
  于是 d 个三角面正好把中心截完 —— 环闭合。

      2(1+R) sin(pi/d) = 2R      =>      R/r = s/(1-s),   s = sin(pi/d)

  R/r < 1 表示外围球比中心球小，> 1 表示外围球更大。
""")
    print(f"  {'d':>3} {'R/r':>9} {'中心到外围误差':>14} {'相邻相切误差':>13} "
          f"{'非相邻最小间隙':>15}")
    print("  " + "-" * 60)
    for d in range(3, 13):
        R, e1, e2, gap = check(d)
        tag = ""
        if d == 4:
            tag = "   <- 1+sqrt2"
        if d == 6:
            tag = "   <- 等大"
        print(f"  {d:>3} {R:>9.6f} {e1:>14.2e} {e2:>13.2e} {gap:>15.6f}{tag}")

    print(f"""
  d=4 时 R/r = 1+sqrt(2) = {1+SQ(2):.6f}：
      中心球半径 1，外围四个球半径 2.4142，四球两两相切，四个三角面闭合。
      这不是特例，它是这条曲线上 d=4 那一点。

  d=6 时 R/r = 1.000000：
      **等大**。六个等大球围一圈、两两相切、环闭合 ——
      这就是为什么等大球最自然的环是 6，也是为什么自组织一直停在 Z≈6.4~7.0。

  换句话说：
      不是你选了几个邻居，是"要闭合"这件事规定了半径比；
      反过来，半径比一给，能闭合的 d 就定了。
""")

    print("=" * 74)
    print("反过来读：半径比决定能闭合几个面")
    print("=" * 74)
    print(f"  {'R/r':>8} {'最大可闭合 d':>12}")
    print("  " + "-" * 24)
    for R in (0.25, 0.5, 1.0, 1.5, 2.0, 1 + SQ(2), 4.0, 10.0):
        # R = s/(1-s) => s = R/(1+R) => d = pi/asin(s)
        s = R / (1 + R)
        d = math.pi / math.asin(s)
        print(f"  {R:>8.3f} {d:>12.2f}")

    print("""
  R/r 越大，中心球相对越小，能围住它的球越多 —— 但注意方向：
  这里是"外围球更大"时中心能挂几个。要外围球比中心小（R/r<1），
  能挂的 d 反而更多，因为小球塞得下。

  这一条正好接上前面那个面积公式 N <= 3.6276(1+R/r)^2 的另一半：
  那个式子给上限，这个式子给"能闭合"的精确值。
""")


if __name__ == "__main__":
    main()