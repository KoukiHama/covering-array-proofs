"""Exact scalar verification for 18-by-20 full coverage. No external solver."""
from math import comb
from itertools import combinations_with_replacement,product,combinations
import json
from collections import Counter
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE.parents[1]/"21-columns/marked-extension/experiments"))
from robust_bound import algebra

def witness():
    rows=(HERE/"data/upper20.txt").read_text(encoding="ascii").splitlines()
    assert len(rows)==18 and all(len(x)==20 and set(x)<=set("01") for x in rows)
    cols=list(zip(*rows))
    assert all(x.count("1")==9 for x in cols)
    assert all(len(set(zip(*triple)))==8 for triple in combinations(cols,3))
    profile=Counter(n for pair in combinations(cols,2) for n in Counter(zip(*pair)).values())
    assert profile=={3:20,4:360,5:360,6:20}
    return dict(interactions=8*comb(20,3),cell_sizes=profile)


def run():
    assert __debug__
    assert algebra()["tables"]==46
    assert 2*32*comb(20,2)-17*72*20+81*153-72==1
    assert 20*81-11*153+72==9
    assert 10*15+9*20>300
    # doubled charges
    limits={}
    for d in range(21):
        j=20-d
        e=d-11
        E=e*e//4
        r=(e+1)//2
        assert 4*E==j*(j-1)-17*j+81-int(j%2==0)
        assert 2*r==e+int(d%2==0)
        W=min(3,max(e,0))
        B=6*E+3*r
        assert B>=0 and W>=0
        if j==2:assert B==84
        for h in range(j*j//4+1):
            if 2*h*W>B:limits.setdefault(d,h)
    assert limits=={12:2,13:3,14:4,15:6}
    triples=[t for t in combinations_with_replacement(range(21),3)if sum(t)==36]
    assert len(triples)==55
    assert all(sum(min(3,max(d-11,0)) for d in t)>=3 for t in triples)
    for u in range(21):
        for p in range(10):
            assert 6*(1-u*(18-u)-p*p)+6*(9-u+p*p)==60-6*u*(19-u)
        if u in range(1,19):assert 60-6*u*(19-u)<0
    # If balanced and T = 0, the moment bound forces z=0 and |p|=1.
    assert [(z,p) for z,p in product(range(1+4*190),range(1,10,2))
             if 4*12*z<=16*z+1-p*p]==[(0,1)]
    bygroup={g:[m for m in range(g)if 11*(18-g)+10*(g-1)+2*m==180]for g in [8,10]}
    assert bygroup=={8:[0],10:[1]}
    # s is the absolute sum on the eight mutually orthogonal rows.
    # a is the number of equal signs in the five pairs of other rows.
    choices=[(s,a)for s in range(0,9,2) for a in range(6)
          if 18*20+4*s*s-8*(2*a-5)==18**2+19*4]
    assert choices==[(0,0),(2,1),(4,4)]
    profiles=[(x,y,z)for x,y,z in product(range(21),repeat=3)
              if x+y+z==20 and y+4*z==5*8]
    assert min(z for x,y,z in profiles)==7
    assert 2*6-8+2>5
    # For u>=19 and no size-three cell of any kind, the budget on z
    # rules out more than one exception to intersection four.
    assert max(u*(u-18)+1 for u in [19,20])<2*(4*12-16)
    return dict(witness=witness(),overload=limits,triples=len(triples),distance12=bygroup,
        signs=choices,profiles=profiles,lower_four=min(z for x,y,z in profiles))
if __name__=='__main__':print(json.dumps(run()))
