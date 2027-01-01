// Generate the marked frames for the 18-row lower bound.
// Distinguished rows occupy the two most significant bits.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <vector>
#include <sys/resource.h>
using namespace std;
using Word=uint32_t;
using Block=uint64_t;
using Letters=array<unsigned char,16>;
constexpr Word universe=(1<<18)-1;
void expect(bool b){if(!b)throw runtime_error("failed invariant");}
int nCk(int n,int k){int s=1;for(int i=0;i<k;i++)s=s*(n-i)/(i+1);return s;}
struct Dictionary{
    set<Letters> list[2];
    // Only the final serialization is shared at the specification level.
    // Each word stores the bits of a row. Compare all column permutations
    // in a tied profile class. Recompute cost by the 8-bit projection codes.
    void visit(int size,int missed,const Word *v){
        vector<int> rows;
        int data[18]={};
        for(int i=0;i<18;i++){
            for(int j=0;j<size;j++)data[i]|=((v[j]>>i)&1)<<j;
            if(i<16){expect(data[i]<(1<<size)-1);rows.push_back(data[i]);}
        }
        int lost=0;
        for(int i=0;i<size;i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++){
            unsigned used=0;
            for(int r:data)used|=1<<(((r>>i)&1)+2*((r>>j)&1)+4*((r>>k)&1));
            lost+=8-popcount(used);
        }
        expect(lost==missed);
        using Profile=tuple<int,vector<pair<int,int>>,int>;
        map<Profile,vector<int>> groups;
        for(int i=0;i<size;i++){
            int z=0;
            for(unsigned r:rows)if(r&(1<<i))z+=1<<(4*(popcount(r)-1));
            vector<pair<int,int>> sizes;
            for(int j=0;j<size;j++)sizes.push_back({popcount(v[j]),popcount(v[i]&v[j])});
            sort(sizes.begin(),sizes.end());
            groups[Profile{popcount(v[i]),sizes,z}].push_back(i);
        }
        Letters best;
        best.fill(255);
        int perm[8];
        auto choose=[&](auto&&step,auto g,int off)->void{
            if(g==groups.end()){
                Letters s{};
                for(int r=0;r<16;r++)for(int j=0;j<size;j++)s[r]|=((data[r]>>perm[j])&1)<<j;
                sort(s.begin(),s.end());
                if(s<best)best=s;
                return;
            }
            vector<int>&a=g->second;
            do{
                copy(a.begin(),a.end(),perm+off);
                step(step,next(g),off+a.size());
            }while(next_permutation(a.begin(),a.end()));
        };
        choose(choose,groups.begin(),0);
        list[lost].insert(best);
    }
    void dump(const string&path,int k){
        ofstream f(path);
        for(int i=0;i<=1;i++)for(auto&w:list[i]){
            f<<i;
            for(int c=0;c<k;c++){
                int z=0;
                for(int r=15;r>=0;r--)z=z*2+((w[r]>>c)&1);
                f<<' '<<4*z+3;
            }
            f<<'\n';
        }
        f.flush();expect(bool(f));
    }
};

template<int M>
struct Deck{
    static constexpr int N=16-M,V=1<<N,L=V/64;
    using Bits=array<Block,L>;
    struct Domain{
        Bits ok,bad;
        void subtract(const Bits&err){
            for(int i=0;i<L;i++){
                bad[i]=(bad[i]&~err[i])|(ok[i]&err[i]);
                ok[i]&=~err[i];
            }
        }
        void forbid(const Bits&err){
            for(int i=0;i<L;i++){
                ok[i]&=~err[i];bad[i]&=~err[i];
            }
        }
    };
    int k,kind,graphs=0;
    Word private_bits[8]{},neighbors[8]{},predecessor[8]{},x[8]{};
    Domain future[9][8];
#ifdef DECK_CHECK
    bool checking=true;
#endif
    Block nodes=0,raw[2]{},rejections=0;
    vector<Bits> zero,one;
    set<vector<int>> covered;
    Dictionary dict;
    Deck(int width,int type):k(width),kind(type),zero(V),one(V){
        // zero[s] marks all free vectors whose projection on s is all 0.
        for(unsigned s=0;s<V;s++){
            unsigned a=(V-1)^s;
            for(unsigned z=a;;z=(z-1)&a){
                zero[s][z>>6]|=Block(1)<<(z&63);
                unsigned t=z^unsigned(V-1);
                one[s][t>>6]|=Block(1)<<(t&63);
                if(!z)break;
            }
        }
    }
    void label(const vector<int>&es,int size){
        vector<int> p(k);iota(p.begin(),p.end(),0);
        fill_n(predecessor,k,0);
        set<vector<int>> images;
        do{
            vector<int> renamed;
            for(unsigned e:es)renamed.push_back((1<<p[countr_zero(e)])+(1<<p[bit_width(e)-1]));
            sort(renamed.begin(),renamed.end());images.insert(renamed);
            if(renamed==es){
                int i=0;while(i<k&&p[i]==i)++i;
                if(i<k)predecessor[p[i]]|=1<<i;
            }
        }while(next_permutation(p.begin(),p.end()));
        expect(int(images.size())==size);
        for(const auto&g:images)expect(covered.insert(g).second);
    }
    void grow(int i,unsigned tied,int missed){
        ++nodes;
        if(i==k){
            ++raw[missed];dict.visit(k,missed,x);
            return;
        }
        const auto& d=future[i][i];
        Word maxmask=V-1;
        for(int p=0;p<i;p++)if(predecessor[i]>>p&1)maxmask=min(maxmask,x[p]&(V-1));
        for(int b=0;b<=int(maxmask/64);b++){
            Block set=d.ok[b]|(missed?0:d.bad[b]);
            while(set){
                int t=countr_zero(set);
                set&=set-1;
                Word v=b*64+t;
                if(v>maxmask)break;
                if(v&~(v>>1)&tied)continue;
                unsigned y=v|private_bits[i];
                int newmiss=missed+int((d.bad[b]>>t)&1);
                x[i]=y;
                bool valid=true;
                for(int j=0;j<i;j++){
                    Word a=x[j];
                    if(popcount(a&y)<3||popcount(a&~y)<2||popcount(y&~a)<2||popcount(universe^(y|a))<2){valid=false;break;}
                }
                if(!valid)continue;
                bool prune=false;
                for(int j=i+1;j<k;j++){
                    Domain& f=future[i+1][j];f=future[i][j];
                    if((neighbors[j]>>i)&1){
                        int total=popcount(y);
                        for(int q=0;q<L;q++){
                            Block xbad=f.ok[q]|f.bad[q],reject=0;
                            while(xbad){
                                int c=countr_zero(xbad);xbad&=xbad-1;
                                unsigned s=(q*64+c)|private_bits[j];
                                int sum=total+popcount(s);
                                if((s&v)||sum<17||sum>18)reject|=Block(1)<<c;
                            }
                            f.ok[q]&=~reject;f.bad[q]&=~reject;
                        }
                    }
                    // Only triples involving the newly assigned column were
                    // not already reflected in the future column's domain.
                    Word a=private_bits[j];
                    for(int h=0;h<i;h++){
                        Word prev=x[h];
                        for(Word cell:{prev&y,prev&~y,~prev&y,universe^(prev|y)}){
                            unsigned mask=cell&(V-1);
                            if(!(cell&a))f.subtract(zero[mask]);
                            if(!(cell&~(a|(V-1))))f.subtract(one[mask]);
                        }
                    }
                    bool any=false;
                    for(int q=0;q<L;q++)if(f.ok[q]||(!newmiss&&f.bad[q])){any=true;break;}
                    if(!any){prune=true;break;}
                }
                if(!prune)grow(i+1,tied&~(v^(v>>1)),newmiss);else ++rejections;
            }
        }
    }
    void run(const vector<int>&es,int size){
        label(es,size);
        fill_n(private_bits,k,3u<<16);fill_n(neighbors,k,0);
        int r=N;
        for(int e:es){
            for(int i=0;i<k;i++)if((e>>i)&1){
                private_bits[i]|=1u<<r;
                neighbors[i]|=e^(1<<i);
            }
            ++r;
        }
        expect(r==16);
        for(int i=0;i<k;i++){
            auto& first=future[0][i];
            first.ok.fill(0);first.bad.fill(0);
            for(unsigned w=0;w<V;w++){
                int n=popcount(private_bits[i]|w);
                if(n<8||n>10||(kind==1&&n!=9)||(kind==2&&n==9))continue;
                first.ok[w/64]|=Block(1)<<(w%64);
            }
        }
        grow(0,(V-1)>>1,0);++graphs;
    }
    void execute(const string&file,const string&out){
        auto t=chrono::steady_clock::now();
        ifstream f(file);expect(bool(f));
        string line;
        while(getline(f,line)){
            istringstream ss(line);
            int w,m,s;expect(bool(ss>>w>>m>>s));if(w!=k||m!=M)continue;
            vector<int>a;unsigned v;
            while(ss>>v){expect(v<(1u<<k)&&popcount(v)==2);a.push_back(v);}
            expect(int(a.size())==m&&is_sorted(a.begin(),a.end())&&adjacent_find(a.begin(),a.end())==a.end());
            run(a,s);
        }
        expect(int(covered.size())==nCk(k*(k-1)/2,M));
        dict.dump(out,k);
        rusage u{};getrusage(RUSAGE_SELF,&u);
        cout<<"{\"width\":"<<k<<",\"kind\":"<<kind<<",\"marks\":"<<M<<",\"graphs\":"<<graphs
            <<",\"labelled\":"<<covered.size()<<",\"nodes\":"<<nodes<<",\"cuts\":"<<rejections
            <<",\"exact_raw\":"<<raw[0]<<",\"deficient_raw\":"<<raw[1]
            <<",\"exact\":"<<dict.list[0].size()<<",\"deficient\":"<<dict.list[1].size()
            <<",\"cpu\":"<<double(clock())/CLOCKS_PER_SEC<<",\"wall\":"<<chrono::duration<double>(chrono::steady_clock::now()-t).count()
            <<",\"rss_kb\":"<<u.ru_maxrss<<"}\n";
    }
};
int main(int argc,char**argv){
    if(argc!=5)return 2;
    int k=stoi(argv[1]),kind=stoi(argv[2]);
    expect(6<=k&&k<=8&&0<=kind&&kind<=2);
    switch((k==6?6:4)-(kind!=0)){
        case 3:Deck<3>(k,kind).execute(argv[3],argv[4]);break;
        case 4:Deck<4>(k,kind).execute(argv[3],argv[4]);break;
        case 5:Deck<5>(k,kind).execute(argv[3],argv[4]);break;
        case 6:Deck<6>(k,kind).execute(argv[3],argv[4]);break;
        default:return 2;
    }
}
