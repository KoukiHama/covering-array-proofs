"""Alternative integer verifier at k=26. Standard library only.
Load the agreed 27 checker privately, changing the two dimension constants
before the first call. New equations are reconstructed from incidences.
Run short_audit.cpp first for completeness of the supplied representatives.
"""
import importlib.util
from pathlib import Path
from functools import cache
from collections import Counter,defaultdict
from itertools import combinations,product
import json,resource,time,sys,hashlib,argparse
HOME=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('isolated_checker',HOME.parents[1]/'27-columns/projection/experiments/recount27.py')
common=importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
k=common.K=common.LIMIT[1]=26
upper=common.max_count
C=common.C
def bound(key):
    t=key[0]
    if t=='SY':return C(19,2)*k*(k-1)
    if t=='J2':return C(19,2)*C(k,2)
    if t=='E':return 19*k
    if t=='AB':return C(19,2)*C(k,2)
    if t=='AD':return 3*C(19,3)
    if t=='SE':return k*C(19,2)
    if t=='I':return 19*C(k,key[2])
    if t=='W':return 19*3*C(k,3)
    if t=='S8':return k
    if t=='S8dbl':return C(19,key[1])*C(k,2)
    return upper(key)
common.max_count=bound

def translate(a,b):
    # Explicit index lists for the 56 unbalanced and 35 balanced cuts.
    short=sorted(sum(1<<i for i in group)for group in combinations(range(8),3))
    equal=sorted(sum(1<<i for i in group)for group in combinations(range(7),4))
    def sides(q,x):
        return [mask for i,mask in enumerate(q)if (x>>i)%2]
    out=sides(short,a)+sides(equal,b)
    assert len(out)==k-1
    return out

def features(a,b):
    v=translate(a,b)
    tally=Counter()
    tally['q']=sum(x.bit_count()==3 for x in v)
    for x,y in combinations(v,2):
        n=(x&y).bit_count()
        cells=sorted((n,x.bit_count()-n,y.bit_count()-n,8-(x|y).bit_count()))
        assert cells[0]>0
        tally[('T',*cells)]+=1
    # Invert the incidence relation by visiting the subsets of each side.
    by=[[]for _ in range(256)]
    for part in v:
        for mask in (part,255-part):
            t=mask
            while t:
                if t&(t-1):by[t].append(mask.bit_count())
                t=(t-1)&mask
    for bits,regions in enumerate(by):
        r=bits.bit_count()
        if r<2:continue
        j=1+len(regions)
        tally['L',r,j]+=1
        for size in regions:tally['Y',r,j,size]+=1
    return tuple(sorted(tally.items(),key=lambda p:repr(p[0])))

@cache
def short_table():
    if k==26:
        path=HOME/'certificates/cuts8.txt'
        digest='4192459a054fe6d5150ba29f40f6b8229e12178ae233376fe19f691a091353cc'
    else:
        assert k==25
        path=HOME/'certificates/cuts24.txt'
        digest='a95ca39ed6253abf24a83b7da6fd0d1d0ca525ae8bff1b024052dd1d92d4c82e'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    f=set();runs=0;weighted=0
    for line in path.read_text().splitlines():
        a,b,n,m=map(int,line.split())
        assert n*m==40320 and n>0
        f.add(features(a,b))
        weighted+=n;runs+=1
    if k==26:assert len(f)==3404 and runs==6704 and weighted==218192464
    else:assert runs==15596 and weighted==sum([417225900,114004800,8211000,228480,8820,3360,5320])
    values=defaultdict(dict)
    for i,vector in enumerate(sorted(f,key=repr)):
        key=('S8',1,i)
        values['mass'][key]=1
        for t,v in vector:
            if v:values[t][key]=v
    return values

class Replay(common.Recount):
    def __init__(self,h):
        super().__init__(h)
        self.parents=defaultdict(Counter)
        self.dom=defaultdict(set)
        self.possible=defaultdict(set)
        for deg,table in self.data.items():
            for key,cells in table.items():
                for word,s in cells.items():
                    self.dom[deg,sum(word)].add(s)
                    if deg!=3:continue
                    ones=sum(word)
                    for i,u in enumerate(word):
                        alt=word[:i]+(1-u,)+word[i+1:]
                        parent=s+cells[alt]
                        self.parents[ones-u,parent,u,s][key]+=s
                        self.possible[ones-u,parent,u].add(s)
    def rowgram(self,kind,e,f,w):
        assert f==0 and 0<=e<=k//2 and all(type(z)is int for z in w)
        if kind=='identity':
            assert self.h==0
            values=dict(zip(range(e,k-e+1),w,strict=True))
            d=Counter()
            for g,u in values.items():
                d['O',1,k,g]=u*u*common.matching(k,e,g,g,g)
                for key,m,z in self.H(g):
                    rev=k-g+m-z
                    if rev in values:d[key]=u*values[rev]*common.matching(k,e,g,rev,m)
            return common.primitive(d)
        assert kind=='anchor'
        values=dict(zip(range(e,min(20,k-e)+1),w,strict=True))
        d=Counter()
        for j,a in values.items():d['R',2,j]=2*a*a*common.matching(k,e,j,j,j)
        for key,m in self.u.items():
            for x,y in combinations(key[1:],2):
                if x in values and y in values:
                    d[key]+=2*values[x]*values[y]*common.matching(k,e,x,y,m)
        return common.primitive(d)
    def H(self,g):
        for m,z in product(range(g+1),range(k-g+1)):
            if m+z<=20:yield ('H',g,m+z,m),m,z
    def directed(self,key):
        name,*p=key
        rows=Counter()
        if name in ('SEa','SEb'):
            j,m,v=p
            n=m if v else j-m
            rows['SE',j,m,v]=1
            rows['O',2,j,m]=-((min(self.h,n)) if name=='SEa' else max(0,n-(k-self.h)))
        elif name=='SEsum':
            j,v=p
            for m in range(j+1):
                if m!=j*(1-v):rows['SE',j,m,v]=1
            rows['L',2,j,8 if v else 11]=-1
        elif name in ('ABmass','ABdrop','ABthird','SEthird'):
            if name=='ABmass':
                j,m,l=p
                rows['O',2,j,m]=-C(m,l)*C(j-m,2-l)
                for s in self.dom[2,l]:
                    if j==2 or s>=3:rows['AB',j,m,l,s]=1
            elif name=='ABdrop':
                j,l,s=p
                rows['B',j,s,l]=-1
                if s in self.dom[2,l]:
                    for m in range(l,j+l-1):rows['AB',j,m,l,s]=1
            else:
                if name=='ABthird':
                    l,s=p
                    for j in range(2,21):
                        if j>2 and s==2:continue
                        for m in range(l,j+l-1):rows['AB',j,m,l,s]=m-l
                else:
                    v,l=p
                    for j in range(3,21):
                        for m in range(j+1):
                            rows['SE',j,m,v]=C(m-v,l)*C(j-m-1+v,2-l)
                # Condition first on a cell in a triple. Distinguish each
                # of its three coordinates and forget that bit in the parent.
                for t,table in self.t.items():
                    for a,mass in table.items():
                        for pos in range(3):
                            if sum(a)-a[pos]!=l:continue
                            if name=='ABthird':
                                other=a[:pos]+(0,)+a[pos+1:]
                                if a[pos]!=1 or mass+table[other]!=s:continue
                            elif t[1+pos]!=8 or a[pos]!=v:continue
                            rows[t]-=C(mass,2)
        elif name in ('ADmass','ADone','ADtwo','ADpriv'):
            j,m,*tags=p
            if name=='ADmass':rows['O',2,j,m]=-17
            if name=='ADone':
                v,=tags
                amt=m if v else j-m
                rows['O',2,j,m]=-amt*(7 if v else 8)
                if self.h and amt:rows['SE',j,m,v]=1 if v else -1
            if name=='ADtwo':
                l,=tags
                for s in self.dom[2,l]:
                    if s>=3:rows['AB',j,m,l,s]=2-s
            if name=='ADpriv':
                l,=tags
                rows['AB',j,m,l,3]=-1
            for i in range(min(16,j)+1):
                for a in range(max(0,i-(j-m)),min(m,i)+1):
                    if name=='ADtwo':z=C(a,l)*C(i-a,2-l)
                    elif name=='ADone':z=a if v else i-a
                    elif name=='ADpriv':z=int(i==2 and a==l)
                    else:z=1
                    rows['AD',j,m,i,a]=z
        elif name=='ADnext':
            i,a=p
            rows['O',3,i,a]=-3
            for j in range(i,21):
                for m in range(a,a+j-i+1):rows['AD',j,m,i,a]=1
        elif name=='ADdrop':
            j,i=p
            rows['D',2,j,i]=-1
            for a in range(i+1):
                for m in range(a,a+j-i+1):rows['AD',j,m,i,a]=1
        else:raise ValueError(name)
        return dict(rows),0

    def conditioned(self,name,p):
        d=Counter()
        if name=='FSforced':
            assert k==26
            j,r=p
            assert (j,r)==(7,6)and self.h in (1,2)
            table=short_table()
            for x,q in table['q'].items():
                if q==r:
                    assert table['L',2,j].get(x)==1 and table['Y',2,j,3].get(x)==r
                    d[x]=1
            for key,(_,t,_,w,_)in self.profiles[j].items():d[key]=-w[8]
            return d,0
        j,m,*params=p
        group={t:v for t,v in self.profiles.get(j,{}).items()if v[0]==m}
        v=('O',2,j,m)
        if name=='Fmassm':
            d[v]=1
            for x in group:d[x]=-1
        elif name=='FBm':
            l,s=params
            d['AB',j,m,l,s]=1
            for x,(_,_,_,_,z)in group.items():d[x]=-z[s,l]
        elif name=='FDm':
            i,=params
            for l in range(i+1):
                if m>=l and j-m>=i-l:d['AD',j,m,i,l]=1
            for x,(_,_,D,_,_)in group.items():d[x]=-D[i]
        elif name in ('Ftcap','limit_m'):
            if name=='limit_m':
                assert k==26
                assert ((self.h<=2 and j>=8 and params==[4])or
                        (self.h==0 and j>=9 and params==[3]))
                sign=-1;u=params[0]
            else:
                sign=1;u=5 if self.h else 4
                for x,(_,t,_,_,_)in group.items():d[x]=t-u
            d[v]=sign*u
            for a in range(3):
                if C(m,a)*C(j-m,2-a)and 3 in self.dom[2,a]:d['AB',j,m,a,3]=-sign
        elif name in ('FSlo','FShi'):
            bit,=params
            d['SE',j,m,bit]=1
            cap=min(self.h,m if bit else j-m)if name=='FShi'else 0
            d[v]=-cap
            for x,(_,_,_,w,_)in group.items():d[x]=cap-w[8 if bit else 11]
        elif name=='FApriv':
            a,=params
            d['AD',j,m,2,a]=1
            for x,(_,_,_,_,z)in group.items():d[x]=-z[3,a]
        else:raise ValueError(name)
        return d,0

    def short_pairs(self,name,p):
        assert 1<=self.h<=k
        d=Counter()
        if name in ('SYcan','SYtwice'):
            j,m,s,*extra=p
            bit=extra[0]if extra else 1
            if name=='SYtwice':
                d['SY',j,m,s,1]=-1;d['J2',j,m,s]=2
            else:
                d['SY',j,m,s,bit]=1
                d['AB',j,m,1+bit,s]=-1
                if bit and self.h>=2:d['J2',j,m,s]=-1
        elif name in ('SYmass','SYshort'):
            j,m,*extra=p
            if name=='SYshort':
                for s in range(3,6):d['J2',j,m,s]=2
                d['SE',j,m,1]=-min(self.h-1,m-1)
            else:
                bit,=extra
                for s in range(3,6):d['SY',j,m,s,bit]=1
                d['SE',j,m,1]=1-m if bit else m-j
        elif name in ('SYcond','SYdup'):
            j,s=p
            v=short_table()['Y',2,j,s]
            if name=='SYcond':
                d.subtract(v)
                for m in range(1,j):
                    d['SY',j,m,s,0]=1
                    d['SY',j,m+1,s,1]=1
            else:
                if v:d['S8dbl',2,s,j]=-1
                for m in range(2,j+1):d['J2',j,m,s]=1
        elif name in ('SY0','SY1','J20','J21'):
            s,*rest=p
            twice=name.startswith('J2')
            bit=1 if twice else rest[0]
            mark=int(name[-1])
            for j in range(2,21):
                for m in range(1+bit,j+bit):
                    key=('J2',j,m,s)if twice else ('SY',j,m,s,bit)
                    d[key]=m-1-bit if mark else 1
            for key,table in (self.t if mark else self.p).items():
                for i,a in enumerate(key[1:3+mark]):
                    if a!=8:continue
                    for r,b in enumerate(key[1:3+mark]):
                        if i==r or (twice and (r<i or b!=8)):continue
                        part=[w for w in table if w[i]==1 and w[r]==bit]
                        if sum(table[w]for w in part)!=s:continue
                        for w in part:
                            if sum(w)==1+bit+mark:d[key]-=C(table[w],2)
        else:raise ValueError(name)
        return d,0

    def coefficient(self,tag):
        if tag=='exception':
            assert self.h>0
            return super().coefficient('short')
        if type(tag)==str:
            if tag=='Esum':return {('E',i):1 for i in range(k+1)},8*self.h
            if tag=='S8count':return short_table()['mass'],self.h
            if tag=='S8sum':
                d={p:-sum(w==8 for w in p[1:3])for p in self.p if p[-1]!=4}
                return d|short_table()['q'],0
            raise AssertionError(tag)
        name,*p=tag
        if name.startswith(('F','limit_m')):return self.conditioned(name,p)
        if name.startswith(('SY','J2')):return self.short_pairs(name,p)
        if name.startswith(('AD','AB','SE')):return self.directed(tag)
        d=Counter()
        if name in ('Hn','Hg','Hh','Ehi','Elo'):
            g,=p
            if name[0]=='H':
                for key,m,z in self.H(g):d[key]={'Hn':1,'Hg':m,'Hh':z}[name]
            d['O',1,k,g]=-{'Hn':18,'Hg':8*g,'Hh':9*(k-g)+self.h,
                'Ehi':min(g,self.h),'Elo':max(0,g+self.h-k)}[name]
            if self.h and name!='Hn':d['E',g]+=1
        elif name=='Hflag':
            j,m=p
            for g in range(k+1):
                if g>=m and k-g>=j-m:d['H',g,j,m]+=1
            d['O',2,j,m]=-2
        elif name=='Hflip':
            g,j,m=p
            rev=m+(k-g)-(j-m)
            assert g<rev<=k
            d['H',g,j,m]=1;d['H',rev,j,m]=-1
        elif name in ('Imass','Imom'):
            g,r,l=p
            for s in self.dom[r,l]:d['I',g,r,l,s]=s-1 if name=='Imom'else 1
            if name=='Imass':d['O',1,k,g]=-C(g,l)*C(k-g,r-l)
            else:
                for q,m,z in self.H(g):d[q]=-C(m,l)*C(z,r-l)
        elif name=='Iproj':
            r,l,s=p
            for g in range(l,k+1-r+l):d['I',g,r,l,s]=1
            for key,values in self.data[r].items():
                for bits,n in values.items():
                    if sum(bits)==l and n==s:d[key]-=n
        elif name=='Imark':
            l,s=p
            for g in range(l,k-1+l):d['I',g,2,l,s]=g-l
            for (o,t,u,x),values in self.parents.items():
                if (o,t,u)==(l,s,1):d.subtract(values)
        elif name=='Wmass':
            l,s,u,v=p
            d.subtract(self.parents[l,s,u,v])
            for g in range(k+1):
                if g>=l+u and k-g>=3-l-u:d['W',g,l,s,u,v]=1
        elif name=='Wlift':
            g,l,s,u=p
            n=(g-l if u==1 else k-g-(2-l))
            d['I',g,2,l,s]=-n
            if n:
                for v in self.possible[l,s,u]:d['W',g,l,s,u,v]=1
        elif name=='Wdown':
            g,l,v,u=p
            d['I',g,3,l,v]=-(l if u else 3-l)
            for s in self.dom[2,l-u]:
                if v in self.possible[l-u,s,u]:d['W',g,l-u,s,u,v]=1
        elif name=='S8T':
            d.update(short_table()[('T',*p)])
            for key,cells in self.t.items():
                for j,w in enumerate(key[1:4]):
                    if w==8 and sorted(n for a,n in cells.items()if a[j])==p:d[key]-=1
        elif name=='S8L':
            r,j=p
            d.update(short_table()['L',r,j])
            d['L',r,j,8]=-1
        elif name=='S8double':
            r,s=p
            for j in range(2,common.LIMIT[r]+1):
                if short_table()['Y',r,j,s]:d['S8dbl',r,s,j]=1
            d['P',8,8,s]=-C(s,r)
        elif name in ('S8Y','dbl1','dbl2'):
            r,s,j=p
            a=short_table()['Y',r,j,s]
            assert a
            if name=='S8Y':
                d.update(a)
                if self.h>=2:d['S8dbl',r,s,j]=-1
                if r==2:
                    for l in (1,2):d['B',j,s,l]=-1
                else:d['Z',r,s,j]=-1
            elif name=='dbl1':
                d.subtract(a)
                d['S8dbl',r,s,j]=2
            else:
                assert r==2
                d['S8dbl',r,s,j]=1;d['B',j,s,2]=-1
        else:return super().coefficient(tag)
        return dict(d),0

    def prove(self,prop,emit=None):
        for key in prop:
            t,z=common.freeze(json.loads(key));n=t if isinstance(t,str)else t[0]
            if n in ('exception','Ehi','S8Y','dbl1','dbl2'):assert z==1
            if n in ('SEb','Elo','ADpriv'):assert z==-1
            if n in ('SEa','SYcan','SYtwice','SYshort','limit_m','FShi','FSforced'):assert z==1
            if n in ('Fmassm','FBm','FDm','Ftcap','FSlo','FApriv'):assert z==-1
        return super().prove(prop,emit)

def audit(minimum):
    cases=[];st=time.process_time()
    for h in range(k,minimum-1,-1):
        rec=json.loads((HOME/f'certificates/p26/k26-h{h}.json').read_text(),object_pairs_hook=common.unique_pairs)
        assert set(rec)=={'k','h','rhs','floor','gap','negative','terms','proposal'}
        assert all(type(value) is int for key,value in rec.items() if key!='proposal')
        assert rec['k']==k and rec['h']==h
        out=Replay(h).prove(rec['proposal'])
        assert out['gap']>0 and all(rec[t]==v for t,v in out.items()),(h,out)
        cases.append(dict(h=h,**out))
    return dict(k=k,cases=cases,terms=sum(a['terms']for a in cases),cpu=time.process_time()-st,
        max_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    p=argparse.ArgumentParser()
    p.add_argument('--profiles',type=Path,required=True)
    common.PROFILE_DIR=p.parse_args().profiles
    print(json.dumps(audit(0),indent=1))
