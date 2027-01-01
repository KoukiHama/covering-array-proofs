"""Independent replay of the 25-factor *partial* obstruction.
The bounds on smaller binary arrays are external inputs, as in verify26.
No local decision search is needed by the initial h>=7 certificates."""
import sys,argparse,subprocess,json,os,time,resource,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S26=Path('../../26-columns/projection')
S27=Path('../../27-columns/projection')
sys.path.insert(0,str((ROOT/S27/'experiments').resolve()))
from verify27 import kk
def check(o):
    start=time.monotonic();cpu=time.process_time()
    dest=o.dest.resolve();dest.mkdir(parents=True)
    os.chdir(ROOT)
    cc=os.environ.get('CXX','g++')
    flags=['-O3','-std=c++20','-DSIDE_LENGTH=24']+(['-march=native']if o.native else [])
    exe=dest/'cuts'
    subprocess.run([cc,*flags,S26/'src/short_audit.cpp','-o',exe],check=True)
    assert [q for q in range(25)if q+35-kk(q)>=24]==list(range(7))
    audit=json.loads(subprocess.check_output([exe,'certificates/cuts24.txt']))
    assert audit['unique']==15596 and audit['total']==[417225900,114004800,8211000,228480,8820,3360,5320]
    assert audit['images']==628830720
    r=json.loads(subprocess.check_output([sys.executable,'-I','experiments/recount25.py']))
    assert [i['h']for i in r['cases']]==list(range(25,6,-1))
    assert all(t['gap']>0 for t in r['cases'])
    assert sum(t['terms']for t in r['cases']if t['h']>=8)==68644
    assert sum(t['terms']for t in r['cases']if t['h']>=7)==84933
    reports=dict(compiler=subprocess.check_output([cc,'--version'],text=True).splitlines()[0],
        flags=flags,short=audit,arithmetic=r)
    files=[Path(f'certificates/p25/k25-h{i}.json')for i in range(7,26)]
    files+=[Path('certificates/cuts24.txt'),Path('experiments/partial25.py'),Path('experiments/recount25.py'),
            S26/'src/short_audit.cpp',S26/'experiments/recount26.py',
            S27/'experiments/recount27.py',S27/'experiments/verify27.py',S27/'experiments/check_marks19.py']
    reports['sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    reports.update(cpu=time.process_time()-cpu+u.ru_utime+u.ru_stime,wall=time.monotonic()-start,peak_kib=u.ru_maxrss)
    (dest/'complete.json').write_text(json.dumps(reports,indent=1)+'\n')
    print('Partial result only. Excluded h = 7 through 25 with',r['terms'],'multipliers. Cases 0 through 6 are outside this proof.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--native',action='store_true')
    check(p.parse_args())
