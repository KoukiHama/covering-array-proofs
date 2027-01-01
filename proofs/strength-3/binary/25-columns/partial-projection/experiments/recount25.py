"""Standard-library arithmetic checker, with a private copy of the 26 model.
The profile-independent exclusions reuse the same double counts. The
admissible cut set and required moment counts depend on the number of factors.
Local graph-search bounds from 26 factors are not applicable at 25.
"""
import importlib.util
from pathlib import Path
import argparse,time,json,resource
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('private25',ROOT.parents[1]/'26-columns/projection/experiments/recount26.py')
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
core.k=core.common.K=core.common.LIMIT[1]=25
core.HOME=ROOT

class Check25(core.Replay):
    def coefficient(self,tag):
        if isinstance(tag,tuple) and tag[0]=='tangent':
            _,width,marked,a=tag
            assert 2<=marked<=width<=20 and 1<=a<min(marked,self.h)
            d={('SE',width,marked,1):-2*a,('O',2,width,marked):a*a+a}
            for sz in [3,4,5]:d['J2',width,marked,sz]=2
            return d,0
        return super().coefficient(tag)
    def prove(self,prop,emit=None):
        for label in prop:
            tag,sign=core.common.freeze(json.loads(label))
            if isinstance(tag,tuple) and tag[0]=='tangent':assert sign==-1
        return super().prove(prop,emit)
core.Replay=Check25

def replay(folder,minimum=7):
    now=time.process_time()
    cases=[]
    for h in range(25,minimum-1,-1):
        d=json.loads((folder/f'k25-h{h}.json').read_text(),object_pairs_hook=core.common.unique_pairs)
        assert all(type(d[t]) is int for t in ('k','h','floor','rhs','gap','negative','terms'))
        assert d['k']==25 and d['h']==h and not d.get('width')and not d.get('nine')
        assert d['profile']==0 and h>=3 and d.get('slices',1)==1
        v=core.Replay(h).prove(d['proposal'])
        assert all(d[t]==u for t,u in v.items()) and v['gap']>0
        cases.append(dict(h=h,**v))
    return dict(k=25,minimum=minimum,cases=cases,terms=sum(t['terms']for t in cases),
        cpu=time.process_time()-now,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=ROOT/'certificates/p25')
    a=p.parse_args()
    print(json.dumps(replay(a.folder),indent=1))
