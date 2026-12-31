// The run-time state is a single rank. The direct token list is an audit
// oracle only. Finite interval lengths are evaluated with the common writer.
#include "transport.hpp"
#include <numeric>
#include <set>
using Token = uint16_t;
constexpr U N=2726;
using Rule=array<U,N>;
using Signature=vector<pair<U,int>>;
struct Partition{
  array<Token,N> code{};
  vector<Token> representative;
  vector<Token> parent;
  U size() const{return representative.size();}
};
struct Machine {
  Partition p[4];
  W capacity=1, initial=0;
  Rule tau;
  string name;
  explicit Machine(string id, const Rule &policy):tau(policy),name(id){
    array<Signature,N> profiles;
    for(int j=3;j>=0;j--){
      map<Signature,Token> codes;
      for(U x=0;x<N;x++){
        if(x==1)continue;
        if(tau[x]>U(j))for(U c=0;c<C;c++){
          U coordinate=c*4+j;
          int a=AtgE4::adjustment(coordinate,x);
          if(a)profiles[x].emplace_back(coordinate,a);
        }
        auto [z,inserted]=codes.emplace(profiles[x],codes.size());
        p[j].code[x]=z->second;
        if(inserted){
          p[j].representative.push_back(x);
          if(j<3)p[j].parent.push_back(p[j+1].code[x]);
        }
        if(j<3)require(p[j].parent.at(z->second)==p[j+1].code[x],"not a quotient");
      }
      if(id!="exact")require(p[j].size()<=(1U<<(name.at(j)-'0')),"capacity exceeded");
      capacity*=p[j].size();
      initial=initial*p[j].size()+p[j].code[0];
    }
  }
  int value(U j,U c,U x) const{return tau[x]>j?AtgE4::adjustment(4*c+j,x):0;}
  int step(W &state,U c,U symbol) const{
    W rank=p[0].code[symbol],mul=p[0].size();
    int d=0;
    for(U j=0;j<4;j++){
      U i=state%p[j].size();state/=p[j].size();
      d+=value(j,c,p[j].representative[i]);
      if(j<3){rank+=mul*p[j].parent[i];mul*=p[j+1].size();}
    }
    if(state||rank>=capacity)throw runtime_error("rank overflow");
    state=rank;
    return clamp(d,-48,48);
  }
};
int main(int argc,char**argv){
  if(argc!=3)throw runtime_error("compact root retention_dir");
  string root=argv[1],dest=argv[2];
  ifstream f(dest+"/policies");
  vector<Machine> v;
  Rule tau;tau.fill(4);
  v.emplace_back("exact",tau);
  string name;
  while(f>>name){
    for(U &n:tau)require(bool(f>>n)&&n<=4,"policy");
    v.emplace_back(name,tau);
  }
  require(v.size()==8,"policy count");
  ofstream t(dest+"/capacity.csv");
  t<<"rule,n1,n2,n3,n4,capacity,bits\n";
  for(auto &m:v){
    t<<m.name;
    for(auto& z:m.p)t<<','<<z.size();
    t<<','<<m.capacity<<','<<U(ceil(log2(double(m.capacity))))<<'\n';
  }
  U cost[512][2];
  for(U i=0;i<512;i++)for(U x=0;x<2;x++)cost[i][x]=lround(-32768*log2(probability(x?i:511-i)));
  ofstream g(dest+"/compact.csv");
  g<<"case,group,rule,frames,regular,bytes0,bytes_t,q15,shifts\n";
  for(auto &seq:catalog(root)){
    if(seq.set>1)continue;
    W bytes=0,regular=0;
    vector<W> sizes(v.size()),fees(v.size()),moves(v.size());
    frames(root,seq,[&](const vector<Raw>& obs,int i,W length){
      bytes+=length/8;
      vector<Writer> writer(v.size());
      vector<W> states;
      for(auto& m:v)states.push_back(m.initial);
      array<U,4> oracle{};
      for(auto& e:obs){
        if(e.ctx==EP){for(auto& w:writer)w.bypassBit(e.x);continue;}
        if(e.ctx==END){for(auto& w:writer)w.terminate();continue;}
        U c=e.ctx,x=e.x,token=2+2*c+x;
        ++regular;
        for(U j=0;j<v.size();j++){
          auto& m=v[j];
          int d=m.step(states[j],c,token),raw=0;
          for(U k=0;k<4;k++)raw+=m.value(k,c,oracle[k]);
          if(d!=clamp(raw,-48,48))throw runtime_error("unpacked reference");
          U row=AtgE4::odds[(48+d)*512+(e.state>>6)];
          fees[j]+=cost[row][x];
          auto& w=writer[j];
          w.regular(x,row,AtgE4::lps(w.width,row));
        }
        oracle={token,oracle[0],oracle[1],oracle[2]};
      }
      for(U j=0;j<v.size();j++){
        auto& w=writer[j];
        sizes[j]+=w.out.size();
        moves[j]+=w.shifts;
        if(!j){
          auto expected=root+"/verified/archive/d4/"+seq.name+"/captured/"+to_string(i)+".rbsp";
          ifstream ref(expected,ios::binary);
          require(bool(ref),"missing capture");
          Bytes data((istreambuf_iterator<char>(ref)),{});
          require(data==w.out,"38-bit writer differs");
        }
      }
    });
    for(U j=0;j<v.size();j++)g<<seq.name<<','<<seq.set<<','<<v[j].name<<','<<seq.frames<<','<<regular<<','
      <<bytes<<','<<sizes[j]<<','<<fees[j]<<','<<moves[j]<<'\n';
  }
}
