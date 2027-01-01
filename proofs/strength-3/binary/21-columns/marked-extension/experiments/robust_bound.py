"""Recompute every scalar inequality in ROBUST.md using only integer arithmetic."""
from itertools import product,combinations,combinations_with_replacement
from math import comb
import json

def values(d):
    e=d-11
    r=(e+1)//2
    E=e*e//4
    W=max(r,0)+3*min(2,max(e-1,0))-int(d==14)
    B=3*r+9*E
    return E,r,W,B

def algebra():
    if not __debug__:raise RuntimeError("disable optimization")
    assert 10*15+9*20>300 and comb(6,3)==20 and max(comb(6,c) for c in range(7)if c!=3)==15
    assert comb(18,2)==153 and 21*81-153*11==18
    assert 2*32*210-19*1512+99*153+81==-60
    tables=0;resid=set()
    for a,b,c,d in product(range(2,9),repeat=4):
        t=a,b,c,d
        if sum(t)!=18 or not all(8<=s<=10 for s in (a+b,c+d,a+c,b+d)):continue
        u=int(a+b!=9 and a+c!=9)
        T=sum(x==3 and (2*x+t[i^1]+t[i^2] in (17,18)) for i,x in enumerate(t))
        D=sum(comb(x,2)for x in t)-32
        assert 2*D<=2*u+4*T+16*t.count(2)
        resid.add((2*D-2*u-4*T,t.count(2)))
        tables+=1
    assert tables==46
    for a in product(range(8,11),repeat=3):
        if all(x+y in (17,18) for x,y in combinations(a,2)):assert sum(a)-9+2>18
    triples=[t for t in combinations_with_replacement(range(22),3)if sum(t)==38]
    assert min(sum(values(d)[2] for d in t)for t in triples)==9
    assert min(sum(min(2,max(0,d-12))for d in t)for t in triples)==2
    for u in range(22):
        for p in range(10):
            assert 9*(-60-u*(20-u)-p*p)+6*(90-u+p*p)==-3*(u*(62-3*u)+p*p)
        if u in (0,21):assert 60+u*(20-u)>12
    assert min(3*u*(62-3*u) for u in range(1,21))>4*27
    assert min(3*u*(62-3*u) for u in range(22))+4*(100-36)>4*27
    thresholds={};uniform={}
    for d in range(22):
        j=21-d
        E,r,W,B=values(d)
        assert 4*E==2*comb(j,2)-19*j+99+int(j%2==0)
        assert 2*r==d-11+int(d%2==0)
        assert B>=0
        for h in range(j*j//4+1):
            if d in (18,19):assert B-h*W>=100
            if h*W>B:thresholds.setdefault(d,h)
            if h*min(2,max(0,d-12))>2*E:uniform.setdefault(d,h)
    assert thresholds=={12:4,13:4,14:4,15:6}
    assert uniform=={13:3,14:3,15:5}
    return dict(tables=tables,residuals=sorted(resid),distance_triples=len(triples),
                strong=thresholds,uniform=uniform)

if __name__=='__main__':print(json.dumps(algebra(),sort_keys=True))
