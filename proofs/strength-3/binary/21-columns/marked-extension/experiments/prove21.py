"""Check that no 18-row binary strength-three array has 21 columns."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from itertools import product,combinations
from pathlib import Path
from hashlib import sha256
from math import comb
import json,sys,argparse,time,subprocess,os,resource
from robust_bound import algebra

ROOT=Path(__file__).resolve().parents[1]
def digest(p):return sha256(Path(p).read_bytes()).hexdigest()
def literal(p,n,k):
    rows=p.read_text('ascii').splitlines()
    assert len(rows)==n and all(len(a)==k and set(a)<={'0','1'}for a in rows)
    missing=[]
    for i,j,l in combinations(range(k),3):
        vals={a[i]+a[j]+a[l]for a in rows}
        for w in range(8):
            if f'{w:03b}'not in vals:missing.append(([i+1,j+1,l+1],f'{w:03b}'))
    return missing

def run(a):
    start=time.monotonic()
    out=a.directory.resolve()
    out.mkdir(parents=True,exist_ok=False)
    os.chdir(ROOT)
    assert a.jobs>=1
    files=['certificates/robust-graphs.txt','experiments/prove21.py','experiments/robust_bound.py',
           'src/deck.cpp','src/robust_extend.cpp']
    spec=Path(files[0])
    cc=os.environ.get('CXX','g++')
    flags=['-O3','-std=c++20']+(['-march=native']if a.native else [])
    meta=dict(loss=0,threads=a.jobs,compiler=subprocess.check_output([cc,'--version'],text=True).splitlines()[0],
        flags=flags,sources={s:digest(s)for s in files},arithmetic=algebra())
    for name in ['deck','robust_extend']:
        subprocess.run([cc,*flags,'src/'+name+'.cpp','-o',out/name],check=True)
    (out/'meta.json').write_text(json.dumps(meta,indent=1)+'\n')
    def tasks(k,t):
        name=f'{k}-{t}'
        destination=out/(name+'.rows')
        row=json.loads(subprocess.check_output([out/'deck',str(k),str(t),spec,destination],text=True))
        assert (row['width'],row['kind'])==(k,t)
        m=(6 if k==6 else 4)-int(t>0)
        assert (row['marks'],row['labelled'])==(m,comb(comb(k,2),m))
        values=destination.read_text().splitlines()
        assert len(values)==len(set(values))==row['exact']+row['deficient']
        assert all(s.startswith('0 'if i<row['exact']else'1 ')for i,s in enumerate(values))
        row['sha256']=digest(destination)
        if (k,t)==(8,1):
            pos=out/'positive.txt'
            hit=json.loads(subprocess.check_output([out/'robust_extend',destination,'977','978','8','1','20','0','0',pos]))
            assert hit['found']==1 and not literal(pos,18,20)
        return row
    def ext(q):
        k,t,l,r=q
        fname=out/f'{k}-{t}.rows'
        dest=out/f'possible-{k}-{t}-{l}.txt'
        args=[out/'robust_extend',fname,str(l),str(r),str(k),str(t),'21','0','0',dest]
        rec=json.loads(subprocess.check_output(args,text=True))
        assert (rec['width'],rec['kind'],rec['lo'],rec['hi'])==q
        assert (rec['budget'],rec['goal'],rec['symmetry'])==(0,21,0)
        if rec['found']:
            assert len(literal(dest,18,21))<=0
            raise ValueError(f'Unexpected feasible array at {dest}')
        assert rec['done']==r-l and rec['hit']==-1 and not dest.exists()
        if rec['leaves']:
            assert not literal(Path(str(dest)+'.control'),18,20)
        return rec
    results=[]
    tables={}
    planned=set();done=set()
    with (out/'pieces.jsonl').open('x')as log,ThreadPoolExecutor(a.jobs)as pool:
        make=[pool.submit(tasks,k,t)for k,t in [(7,0),(8,0),(8,1),(6,0),(7,1),(7,2),(6,1),(6,2),(8,2)]]
        search={}
        for make_job in as_completed(make):
            row=make_job.result()
            k,t,perfect=row['width'],row['kind'],row['exact']
            n=perfect
            tables[k,t]=row
            print('Generated',k,t,'checking',n,flush=True)
            i=0
            while i<n:
                stride=1 if k==6 else 8
                j=min(n,i+stride)
                assert j>i
                q=(k,t,i,j)
                assert q not in planned;planned.add(q)
                search[pool.submit(ext,q)]=q
                i=j
        for job in as_completed(search):
            rec=job.result();key=search[job]
            assert key not in done;done.add(key)
            print(json.dumps(rec,separators=(',',':')),file=log,flush=True)
            results.append(rec)
            if len(done)%500==0:print(len(done),'of',len(planned),'blocks',flush=True)
    assert planned==done and set(tables)==set(product([6,7,8],[0,1,2]))
    for (k,t),row in tables.items():
        n=row['exact']
        end=0
        for lo,hi in sorted((l,r)for i,j,l,r in done if (i,j)==(k,t)):
            assert end==lo<hi<=n;end=hi
        assert end==n and digest(out/f'{k}-{t}.rows')==row['sha256']
    totals={key:sum(r[key]for r in results)for key in
            'found done deficient graphs pairs edges nodes branches symmetry_cuts leaves cpu'.split()}
    assert totals['done']==16812 and not totals['found'] and totals['symmetry_cuts']==0
    assert totals['deficient']==0
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    meta.update(totals=totals,blocks=len(done),cases=[tables[k]for k in sorted(tables)],
       elapsed=time.monotonic()-start,root_filter=False,children_cpu=u.ru_utime+u.ru_stime,
       peak_child_kib=u.ru_maxrss)
    (out/'complete.json').write_text(json.dumps(meta,indent=1)+'\n')
    print('CHECKED',json.dumps(totals),flush=True)
    print('CHECKED: no CA(18;3,21,2).')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--jobs','-j',type=int,default=1)
    p.add_argument('--native',action='store_true')
    run(p.parse_args())
