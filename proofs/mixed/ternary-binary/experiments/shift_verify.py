"""Pure Python verifier of the finite hypothesis for arbitrary strengths.
Rows and shift vectors are literal. No SAT or search imports."""
import itertools as it,math,json,sys,time,resource,argparse
from pathlib import Path

def project(rows,L,t):
    total=0
    for sub in it.combinations(range(len(L)),t):
        size=math.prod(L[j]for j in sub)
        assert len(set(tuple(row[j]for j in sub)for row in rows))==size
        total+=size
    return total

def read(path):
    data=json.loads(path.read_text())
    assert set(data)=={'base','steps'}
    b,s=[list(map(tuple,data[p]))for p in ('base','steps')]
    assert len(b)==10 and len(s)>0
    m=len(b[0])-4;L=(3,)*4+(2,)*m
    assert m>=1 and all(len(r)==len(L)and all(type(u)is int and 0<=u<k for u,k in zip(r,L)) for r in b+s)
    return L,b,s

def add(x,y,L):
    return tuple((u+v)%k for u,v,k in zip(x,y,L,strict=True))
def proof(path):
    start=time.process_time();wall=time.monotonic()
    L,b,s=read(path);V=set(b);log=[]
    for d in range(len(L)-1):
        if d:V={add(x,y,L)for x in V for y in s}
        total=project(V,L,d+2)
        z=set(x[:4]for x in V)
        if d==0:assert len(z)==9
        pure=project(z,(3,)*4,d+2)if d<=2 else 0
        log.append(dict(d=d,distinct=len(V),checks=total,pure=pure))
    assert len(V)==math.prod(L)
    print(json.dumps(dict(file=str(path),minimum=len(s),binary=len(L)-4,log=log,cpu=time.process_time()-start,
         wall=time.monotonic()-wall,rss_kb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)
def example(path,sizes,bits,output):
    L,b,s=read(path)
    assert all(i>=len(s)for i in sizes)and 0<=bits<=len(L)-4
    if bits==0:b=sorted({r[:4]for r in b})
    if bits==0:s=[r[:4] for r in s];L=L[:4]
    with output.open('x')as f:
        for high in it.product(*(range(i)for i in sizes)):
            total=tuple(0 for _ in L)
            for u in high:total=add(total,s[u%len(s)],L)
            for row in b:
                low=add(total,row,L)
                f.write(' '.join(map(str,high+low[:4+bits]))+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    a=argparse.ArgumentParser()
    a.add_argument('file',type=Path,nargs='+');a.add_argument('--sizes',type=int,nargs='+')
    a.add_argument('--binary',type=int,default=1);a.add_argument('--output',type=Path)
    opt=a.parse_args()
    for p in opt.file:proof(p)
    if opt.sizes:
        assert len(opt.file)==1 and opt.output
        example(opt.file[0],opt.sizes,opt.binary,opt.output)
