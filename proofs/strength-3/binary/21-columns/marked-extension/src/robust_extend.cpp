// Complete a marked agreement frame. The proof uses the exact case
// (budget=0) with the optional root symmetry filter disabled.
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
using W=uint32_t;
using L=uint64_t;
using List=vector<W>;
using Bits=vector<L>;
constexpr W U=(1u<<18)-1;
void ensure(bool b,const char* msg){if(!b)throw runtime_error(msg);}
int loss3(W x,W y,W z){
    int d=0;
    for(W p:{x&y,x&~y,y&~x,U^(x|y)})d+=!(p&z)+!(p&~z);
    return d;
}
bool covers(W x,W y,W z){
    for(W p:{x&y,x&~y,y&~x,U^(x|y)})if(!(p&z)||!(p&~z))return false;
    return true;
}
int direct(const List&all){
    int loss=0;
    for(size_t i=0;i<all.size();i++)for(size_t j=0;j<i;j++)for(size_t h=0;h<j;h++){
        int seen=0;
        for(int r=0;r<18;r++)seen|=1<<(((all[i]>>r)&1)+2*((all[j]>>r)&1)+4*((all[h]>>r)&1));
        loss+=8-popcount(unsigned(seen));
    }
    return loss;
}
void add(Bits&b,int i){b[i/64]|=L(1)<<(i%64);}
bool allowed(int w,int kind){return w>=8&&w<=10&&(!kind||(w==9)==(kind==1));}

struct Extension{
    int k,kind,goal,budget;
    bool symmetry;
    List domain,H,G,J,V,answer,example;
    vector<int> chosen;
    int n=0,nw=0,delay=0,low=0;
    L records=0,with_hole=0,graph_count=0,G_count=0,J_count=0,pairs=0,edges=0,nodes=0,branches=0,
      reduced=0,leaves=0,last_trials=0,peak=0,last_tables=0;
    double graph_s=0,dfs_s=0;
    vector<unsigned char> mono=vector<unsigned char>(U+1);
    vector<L> graph;
    struct Layer{Bits live,left,possible;};
    Layer work[18];
    struct Link{Bits exact,one;};
    vector<Link> table;
    Bits cost0,cost1;
    Extension(int k0,int kind0,int goal0,int budget0,bool sy):
        k(k0),kind(kind0),goal(goal0),budget(budget0),symmetry(sy){
        ensure(6<=k&&k<=8&&kind>=0&&kind<=2&&goal>=k+2&&goal<=21&&budget>=0&&budget<=1,"arguments");
        for(W q=0;q<(1u<<16);q++){
            for(W b=2;b<=(k==8&&!kind?3u:2u);b++){
                W x=(q<<2)|b;
                if(allowed(popcount(x),kind))domain.push_back(x);
            }
        }
    }
    const L* adj(int i)const{return graph.data()+size_t(i)*nw;}
    void prepare(){
        fill(mono.begin(),mono.end(),0);
        for(W x:H)for(W p:{x,x^U})for(W v=p;v;v=(v-1)&p)++mono[v];
        mono[0]=2*k;
    }
    int cost(W x,W y)const{
        if(x&y&1u)return 100; // two additional agreements disallowed
        int z=mono[x&y]+mono[x&~y]+mono[~x&y]+mono[U^(x|y)];
#ifdef ROBUST_AUDIT
        int check=0;for(W a:H)check+=loss3(x,y,a);
        ensure(check==z,"link");
#endif
        return z;
    }
    void candidates(){
        List cells;
        for(int i=0;i<k;i++)for(int j=0;j<i;j++){
            W x=H[i],y=H[j];
            for(W p:{x&y,x&~y,~x&y,U^(x|y)})cells.push_back(p);
        }
        // Multiplicities matter. Two identical cells on different pairs
        // correspond to distinct interactions.
        sort(cells.begin(),cells.end(),[](W x,W y){return popcount(x)<popcount(y);});
        G.clear();J.clear();
        for(W x:domain){
            int d=0;
            for(W p:cells)if(!(x&p)||!(~x&p)){if(++d>delay)break;}
#ifdef ROBUST_AUDIT
            int sum=0;
            for(int i=0;i<k;i++)for(int j=0;j<i;j++)sum+=loss3(x,H[i],H[j]);
            ensure(d==min(sum,delay+1),"domain");
#endif
            if(!d)G.push_back(x);
            else if(d<=delay)J.push_back(x);
        }
        G_count+=G.size();J_count+=J.size();peak=max(peak,L(G.size()));
    }
    // An additional column can be the special last column even if it was
    // removed by a sibling of this branch, or pruned from the perfect set.
    const Link& lookup(int i){
        Link& t=table[i];if(!t.exact.empty())return t;
        ++last_tables;
        int size=G.size()+J.size();
        t.exact.assign((size+63)/64,0);t.one.assign(t.exact.size(),0);
        for(int j=0;j<size;j++){
            W x=j<int(G.size())?G[j]:J[j-G.size()];
            int d=cost(V[i],x);
            if(!d)add(t.exact,j);
            if(d==1)add(t.one,j);
        }
        return t;
    }
    void capture(List&dest)const{
        dest=H;for(int u:chosen)dest.push_back(V[u]);
    }
    bool check_last(){
        ++leaves;
        if(example.empty()){
            capture(example);
            ensure(int(example.size())==goal-1&&direct(example)==0,"perfect subarray");
        }
        int size=G.size()+J.size();
        cost0.assign((size+63)/64,0);cost1.assign(cost0.size(),0);
        for(int j=0;j<size;j++)add(j<int(G.size())?cost0:cost1,j);
        for(int u:chosen){
            const Link&t=lookup(u);int left=0;
            for(size_t j=0;j<cost0.size();j++){
                cost1[j]=(cost1[j]&t.exact[j])|(cost0[j]&t.one[j]);
                cost0[j]&=t.exact[j];
                left+=popcount(cost0[j]|cost1[j]);
            }
            if(left==0)return false;
        }
        for(size_t j=0;j<cost0.size();j++)for(L q=cost0[j]|cost1[j];q;q&=q-1){
            ++last_trials;
            int v=64*j+countr_zero(q);
            W x=v<int(G.size())?G[v]:J[v-G.size()];
            int d=(cost1[j]>>countr_zero(q))&1;
            for(size_t a=1;a<chosen.size()&&d<2;a++)for(size_t b=0;b<a&&d<2;b++)
                d+=loss3(x,V[chosen[a]],V[chosen[b]]);
            if(d<=1){capture(answer);answer.push_back(x);return true;}
        }
        return false;
    }
    vector<bool> prune;
    // A root pivot can be skipped only when the same symmetry sends it to
    // a higher-numbered root pivot. This test never maps a pivot to a vertex
    // hidden in one of the independent classes.
    void root_symmetry(const Bits&uncolored){
        prune.assign(n,false);
        if(!symmetry)return;
        vector<int> index(U+1,-1);
        for(int i=0;i<n;i++)if((uncolored[i/64]>>(i%64))&1)index[V[i]]=i;
        vector<pair<W,W>> swaps;
        for(W i=2;i<18;i++)for(W j=2;j<i;j++){
            bool same=true;
            for(W a:H)if(((a>>i)^(a>>j))&1)same=false;
            if(same)swaps.emplace_back(1u<<i,1u<<j);
        }
        for(int i=0;i<n;i++)if(index[V[i]]==i){
            W x=V[i];
            if(!(x&1)&&index[x^(U^3u)]>i)prune[i]=true;
            for(auto [a,b]:swaps)if(bool(x&a)!=bool(x&b)&&index[x^a^b]>i)prune[i]=true;
        }
    }
    bool descend(int level,int need,int count,int words){
        ++nodes;
        if(count<need)return false;
        auto& layer=work[level];
        Bits &live=layer.live,&left=layer.left,&can=layer.possible;
        while(words&&!live[words-1])--words;
        if(need==1){
            for(int i=0;i<words;i++)for(L v=live[i];v;v&=v-1){
                chosen.push_back(64*i+countr_zero(v));
                if(!delay){capture(answer);return true;}
                if(check_last())return true;
                chosen.pop_back();
            }
            return false;
        }
        copy_n(live.begin(),words,left.begin());
        int rem=count;
        for(int c=1;c<need;c++){
            copy_n(left.begin(),words,can.begin());
            for(int h=0;h<words;h++)while(can[h]){
                int bit=countr_zero(can[h]);
                can[h]&=can[h]-1;left[h]^=L(1)<<bit;--rem;
                const L* p=adj(64*h+bit);
                for(int l=h;l<words;l++)can[l]&=~p[l];
            }
            if(rem+c<need)return false;
        }
        if(!level)root_symmetry(left);
        auto&child=work[level+1].live;
        for(int j=words-1;j>=0;j--)while(left[j]){
            if(count<need)return false;
            int b=63-countl_zero(left[j]),u=64*j+b;
            left[j]^=L(1)<<b;live[j]^=L(1)<<b;--count;
            if(!level&&prune[u]){++reduced;continue;}
            ++branches;
            const L*p=adj(u);
            int sz=0;
            for(int h=0;h<words;h++){child[h]=live[h]&p[h];sz+=popcount(child[h]);}
            if(sz<need-1)continue;
            if(level)for(int h=0;h<words&&sz>=need-1;h++)for(L v=child[h];v;v&=v-1){
                int t=64*h+countr_zero(v);
                for(int a:chosen)if(!covers(V[u],V[t],V[a])){
                    --sz;child[h]&=~(v&(-v));break;
                }
            }
            if(sz<need-1)continue;
            chosen.push_back(u);
            if(descend(level+1,need-1,sz,words))return true;
            chosen.pop_back();
        }
        return false;
    }
    bool solve(){
        const int need=goal-k-delay;
        if(int(G.size())<need)return false;
        auto start=clock();
        prepare();++graph_count;
        int m=G.size(),mw=(m+63)/64;
        vector<L> matrix(size_t(m)*mw);
        vector<int> deg(m),idx(m,-1),perm;
        pairs+=L(m)*(m-1)/2;
        for(int i=0;i<m;i++)for(int j=0;j<i;j++)if(!cost(G[i],G[j])){
            ++edges;++deg[i];++deg[j];
            matrix[size_t(i)*mw+j/64]|=L(1)<<(j%64);
            matrix[size_t(j)*mw+i/64]|=L(1)<<(i%64);
        }
        for(int i=0;i<m;i++)if(deg[i]+1>=need)perm.push_back(i);
        sort(perm.begin(),perm.end(),[&](int a,int b){return deg[a]!=deg[b]?deg[a]>deg[b]:a<b;});
        V.clear();
        for(int i:perm){idx[i]=int(V.size());V.push_back(G[i]);}
        n=V.size();nw=(n+63)/64;
        if(n<need){graph_s+=double(clock()-start)/CLOCKS_PER_SEC;return false;}
        graph.assign(size_t(n)*nw,0);
        for(int i=0;i<n;i++)for(int j=0;j<mw;j++)for(L v=matrix[size_t(perm[i])*mw+j];v;v&=v-1){
            int q=idx[64*j+countr_zero(v)];
            if(q>=0)graph[size_t(i)*nw+q/64]|=L(1)<<(q%64);
        }
        for(int i=0;i<=need;i++){
            work[i].live.resize(nw);work[i].left.resize(nw);work[i].possible.resize(nw);
        }
        if(delay){table.clear();table.resize(n);}
        auto&start_set=work[0].live;
        fill(start_set.begin(),start_set.end(),~L(0));
        if(n%64)start_set.back()=(L(1)<<(n%64))-1;
        graph_s+=double(clock()-start)/CLOCKS_PER_SEC;
        chosen.clear();auto t=clock();
        bool found=descend(0,need,n,nw);
        dfs_s+=double(clock()-t)/CLOCKS_PER_SEC;
        return found;
    }
    bool process(const string&line){
        ++records;
        istringstream s(line);
        int d;ensure(bool(s>>d)&&(d==0||d==1),"loss");
        H.resize(k);
        for(W&x:H)ensure(bool(s>>x)&&x<=U&&(x&3)==3&&allowed(popcount(x),kind),"column");
        string extra;ensure(!(s>>extra)&&direct(H)==d,"input");
        with_hole+=d;
        if(d>budget)return false;
        delay=budget-d;
        candidates();
        if(!solve())return false;
        ensure(int(answer.size())==goal&&direct(answer)<=budget,"invalid solution");
        return true;
    }
};
void save(const List&cols,const string&file){
    ofstream out(file);
    for(int r=0;r<18;r++){
        for(W x:cols)out<<((x>>r)&1);
        out<<'\n';
    }
    out.flush();ensure(bool(out),"write");
}
#ifndef ROBUST_LIB
int main(int argc,char**argv){
    if(argc!=10)return 2;
    auto t=chrono::steady_clock::now();
    ifstream f(argv[1]);int lo=stoi(argv[2]),hi=stoi(argv[3]);
    ensure(bool(f)&&0<=lo&&lo<hi,"interval");
    Extension z(stoi(argv[4]),stoi(argv[5]),stoi(argv[6]),stoi(argv[7]),stoi(argv[8]));
    string line,path=argv[9];int hit=-1;
    for(int i=0;i<hi;i++){
        ensure(bool(getline(f,line)),"short input");
        if(i>=lo&&z.process(line)){hit=i;save(z.answer,path);break;}
    }
    if(!z.example.empty())save(z.example,path+".control");
    rusage u{};getrusage(RUSAGE_SELF,&u);
    cout<<"{\"width\":"<<z.k<<",\"kind\":"<<z.kind<<",\"goal\":"<<z.goal<<",\"budget\":"<<z.budget
        <<",\"symmetry\":"<<int(z.symmetry)<<",\"lo\":"<<lo<<",\"hi\":"<<hi<<",\"done\":"<<z.records
        <<",\"deficient\":"<<z.with_hole<<",\"G\":"<<z.G_count<<",\"J\":"<<z.J_count
        <<",\"graphs\":"<<z.graph_count<<",\"pairs\":"<<z.pairs<<",\"edges\":"<<z.edges<<",\"peak\":"<<z.peak
        <<",\"nodes\":"<<z.nodes<<",\"branches\":"<<z.branches<<",\"symmetry_cuts\":"<<z.reduced
        <<",\"leaves\":"<<z.leaves<<",\"tables\":"<<z.last_tables<<",\"trials\":"<<z.last_trials
        <<",\"found\":"<<int(hit>=0)<<",\"hit\":"<<hit
        <<",\"graph_cpu\":"<<z.graph_s<<",\"dfs_cpu\":"<<z.dfs_s
        <<",\"cpu\":"<<double(clock())/CLOCKS_PER_SEC<<",\"wall\":"<<chrono::duration<double>(chrono::steady_clock::now()-t).count()
        <<",\"rss_kb\":"<<u.ru_maxrss<<"}\n";
    return 0;
}
#endif
