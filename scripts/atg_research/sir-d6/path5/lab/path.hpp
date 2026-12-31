#pragma once
#include "shared.hpp"
#include "phase4.hpp"
namespace p5 {
constexpr double ticks=16/0.6931471805599453094;
inline int signedval(int y){return 1-2*y;}
struct Entry{
 U x,y,w,h,comp,j,ybit,flags;
 uint16_t q,mag;int i;
 bool reset()const{return flags&1;}
 bool sign()const{return j>=8;}
 bool near()const{return j==9;}
 bool starts()const{return flags&2;}
 bool ends()const{return flags&4;}
 bool inter()const{return flags&8;}
};
static_assert(sizeof(Entry)==16);
inline string path5(int id,string prefix="p"){return "path5/work/"+prefix+to_string(id)+".bin";}
template<class T>inline vector<T> fetch5(const Meta&m,string pref){
 ifstream f(path5(m.id,pref),ios::binary|ios::ate);assert(f);
 size_t d=f.tellg();assert(d%sizeof(T)==0&&d/sizeof(T)<=size_t(m.n+m.ep));f.seekg(0);
 vector<T>z(d/sizeof(T));if(d)f.read((char*)z.data(),d);assert(f);return z;
}
inline void save5(string s,const void*data,size_t bytes){
 auto a=s+".tmp";ofstream f(a,ios::binary);f.write((const char*)data,bytes);f.close();assert(f);
 int fd=open(a.c_str(),O_RDONLY);assert(fd>=0&&fsync(fd)==0&&close(fd)==0);assert(!rename(a.c_str(),s.c_str()));
}
inline void store5(string name,string head,const vector<string>&rows){
 ofstream f("path5/tables/"+name+".csv");f<<head<<"\n";for(auto&r:rows)f<<r;f.close();assert(f);
}
}
