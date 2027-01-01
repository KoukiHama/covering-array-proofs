"""Certificate checker for 19 by 27 using the Python standard library.
Inputs: 28 integer files and two profile lists. Rebuild the profile lists with
flags19.cpp as in verify27.py. Smaller covering bounds are mathematical inputs.
Does not import any code constructing or solving the relaxation.
"""
from collections import Counter,defaultdict
from functools import cache
from itertools import combinations,combinations_with_replacement,permutations,product
from math import comb,gcd
from pathlib import Path
import argparse,json,time,resource

ROOT=Path(__file__).resolve().parents[1]
K=27
# After discarding repeated row positions on agreeing columns.
LIMIT={1:K,2:20,3:16,4:14,5:12,6:11,7:11,8:11,9:11,10:11,11:11}

def freeze(t):
    if type(t) is list:
        return tuple(map(freeze,t))
    assert type(t) in (int,str), "only integer parameters and symbolic labels are allowed"
    return t

def unique_pairs(pairs):
    result=dict(pairs)
    assert len(result)==len(pairs), "duplicate JSON key"
    return result
def C(n,k):
    return comb(n,k) if 0<=k<=n else 0
def combs(j,r):
    return range(min(j,LIMIT[r])+1)
def joint(w,a,b):
    return min(w,a)>=8 and ((2<=b<=7) if w==a==9 else (3<=b<=5))
def linear(xs):
    d=Counter()
    for key,n in xs:
        if n:d[key]+=n
    return d
def primitive(d):
    g=gcd(*d.values())
    assert g>0
    return {k:x//g for k,x in d.items()if x}

@cache
def matching(n,d,p,q,u):
    # Pick the first unordered pair in the list; either 11 & 00 or 01 & 10.
    if d==0:return 1
    assert min(p,q,n-p,n-q)>=d
    same=u*(n-p-q+u)
    opposite=(p-u)*(q-u)
    f=matching(n-2,d-1,p-1,q-1,u-1)*same if same else 0
    g=matching(n-2,d-1,p-1,q-1,u)*opposite if opposite else 0
    return f-g

def coordinates(weights,intersections,q):
    v=tuple(weights[i]for i in q)
    return (*v,*(intersections[tuple(sorted(pair))]for pair in combinations(q,2)))

@cache
def projections(target):
    """Generate triple types by splitting every 2-column cell in two positive parts."""
    P={};T={}
    for x,y in combinations_with_replacement((8,9),2):
        for s in range(2,min(x,y)):
            if not joint(x,y,s):continue
            a,b,c,d=s,x-s,y-s,19-x-y+s
            P['P',x,y,s]=dict(zip(product((1,0),repeat=2),(a,b,c,d)))
            for numerators in product(*(range(1,n)for n in (a,b,c,d))):
                e,f,g,l=numerators
                z=e+f+g+l
                if not y<=z<=9:continue
                if not (joint(x,z,e+f)and joint(y,z,e+g)):continue
                pairs={(0,1):s,(0,2):e+f,(1,2):e+g}
                weights=(x,y,z)
                label=coordinates(weights,pairs,(0,1,2))
                if label!=min(coordinates(weights,pairs,q)for q in permutations(range(3))):continue
                tk=('T',*label,e)
                cells=(e,a-e,f,b-f,g,c-g,l,d-l)
                assert tk not in T and min(cells)>=1 and sum(cells)==19
                T[tk]=dict(zip(product((1,0),repeat=3),cells))
    return P,T
def projections_for(h):
    p,t=projections(K)
    def ok(key,n):return key[1:n+1].count(8)<=h and key[1:n+1].count(9)<=K-h
    return {k:v for k,v in p.items()if ok(k,2)}, {k:v for k,v in t.items()if ok(k,3)}

@cache
def flags(q,h):
    # A flag is indexed by its line number, before the short-count filter.
    file=PROFILE_DIR/f'flags{q}.txt'
    v=defaultdict(dict)
    prev=()
    for i,line in enumerate(file.read_text().splitlines()):
        a=tuple(map(int,line.split()))
        assert len(a)==36 and min(a)>=0 and a>prev
        prev=a
        width,n,m,p=a[:4]
        if n>h:continue
        assert 4<=width<=10 and 0<=p<=min(n,m) and 0<=n-p<=width-m
        D=a[4:15]
        assert sum(D)==17 and sum(i*r for i,r in enumerate(D))==8*width-m+n-2*p
        z={(s,l):a[15+7*l+s-3]for l in range(3)for s in range(3,10)}
        for l in range(3):
            assert sum(z[s,l]for s in range(3,10))==C(m,l)*C(width-m,2-l)
        t=sum(z[3,l]for l in range(3))
        assert q<=t<=D[2]
        counts={8:p,9:m-p,10:width-m-n+p,11:n-p}
        v[width]['F',q,i]=(m,t,D,counts,z)
    return v

@cache
def row_triples():
    # Of the k binary patterns a are constant and b,c,d have their odd
    # entries at each of the three positions. Pair agreements are a+b, etc.
    triples={}
    for a in range(LIMIT[3]+1):
        for b in range(K-a+1):
            for c in range(b,K-a-b+1):
                d=K-a-b-c
                if c<=d and a+d<=LIMIT[2]:triples['U',a+b,a+c,a+d]=a
    return triples

def max_count(key):
    t=key[0]
    if t in ('P','T'):return C(K,2 if t=='P' else 3)
    if t in ('U','private3'):return C(19,3)
    if t in ('O','R'):return C(19,key[1])
    if t=='F':return C(19,2)
    if t=='B':return C(19,2)*C(K,2)
    if t=='H':return 19*18
    r=key[1]
    if t=='Z':return C(19,r)*C(K,2)
    if t=='L':return C(19,r)*K
    if t=='D':return C(19,r)*(19-r)
    if t=='X':return C(19,r)*(19-r)*C(K,2)
    raise ValueError(key)

def parentcells(t):
    for a in combinations(range(3),2):
        cells=defaultdict(list)
        for row,n in t.items():
            cells[row[a[0]],row[a[1]]].append(n)
        for bits,v in cells.items():yield sum(bits),sum(v),v
def face(key):
    _,x,y,z,a,b,c,_=key
    return [(('P',x,y,a),z),(('P',x,z,b),y),(('P',y,z,c),x)]
def shift(r,j):
    return max(0,r-j)

class Recount:
    def __init__(self,h):
        self.h=h
        self.n={8:h,9:K-h}
        self.sides={i:self.n[min(i,19-i)]for i in range(8,12)if self.n[min(i,19-i)]}
        self.p,self.t=projections_for(h)
        self.data={2:self.p,3:self.t}
        self.u=row_triples()
        self.pcells={key:list(parentcells(t))for key,t in self.t.items()}
        self.profiles=flags(5 if not h else 6,h) if h<=2 else {}
    def gram(self,s,e,f,w):
        assert self.n[s]>0 and 0<=e<=s//2 and 0<=f<=(19-s)//2
        pairs=set()
        for _,x,y,a in self.p:
            if x==s:pairs.add((y,a))
            if y==s:pairs.add((x,a))
        assert len(pairs)==len(w)
        weight=dict(zip(sorted(pairs),w))
        answer=Counter()
        for arity,L in self.data.items():
            for key,cells in L.items():
                for order in permutations(range(arity)):
                    i,j=order[:2]
                    z=j if arity==2 else order[2]
                    if key[1+i]!=s:continue
                    value=1
                    for side,length,deg in [(1,s,e),(0,19-s,f)]:
                        v=[0,0,0]
                        for bits,c in cells.items():
                            if bits[i]!=side:continue
                            v[0]+=bits[j]*c;v[1]+=bits[z]*c;v[2]+=bits[j]*bits[z]*c
                        a,b,d=v
                        if side==1:value*=weight[key[1+j],a]*weight[key[1+z],b]
                        if min(a,b,length-a,length-b)<deg:
                            value=0;break
                        value*=matching(length,deg,a,b,d)
                    answer[key]+=value
        return primitive(answer)
    def rowgram(self,kind,e,f,w):
        assert f==0 and e in [0,1]
        d=Counter()
        if kind=='anchor':
            weights=dict(zip(range(e,21),w,strict=True))
            for j,a in weights.items():d['R',2,j]+=2*a*a*matching(K,e,j,j,j)
            for key,u in self.u.items():
                for i,j in permutations(range(1,4),2):
                    x,y=key[i],key[j]
                    if x>=e and y>=e:d[key]+=weights[x]*weights[y]*matching(K,e,x,y,u)
        else:
            assert kind=='identity' and self.h==0
            weights=dict(zip(range(e,K-e+1),w,strict=True))
            for x,a in weights.items():
                d['O',1,K,x]+=a*a*matching(K,e,x,x,x)
                for y,b in weights.items():
                    for m in range(max(0,x+y-K),min(x,y)+1):
                        j=K-x-y+2*m
                        if j<=20:d['H',x,j,m]+=a*b*matching(K,e,x,y,m)
        return primitive(d)
    def residual(self,q,j,name,*idx):
        assert self.h<=2 and q==(5 if self.h==0 else 6)and 3<=j<=20
        F=self.profiles.get(j,{})
        d=Counter()
        if name=='max':
            d['R',2,j]=q-1;d['Z',2,3,j]=-1
            for key,(_,t,*_)in F.items():d[key]+=t-q+1
        elif name=='priv':
            d['D',2,j,2]=1;d['Z',2,3,j]=-1
            for key,(_,t,D,*_)in F.items():d[key]+=t-D[2]
        elif name=='subset':
            mask,=idx
            li=[i for i in range(3)if mask>>i&1]
            for l in li:d['B',j,3,l]=-1
            for m in range(j+1):
                d['O',2,j,m]=min(q-1,sum(C(m,l)*C(j-m,2-l)for l in li))
            for key,(m,t,D,W,Z)in F.items():d[key]=sum(Z[3,l]for l in li)-d['O',2,j,m]
        elif name=='B':
            s,l=idx
            d['B',j,s,l]=1
            for key,(*_,Z)in F.items():d[key]=-Z[s,l]
        else:
            a,=idx
            assert name in ('D','O','L')
            d[name,2,j,a]=1
            for key,(m,t,D,W,Z)in F.items():
                if name=='D':d[key]=-D[a]
                if name=='L':d[key]=-W[a]
                if name=='O':d[key]=-int(m==a)
        return d
    def coefficient(self,tag):
        if tag=='short':
            assert self.h
            return {key:key[1:3].count(8)for key in self.p if key[-1]!=4},6*self.h
        name,*a=tag
        d=Counter()
        b=0
        if name=='gram':return self.gram(*a),0
        if name=='rowgram':return self.rowgram(*a),0
        if name=='profile':return self.residual(*a),0
        if name=='pairs':
            x,y=a
            for key in self.p:
                if key[1:3]==(x,y):d[key]=1
            b=self.n[x]*self.n[y] if x!=y else C(self.n[x],2)
        elif name in ('trace','joint'):
            # Trace inequality on weighted projected vectors minus an outer
            # product. Ordered off-diagonal terms occur twice.
            if name=='trace':
                w,z=a
                assert w*w<=z<=19*w
                diag=19*w-z
                b=(self.n[w]*diag)**2-18*self.n[w]*diag**2
                for key in self.p:
                    if key[1:3]==(w,w):d[key]=36*(19*key[3]-z)**2
            else:
                x,y,u,v=a
                mu={8:x,9:y}
                sh={8:u,9:v}
                assert min(x,y)>=0
                def item(w,z,t):return 19*t-w*z-sh[w]*sh[z]
                sums=[mu[w]*item(w,w,w)for w in self.n for _ in range(self.n[w])]
                assert sum(sums)>=0
                b=sum(sums)**2-18*sum(g*g for g in sums)
                for key in self.p:
                    _,w,z,t=key
                    d[key]=36*mu[w]*mu[z]*item(w,z,t)**2
        elif name in ('mass','first','second','third'):
            r,=a;deg=['mass','first','second','third'].index(name)
            for j in range(LIMIT[r]+1):d['R',r,j]=C(j,deg)
            if deg==0:b=C(19,r)
            elif deg==1:b=sum(n*C(s,r)for s,n in self.sides.items())
            else:
                for key,cells in self.data[deg].items():d[key]=-sum(C(n,r)for n in cells.values())
        elif name=='drop':
            r,c=a
            for j in range(c,LIMIT[r]+1):d['R',r,j]=r
            for j in range(c,LIMIT[r-1]+1):d['R',r-1,j]=-(19-r+1)
        elif name in ('cell','Ocell'):
            r=a[0];l=None if name=='cell'else a[1]
            d[('R',r,2)if l is None else ('O',r,2,l)]=1
            for key,cells in self.p.items():d[key]=-sum(v==r and (l is None or sum(word)==l)for word,v in cells.items())
        elif name=='TP':
            p,w=a
            d[p]=-(self.n[w]-p[1:3].count(w))
            for key in self.t:d[key]=face(key).count((p,w))
        elif name=='orient':
            r,j=a
            for m in range(j+1):d['O',r,j,m]=1
            if r==1:
                assert j==K
                b=19
            else:d['R',r,j]=-1
        elif name=='Omom':
            r,deg,l=a
            assert 1<=deg<=3 and 0<=l<=deg
            for j in ([K]if r==1 else range(LIMIT[r]+1)):
                for m in range(j+1):d['O',r,j,m]=C(m,l)*C(j-m,deg-l)
            if deg==1:b=sum(C(s,r)*n for s,n in self.sides.items()if (s<10)==l)
            else:
                for key,cells in self.data[deg].items():
                    d[key]=-sum(C(n,r)for word,n in cells.items()if sum(word)==l)
        elif name in ('r3edge','r3all','explicit','C3j'):
            j=a[0]
            for key,i in self.u.items():
                m=key[1:].count(j)
                if name=='r3edge':d[key]=m
                if name=='r3all' and i==j:d[key]=1
                if name=='explicit' and i==a[1]:d[key]=-m
                if name=='C3j' and i==2:d['private3',key]=m
            if name=='r3edge':d['R',2,j]=-17
            if name=='r3all':d['R',3,j]=-1
            if name=='explicit':d['D',2,j,a[1]]=1
            if name=='C3j':d['Z',2,3,j]=-1
        elif name=='C3':
            key,=a
            assert self.u[key]==2
            d['private3',key]=1;d[key]=-1
        elif name in ('Zmom','B0','B1'):
            if name=='Zmom':
                r,s,m=a;l=None
                assert 2<=r<=s<=9 and m in (0,1)
                for j in range(2,(2 if r==s else LIMIT[r])+1):
                    d['Z',r,s,j]=C(j-2,m)
            else:
                s,l=a;r=2;m=int(name=='B1')
                for j in range(2,3 if s==2 else 21):
                    d['B',j,s,l]=C(j-2,m)
            if m==0:
                for key,cells in self.p.items():
                    d[key]=-C(s,r)*sum(u==s and (l is None or sum(w)==l)for w,u in cells.items())
            else:
                for key,items in self.pcells.items():
                    d[key]=-sum(C(h,r)for o,v,pieces in items if v==s and (l is None or l==o)for h in pieces)
        elif name=='Bori':
            j,l=a
            for s in range(2 if j==2 else 3,10):d['B',j,s,l]=1
            for m in range(j+1):d['O',2,j,m]=-C(m,l)*C(j-m,2-l)
        elif name=='Bsize':
            j,s=a
            d['Z',2,s,j]=-1
            for l in range(3):d['B',j,s,l]=1
        elif name=='Zdrop':
            r,s,c=a
            assert c>2 and s>r
            for j in range(c,LIMIT[r]+1):d['Z',r,s,j]=r
            for j in range(c,LIMIT[r-1]+1):d['Z',r-1,s,j]=r-1-s
        elif name=='Zsum':
            r,j=a
            for s in range(r if j==2 else r+1,10):d['Z',r,s,j]=1
            d['R',r,j]=-C(j,2)
        elif name=='private':
            if len(a)==1:
                j,=a;d['Z',2,3,j]=1
                d['R',2,j]=-min(17,C(j,2)if self.h else j*j//4)
            else:
                r,j=a;d['Z',r,r+1,j]=1;d['D',r,j,2]=-1
        elif name in ('Dmass','Dfirst','Dsecond'):
            r,j=a
            deg=['Dmass','Dfirst','Dsecond'].index(name)
            for i in combs(j,r+1):d['D',r,j,i]=C(i,deg)
            if deg==0:d['R',r,j]=r-19
            if deg==1:
                for w in self.sides:
                    if w>=r:d['L',r,j,w]=r-w
            if deg==2 and j>=2:
                for s in range(r+1,10):d['Z',r,s,j]=r-s
        elif name=='Dnext':
            r,i=a
            for j in range(i,LIMIT[r]+1):d['D',r,j,i]=1
            d['R',r+1,i]=-r-1
        elif name=='Xij':
            r,j,i=a
            for s in range(r+1+int(i!=2),10):d['X',r,j,i,s]=1
            d['D',r,j,i]=-C(i,2)
        elif name=='Xsi':
            r,i,s=a
            for j in range(i,LIMIT[r]+1):d['X',r,j,i,s]=1
            d['Z',r+1,s,i]=-r-1
        elif name=='Xsj':
            r,j,s=a
            for i in combs(j,r+1):
                if i>=2 and (s>r+1 or i==2):d['X',r,j,i,s]=1
            d['Z',r,s,j]=r-s
        elif name in ('forgetL','maxL','massL','orientedL'):
            r,j=a[:2]
            counts=[w for w in self.sides if w>=r]
            if name=='forgetL':
                for w in counts:d['L',r,j,w]=1
                d['R',r,j]=-j
            elif name=='maxL':
                w=a[2]
                d['L',r,j,w]=1;d['R',r,j]=-min(j,self.sides[w])
            elif name=='massL':
                q=a[2]
                for w in counts:
                    if min(w,19-w)==q:d['L',r,j,w]=1
                d['R',r,j]=-self.n[q]
            else:
                v=a[2]
                for w in counts:
                    if (w<10)==v:d['L',r,j,w]=1
                for m in range(j+1):d['O',r,j,m]=-m if v else m-j
        elif name=='Lproj':
            r,w,m=a
            assert w in self.sides and 0<=m<=2
            for j in range(1,LIMIT[r]+1):d['L',r,j,w]=C(j-1,m)
            if not m:b=self.sides[w]*C(w,r)
            else:
                for key,cells in self.data[m+1].items():
                    for word,n in cells.items():
                        d[key]-=C(n,r)*sum((x if one else 19-x)==w for x,one in zip(key[1:],word))
        elif name in ('Hn','Hg','Hh'):
            assert self.h==0
            g,=a
            for i in range(g+1):
                for z in range(K-g+1):
                    if i+z<=20:
                        d['H',g,i+z,i]=dict(Hn=1,Hg=i,Hh=z)[name]
            d['O',1,K,g]=-dict(Hn=18,Hg=8*g,Hh=9*(K-g))[name]
        elif name=='Hflag':
            assert self.h==0
            j,m=a
            for g in range(m,m+K-j+1):d['H',g,j,m]=1
            d['O',2,j,m]=-2
        elif name=='Hflip':
            assert self.h==0
            g,j,m=a
            y=2*m+K-j-g
            assert y>g
            d['H',g,j,m]=1;d['H',y,j,m]=-1
        else:raise ValueError(tag)
        return dict(d),b

    def prove(self,prop,emit=None):
        d=Counter()
        b=0
        seen=set()
        for encoded,n in prop.items():
            tag,sign=freeze(json.loads(encoded))
            assert type(n) is int and n>0 and type(sign) is int and sign in [-1,1]
            assert (tag,sign) not in seen;seen.add((tag,sign))
            name=tag if type(tag)==str else tag[0]
            if name in ('private','maxL','massL','C3','drop','Zdrop','short'):assert sign==1
            if name in ('cell','Ocell','profile','gram','rowgram','trace','joint'):assert sign==-1
            row,rhs=self.coefficient(tag)
            assert type(rhs) is int and all(type(v) is int for v in row.values())
            if emit is not None:emit(encoded,sign,row,rhs)
            b+=n*sign*rhs
            for k,v in row.items():d[k]+=n*sign*v
        neg={k:v for k,v in d.items()if v<0}
        low=sum(v*max_count(k)for k,v in neg.items())
        return dict(rhs=b,negative=len(neg),floor=low,gap=low-b,terms=len(prop))

def check_case(certs,h):
    rec=json.loads((certs/f'k27-h{h}.json').read_text(),object_pairs_hook=unique_pairs)
    assert set(rec)=={'k','h','rhs','floor','gap','negative','terms','proposal'}
    assert all(type(v) is int for k,v in rec.items() if k!='proposal')
    assert rec['k']==K and rec['h']==h
    data=Recount(h).prove(rec['proposal'])
    assert data['gap']>0 and all(v==rec[k]for k,v in data.items()),(h,data,{k:rec[k]for k in data})
    return dict(h=h,**data)

def audit(certs):
    start=time.process_time()
    cases=[check_case(certs,h) for h in range(28)]
    return dict(k=K,terms=sum(t['terms']for t in cases),cases=cases,cpu=time.process_time()-start,
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

if __name__=='__main__':
    if not __debug__:raise SystemExit('requires assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--certs',type=Path,default=ROOT/'certificates/p27')
    parser.add_argument('--profiles',type=Path,required=True)
    options=parser.parse_args()
    PROFILE_DIR=options.profiles
    print(json.dumps(audit(options.certs),indent=1))
