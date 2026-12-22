// Independent array-based replay of the 2-pound reservation bound.
// Input: positive W=100, L=3 instance, n then sizes. Only canonical alphabet.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Slots=array<unsigned char,10>;
struct Row {Slots slots; int prepaid, value;};
const int INF=100000000;
struct Table {
    vector<int> indexes, used;
    vector<Row> rows;
    void reset(int k){
        if(indexes.empty()){
            size_t size=1;
            while(size<64u*(k+16)) size*=2;
            indexes.resize(size,-1);
        }
        for(int j:used) indexes[j]=-1;
        rows.clear();
        used.clear();
    }
    void push(Slots a,int credit,int cost){
        unsigned h=credit+1;
        for(auto x:a){if(!x)break;h=h*67+x;}
        int at=(h*2654435761u) & (indexes.size()-1);
        while(indexes[at]!=-1){
            auto& item=rows[indexes[at]];
            if(item.prepaid==credit && item.slots==a){
                item.value=min(item.value,cost);
                return;
            }
            at=(at+1)&(indexes.size()-1);
        }
        used.push_back(at);
        indexes[at]=rows.size();
        rows.push_back({a,credit,cost});
    }
    void reduce(int k,int slack){
        if(int(rows.size())<=k)return;
        vector<int> scores;
        for(auto &r:rows)scores.push_back(r.value);
        nth_element(scores.begin(),scores.begin()+k-1,scores.end());
        int threshold=scores[k-1];
        array<int,5> best, room{};
        best.fill(INF);
        auto split=remove_if(rows.begin(),rows.end(),[&](Row const &r){
            if(r.value<threshold)return false;
            best[r.prepaid]=min(best[r.prepaid],r.value);
            int sum=0;
            for(int x:r.slots)sum+=x;
            room[r.prepaid]=max(room[r.prepaid],sum);
            return true;
        });
        rows.erase(split,rows.end());
        for(int b=0;b<5;b++)if(best[b]!=INF){
            if(slack<2*b)abort();
            Slots a{};
            a[0]=room[b];
            rows.push_back({a,b,best[b]});
        }
    }
};
int main(int argc,char**argv){
    int n;
    if((argc!=2 && argc!=4)||!(cin>>n)||n<1||n>300000)return 1;
    int k=stoi(argv[1]);
    // Round 7 optional threshold and aggregate charge. Defaults reproduce R6.
    int far=argc==4?stoi(argv[2]):3;
    int charge=argc==4?stoi(argv[3]):3;
    if(far<3 || far>5 || charge<3 || charge>far)return 1;
    if(k<1||k>100000)return 1;
    vector<int> c(n);
    for(int &v:c)if(!(cin>>v)||v<1||v>100||(v!=2 && v%5))return 1;
    vector<Table> now(far),after(far);
    now[0].rows.push_back({{},0,0});
    using Costs=array<int,5>;
    Costs distant,debt;
    distant.fill(INF);debt.fill(INF);
    int weight=0;
    int64_t volume=0;
    for(int i=n-1;i>=0;i--){
        for(auto& t:after)t.reset(k);
        int old=(weight+99)/100;
        weight+=c[i];
        int bins=(weight+99)/100;
        int unit=(i==0)?4:1;
        volume+=int64_t(unit)*bins;
        int slack=100*bins-weight;
        Costs next,lower;
        next.fill(INF);lower.fill(INF);
        auto record=[&](int credit,int cost,int lost){
            next[credit]=min(next[credit],cost+charge*unit);
            lower[credit]=min(lower[credit],lost);
        };
        for(int b=0;b<=4;b++)if(distant[b]<INF){
            auto advance=[&](int z,int lost){
                record(z,distant[b],lost);
                int remaining=slack+100*(far-1)-2*z-lost;
                if(bins>old && remaining>=0){
                    if(remaining%5)abort();
                    Slots a{};
                    a[0]=remaining/5;
                    after[far-1].push(a,z,distant[b]+(far-1)*unit);
                }
            };
            if(c[i]!=2)advance(b,debt[b]);
            else if(b)advance(b-1,debt[b]);
            else {advance(4,debt[b]); advance(1,debt[b]+1);}
        }
        for(int level=0;level<far;level++)for(auto& r:now[level].rows){
            int base=old+level-bins;
            auto place=[&](int need,int credit){
                Slots a=r.slots;
                int j=0;
                while(j<10 && a[j]>need)j++;
                if(j<10 && a[j]==need){
                    for(int t=j;t<9;t++)a[t]=a[t+1];
                    a[9]=0;
                    after.at(base).push(a,credit,r.value+unit*base);
                    return;
                }
                if(base>=0)for(int s=0;s<j;s++){
                    if(s && a[s]==a[s-1])continue;
                    Slots b=a;
                    b[s]-=need;
                    for(int t=s;t<9 && b[t]<b[t+1];t++)swap(b[t],b[t+1]);
                    after[base].push(b,credit,r.value+unit*base);
                }
                int e=base+1;
                if(e==far){
                    int lost=slack+100*far-2*credit-5*(20-need);
                    for(int x:a)lost-=5*x;
                    if(lost<0)abort();
                    record(credit,r.value,lost);
                    return;
                }
                int x=20-need;
                if(x){
                    if(a[9] && x>a[8]){
                        a[8]+=a[9];
                        for(int t=8;t>0 && a[t]>a[t-1];t--)swap(a[t],a[t-1]);
                        a[9]=0;
                    }
                    a[9]+=x;
                    for(int t=9;t>0 && a[t]>a[t-1];t--)swap(a[t],a[t-1]);
                }
                after[e].push(a,credit,r.value+unit*e);
            };
            if(c[i]!=2)place(c[i]/5,r.prepaid);
            else if(r.prepaid)after.at(base).push(r.slots,r.prepaid-1,r.value+unit*base);
            else{place(2,4);place(1,1);}
        }
        distant=next;debt=lower;
        for(int level=0;level<far;level++)after[level].reduce(k,slack+level*100);
        now.swap(after);
    }
    int answer=*min_element(distant.begin(),distant.end());
    for(auto &t:now)for(auto &r:t.rows)answer=min(answer,r.value);
    cout<<volume+answer<<'\n';
}
