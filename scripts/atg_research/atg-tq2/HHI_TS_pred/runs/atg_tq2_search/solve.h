#pragma once
#include "signal.h"
#include "boundary.h"
#include <cstdint>
#include <map>
#include <set>
#include <cassert>
#include <tuple>
#include <cmath>
#include <numeric>
namespace opt {
using namespace boundary;
using Cost=int64_t;
constexpr Cost inf=INT64_MAX/8;
inline Cost square(int v){return Cost(v)*v;}
struct Edge{
   int m=-1,t=-1;
   Cost bill=inf;
};
using Move=array<Edge,4>;
struct Step{array<Move,5> take;};
struct Sol{
   Cost cost=inf;
   vector<int> words;
   int cut=INT32_MIN;
   int arena=0;
};
struct Counts{
   int stages=0,relaxed=0,cutleaf=0,catalog=0;
   int64_t offers=0,kept=0,peak=0,feasible=0;
};
struct Block{
   int n,fee;
   Cost price;
   int d;
   vector<Step> step;
   vector<int> input;
   Scale scale;
   vector<int> thresholds;
   Counts counts{};
   Sol best{};
   vector<Sol> rec;
   bool trace=false;
   int cap;
   Block(const Head&u,const Item* q,Cost price0,int fee0=2,int limit=16383,bool useCatalog=true):
     n(u.w*u.h),fee(fee0),price(price0),step(n),input(n),scale(u),cap(limit){
      d=scale(2)-scale(1);
      assert(d>=2&&scale(2)+d<=32767&&n<=1024&&price>0&&fee>=1);
      if(useCatalog){
        if(n<=64){
          static map<pair<int,int>,vector<int>> db;
          auto&v=db[{d,n}];if(v.empty())v=minimalCatalog(d,n);
          thresholds=v;
        }else thresholds=domain(d);
      }else thresholds=domain(d);
      counts.catalog=thresholds.size();
      for(int i=0;i<n;i++){
        int a=input[i]=abs(q[n-1-i].x);
        for(int s=0;s<5;s++){
          auto& b=step[i].take[s];int low=s==4?0:s&1;
          b[0]={0,update(s,0),square(a)};
          b[1]={1,update(s,1),0};
          // At m>=2 the decoder correction vanishes. Each parity retains
          // the best magnitude payment, with even and odd paths kept apart.
          for(int parity=0;parity<2;parity++){
            for(int m=2+parity;m<=cap;m+=2){
              int rep=scale(2*m-low);
              Cost cost=square(a-rep)+price*(fee+m-1);
              if(cost<b[2+parity].bill)b[2+parity]={m,update(s,m),cost};
              if(rep>=a)break;
            }
          }
        }
      }
   }
   int one(int s)const{return scale((s==4||!(s&1))?2:1);}
   Cost unitCost(int i,int s,int z) const{
     return square(input[i]-one(s)-z)+fee*price;
   }
   // Exact cost of the word after applying D1. No condition on its origin.
   Sol actual(const vector<int>&w,bool legacy=false) const{
     vector<int> g;
     int s=4;
     for(int m:w){if(m==1)g.push_back(role(s));s=update(s,m);}
     auto z=project(d,g);int j=0,cut=INT32_MIN;
     Cost sum=0;s=4;
     for(int i=0;i<n;i++){
        int m=w[i],v=m?scale(2*m-(s==4?0:s&1)):0;
        if(m==1){if(!legacy)v+=z[j];cut=max(cut,mark(g[j],d,z[j]));++j;}
        sum+=square(input[i]-v)+(m?price*(fee+m-1):0);
        s=update(s,m);
     }
     if(!g.empty())assert(accepted(d,g,z,cut));
     return {sum,w,cut,0};
   }
   void incumbent(Sol q){
     if(trace)rec.push_back(q);
     if(q.cost<best.cost)best=std::move(q);
   }
   struct Low{
      vector<array<Cost,5>> back;
      vector<int> w;
      Cost value;
   };
   Low relax(int a,int b,int atom=0){
      // 0 = integral interval. 1 = original center, 2 = no unit
      // allowed. 3 = one common shift estimate, nearest integer.
      Low z;z.back.resize(n+1);
      ++counts.relaxed;
      z.back[n].fill(0);
      vector<array<Edge,5>> which(n);
      for(int i=n-1;i>=0;i--)for(int s=0;s<5;s++){
         int r=role(s);Cost bestv=inf;
         for(auto e:step[i].take[s]){
           if(e.m<0)continue;
           if(e.m==1){
             if(atom==2)continue;
             int val=0;
             if(atom==0){
               int lo=ceilDiv(d*digit[r]+a-128,128),hi=floorDiv(d*digit[r]+b,128);
               val=clamp(input[i]-one(s),lo,hi);
             }else if(atom==3)val=floorDiv(d*digit[r]+a,128);
             e.bill=unitCost(i,s,val);
           }
           Cost nv=e.bill+z.back[i+1][e.t];
           if(nv<bestv){bestv=nv;which[i][s]=e;}
         }
         z.back[i][s]=bestv;
      }
      z.value=z.back[0][4];
      for(int i=0,s=4;i<n;++i){auto e=which[i][s];z.w.push_back(e.m);s=e.t;}
      return z;
   }
   struct State{int s,p,B; bool operator<(const State&other)const{
     return tie(s,p,B)<tie(other.s,other.p,other.B);
   }};
   struct Link{int prev,m;};
   struct Path{Cost cost;int id;};
   void exact(int cut,const Low&lo){
      ++counts.cutleaf;
      // Resource bounds ignoring future state restrictions are one-sided safe.
      int mn=0,mx=0;
      for(int g=0;g<3;g++){
          int a=ceilDiv(d*digit[g]+cut-128,128),b=floorDiv(d*digit[g]+cut,128);
          mn=min(mn,credit(g,d,a));mx=max(mx,credit(g,d,b));
      }
      map<State,Path> frontier,next;frontier[{4,0,0}]={0,-1};
      vector<Link> chain;
      for(int i=0;i<n;i++){
         next.clear();int left=n-i-1;
         for(auto &pair:frontier){
            auto st=pair.first;auto h=pair.second;int s=st.s;
            for(auto e:step[i].take[s]){
               if(e.m<0)continue;
               Pair options[2]={{0,st.p},{0,st.p}};
               int r=role(s),k=e.m==1?choices(d,r,cut,st.p,options):1;
               for(int j=0;j<k;j++){
                 counts.offers++;
                 auto opt=options[j];int B=st.B;
                 if(e.m==1)B+=credit(r,d,opt.z);
                 if(B+mn*left>63||B+mx*left< -64||(!left&&!opt.b))continue;
                 Cost cost=h.cost+(e.m==1?unitCost(i,s,opt.z):e.bill);
                 if(cost+lo.back[i+1][e.t]>=best.cost)continue;
                 auto z=next.emplace(State{e.t,opt.b,B},Path{inf,-1}).first;
                 if(cost<z->second.cost){
                    if(z->second.id<0){z->second.id=int(chain.size());chain.push_back({-1,-1});}
                    z->second.cost=cost;
                    chain[z->second.id]={h.id,e.m};
                 }
               }
            }
         }
         counts.kept+=next.size();counts.peak=max(counts.peak,int64_t(next.size()));
         frontier.swap(next);if(frontier.empty())break;
      }
      for(auto &x:frontier){
         if(x.second.cost>=best.cost)continue;
         auto h=x.second.id;vector<int> w(n);
         for(int i=n;i;--i){assert(h>=0);w[i-1]=chain[h].m;h=chain[h].prev;}
         auto v=actual(w);assert(h==-1&&x.second.cost==v.cost&&v.cut==cut);
         counts.feasible++;incumbent(v);
      }
   }
   void search(int a,int b,int hint){
      if(a>b)return;
      auto z=relax(thresholds[a],thresholds[b]);
      if(z.value>=best.cost)return;
      auto candidate=actual(z.w);
      if(candidate.cost<best.cost)hint=candidate.cut;
      incumbent(candidate);
      if(z.value>=best.cost)return;
      if(a==b){exact(thresholds[a],z);return;}
      int mid=(a+b)/2;
      if(hint<=thresholds[mid]){search(a,mid,hint);search(mid+1,b,hint);}
      else{search(mid+1,b,hint);search(a,mid,hint);}
   }
   Sol solve(){
      incumbent(actual(relax(0,0,1).w));
      incumbent(actual(relax(0,0,2).w));
      search(0,int(thresholds.size())-1,best.cut);
      return best;
   }
};
}
