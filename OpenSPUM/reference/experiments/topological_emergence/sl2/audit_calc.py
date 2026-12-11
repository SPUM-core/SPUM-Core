# -*- coding: utf-8 -*-
import math
print("=== 命题5 判据1：直径/棱长 vs 半径/棱长 ===")
rows=[("正四面体","sqrt(6)/4",math.sqrt(6)/4),("正八面体","sqrt(2)/2",math.sqrt(2)/2),
      ("正十二面体","(sqrt(3)/4)(1+sqrt5)",math.sqrt(3)/4*(1+math.sqrt(5))),
      ("正二十面体","sqrt(10+2sqrt5)/4",math.sqrt(10+2*math.sqrt(5))/4)]
print("多面体        R/a(原文所用)  D/a=2R/a   判据 D>=4k 需 a>=")
for n,s,r in rows:
    print(f"{n:<10} {r:>10.4f} {2*r:>10.4f}   {'R/a (错，应为 D/a)' if abs(r-0.9511)<1e-3 or abs(r-0.6124)<1e-3 or abs(r-0.7071)<1e-3 else 'R/a'}   a >= {4/(2*r):.4f}k")
print("\n若棱长被 kappa 钉死 (a=kappa)：")
for n,s,r in rows:
    print(f"  {n}: D={2*r:.4f}k  --> D>=4k ? {2*r>=4}")
print("\n=== 恒等式 Sigma(6-deg)=12 与顶点数无关 ===")
def subdiv(V,F):
    V=list(V);cache={};NF=[]
    def mid(a,b):
        kk=(min(a,b),max(a,b))
        if kk not in cache:
            cache[kk]=len(V);V.append(0)
        return cache[kk]
    for a,b,c in F:
        ab,bc,ca=mid(a,b),mid(b,c),mid(c,a)
        NF+=[(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
    return V,NF
p=(1+5**0.5)/2
V=[(0,1,p),(0,-1,p),(0,1,-p),(0,-1,-p),(1,p,0),(-1,p,0),(1,-p,0),(-1,-p,0),(p,0,1),(p,0,-1),(-p,0,1),(-p,0,-1)]
F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,5-5+11)]
F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
   (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,1,8)]
for it in range(4):
    deg={}
    for f in F:
        for v in f: deg[v]=deg.get(v,0)+1
    s=sum(6-d for d in deg.values())
    E=len({tuple(sorted(e)) for f in F for e in((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))})
    print(f"  细分{it}次: N={len(V):>4} E={E:>5} F={len(F):>5}  Sigma(6-deg)={s}  度数集={sorted(set(deg.values()))}")
    V,F=subdiv(V,F)
print("  -> Sigma(6-deg) 恒为 12，而 N 从 12 涨到 2562。该 12 是总亏量(12*pi/3=4pi)，不是顶点数。")

