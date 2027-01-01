// Independent local verification. Reverse the anchors and store them in
// positions 0,1. Orient new columns to the smaller side. Vertices are
// ordered by *decreasing* number of neighbors then placed into bit sets.
// We do not assume the bound of six on non-balanced splits, nor the
// antichain bound on an adjacent cell. A clique of ordinary (9-side)
// vertices is necessary. Complete its final one/two slots by direct tests.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>
using namespace std;
using Word = unsigned;
using Row = vector<Word>;
using Q = uint64_t;
using Set = vector<Q>;
constexpr Word full=(1u<<19)-1;

void verify(bool cond){if(!cond)throw logic_error("bad record");}
bool ok(Word x,Word y,Word z){
    auto u=x&y, v=x&~y, w=~x&y, t=full&~(x|y);
    return (u&z)&&(v&z)&&(w&z)&&(t&z)&&(u&~z)&&(v&~z)&&(w&~z)&&(t&~z);
}
int low(Word a){
    return min(popcount(a),19-popcount(a));
}
int firstBit(const Set& s,int start=0){
    for(int j=start;j<int(s.size());++j)if(s[j])return 64*j+countr_zero(s[j]);
    return -1;
}
int sizeOf(const Set& s){
    int a=0;for(Q x:s)a+=popcount(x);return a;
}
void insert(Set& s,int i){s[i>>6]|=1ull<<(i&63);}
void drop(Set& s,int i){s[i>>6]&=~(1ull<<(i&63));}
bool has(const Set& s,int i){return s[i>>6]>>(i&63)&1;}

struct Verifier{
    int total,cap,quota,n,words;
    Row pool,h,v,partial,answer;
    Set regular;
    vector<Set> adj;
    Q edges=0,nodes=0,pairs=0,small=0,chosen=0,work=0,cut=0,maxwork;
    bool limit=false;
    Verifier(int k,int s,Q bound):total(k),cap(s),maxwork(bound){
        verify(s>=0&&s<=2&&k>=21&&k<=27);
        for(Word x=0;x<=full;x++)if(((x&3)==1||(x&3)==2)&&
            (popcount(x)==9||(cap&&popcount(x)==8)))pool.push_back(x);
    }
    void read(string str){
        istringstream input(str);char r;int j;
        verify(bool(input>>r>>j)&&r=='R'&&j>=3&&j<17);
        h.assign(j,3);
        for(int x=2;x<19;x++){
            Word bits;
            verify(bool(input>>bits)&&bits<(1u<<j));
            for(int t=0;t<j;t++)h[t]|=((bits>>t)&1)<<x;
        }
        string more;verify(!(input>>more));
        quota=cap;
        for(int a=0;a<j;a++){
            verify(low(h[a])>=8);
            if(low(h[a])==8)quota--;
            for(int b=0;b<a;b++)for(int c=0;c<b;c++)verify(ok(h[a],h[b],h[c]));
        }
        verify(quota>=0);
        v.clear();answer.clear();partial.clear();edges=nodes=pairs=small=chosen=work=cut=0;limit=false;
        for(Word y:pool){
            if(!quota&&popcount(y)==8)continue;
            bool complete=true;
            for(int a=1;a<j&&complete;a++)for(int b=0;b<a;b++)
                if(!ok(y,h[a],h[b])){complete=false;break;}
            if(complete)v.push_back(y);
        }
        n=int(v.size());words=(n+63)/64;
    }
    void build(){
        vector<Set> old(n,Set(words));
        for(int a=0;a<n;a++)for(int b=0;b<a;b++){
            pairs++;
            bool safe=true;
            for(auto z:h)if(!ok(z,v[a],v[b])){safe=false;break;}
            if(safe){insert(old[a],b);insert(old[b],a);edges++;}
        }
        vector<int> d(n),perm(n);iota(perm.begin(),perm.end(),0);
        for(int i=0;i<n;i++)d[i]=sizeOf(old[i]);
        stable_sort(perm.begin(),perm.end(),[&](int a,int b){return d[a]!=d[b]?d[a]>d[b]:v[a]>v[b];});
        Row nv(n);
        adj.assign(n,Set(words));
        regular.assign(words,0);
        for(int a=0;a<n;a++){
            nv[a]=v[perm[a]];
            if(popcount(nv[a])==9)insert(regular,a);
            for(int b=0;b<a;b++)if(has(old[perm[a]],perm[b])){
                insert(adj[a],b);insert(adj[b],a);
            }
        }
        v.swap(nv);
    }
    bool extend(int a,int b){
        for(Word c:partial)if(!ok(c,v[a],v[b]))return false;
        return true;
    }
    bool finish(int a,int b=-1){
        answer=h;
        answer.insert(answer.end(),partial.begin(),partial.end());
        answer.push_back(v[a]);if(b>=0)answer.push_back(v[b]);
        verify(int(answer.size())==total);
        int found=0;
        for(int i=0;i<total;i++){
            if(low(answer[i])==8)found++;
            for(int j=0;j<i;j++)for(int l=0;l<j;l++){
                int m=0;
                for(int r=0;r<19;r++){
                    int value=4*((answer[i]>>r)&1)+2*((answer[j]>>r)&1)+((answer[l]>>r)&1);
                    m|=1<<value;
                }
                verify(m==255);
            }
        }
        verify(found<=cap);return true;
    }
    bool endgame(Set s,int need){
        small++;
        for(int a=firstBit(s);a>=0;a=firstBit(s,a/64)){
            drop(s,a);
            if(need==1)return finish(a);
            verify(need==2);
            for(int t=a/64;t<words;t++){
                for(Q q=s[t]&adj[a][t];q;q&=q-1){
                    int b=64*t+countr_zero(q);
                    if(extend(a,b))return finish(a,b);
                }
            }
        }
        return false;
    }
    bool branch(Set active,int need){
        nodes++;
        if(maxwork&&nodes>maxwork){limit=true;cut++;return false;}
        if(sizeOf(active)<need)return false;
        if(need<=quota||need==1)return endgame(std::move(active),need);
        Set uncovered=active;
        for(int j=0;j<words;j++)uncovered[j]&=regular[j];
        const int required=need-quota;
        if(sizeOf(uncovered)<required)return false;
        vector<pair<int,int>> order;
        // A full static greedy coloring of all ordinary vertices.
        int color=0;
        while(firstBit(uncovered)>=0){
            ++color;Set colorable=uncovered;
            for(int a=firstBit(colorable);a>=0;a=firstBit(colorable,a/64)){
                drop(uncovered,a);drop(colorable,a);
                if(color>=required)order.emplace_back(a,color);
                for(int j=a/64;j<words;j++)colorable[j]&=~adj[a][j];
            }
        }
        if(color<required)return false;
        while(!order.empty()){
            auto [a,rank]=order.back();order.pop_back();
            verify(rank>=required);
            drop(active,a);chosen++;
            Set child(words);
            for(int j=0;j<words;j++){
                Q bits=active[j]&adj[a][j];
                if(!partial.empty())for(Q q=bits;q;q&=q-1){
                    int b=64*j+countr_zero(q);work++;
                    if(!extend(a,b))bits^=q&-q;
                }
                child[j]=bits;
            }
            partial.push_back(v[a]);
            if(branch(std::move(child),need-1))return true;
            partial.pop_back();if(limit)return false;
        }
        return false;
    }
    bool solve(){
        int left=total-int(h.size());
        if(n<left)return false;
        build();
        Set fullgraph(words);
        for(int a=0;a<n;a++)insert(fullgraph,a);
        return branch(std::move(fullgraph),left);
    }
};
int main(int argc,char**argv){
    if(argc!=7){cerr<<"file target cap first end limit(0=unlimited)\n";return 2;}
    Verifier solver(stoi(argv[2]),stoi(argv[3]),stoull(argv[6]));
    int first=stoi(argv[4]),end=stoi(argv[5]);
    ifstream f(argv[1]);verify(f&&first>=0&&end>first);
    string s;
    for(int index=0;index<end;index++){
        verify(bool(getline(f,s)));
        if(index<first)continue;
        auto t=chrono::steady_clock::now();
        auto c=clock();
        solver.read(s);
        bool hit=solver.solve();
        rusage usage{};getrusage(RUSAGE_SELF,&usage);
        cout<<"{\"index\":"<<index<<",\"k\":"<<solver.total<<",\"cap\":"<<solver.cap<<",\"budget\":"<<solver.quota
          <<",\"j\":"<<solver.h.size()<<",\"vertices\":"<<solver.n<<",\"pairs\":"<<solver.pairs<<",\"edges\":"<<solver.edges
          <<",\"nodes\":"<<solver.nodes<<",\"endgame\":"<<solver.small<<",\"triple_tests\":"<<solver.work
          <<",\"calls\":"<<solver.chosen<<",\"limit\":"<<solver.maxwork<<",\"cut\":"<<solver.limit<<",\"hit\":"<<hit
          <<",\"cpu\":"<<double(clock()-c)/CLOCKS_PER_SEC<<",\"wall\":"
          <<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<",\"rss_kib\":"<<usage.ru_maxrss
          <<",\"witness\":[";
        for(size_t i=0;i<solver.answer.size();i++)cout<<(i?",":"")<<solver.answer[i];
        cout<<"]}"<<endl;
        if(hit)break;
    }
}
