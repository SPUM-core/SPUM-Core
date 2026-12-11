# -*- coding: utf-8 -*-
"""轮辐双锥：rim 长度 m，两个顶点度都是 m。任意 d0 的显式构造。"""
import math, collections
PI=math.pi
def bipyr_m(m):
    V=[(0,0,1)]+[(math.cos(2*PI*i/m),math.sin(2*PI*i/m),0) for i in range(m)]+[(0,0,-1)]
    F=[]
    for i in range(m):
        j=(i+1)%m
        F.append((0,1+i,1+j))          # 上锥
        F.append((m+1,1+j,1+i))        # 下锥
    return V,F

def run(V,F,v0,name):
    rem=[f for f in F if v0 in f]; keep=[f for f in F if v0 not in f]
    Es=set()
    for f in keep:
        for e in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0])): Es.add(tuple(sorted(e)))
    N,E,Fn=len(V)-1,len(Es),len(keep); chi=N-E+Fn
    tri=collections.Counter()
    for f in keep:
        for x in f: tri[x]+=1
    bnd=set(x for f in rem for x in f)-{v0}
    d0=len(rem); si=sb=0.0; kap=[]
    for x in tri:
        a=tri[x]*PI/3
        if x in bnd: k=PI-a; sb+=k; kap.append(k/PI)
        else: si+=k if False else 2*PI-a; si+=0
    si=sum(2*PI-tri[x]*PI/3 for x in tri if x not in bnd)
    tot=si+sb
    print(f"{name}: 移除度 {d0} 顶点 → N'={N} E'={E} F'={Fn} χ'={chi} 边界 {len(bnd)} 点")
    print(f"  Σ_int δ={si/PI:.4f}π  Σκ_g={sb/PI:.4f}π  合计={tot/PI:.4f}π  GB={abs(tot-2*PI*chi)<1e-9}"
          f"  ρ={d0}/{len(F)}={d0/len(F):.4f}  κ_g 取值={sorted(set(round(k,4) for k in kap))}")

for m in (3,6,12,20):
    V,F=bipyr_m(m); run(V,F,0,f"轮辐双锥 rim={m}")
print("\n结论：apex 度 = rim 长度 = m，m 任意 ≥3 ⇒ 组合域内 d0 无上界。")
print("且 ρ = m/(2m) = 1/2 恒定 > 1/3，GB 逐例精确成立。")
