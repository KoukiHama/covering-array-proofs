// Exact upper bounds for the number of size-three cells through a row pair.
// The graph consists of selected edges; unselected size-three cells are allowed.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>
#include <sstream>
#include <stdexcept>
#include <vector>
#include <sys/resource.h>
using namespace std;
using M=uint32_t;
using B=uint64_t;
constexpr M full=(M(1)<<19)-1, anchors=M(3)<<17;
constexpr int K=20;
void verify(bool ok){if(!ok)throw logic_error("failed invariant in marks19");}
int shortcol(M w){int n=popcount(w);return n==8||n==11;}
bool valid(M x,M y){
    int d[]={popcount(x&y),popcount(x&~y),popcount(y&~x),popcount(full^(x|y))};
    if(d[0]<3)return false;
    for(int i=0;i<4;i++)if(d[i]<2||(d[i]==2&&min(d[i^1],d[i^2])<7))return false;
    return true;
}
#ifdef MARKS_CATALOG
#include "marks_catalog.hpp"
#endif
template<int h> struct Run {
    static constexpr int r=17-h, v=1<<r, L=v/64;
    using Bits=array<B,L>;
    M col[K],fixed[K],neighbor[K],prior[K];
    int width,goal,allowed;
    Bits possible[K+1][K];
    vector<Bits> z,o;

    uint64_t nodes=0,trials=0;
    array<int,3> best{};
    array<vector<M>,3> sol;
    Run(int goal_,int allowed_):goal(goal_),allowed(allowed_),z(v),o(v){
        for(M s=0;s<v;s++){
            M all=(v-1)^s;
            for(M t=all;;t=(t-1)&all){
                z[s][t/64]|=B(1)<<(t%64);
                M t1=(v-1)^t;
                o[s][t1/64]|=B(1)<<(t1%64);
                if(!t)break;
            }
        }
    }
    void graph(const vector<M>&g,int vertices){
        width=vertices;
        fill_n(fixed,K,anchors);fill_n(prior,K,0);fill_n(neighbor,K,0);
        nodes=trials=0;best.fill(0);for(auto&a:sol)a.clear();
        int p=r;
        for(M e:g){
            verify(popcount(e)==2&&e<(1u<<width));
            for(int i=0;i<width;i++)if((e>>i)&1){
                fixed[i]|=1u<<p;
                neighbor[i]|=e^(1u<<i);
            }
            p++;
        }
        verify(p==17);
        for(int i=0;i<goal;i++){
            verify((i<width)==bool(neighbor[i]));
            // Only literal transpositions preserving the marks are used.
            for(int j=0;j<i;j++)
                if(((neighbor[i]^neighbor[j])&~((1u<<i)|(1u<<j)))==0)prior[i]|=1u<<j;
            Bits &a=possible[0][i];
            a.fill(0);
            for(M y=0;y<v;y++){
                int w=popcount(y|fixed[i]);
                if((w==9||w==10)||(allowed&&(w==8||w==11)))a[y/64]|=B(1)<<(y%64);
            }
        }
        walk(0,0,(v-1)/2);
    }
    void walk(int i,int short_used,M tied){
        ++nodes;
        if(i>=width){
#ifdef MARKS_CATALOG
            saveH(col,i);
#endif
            for(int l=short_used;l<=allowed;l++)if(best[l]<i){
                best[l]=i;
                sol[l]=vector<M>(col,col+i);
            }
        }
        if(i==goal || best[short_used]==goal)return;
        M limit=v-1;
        for(M t=prior[i];t;t&=t-1)limit=min(limit,col[countr_zero(t)]&(v-1));
        auto&d=possible[i][i];
        // Iterate with heavier early free bits first.
        for(int b=int(limit>>6);b>=0;b--){
            B u=d[b];
            while(u){
                int t=63-countl_zero(u);u^=B(1)<<t;
                M y=64*b+t;
                if(y>limit||(y&~(y>>1)&tied))continue;
                M x=fixed[i]|y;
                int ns=short_used+shortcol(x);
                if(ns>allowed||best[ns]==goal)continue;
                ++trials;
                bool ok=true;
                for(int j=0;j<i;j++){
                    if(!valid(x,col[j])){ok=false;break;}
                }
                if(!ok)continue;
                col[i]=x;
                // One future domain suffices for all isolated filler columns.
                // A possible extension to the current prefix cannot be rejected
                // because of a later empty *optional* domain.
                for(int j=i+1;j<goal&&j<=max(i+1,width);j++){
                    if(j>=width&&i>=width&&j>i+1)break;
                    Bits&dst=possible[i+1][j];
                    dst=possible[i][min(j,max(width,i))];
                    auto reject=[&](const Bits&q){for(int l=0;l<L;l++)dst[l]&=~q[l];};
                    if(neighbor[i]>>j&1)for(int l=0;l<L;l++)dst[l]&=z[y][l];
                    for(int l=0;l<i;l++){
                        M a=col[l];
                        for(M cell:{a&x,a&~x,x&~a,full^(a|x)}){
                            M mask=cell&(v-1);
                            if(!(cell&fixed[j]))reject(z[mask]);
                            if(!(cell&~(fixed[j]|(v-1))))reject(o[mask]);
                        }
                    }
                    if(j<width&&none_of(dst.begin(),dst.end(),[](B a){return a!=0;})){ok=false;break;}
                }
                if(ok)walk(i+1,ns,tied&~(y^(y>>1)));
            }
        }
    }
};
template<int h> int main_run(int argc,char**argv){
    int goal=stoi(argv[3]),allowed=stoi(argv[4]);
    int start=argc>5?stoi(argv[5]):0,end=argc>6?stoi(argv[6]):100000000;
    verify(goal<=K&&goal>=3&&allowed>=0&&allowed<=2);
    ifstream f(argv[1]);verify(bool(f));
    Run<h> calc(goal,allowed);
    string s;
    int n=0;
    while(getline(f,s)){
        int m,k;long long a;
        istringstream in(s);verify(bool(in>>m>>k>>a));
        if(m!=h)continue;
        int id=n++;
        if(id<start||id>=end||k>goal)continue;
        vector<M>g;M e;
        while(in>>e)g.push_back(e);
        verify(g.size()==h&&is_sorted(g.begin(),g.end())&&adjacent_find(g.begin(),g.end())==g.end());
        auto before=clock();
        calc.graph(g,k);
        rusage r{};getrusage(RUSAGE_SELF,&r);
        cout<<"{\"id\":"<<id<<",\"m\":"<<h<<",\"endpoints\":"<<k<<",\"limit\":"<<goal
            <<",\"allowed\":"<<allowed<<",\"nodes\":"<<calc.nodes<<",\"trials\":"<<calc.trials
            <<",\"cpu\":"<<double(clock()-before)/CLOCKS_PER_SEC<<",\"rss_kb\":"<<r.ru_maxrss
            <<",\"best\":[";
        for(int l=0;l<=allowed;l++)cout<<(l?",":"")<<calc.best[l];
        cout<<"],\"witness\":[";
        for(int l=0;l<=allowed;l++){
            cout<<(l?",[":"[");
            for(int j=0;j<calc.best[l];j++)cout<<(j?",":"")<<calc.sol[l][j];
            cout<<"]";
        }
        cout<<"]}"<<endl;
    }
#ifdef MARKS_CATALOG
    dumpH();
#endif
    return 0;
}
int main(int argc,char**argv){
    if(argc<5)return 2;
    switch(stoi(argv[2])){
        case 4:return main_run<4>(argc,argv);
        case 9:return main_run<9>(argc,argv);
        case 5:return main_run<5>(argc,argv);
        case 6:return main_run<6>(argc,argv);
        case 7:return main_run<7>(argc,argv);
        case 8:return main_run<8>(argc,argv);
    }
    return 2;
}
