"""Check graph classes and automorphism group orders by components."""
from itertools import combinations, permutations, product
from math import factorial, prod
from collections import Counter,defaultdict

def component(adj,part):
    # Degree partition followed by equitable refinement, then all orderings
    # within a cell. A complete or empty twin class has one ordering times n!.
    cells=[sorted(part)]
    while True:
        nxt=[]
        for cell in cells:
            q=defaultdict(list)
            for i in cell:q[tuple(len(adj[i].intersection(c))for c in cells)].append(i)
            for k in sorted(q):nxt.append(q[k])
        if len(nxt)==len(cells):break
        cells=nxt
    weight=1;choices=[]
    for c in cells:
        if all((adj[i]^adj[j])<={i,j} for i,j in combinations(c,2)):
            choices.append([c]);weight*=factorial(len(c))
        else:choices.append(permutations(c))
    best=None;aut=0
    for a in product(*choices):
        v=[x for t in a for x in t]
        code=tuple(sum((y in adj[x])<<i for i,y in enumerate(v))for x in v)
        if best is None or code<best:best=code;aut=0
        if code==best:aut+=weight
    return best,aut

def verify_graph(k,edges):
    adj=[set()for _ in range(k)]
    for x in edges:
        assert x.bit_count()==2 and 0<x<1<<k
        i,j=[q for q in range(k)if x>>q&1]
        assert i not in adj[j]
        adj[i].add(j);adj[j].add(i)
    assert all(adj)
    ords=[]
    unseen=set(range(k))
    while unseen:
        c={min(unseen)}
        while True:
            s=c.union(*(adj[i]for i in c))
            if s==c:break
            c=s
        unseen-=c
        ords.append(component(adj,c))
    mult=prod(factorial(n) for n in Counter(k for k,a in ords).values())
    return tuple(sorted(k for k,a in ords)),mult*prod(a for k,a in ords)
