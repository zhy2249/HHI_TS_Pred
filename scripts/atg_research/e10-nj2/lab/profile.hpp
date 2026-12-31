#pragma once
#include "common.hpp"
#include "legacy.h"
struct Part {
  string label;
  int type,bank;
  int legacy[4]{};
  struct Lookup{unsigned key;int16_t v[64];};
  array<vector<Lookup>,4>runs;
  int score(const Wire&w,int t,const vector<Bank>&prev,int &reads)const{
    reads=0;
    if(type==0)return w.raw;
    if(type==1)return w.ref[2];
    if(type==2){N1Event z;memcpy(&z,&w,sizeof(z));return prev.at(legacy[t]).score(z,reads);}
    int d=0;
    for(const Lookup&u:runs[t]){
      unsigned i=w.addr[u.key];if(i==255)continue;
      d+=u.v[i];++reads;
    }
    return project(w.raw,d);
  }
};
inline vector<Part> parseModel(const char*file){
 ifstream f(file);vector<Part>a;
 for(string name;f>>name;){
  Part q{};q.label=name;f>>q.type>>q.bank;
  if(q.type==2)for(int&i:q.legacy)f>>i;
  if(q.type==3){
   string fp;f>>fp;
   for(auto&u:load(filesystem::path(fp).is_absolute()?fp:(filesystem::path(file).parent_path().parent_path()/fp).string())){
    req(secondary[u.id]==q.bank,"section");
    for(int t=q.bank;t<(q.bank?4:1);t++){
     int k=u.key(t);if(!k)continue;
     Part::Lookup h;h.key=slot[u.id];
     for(int j=0;j<64;j++)h.v[j]=k*u.value(j);
     q.runs[t].push_back(h);
    }
   }
  }
  a.push_back(q);
 }
 req(f.eof()&&!a.empty(),"could not read list");return a;
}
