// Full row-word records for local exact extension experiments.
// The two anchor rows are implicit. Sort the other 17 under each selected
// permutation of columns. A tie class comes from invariant data only.
#include <tuple>
using HRecord=array<unsigned short,18>;
using Label=array<int,55>;
struct RClass{Label label{};int id;
    bool operator<(const RClass&b)const{return label==b.label?id<b.id:label<b.label;}};
set<HRecord> records;
long long total=0,perms=0;
void saveH(const M*cols,int j){
#ifdef MARKS_MIN_WIDTH
    if (j<MARKS_MIN_WIDTH)return;
#endif
#ifdef MARKS_EXACT
    int count_marked=0;
    for(int u=0;u<j;u++)for(int v=0;v<u;v++)count_marked+=popcount(cols[u]&cols[v])==3;
    if(count_marked!=MARKS_EXACT)return;
#endif
    ++total;
    verify(4<=j&&j<=15);
    vector<RClass> p(j);
    int count[17]{};
    for(int c=0;c<j;c++)for(int i=0;i<17;i++)count[i]+=(cols[c]>>i)&1u;
    for(int c=0;c<j;c++){
        auto&v=p[c];
        v.id=c;
        v.label[0]=popcount(cols[c]);
        for(int i=0;i<17;i++)if(cols[c]>>i&1)v.label[count[i]]++;
        for(int i=0;i<j;i++)if(c!=i){
            int z=popcount(cols[c]&cols[i]);
            ++v.label[17+z+9*(popcount(cols[i])-8)];
        }
    }
    sort(p.begin(),p.end());
    HRecord best;best.fill(65535);
    array<int,17> order{};for(int i=0;i<17;i++)order[i]=i;
    auto dfs=[&](auto&& self,int l,unsigned used,const HRecord &prefix)->void{
        if(l==j){
            ++perms;
            HRecord r=prefix;r[0]=j;
            sort(r.begin()+1,r.end());
            if(r<best)best=r;
            return;
        }
        // Select a column by the lexicographically largest number of
        // ones in each ordered prefix class. When tied branch on all.
        unsigned next=0;
        array<int,17> high{};
        for(int i=0;i<j;i++)if(!(used>>i&1)&&p[l].label==p[i].label){
            array<int,17> v{};
            int a=0;
            for(int r=1;r<=17;r++){
                if(r>1&&prefix[r]!=prefix[r-1])a++;
                v[a]+=(cols[p[i].id]>>(order[r-1]))&1u;
            }
            if(v>high){high=v;next=0;}
            if(v==high)next|=1u<<i;
        }
        verify(next!=0);
        auto old=order;
        for(;next;next&=next-1){
            int i=countr_zero(next);
            array<pair<int,int>,17> rows{};
            for(int r=1;r<=17;r++){
                int u=old[r-1];
                rows[r-1]={2*prefix[r]+int((cols[p[i].id]>>u)&1u),u};
            }
            sort(rows.begin(),rows.end());
            HRecord update{};
            for(int r=0;r<17;r++){order[r]=rows[r].second;update[r+1]=rows[r].first;}
            self(self,l+1,used|(1u<<i),update);
            order=old;
        }
    };
    dfs(dfs,0,0,HRecord{});
    records.insert(best);
}
void dumpH(){
    for(auto&a:records){
        cout<<"R";
        for(unsigned x:a)cout<<' '<<x;
        cout<<'\n';
    }
    cerr<<"{\"occurrences\":"<<total<<",\"permutations\":"<<perms<<",\"unique\":"<<records.size()<<"}"<<endl;
}
