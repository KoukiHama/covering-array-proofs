// Independent profile enumeration. First rows: 11 anchor and the selected
// third points. Only recompute requirements on the immediate next column.
// No deletion based on future columns or isomorphism libraries.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <vector>
#include <sys/resource.h>
using namespace std;
using Code=array<int,36>;
static void ensure(bool b){if(!b)throw runtime_error("invalid flag");}
static constexpr unsigned U=(1u<<19)-1;
static bool balanced(unsigned x){
    return popcount(x)==9||popcount(x)==10;
}
// Check the four sizes by normalizing to the shorter side in each column.
static bool pair_ok(unsigned a,unsigned b){
    int u=popcount(a),v=popcount(b);
    if(u>9){a^=U;u=19-u;}
    if(v>9){b^=U;v=19-v;}
    int e=popcount(a&b);
    if(u==9&&v==9)return e>=2&&e<=7;
    return e>=3 && e<=5;
}
template<int Q>struct Check {
    static constexpr int R=17-Q, F=1<<R, B=F/64, D=Q+2;
    using Mask=array<uint64_t,B>;
    int maxu,stop,used=0;
    array<unsigned,12> col{},pin{},ng{};
    vector<Mask> disjoint,contains;
    Mask weights[13][2]{};
    vector<unsigned> limits;
    uint64_t nodes=0,ends=0,tried=0;
    int graphcount=0;
    set<Code> catalog;
    Check(int maxu_,int stop_):maxu(maxu_),stop(stop_),disjoint(F),contains(F),limits(F){
        for(unsigned a=0;a<F;a++){
            // bit i set when two equal-prefix rows in positions i, i+1
            // would be put in the wrong order by the new column
            limits[a]=(a>>1)&~a;
            for(unsigned z=a;;z=(z-1)&a){
                unsigned v=(F-1)^z;
                disjoint[a^(F-1)][z/64]|=uint64_t(1)<<(z%64);
                contains[a^(F-1)][v/64]|=uint64_t(1)<<(v%64);
                if(z==0)break;
            }
            for(int i=2;i<=Q+2;i++){
                int total=i+popcount(a);
                if(8<=total&&total<=11)weights[i][1][a>>6]|=1ull<<(a%64);
                if(9<=total&&total<=10)weights[i][0][a>>6]|=1ull<<(a%64);
            }
        }
    }
    void account(int j){
        ++ends;
        ensure(j<=10);
        Code code{};
        code[0]=j;
        for(int u=0;u<j;u++){
            auto x=col[u];
            int w=popcount(x);
            code[1]+=min(w,19-w)==8;code[2]+=w<10;code[3]+=w==8;
        }
        for(int i=2;i<19;i++){
            int a=0;
            for(int u=0;u<j;u++)if(col[u]&(1u<<i))++a;
            ++code[4+a];
        }
        for(int u=0;u<j;u++)for(int v=u+1;v<j;v++){
            int bit=(popcount(col[u])<10)+(popcount(col[v])<10);
            int z=popcount(col[u]&col[v]);
            ensure(z>=3&&z<=9);
            ++code[12+7*bit+z];
        }
        ensure(code[15]+code[22]+code[29]>=Q);
        catalog.insert(code);
    }
    void next(int i,unsigned ties,int unbal){
        ++nodes;
        if(i>=used){
            ensure(i<stop); // reaching the cutoff invalidates this certificate
            account(i);
        }
        auto a=pin[i];
        Mask possible=weights[popcount(a)][unbal<maxu];
        unsigned low=(1u<<D)-1;
        auto ban=[&](const Mask&no){
            for(int l=0;l<B;l++)possible[l]&=~no[l];
        };
        for(int u=0;u<i;u++){
            if(ng[i]&(1u<<u)){
                auto&pool=disjoint[col[u]>>D];
                for(int l=0;l<B;l++)possible[l]&=pool[l];
            }
        }
        // Both colors are required on each earlier two-column pattern.
        for(int u=0;u<i;u++)for(int v=0;v<u;v++){
            for(int sign=0;sign<4;sign++){
                unsigned p=col[u]^(sign&1?U:0);
                unsigned q=col[v]^(sign&2?U:0);
                unsigned rows=p&q;
                if((rows&a)==0)ban(disjoint[rows>>D]);
                if((rows&low&~a)==0)ban(contains[rows>>D]);
            }
        }
        int maxscore=1<<29;
        // In a consecutive group of interchangeable vertices order the total
        // weight first, and then the reflected word on the remaining R rows.
        if(i&&((ng[i]^ng[i-1])&~(3u<<(i-1)))==0){
            maxscore=popcount(col[i-1])<<R;
            for(int r=0;r<R;r++)maxscore+=((col[i-1]>>(r+D))&1u)<<(R-1-r);
        }
        for(int l=0;l<B;l++){
            auto y=possible[l];
            while(y){
                int id=64*l+countr_zero(y);y&=y-1;
                if(limits[id]&ties)continue;
                ++tried;
                unsigned x=a|(id<<D);
                if(maxscore<(1<<29)){
                    int score=popcount(x)<<R;
                    for(int r=0;r<R;r++)score+=((id>>r)&1)<<(R-1-r);
                    if(score>maxscore)continue;
                }
                bool pass=true;
                for(int u=0;u<i;u++){
                    if(!pair_ok(x,col[u])){pass=false;break;}
                }
                if(!pass)continue;
                col[i]=x;
                next(i+1,ties&~(id^(id>>1)),unbal+!balanced(x));
            }
        }
    }
    void run(const string&file,const string&output){
        auto start=chrono::steady_clock::now();
        ifstream f(file);ensure(bool(f));string line;
        while(getline(f,line)){
            int n;long long aut;
            istringstream s(line);
            ensure(bool(s>>n>>used>>aut));
            if(n!=Q)continue;
            ++graphcount;
            pin.fill(3u);ng.fill(0);
            int row=2;unsigned edge;
            while(s>>edge){
                ensure(popcount(edge)==2&&edge<(1u<<used));
                for(int i=0;i<used;i++)if((edge>>i)&1){
                    pin[i]|=1u<<row;
                    ng[i]|=edge^(1u<<i);
                }
                ++row;
            }
            ensure(row==D&&used<=2*Q);
            // For a large endpoint set we must test all used columns
            // before reporting any position pair. The cutoff is max(used,stop).
            next(0,(F-1)>>1,0);
        }
        ofstream out(output);ensure(bool(out));
        for(auto&v:catalog){
            for(int i=0;i<36;i++)out<<(i?" ":"")<<v[i];
            out<<'\n';
        }
        out.close();ensure(bool(out));
        rusage r{};getrusage(RUSAGE_SELF,&r);
        cout<<"{\"marks\":"<<Q<<",\"short_cap\":"<<maxu<<",\"stop\":"<<stop
            <<",\"graphs\":"<<graphcount<<",\"nodes\":"<<nodes<<",\"tried\":"<<tried
            <<",\"occurrences\":"<<ends<<",\"distinct\":"<<catalog.size()
            <<",\"cpu\":"<<double(clock())/CLOCKS_PER_SEC
            <<",\"wall\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()
            <<",\"rss_kb\":"<<r.ru_maxrss<<"}"<<endl;
    }
};
int main(int n,char**v){
    if(n!=5)return 2;
    int q=stoi(v[2]),s=stoi(v[3]);
    if(q==5)Check<5>(s,11).run(v[1],v[4]);
    else if(q==6)Check<6>(s,10).run(v[1],v[4]);
    else return 2;
}
