#pragma once
#include "engine.h"
#include <cstdio>
#include <cstdlib>
namespace tq2 {
template<int M> struct Compact{
  using V=array<int16_t,M>;
  struct Ref {
    int lo,hi;
    int field,start;
    int ix(int x)const{return start+std::clamp(x,lo,hi);}
  };
  vector<uint16_t> gate;
  vector<Ref> spec[3];
  vector<V> table;
  V base{},zero{},bias{},anchor{};
  int step=0;
  void add(V&v,const V&b)const{for(int j=0;j<M;++j)v[j]+=b[j];}
  void set(int field,unsigned base,const vector<int16_t>&a){
    if(a.empty()||!is_sorted(a.begin(),a.end()))throw runtime_error("cuts invalid");
    int lo=a.front(),hi=1+a.back(),s=gate.size();
    int group=field>=2&&field<72?0:field<88?1:2;
    spec[group].push_back(Ref{lo,hi,field,s-lo});
    for(int x=lo;x<=hi;x++)gate.push_back(base+(lower_bound(a.begin(),a.end(),x)-a.begin()));
  }
  void load(const string &path,int raw=0){
    if(raw){
       Bank b;b.load(path);step=1;
       for(auto &t:b.tests)set(t.f,t.first,t.cut);
       for(auto &v:b.weights){
         V s;for(int k=0;k<M;k++)s[k]=v[k];table.push_back(s);
       }
    }else{
      ifstream f(path,ios::binary);
      auto byte=[&](){int x=f.get();if(x<0)throw runtime_error("short data");return x;};
      auto word=[&](){int l=byte();int x=l+byte()*256;return x<32768?x:x-65536;};
      if(byte()!='T'||byte()!='Q'||byte()!=2)throw runtime_error("TQ2 identity");
      step=byte();int n=word(),nt=word(),at=0;
      if(step!=4||n!=(M==32?1230:894)||nt!=(M==32?128:120))throw runtime_error("bad data");
      for(int i=0;i<nt;i++){
        int h=byte();int count=byte();vector<int16_t> cut(count);
        if(h>=128)throw runtime_error("bad field");
        for(auto &x:cut)x=word();
        set(h,at,cut);at+=count+1;
      }
      if(at!=n)throw runtime_error("row count");
      for(auto&x:bias)x=word();
      table.resize(n);for(auto&v:table)for(auto&x:v){int y=byte();x=y<128?y:y-256;}
      if(f.peek()!=EOF)throw runtime_error("trailing data");
    }
    for(int j=0;j<M;j++){
      int sum=0;for(auto &block:spec)for(auto &t:block){
        int worst=0;
        for(int v=gate[t.ix(t.lo)];v<=gate[t.ix(t.hi)];v++)worst=max(worst,abs(int(table.at(v)[j])));
        sum+=worst;
      }
      if(sum>32767)throw runtime_error("unsafe accumulator");
    }
    for(auto&t:spec[2])add(zero,table[gate[t.ix(0)]]);
  }
  void accumulate(V&out,int id,const Feature&z)const {
    for(auto&t:spec[id])add(out,table[gate[t.ix(z[t.field])]]);
  }
  bool valid=false;
  void fresh(){valid=false;}
  int score(const Feature&z,int g){
    if(!valid){
       base={};accumulate(base,0,z);
       anchor=base;add(anchor,zero);
       valid=true;
    }
    V y=g<3?anchor:base;accumulate(y,1,z);if(g>=3)accumulate(y,2,z);
    int s=0;
    for(int k=0;k<M;k++){
       int v=bias[k]+step*int(y[k]);
       int h=H[min(512,(abs(v)+2)/4)];s+=v<0?-h:h;
    }
    const int divide=M==8?8:16;
    return (s<0?-1:1)*((abs(s)+divide/2)/divide);
  }
};
}
