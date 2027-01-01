"""Recompute all the finite premises for k=26, conditional on the smaller
covering-array bounds stated in the proof. No SAT or LP libraries needed.
Use a fresh output directory. Run the root verifier for the 18-row lemma.
"""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from math import comb
from collections import Counter
import os,sys,subprocess,resource,time,argparse,json
ROOT=Path(__file__).resolve().parents[1]
SHARED=Path('../../27-columns/projection')
sys.path.insert(0,str((ROOT/SHARED/'experiments').resolve()))
from verify27 import checkgraphs,kk
def sha(file):return sha256(Path(file).read_bytes()).hexdigest()

def complete(file):
    a=Path(file).read_text().splitlines()
    assert len(a)==20 and all(len(x)==26 and set(x)<=set('01')for x in a)
    n=0
    for x,y,z in combinations(zip(*a),3):
        t=set(zip(x,y,z))
        assert len(t)==8
        n+=len(t)
    assert n==8*comb(26,3)==20800
    assert a==[row[:26] for row in (SHARED/'data/upper27.txt').read_text().splitlines()]
    return n

def certify(args):
    assert __debug__
    started=time.monotonic();cpu=time.process_time()
    folder=args.dest.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    os.chdir(ROOT)
    cc=os.environ.get('CXX','g++')
    flags=['-std=c++20','-O3']+(['-march=native']if args.native else [])
    def build(stem,variant=None,defs=()):
        target=folder/(variant or stem)
        src=(SHARED if stem=='flags19' else Path('.'))/'src'/(stem+'.cpp')
        subprocess.run([cc,*flags,*('-D'+d for d in defs),src,'-o',target],check=True)
        return target
    g=Path('certificates/marks19.txt')
    graphs={q:checkgraphs(g,q)for q in [4,5,6]}
    assert comb(6,3)<24 and [q for q in range(26)if q+35-kk(q)>=25]==list(range(7))
    stats=dict(compiler=subprocess.check_output([cc,'--version'],text=True).splitlines()[0],
        flags=flags,graphs=graphs,covered=complete('data/upper26.txt'),recheck=args.direct,profiles={},local={})
    print('Orbit counts checked',graphs,flush=True)
    audit=build('short_audit')
    result=json.loads(subprocess.check_output([audit,'certificates/cuts8.txt']))
    assert result['unique']==6704 and sum(result['total'])==218192464
    stats['cuts8']=result
    print('Short-side slices checked',result['unique'],flush=True)
    binary=build('flags19')
    for q,n in [(5,22947),(6,13182)]:
        fresh=folder/f'flags{q}.txt'
        result=json.loads(subprocess.check_output([binary,g,str(q),'2',fresh]))
        assert result['marks']==q and result['graphs']==graphs[q]['graphs']
        assert result['stop']==16-q and result['short_cap']==2 and result['distinct']==n
        expected={5:'0f2691ea2522a355c9e4aab1c89098a5b057e68a1407f1a2a396eaca8be6408e',
                  6:'45e7e6a16a7184d0127fbb5ac24c681327d67f1511439fab70ee46739e3a238d'}
        assert sha(fresh)==expected[q]
        result['sha256']=sha(fresh)
        stats['profiles'][q]=result
        print('Profile lists checked',q,n,flush=True)
    for q,j,u,stop,number,ref in [
          (5,8,2,11,3389,'b82ec71afb2860acd32864342945049c188fb7a41166a0f8af7300f423002ca1'),
          (4,9,0,16,9938,'a77dd3cf6eaacc1ed56376fb0f92467c5a125cce14873478769a845ece8f62f3')]:
        defs=['MARKS_CATALOG',f'MARKS_MIN_WIDTH={j}']
        if q==4:defs.append('MARKS_EXACT=4')
        cat=build('marks19',f'generate{q}',defs)
        raw=folder/f'input{q}.dump'
        with raw.open('wb')as out:
            p=subprocess.run([cat,g,str(q),str(stop),str(u)],check=True,stdout=out,stderr=subprocess.PIPE)
        rows=[];summaries=[]
        for line in raw.read_text().splitlines(True):
            if line.startswith('R '):
                z=list(map(int,line.split()[1:]))
                assert j<=z[0]<stop and len(z)==18 and all(0<=w<1<<z[0]for w in z[1:])
                rows.append(line)
            else:
                record=json.loads(line)
                assert record['m']==q and record['id']==len(summaries)
                assert record['limit']==stop and max(record['best'])<stop and record['allowed']==u
                summaries.append(record)
        assert len(summaries)==graphs[q]['graphs']
        local=json.loads(p.stderr)
        assert number==local['unique']==len(rows)==len(set(rows))
        recs=folder/f'input{q}.txt'
        rows.sort();recs.write_text(''.join(rows))
        assert sha(recs)==ref
        local.update(source=ref,graph_nodes=sum(s['nodes']for s in summaries),graph_cpu=sum(s['cpu']for s in summaries))
        print('Regenerated',number,'inputs with',q,'marks',flush=True)
        defs=['LINK_SHORT']if u else []
        if args.direct:defs.append('LINK_TEST')
        link=build('link19',f'link{q}',defs)
        if q==4:
            ctrl=json.loads(subprocess.check_output([link,'data/star19-control.txt','22','0','1','1','0']))
            assert ctrl['hit']==1 and not ctrl['cut']
            stats['control']=ctrl
        log=folder/f'link{q}.jsonl'
        with log.open('wb')as out:
            subprocess.run([link,recs,'26','0',str(number),'1','0'],stdout=out,check=True)
        total=Counter()
        with log.open()as f:
            for i,(r,y)in enumerate(zip(rows,map(json.loads,f),strict=True)):
                w=int(r.split()[1])
                assert (y['k'],y['j'],y['case'],y['limit'],y['hit'],y['cut'])==(26,w,i,0,0,0)
                assert not y['witness']
                assert y['pairs']==(comb(y['vertices'],2)if y['vertices']>=26-w else 0)
                for t in ['vertices','pairs','nodes','edges','branches','hit','cut','cpu']:total[t]+=y[t]
        local['extensions']=dict(total)
        stats['local'][q]=local
        print('Exhausted',q,local['extensions'],flush=True)
    counts=json.loads(subprocess.check_output([sys.executable,'-I','experiments/recount26.py','--profiles',str(folder)]))
    stats['arithmetic']=counts
    assert [r['h']for r in counts['cases']]==list(reversed(range(27)))
    assert counts['terms']==98218 and all(r['gap']>0 for r in counts['cases'])
    sources=[*Path('certificates/p26').glob('*.json'),g,
        SHARED/'src/flags19.cpp',SHARED/'data/upper27.txt',Path('certificates/cuts8.txt'),
        Path('data/upper26.txt'),Path('data/star19-control.txt'),Path('src/marks_catalog.hpp'),
        *[Path('src/'+s+'.cpp')for s in ['short_audit','marks19','link19']],
        *[Path('experiments/'+s+'.py')for s in ['verify26','recount26']]+[SHARED/'experiments'/(s+'.py')for s in ['verify27','check_marks19','recount27']]]
    stats['sha256']={str(p):sha(p)for p in sorted(sources)}
    stats['elapsed']=time.monotonic()-started
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    stats['total_cpu']=time.process_time()-cpu+usage.ru_utime+usage.ru_stime
    stats['peak_child_kib']=usage.ru_maxrss
    (folder/'complete.json').write_text(json.dumps(stats,indent=1)+'\n')
    print('CHECKED 27 exclusions together with the 20-row witness, given smaller CAN bounds.',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--direct',action='store_true',help='add literal tests of every graph pair')
    p.add_argument('--native',action='store_true')
    certify(p.parse_args())
