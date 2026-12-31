#pragma once
#include "contrast.hpp"
using namespace std;
struct Tick{
 uint16_t c,base,host,flux; // code, original, 567, Flux8
 uint8_t y,role,start,geom;
};
static_assert(sizeof(Tick)==12);
inline string unitfile(int id){
 return "path3/work/u_"+to_string(id)+".data";
}
struct Timeline{
 int fd;size_t n;const Tick*a;
 explicit Timeline(const Meta&m):n(m.n+m.ep){
  fd=open(unitfile(m.id).c_str(),O_RDONLY);assert(fd>=0);
  struct stat stat;int r=fstat(fd,&stat);assert(r==0&&size_t(stat.st_size)==n*sizeof(Tick));
  a=(const Tick*)mmap(nullptr,n*sizeof(Tick),PROT_READ,MAP_PRIVATE,fd,0);assert(a!=MAP_FAILED);
  madvise((void*)a,n*sizeof(Tick),MADV_SEQUENTIAL);
 }
 const Tick&operator[](int i)const{return a[i];}
 ~Timeline(){munmap((void*)a,n*sizeof(Tick));close(fd);}
};
inline int unit6(int role){
 static constexpr int unit[38]={1,1,1,1,3,3,3,6,6,6,4,4,4,5,5,5,5,2,2,2,7,7,7,7,8,8,8,8,7,9,9,9,8,9,9,8,7,0};return unit[role];
}
inline double prob(int q){return q==512?.5:(q+.5)/512.;}
inline int quantrow(int q,double delta){
 int k=clamp(int(lround(delta*16/log(2.))),-48,48);
 return table0[q][48+k];
}
inline int height(int x){return x==0?0:min(7,32-__builtin_clz(unsigned(x)));}
constexpr const char *dir6="path3/tables/";
