"""Solver-free checker for the seed family. All arithmetic is exact.
Inflation is a separate proof in certificates/FAMILY.md."""
from pathlib import Path
import itertools as it
from collections import Counter
import time,resource,json,math,hashlib,argparse
def check(rows,levels,t):
    assert all(len(a)==len(levels)and all(type(v)is int and 0<=v<w for v,w in zip(a,levels))for a in rows)
    masks=[[0]*v for v in levels]
    for idx,row in enumerate(rows):
        for j,r in enumerate(row):masks[j][r]|=1<<idx
    words=0;sets=0
    for factors in it.combinations(range(len(levels)),t):
        sets+=1
        for pattern in it.product(*(masks[j]for j in factors)):
            hit=pattern[0]
            for b in pattern[1:]:hit&=b
            assert hit
            words+=1
    return dict(strength=t,k=len(levels),tests=len(rows),factors=sets,total=words)

def read(path):
    return [tuple(map(int,s))for s in Path(path).read_text().splitlines()]
def verify(path,high,binary):
    start=time.process_time();wall=time.monotonic()
    rows=read(path)
    levels=tuple(high)+(3,)*4+(2,)*binary
    t=len(high)+2
    summary=check(rows,levels,t)
    expected=math.prod(high)
    assert len(rows)==10*expected
    core={r[:len(high)+4]for r in rows}
    assert len(core)==9*expected
    ternary=check(sorted(core),levels[:len(high)+4],t)
    parts=Counter(r[:len(high)]for r in rows)
    assert len(parts)==expected and set(parts.values())=={10}
    smaller=[]
    for m in range(len(high)):
        l=tuple(high[m+1:])+(3,)*4+(2,)*binary
        sub=[r[m+1:]for r in rows if not any(r[:m+1])]
        assert len(sub)==10*math.prod(high[m+1:])
        smaller.append(check(sub,l,t-m-1))
    print(json.dumps(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        high=high,binary=binary,maximum=summary,ternary=ternary,slices=smaller,
        cpu=time.process_time()-start,wall=time.monotonic()-wall,rss_kb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)

def cell_capacity():
    """Exhaust every 10-row table of four ternary pairwise-independent
    columns, followed by every distinct binary cut up to complementation."""
    start=time.process_time();wall=time.monotonic()
    grid=list(it.product(range(3),repeat=2))+[(0,0)]
    a,b=map(tuple,zip(*grid))
    def ca(x,y,d):return len(set(zip(x,y,strict=True)))==d
    # Generate third columns as permutations within each row of the
    # 3 by 3 grid. The row whose first coordinate is 0 has four entries.
    perm=list(it.permutations([0,1,2]))
    four=sorted(set(it.permutations([0,0,1,2])))
    eligible=[]
    for first,m,l in it.product(four,perm,perm):
        c=first[:3]+m+l+first[3:]
        assert ca(a,c,9)
        if ca(b,c,9):eligible.append(c)
    shapes=Counter();count=0
    for x,y in it.permutations(eligible,2):
        if not ca(x,y,9):continue
        count+=1;choices=[]
        for u in it.product(range(2),repeat=9):
            r=(0,)+u
            if all(ca(r,c,6)for c in (a,b,x,y)):choices.append(r)
        largest=0
        for j in range(1,len(choices)+1):
            if not any(all(ca(r,s,4)for r,s in it.combinations(g,2))
                       for g in it.combinations(choices,j)):break
            largest=j
        shapes[len(choices),largest]+=1
    best=max(e[1]for e in shapes)
    assert len(eligible)==24 and count==136
    assert best==6 and shapes=={(6,6):8,(9,6):128}
    print(json.dumps(dict(test='10-row capacity',eligible=len(eligible),ordered=count,
        splitter_histogram=[[a,b,v]for(a,b),v in sorted(shapes.items())],
        maximum=best,cpu=time.process_time()-start,wall=time.monotonic()-wall,
        rss_kb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=Path('data/mixed/base55.txt'))
    p.add_argument('--high',type=int,nargs='+',default=[5,5])
    p.add_argument('--binary',type=int,default=6)
    a=p.parse_args()
    verify(a.input,a.high,a.binary)
    cell_capacity()
