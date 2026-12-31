#pragma once
#include "measure18.hpp"
namespace share21 {
constexpr int W21=38;
struct list21 {
 int16_t sum;
 int16_t terms[30]{};
 inline void build(const run16::Tape&tx,int g,int role,int at){
  const U*addr=(prior16::obtain[g]?tx.data->extra:tx.data->kept).v.data()+tx.offset[at];
  int sub=prior16::task(g,role),s=0;
  for(int j=0;j<prior16::width[g];j++){
   if(addr[j]==255)continue;
   int i=tx.t.start[g]+j;const auto&u=tx.t.rows[i];
   int v=u.bias+u.m[sub]*tx.model[0][i][addr[j]];assert(abs(v)<32768);terms[j]=int16_t(v);s+=v;
  }
  sum=clamp(s,-192,192);
 }
};
inline void save21(const string&key,const string&data){
 p5::save5("path21/tables/"+key+".csv",data.data(),data.size());
}
}
