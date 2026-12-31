#pragma once
#include "intgate.hpp"
namespace d6 {
struct Record{
 uint16_t c,u,m,q;
 uint8_t task,y,kind,flags;
};
static_assert(sizeof(Record)==12);
inline string inputname(int id){return "path6/work/"+to_string(id)+".events";}
inline vector<Record> stream(const Meta&m){
 size_t n=m.n+m.ep;
 ifstream f(inputname(m.id),ios::binary);
 vector<Record>r(n);f.read((char*)r.data(),n*sizeof(Record));assert(f&&f.peek()==EOF);return r;
}
inline void report6(string name,string header,const vector<string>&v){
 string out="path6/tables/"+name+".csv";ofstream f(out,ios::binary);f<<header<<"\n";
 for(auto&l:v)f<<l;
 f.close();assert(f);
}
inline int unit(int t){return fix3::sections[t];}
inline int scale64(int q){return q==512?256:q;}
inline int pm(int x){return x==512?512:2*x+1;}
}
