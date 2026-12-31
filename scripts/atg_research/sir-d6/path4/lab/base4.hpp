#pragma once
#include "runtime.hpp"
#include <omp.h>
inline string recfile(int i){return "path4/work/R_"+to_string(i)+".bin";}
struct Data4{
 const Meta &m;
 Input raw;
 Extra side;
 vector<uint16_t>pr;
 Data4(const Meta&v):m(v),raw(v),side(v),pr(raw.n){
  ifstream f(recfile(m.id),ios::binary);f.read((char*)pr.data(),raw.n*2);assert(f&&f.peek()==EOF);
 }
};
inline vector<Meta>files(string part){
 ifstream f("work/"+part+".txt");vector<Meta>v;Meta m;while(m.next(f))v.push_back(m);
 assert(v.size()==(part=="train"?77:part=="select"?25:35));return v;
}
inline double prob4(int r){return r==512?.5:(r+.5)/512.;}
inline void writeLines(string path,string fields,const vector<string>&lines){
 ofstream f("path4/tables/"+path+".csv");f<<fields<<"\n";for(auto&s:lines)f<<s;
 f.close();assert(f);
}
inline int phase4(const Event&e,const Side&z){
 return which(e)<0?-1:e.role==31?0:z.val[12];
}
inline int target4(const Event&e,const Side&s){
 int j=phase4(e,s);return j<0?(e.role==37?8+epkind(s.line):e.role+20):j;
}

