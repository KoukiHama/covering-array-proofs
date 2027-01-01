// Audit the supplied 8-point slices without the original enumeration.
// Recount all labelled families of up to six intersecting triples directly.
// Compare minimum transformed codes for 8! permutations and orbit sizes.
#include <algorithm>
#include <array>
#include <bit>
#include <ctime>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>
using namespace std;
using V=unsigned long long;
using I=unsigned int;
void req(bool b){if(!b)throw logic_error("short8 audit failed");}
vector<I>tri,bal;
V choose(int n,int k){
    if(n<k||k<0)return 0;
    V z=1;for(int j=1;j<=k;j++)z=z*(n+1-j)/j;
    return z;
}
#ifndef SIDE_LENGTH
#define SIDE_LENGTH 25
#endif
constexpr int length8=SIDE_LENGTH;
static_assert(length8==24 || length8==25);
V direct[7],recorded[7];
V cuts[56];
int chosen[6];
void visit(int pos,int n,V allow){
    int a=popcount(allow);
    direct[n]+=choose(a,length8-n);
    if(n==6||a<length8-6)return;
    for(int j=pos;j<56;j++){
        bool common=true;
        for(int u=0;u<n;u++)if(!(tri[j]&tri[chosen[u]])){common=false;break;}
        if(!common)continue;
        chosen[n]=j;
        visit(j+1,n+1,allow&cuts[j]);
    }
}
struct Row{V trip,wide,weight,iso;};
int main(int argc,char**argv){
    req(argc==2);auto t=clock();
    constexpr V all=(1ull<<35)-1;
    for(int i=0;i<256;i++){
        if(popcount(I(i))==3)tri.push_back(i);
        if(popcount(I(i))==4&&i<128)bal.push_back(i);
    }
    for(int i=0;i<56;i++)for(int j=0;j<35;j++){
        // The smaller side must meet both half-sets.
        if((tri[i]&bal[j])&&(tri[i]&(bal[j]^255u)))cuts[i]|=V(1)<<j;
    }
    visit(0,0,all);
    ifstream file(argv[1]);Row r;
    vector<Row> reps;
    while(file>>r.trip>>r.wide>>r.weight>>r.iso){
        int q=popcount(r.trip);
        req(q<=6&&q+popcount(r.wide)==length8&&r.trip<(1ull<<56)&&r.wide<=all);
        for(int i=0;i<56;i++)if((r.trip>>i)&1){
            req((r.wide&cuts[i])==r.wide);
            for(int j=0;j<i;j++)if((r.trip>>j)&1)req(tri[i]&tri[j]);
        }
        req(r.weight*r.iso==40320);
        recorded[q]+=r.weight;
        reps.push_back(r);
    }
    req(file.eof()&&reps.size()==(length8==25?6704:15596));
    for(int i=0;i<=6;i++)req(direct[i]==recorded[i]);
    vector<pair<V,V>> minimum(reps.size(),{~V(0),~V(0)});
    vector<int> fixes(reps.size());
    I permutation[8]={0,1,2,3,4,5,6,7};
    // Each iteration uses *one* action on every representative. Apply
    // the balanced component via four 9-bit lookup tables for missing cuts.
    do{
        int map[256];map[0]=0;
        for(I m=1;m<256;m++)
            map[m]=map[m&(m-1)]+(1<<permutation[countr_zero(m)]);
        array<int,56> small{};
        V z[4][512]{};
        for(int j=0;j<56;j++)
            small[j]=find(tri.begin(),tri.end(),map[tri[j]])-tri.begin();
        for(int j=0;j<35;j++){
            int d=map[bal[j]];d=min(d,255-d);
            int a=find(bal.begin(),bal.end(),d)-bal.begin();
            z[j/9][1<<(j%9)]=V(1)<<a;
        }
        for(int b=0;b<4;b++)for(int m=1;m<512;m++)
            z[b][m]=z[b][m&(m-1)]|z[b][m&-m];
        for(size_t i=0;i<reps.size();i++){
            auto row=reps[i];V t1=0,u=row.trip;
            while(u){t1|=V(1)<<small[countr_zero(u)];u&=u-1;}
            V m=all^row.wide;
            V t2=z[0][m&511]|z[1][(m>>9)&511]|z[2][(m>>18)&511]|z[3][m>>27];
            fixes[i]+=(t1==row.trip&&t2==m);
            minimum[i]=min(minimum[i],make_pair(t1,t2));
        }
    }while(next_permutation(permutation,permutation+8));
    set<pair<V,V>>unique;
    for(size_t i=0;i<reps.size();i++){
        req(V(fixes[i])==reps[i].iso);
        req(unique.insert(minimum[i]).second);
    }
    rusage r0{};getrusage(RUSAGE_SELF,&r0);
    cout<<"{\"unique\":"<<unique.size()<<",\"total\":[";
    for(int q=0;q<=6;q++)cout<<(q?",":"")<<direct[q];
    cout<<"],\"images\":"<<40320*reps.size()<<",\"cpu\":"<<double(clock()-t)/CLOCKS_PER_SEC
        <<",\"rss_kb\":"<<r0.ru_maxrss<<"}"<<endl;
}
