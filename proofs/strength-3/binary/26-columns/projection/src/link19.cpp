// Extend all H containing the agreeing columns of two designated rows.
// An extension vertex has unequal high bits. H includes all agreeing columns.
// The default uses only 9+10 cuts. LINK_SHORT additionally admits up to
// two 8+11 cuts for k=26. Integer target is the final number of columns.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>
using namespace std;
using M=uint32_t;
using L=uint64_t;
using Board=vector<M>;
constexpr M all19=(M{1}<<19)-1;
constexpr M pins=3<<17;
void need(bool ok){if(!ok)throw logic_error("bad record or invariant");}
static bool triple(M x,M y,M z){
    for(M t:{x&y,x&~y,y&~x,all19^(x|y)})if(!(z&t)||!(t&~z))return false;
    return true;
}
static constexpr int extra=
#ifdef LINK_SHORT
    2;
#else
    0;
#endif
static bool short_side(M x){int n=popcount(x);return n==8||n==11;}
static bool cells(M x,M y){
    int s[4]={popcount(x&y),popcount(x&~y),popcount(~x&y),popcount(all19^(x|y))};
    for(int i=0;i<4;i++)if(s[i]<2||(s[i]==2&&min(s[i^1],s[i^2])<7))return false;
    return true;
}
static bool valid(const Board& C){
    if(count_if(C.begin(),C.end(),short_side)>extra)return false;
    for(int u=0;u<int(C.size());u++){
        int w=popcount(C[u]);if(w!=9&&w!=10&&(!extra||!short_side(C[u])))return false;
        for(int v=0;v<u;v++)for(int r=0;r<v;r++)
            if(!triple(C[u],C[v],C[r]))return false;
    }
    return true;
}
struct Link {
    Board H,X,V,stack,winner;
    int need_more,blocks,m,budget,quota=0;
    L cap;
    bool cut=false;
    L nodes=0,edges=0,branches=0,checks=0;
    unsigned lo[512]{},hi[1024]{},full=0;
    vector<L> E;
    struct Level{vector<int> available,unused;vector<L> blocked;};
    array<Level,30> layer;
    Link(){
        for(M t=1u<<17;t<2u<<17;t++)if(popcount(t)==9||popcount(t)==10||(extra&&short_side(t)))X.push_back(t);
    }
    M literals(M r)const{return lo[r&511]|hi[r>>9];}
    void setup(const string& line,int k,L limit){
        istringstream f(line);char code=0;int n=0;
        need(bool(f>>code>>n)&&code=='R'&&n>=3&&n<=15&&n<k&&k<=28);
        H.assign(n,pins);
        for(int r=0;r<17;r++){
            M w;need(bool(f>>w)&&w<(1u<<n));
            for(int i=0;i<n;i++)if(w>>i&1)H[i]|=1u<<r;
        }
        string tailcode;need(!(f>>tailcode)&&valid(H));
        if(extra)need(k==26);
        quota=extra-count_if(H.begin(),H.end(),short_side);
        if(extra)for(int i=1;i<n;i++)for(int j=0;j<i;j++)need(cells(H[i],H[j]));
        need_more=k-n;budget=k;cap=limit;
        cut=false;nodes=edges=branches=checks=0;
        V.clear();stack.clear();winner.clear();
        full=(1u<<(2*n))-1;
        for(int r=0;r<19;r++){
            unsigned a=0;
            for(int i=0;i<n;i++)a|=1u<<(2*i+((H[i]>>r)&1));
            if(r<9)lo[1<<r]=a;else hi[1<<(r-9)]=a;
        }
        for(int i=1;i<512;i++)lo[i]=lo[i&(i-1)]|lo[i&-i];
        for(int i=1;i<1024;i++)hi[i]=hi[i&(i-1)]|hi[i&-i];
        // The 11 cell contains both pins, split by every vertex.
        vector<M> sets;
        for(int i=0;i<n;i++)for(int j=0;j<i;j++){
            auto x=H[i],y=H[j];
            for(M u:{x&~y,y&~x,all19^(x|y)})sets.push_back(u);
        }
        sort(sets.begin(),sets.end(),[](M a,M b){return popcount(a)!=popcount(b)?popcount(a)<popcount(b):a<b;});
        sets.erase(unique(sets.begin(),sets.end()),sets.end());
        for(M x:X){
            if(extra&&!quota&&short_side(x))continue;
            if(any_of(sets.begin(),sets.end(),[x](M r){return !(x&r)||!(r&~x);}))continue;
            if(extra&&!all_of(H.begin(),H.end(),[x](M z){return cells(x,z);}))continue;
            if(extra&&short_side(x)){
                M small=popcount(x)==8?x:all19^x;
                int unequal=0;
                for(M z:H)unequal+=popcount(small&z)!=4;
                if(unequal>6)continue;
            }
            V.push_back(x);
        }
        m=int(V.size());
    }
    const L* nb(int i)const{return E.data()+size_t(i)*blocks;}
    bool search(int level,int remaining){
        if(cap&&nodes>=cap){cut=true;return false;}
        nodes++;
        auto&[lst,todo,blocked]=layer[level];
        if(int(lst.size())<remaining)return false;
        if(remaining==1){
            winner=H;
            winner.insert(winner.end(),stack.begin(),stack.end());
            winner.push_back(V[lst.front()]);
            need(int(winner.size())==budget&&valid(winner));return true;
        }
        todo=lst;lst.clear();
        int used=0;
        // While more vertices are needed than the outstanding short quota,
        // set all short vertices aside and account for at most quota choices.
        // They remain available to every child. The pivots will be regular.
        if(extra&&quota&&remaining>quota){
            auto q=stable_partition(todo.begin(),todo.end(),[&](int i){return !short_side(V[i]);});
            lst.insert(lst.end(),q,todo.end());
            todo.erase(q,todo.end());
            used=min(quota,int(lst.size()));
        }
        for(int color=1+used;color<remaining;color++){
            fill(blocked.begin(),blocked.end(),0);
            auto target=todo.begin();
            for(int v:todo){
                if(blocked[v/64]>>(v%64)&1){*target++=v;continue;}
                lst.push_back(v);
                const auto *a=nb(v);
                for(int j=0;j<blocks;j++)blocked[j]|=a[j];
            }
            todo.erase(target,todo.end());
            if(int(todo.size())+color<remaining)return false;
        }
        size_t start=lst.size();
        lst.insert(lst.end(),todo.begin(),todo.end());
        auto&dst=layer[level+1].available;
        while(lst.size()>start){
            int v=lst.back();lst.pop_back();branches++;
            const auto*a=nb(v);M x=V[v];
            dst.clear();
            if(extra&&short_side(x))--quota;
            for(int t:lst)if(a[t/64]>>(t%64)&1){
                if(extra&&!quota&&short_side(V[t]))continue;
                if(all_of(stack.begin(),stack.end(),[&](M z){return triple(x,V[t],z);}))dst.push_back(t);
            }
            if(int(dst.size())<remaining-1){
                if(extra&&short_side(x))++quota;
                continue;
            }
            stack.push_back(x);
            bool ok=search(level+1,remaining-1);
            stack.pop_back();
            if(extra&&short_side(x))++quota;
            if(ok||cut)return ok;
        }
        return false;
    }
    bool run(){
        if(m<need_more)return false;
        blocks=(m+63)/64;
        E.assign(size_t(m)*blocks,0);
        vector<int> degree(m);
        for(int l=0;l<need_more;l++)layer[l].blocked.resize(blocks);
        for(int i=0;i<m;i++){
            M x=V[i];
            for(int j=0;j<i;j++){
                checks++;
                M y=V[j];
                bool pass=literals(x&~y)==full&&literals(y&~x)==full&&
                          literals(x&y)==full&&literals(all19^(x|y))==full;
#ifdef LINK_TEST
                need(pass==all_of(H.begin(),H.end(),[&](M z){return triple(x,y,z);}));
#endif
                if(!pass)continue;
                if(extra&&(!cells(x,y)||(quota==1&&short_side(x)&&short_side(y))))continue;
                edges++;degree[i]++;degree[j]++;
                E[size_t(i)*blocks+j/64]|=L(1)<<(j%64);
                E[size_t(j)*blocks+i/64]|=L(1)<<(i%64);
            }
        }
        auto&lst=layer[0].available;lst.clear();
        for(int i=0;i<m;i++)if(degree[i]+1>=need_more)lst.push_back(i);
        sort(lst.begin(),lst.end(),[&](int a,int b){return degree[a]!=degree[b]?degree[a]>degree[b]:a<b;});
        return search(0,need_more);
    }
};
int main(int argc,char**argv){
    if(argc!=7){cerr<<"file target first last step limit_nodes(0=all)\n";return 2;}
    ifstream f(argv[1]);int k=stoi(argv[2]),lo=stoi(argv[3]),hi=stoi(argv[4]),step=stoi(argv[5]);
    need(f&&lo>=0&&hi>lo&&step>=1);
    L cap=stoull(argv[6]);Link x;string s;
    for(int i=0;i<hi;i++){
        need(bool(getline(f,s)));
        if(i<lo||(i-lo)%step)continue;
        clock_t start=clock();
        auto wall=chrono::steady_clock::now();
        x.setup(s,k,cap);
        auto ready=clock();
        int saved=x.quota;
        bool result=x.run();
        need(saved==x.quota);
        rusage r{};getrusage(RUSAGE_SELF,&r);
        cout<<"{";
        if(extra)cout<<"\"additional_short\":"<<saved<<",";
        cout<<"\"case\":"<<i<<",\"k\":"<<k<<",\"j\":"<<x.H.size()<<",\"vertices\":"<<x.m<<",\"pairs\":"<<x.checks
            <<",\"edges\":"<<x.edges<<",\"limit\":"<<cap<<",\"cut\":"<<x.cut<<",\"nodes\":"<<x.nodes<<",\"branches\":"<<x.branches
            <<",\"domain_cpu\":"<<double(ready-start)/CLOCKS_PER_SEC<<",\"cpu\":"<<double(clock()-start)/CLOCKS_PER_SEC
            <<",\"elapsed\":"<<chrono::duration<double>(chrono::steady_clock::now()-wall).count()<<",\"rss_kb\":"<<r.ru_maxrss
            <<",\"hit\":"<<result<<",\"witness\":[";
        for(size_t j=0;j<x.winner.size();j++)cout<<(j?",":"")<<x.winner[j];
        cout<<"]}"<<endl;
        if(result)return 0;
    }
}
