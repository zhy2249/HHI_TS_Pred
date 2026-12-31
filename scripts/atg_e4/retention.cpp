// Modular bounds on all lifetime assignments, including LUT clipping/rounding.
// Scores are in 24 * 32768 units per bit. Only regular bins have a difference.
#include "paths.hpp"
#include "AtgE4.h"
#include <iostream>
#include <sstream>
#include <cassert>
using namespace e4;
using namespace std;
constexpr U N=2726;
using Z=int64_t;
using Costs=array<array<Z,4>,N>;
using Policy=array<U,N>;
static int loss[512][2];
inline int price(int row,int x,int shift){
  return loss[AtgE4::odds[(48+clamp(shift,-48,48))*512+row]][x];
}
struct Account {
  Costs lower{},upper{};
  W bins=0,regular=0;
  Z raw=0,full=0;
  array<W,5> sizes{};
  void record(int row,int x,const array<int,4>& a,const array<U,4>& token, const vector<Policy>& rules,vector<Z>& fees){
    int d=0;
    U ids[4],len=0;
    for(U j=0;j<4;j++){
      d+=a[j];
      if(a[j])ids[len++]=j;
    }
    sizes[len]++;
    raw+=loss[row][x];
    int start=price(row,x,d);
    full+=start;
    if(!len)return;
    int f[16]{},shift[16]{};
    for(U m=1;m<(1U<<len);m++){
      shift[m]=shift[m&(m-1)]+a[ids[__builtin_ctz(m)]];
      f[m]=price(row,x,d-shift[m])-start;
    }
    for(U j=0;j<len;j++){
      U k=1u<<j, b=ids[j];
      int lo[16],hi[16];
      int fact[]={1,1,2,6,24};
      for(U m=0;m<(1U<<len);m++){
        if(k&m)continue;
        lo[m]=hi[m]=f[m|k]-f[m];
        for(U v=m;v;v&=v-1){
          U sub=m^(v&-v);
          lo[m]=min(lo[m],lo[sub]);hi[m]=max(hi[m],hi[sub]);
        }
        int c=__builtin_popcount(m);
        int multiplicity=fact[c]*fact[len-1-c]*(24/fact[len]);
        lower[token[b]][b]+=multiplicity*lo[m];
        upper[token[b]][b]+=multiplicity*hi[m];
      }
    }
    for(U r=0;r<rules.size();r++){
      U mask=0;
      for(U j=0;j<len;j++)mask|=U(rules[r][token[ids[j]]]<=ids[j])<<j;
      fees[r]+=f[mask];
    }
  }
};
int main(int argc,char**argv){
  if(argc!=3&&argc!=4)throw runtime_error("retention root directory [policies]");
  string root=argv[1],out=argv[2];
  for(int p=0;p<512;p++)for(int x=0;x<2;x++)loss[p][x]=lround(-32768*log2(probability(x?p:511-p)));
  vector<string> names;
  vector<Policy> rules;
  if(argc>3){
    ifstream f(argv[3]);string s;
    while(f>>s){
      names.push_back(s);
      Policy p;
      for(auto &v:p)if(!(f>>v)||v>4)throw runtime_error("policy");
      rules.push_back(p);
    }
    if(names.empty())throw runtime_error("policies");
  }
  ofstream score(out+"/bounds.csv");
  score<<"case,group,rule,regular,raw_q15,full_q15,lo_24q15,loss_q15,hi_24q15\n";
  Account total{};
  for(auto& seq:catalog(root)){
    if(seq.set>1 || (names.empty()&&seq.set))continue;
    Account a{};
    vector<Z> fees(names.size());
    frames(root,seq,[&](const auto& obs,int,W){
      array<U,4> token{};
      for(auto& e:obs){
        ++a.bins;
        if(e.ctx>=C)continue;
        ++a.regular;
        array<int,4> x;
        for(U j=0;j<4;j++)x[j]=AtgE4::adjustment(4*e.ctx+j,token[j]);
        a.record(e.state>>6,e.x,x,token,rules,fees);
        token={2u+2u*e.ctx+e.x,token[0],token[1],token[2]};
      }
    });
    if(seq.set==0){
      total.raw+=a.raw;total.full+=a.full;
      for(U k=0;k<5;k++)total.sizes[k]+=a.sizes[k];
      for(U t=0;t<N;t++)for(U k=0;k<4;k++){
        total.lower[t][k]+=a.lower[t][k];total.upper[t][k]+=a.upper[t][k];
      }
    }
    for(U r=0;r<rules.size();r++){
      Z lo=0,hi=0;
      for(U t=0;t<N;t++)for(U j=rules[r][t];j<4;j++){
        lo+=a.lower[t][j];hi+=a.upper[t][j];
      }
      if(!(lo<=fees[r]*24&&fees[r]*24<=hi))throw runtime_error("invalid envelope");
      score<<seq.name<<','<<seq.set<<','<<names[r]<<','<<a.regular<<','<<a.raw<<','<<a.full<<','
           <<lo<<','<<fees[r]<<','<<hi<<'\n';
    }
  }
  ofstream f(out+"/weights.csv");
  f<<"token,age,lower24,upper24\n";
  for(U t=0;t<N;t++)for(U j=0;j<4;j++)f<<t<<','<<j+1<<','<<total.lower[t][j]<<','<<total.upper[t][j]<<'\n';
  cout<<"raw "<<total.raw<<" full "<<total.full<<" full_saving "<<double(total.raw-total.full)/32768
      <<" active";
  for(auto j:total.sizes)cout<<' '<<j;
  cout<<endl;
}
