#include "schema.h"
#include <iostream>
#include <fstream>
#include <filesystem>
#include <string>
#include <stdexcept>
#include <random>
using namespace std;
using namespace tq2;
namespace fs=std::filesystem;
void check(bool x){if(!x)throw runtime_error("trace alignment");}
template<class T>vector<T>load(string file){
 ifstream f(file,ios::binary|ios::ate);auto bytes=f.tellg();if(bytes<0||size_t(bytes)%sizeof(T))throw runtime_error(file);
 vector<T> z(bytes/sizeof(T));f.seekg(0);if(bytes>0)f.read((char*)z.data(),bytes);check(bool(f));return z;
}
template<class F>void frame(string path,string h,int j,F call) {
 auto a=load<Point>(path+"/"+to_string(j)+".events");
 auto n=load<Node>(path+"/"+to_string(j)+".nodes");
 auto q=load<Shelf>(h+"/"+to_string(j)+".spectrum");
 Past p{};Region b{};unsigned v=0,t=0;
 for(unsigned i=0;i<a.size();++i){
  auto &x=a[i];while(v<n.size()&&n[v].index<=i){p.enter();b=n[v++].data;}
  int g=task(x.c);Shelf sp{};
  if(g>=3||(x.c>=1299&&x.c<1307)){check(t<q.size());sp=q[t++];}
  call(x,b,sp,p,g);
  if(g>=0)p.add(g,x.r,x.truth);
 }
 check(t==q.size());
}
#ifndef NOEXTRACT
int main(int argc,char**argv){
 if(argc!=5)return 2;
 string base=argv[1],root=argv[2],scope=argv[3],out=argv[4];fs::create_directories(out);
 ofstream files[7];for(int i=0;i<7;i++)files[i].open(out+"/"+to_string(i)+".raw",ios::binary);
 ifstream f(root+"/files.txt");string sc,k,p;int n;
 while(f>>sc>>k>>n>>p){
  if((","+scope+",").find(","+sc+",")==string::npos)continue;
  cerr<<k<<endl;
  for(int i=0;i<n;++i)
   frame(base+"/"+k,root+"/spectrum/trace/"+k,i,[&](const Point&a,const Region&b,const Shelf&sp,const Past&p,int g){
     if(g<0)return;
     auto z=describe(a,b,sp,p,g);
     files[g].write((char*)z.data(),sizeof(z));
     uint16_t tag=a.truth;files[g].write((char*)&tag,2);
   });
 }
}
#endif
