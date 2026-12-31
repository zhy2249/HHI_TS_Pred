#include "solve.h"
#include <random>
namespace {
using namespace opt;
mt19937 rng(1729);
Cost byRaw(const Head&u,const vector<Item>&src,const vector<int>&path,int fee,Cost price){
 const Scale sc(u);vector<int> p(path.size()),roles(path.size(),-1);int n=0,s=0,sum=0;bool started=false;
 for(int i=0;i<int(path.size());++i){
    int m=path[i];int g=started?(s&1):2;
    p[i]=sc(rec(s,m));
    if(m==1){roles[i]=g;++n;sum+=digit[g];}
    started|=m!=0;
    s=int((587280912u>>(8*s+(m&1)*4))&15u);
 }
 int d=sc(2)-sc(1);
 vector<pair<int,int>> rem;int debt=target(n,d);
 for(int i=0;i<int(path.size());i++)if(roles[i]>=0){
    int num=d*(n*(digit[roles[i]]-7)-sum);
    int q=int(floor(double(num)/(128*n)));
    p[i]+=q;debt-=q;rem.emplace_back(-(num-128*n*q),i);
 }
 sort(rem.begin(),rem.end());
 for(int i=0;i<debt;i++)p[rem[i].second]++;
 Cost j=0;for(int i=0;i<int(path.size());i++)
    j+=square(abs(src[path.size()-i-1].x)-p[i])+(path[i]?price*(fee+path[i]-1):0);
 return j;
}
}
int main(){
 using namespace opt;
 int tests=0,traces=0;int64_t leaves=0;
 for(int n=1;n<=7;n++)for(int test=0;test<48;test++){
    int cap=4;Head u{};u.w=1;u.h=n;u.q=19+rng()%38;
    Scale sc(u);int d=sc(2)-sc(1);if(d<2||sc(2)+d>32767)continue;
    vector<Item> input(n);
    for(auto&i:input)i.x=(rng()%3==0?0:int(rng()%(5*d)));
    Cost price=1+(rng()%max(1,d*d));int fee=1+rng()%4;
    Block a(u,input.data(),price,fee,cap,true);
    Block b(u,input.data(),price,fee,cap,false);
    Sol r=a.solve(),t=b.solve();
    assert(r.cost==t.cost);
    int total=1;for(int j=0;j<n;j++)total*=cap+1;
    Cost best=inf;vector<int> path(n);
    for(int j=0;j<total;j++){
      for(int v=j,i=0;i<n;i++,v/=cap+1)path[i]=v%(cap+1);
      Cost v=byRaw(u,input,path,fee,price);best=min(best,v);
      traces++;
    }
    assert(best==r.cost&&best==byRaw(u,input,r.words,fee,price));
    leaves+=a.counts.cutleaf;++tests;
 }
 cout<<"small "<<tests<<" words "<<traces<<" leaf DP "<<leaves<<endl;
}
