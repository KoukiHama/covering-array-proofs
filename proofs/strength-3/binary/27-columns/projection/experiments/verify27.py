"""Verify the projection certificates, assuming the documented smaller bounds."""
from pathlib import Path
from hashlib import sha256
from math import comb,factorial
from itertools import combinations
from check_marks19 import verify_graph
import os,subprocess,sys,json,time,argparse,resource
ROOT=Path(__file__).resolve().parents[1]

def checkgraphs(file,marks):
    mass=0;seen=set()
    for l in file.read_text().splitlines():
        q,k,n,*g=map(int,l.split())
        if q!=marks:continue
        assert 1<=k<=2*q and len(g)==q
        s,aut=verify_graph(k,g)
        assert s not in seen and n==aut and factorial(k)%n==0
        seen.add(s);mass+=comb(2*q,k)*factorial(k)//n
    assert mass==comb(comb(2*marks,2),marks)
    return dict(graphs=len(seen),labelled=mass)

def kk(q):
    a=sorted(combinations(range(8),5),key=lambda s:sum(1<<i for i in s))
    return len({r for s in a[:q]for r in combinations(s,4)})
def upper(witness=ROOT/'data/upper27.txt'):
    a=witness.read_text().splitlines()
    assert len(a)==20 and all(len(r)==27 and set(r)<={'0','1'}for r in a)
    count=sum(len({r[i]+r[j]+r[k]for r in a})for i,j,k in combinations(range(27),3))
    assert count==8*comb(27,3)==23400
    # An independent check via intersections of positive and negative masks.
    full=(1<<len(a))-1
    one=[sum((int(row[c])<<r) for r,row in enumerate(a)) for c in range(27)]
    for x,y,z in combinations(one,3):
        for u in (x,x^full):
            for v in (y,y^full):
                for w in (z,z^full):
                    assert u & v & w
    return count

def run(a):
    dest=a.folder.resolve()
    os.chdir(ROOT)
    dest.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    assert [q for q in range(27)if q+35-kk(q)>=26]==[0,1,2,3,6]
    assert comb(6,3)==20<25
    cc=os.environ.get('CXX','g++')
    flags=['-std=c++20','-O3']+(['-march=native']if a.native else [])
    metadata=dict(compiler=subprocess.check_output([cc,'--version'],text=True).splitlines()[0],
                  flags=flags,upper=upper(),classes={})
    graphfile=Path('certificates/marks19.txt')
    exe=dest/'flags19'
    subprocess.run([cc,*flags,'src/flags19.cpp','-o',exe],check=True)
    for q,h in ((5,0),(6,2)):
        r=checkgraphs(graphfile,q)
        p=dest/f'flags{q}.txt'
        info=json.loads(subprocess.check_output([exe,graphfile,str(q),str(h),p],text=True))
        assert r['graphs']==info['graphs'] and info['marks']==q and info['short_cap']==h
        assert info['stop']==(11 if q==5 else 10)
        wanted=p.read_bytes()
        expected={5:(2729,'66e376f995d1c28250e706bec74eb38b99ac6e97c9492d95907fc598891fa2c9'),
                  6:(13182,'45e7e6a16a7184d0127fbb5ac24c681327d67f1511439fab70ee46739e3a238d')}
        assert len(wanted.splitlines())==info['distinct']==expected[q][0]
        assert sha256(wanted).hexdigest()==expected[q][1]
        r.update(info);r['hash']=sha256(wanted).hexdigest()
        print('Profile check',q,r,flush=True)
        metadata['classes'][q]=r
    report=json.loads(subprocess.check_output([sys.executable,'-I','experiments/recount27.py','--profiles',str(dest)],text=True))
    assert sorted(r['h']for r in report['cases'])==list(range(28)) and report['terms']==8702
    metadata['recount']=report
    metadata['elapsed']=time.monotonic()-start
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata['child_cpu']=r.ru_utime+r.ru_stime
    metadata['peak_child_kib']=r.ru_maxrss
    sources=[*Path('certificates/p27').glob('*.json'),graphfile,
        Path('data/upper27.txt'),Path('src/flags19.cpp')]+[Path('experiments/'+v+'.py')for v in
            ('verify27','check_marks19','recount27')]
    metadata['sources']={str(p):sha256(p.read_bytes()).hexdigest()for p in sorted(sources)}
    (dest/'complete.json').write_text(json.dumps(metadata,indent=1)+'\n')
    print('CHECKED 28 integer contradictions and the 20-row witness, given smaller CAN bounds.',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions must be enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('--native',action='store_true')
    run(p.parse_args())
