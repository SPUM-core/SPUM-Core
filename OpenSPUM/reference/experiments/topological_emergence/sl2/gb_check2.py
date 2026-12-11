# -*- coding: utf-8 -*-
import math, collections
PI=math.pi
def ico():
    p=(1+5**0.5)/2
    V=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
       (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    return list(V),list(F)
def bipyr():
    V=[(0,0,1.6),(0,0,-1.6),(1,0,0),(-0.5,0.866,0),(-0.5,-0.866,0)]
    F=[(0,2,3),(0,3,4),(0,4,2),(1,3,2),(1,4,3),(1,2,4)]
    return V,F
def subdiv(V,F):
    V=list(V); cache={}; NF=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:
            cache[k]=len(V); V.append(tuple((V[a][i]+V[b][i])/2 for i in range(3)))
        return cache[k]
    for a,b,c in F:
        ab,bc,ca=mid(a,b),mid(b,c),mid(c,a)
        NF+=[(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
    return V,NF

def run(V,F,v0,name,verbose=True):
    rem=[f for f in F if v0 in f]; keep=[f for f in F if v0 not in f]
    Es=set()
    for f in keep:
        for e in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0])): Es.add(tuple(sorted(e)))
    N,E,Fn=len(V)-1,len(Es),len(keep); chi=N-E+Fn
    tri=collections.Counter()
    for f in keep:
        for x in f: tri[x]+=1
    bnd=set(x for f in rem for x in f)-{v0}
    d0=len(rem)                      # = F_open = deg(v0)
    rows=[];si=0.0;sb=0.0
    for x in sorted(tri):
        a=tri[x]*PI/3
        if x in bnd: k=PI-a; sb+=k; t="边界 κ_g"
        else: k=2*PI-a; si+=k; t="内部 δ"
        rows.append((x,tri[x],a/PI,k/PI,t))
    if verbose:
        print(f"\n=== {name} | 移除 v0(度 {d0}) → N'={N} E'={E} F'={Fn} χ'={chi} 边界点数={len(bnd)} ===")
        print(" v  三角形数  角和(π)  曲率(π)  类型")
        for r in rows: print(f"{r[0]:>2} {r[1]:>8} {r[2]:>8.4f} {r[3]:>8.4f}  {r[4]}")
    tot=si+sb
    print(f"Σ_int δ={si/PI:.6f}π  Σ_∂ κ_g={sb/PI:.6f}π  合计={tot/PI:.6f}π  2πχ'={2*chi}π  GB={abs(tot-2*PI*chi)<1e-9}")
    # 命题4 原文式
    doc_int=(4*PI - d0*PI + d0*PI/3)
    doc_kap=-2*PI + d0*PI - d0*PI/3
    print(f"  原文步骤4 Σ_int δ_new={doc_int/PI:.6f}π（真值 {si/PI:.6f}π，差 {(si-doc_int)/PI:.6f}π）")
    print(f"  原文步骤5 Σκ_g   ={doc_kap/PI:.6f}π（真值 {sb/PI:.6f}π，差 {(sb-doc_kap)/PI:.6f}π）")
    print(f"  π/3(2d0-6)={PI/3*(2*d0-6)/PI:.6f}π   ρ=d0/F_total={d0}/{len(F)}={d0/len(F):.4f}")
    rho=d0/len(F)
    return dict(d0=d0,rho=rho,sb=sb/PI,gb=abs(tot-2*PI*chi)<1e-9,chi=chi)

V,F=ico(); a=run(V,F,0,"正二十面体 · 移除一个顶点")
V2,F2=bipyr(); b=run(V2,F2,2,"三棱双锥 · 移除一个赤道顶点(4度)")
V3,F3=subdiv(*ico()); c=run(V3,F3,0,"二十面体细分1次 · 移除5度顶点",verbose=False)
d6=[v for v in collections.Counter(x for f in F3 for x in f) if sum(1 for f in F3 if v in f)==6][0]
d=run(V3,F3,d6,"二十面体细分1次 · 移除6度顶点",verbose=False)
V4,F4=subdiv(V3,F3); deg4=collections.Counter(x for f in F4 for x in f)
v12=[v for v in deg4 if sum(1 for f in F4 if v in f)==12]
print("\n细分2次 度数分布:",dict(collections.Counter(deg4.values())),"12度顶点数:",len(v12))
if v12: e=run(V4,F4,v12[0],"二十面体细分2次 · 移除12度顶点",verbose=False)

print("\n--- 汇总：GB 对 d0 / ρ 有无约束 ---")
print("案例            d0   ρ       Σκ_g/π   GB")
for n,r in [("二十面体",a),("双锥移除赤道点",b),("细分1·5度",c),("细分1·6度",d)]:
    print(f"{n:<14}{r['d0']:>3} {r['rho']:>7.4f} {r['sb']:>8.4f}  {r['gb']}")
