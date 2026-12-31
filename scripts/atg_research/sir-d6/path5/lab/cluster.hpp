#pragma once
#include "path.hpp"
#include "observation.hpp"
namespace node5 {
struct Atom5{uint8_t key[Q];uint16_t id;uint8_t n,inter;};
struct Touch{float g,h;uint16_t task,n;};
struct List{
 std::vector<Atom5>blocks;std::vector<Touch>items;
 void read(const Meta&m){
  std::ifstream f(p5::path5(m.id,"a"),std::ios::binary),g(p5::path5(m.id,"b"),std::ios::binary);
  auto get=[](auto&file,auto&v){size_t n;file.read((char*)&n,sizeof n);assert(file&&n<50000000);size_t start=v.size();v.resize(start+n);file.read((char*)&v[start],n*sizeof(v[0]));assert(file&&file.peek()==EOF);};
  get(f,blocks);get(g,items);
 }
 void write(const Meta&m){
  auto put=[](std::string path,auto&v){
   size_t n=v.size();ofstream f(path,ios::binary);f.write((char*)&n,sizeof n);f.write((char*)v.data(),n*sizeof(v[0]));f.close();assert(f);};
  put(p5::path5(m.id,"a"),blocks);put(p5::path5(m.id,"b"),items);
 }
};
inline std::string nnfile(int id){ostringstream s;s<<"path5/work/nodes/"<<setw(3)<<setfill('0')<<id<<"/node.data";return s.str();}
inline vector<Position> readnode(string path){
 ifstream f(path,ios::binary|ios::ate);assert(f);size_t n=f.tellg();assert(n&&n%sizeof(Position)==0&&n<2000000000);
 vector<Position>v(n/sizeof(Position));f.seekg(0);f.read((char*)v.data(),n);assert(f);return v;
}
inline int task5(const Event&e,const Side&s){
 if(e.role!=37)return e.role;
 if(s.line==4160||s.line==4648)return -1;
 return min(47,37+epkind(s.line));
}
}

