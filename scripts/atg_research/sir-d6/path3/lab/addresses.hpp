#pragma once
#include "units.hpp"
#include "../../sir-d5/meta/family.h"
constexpr int width6[21]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0,0};
constexpr int start6[21]={0,30,56,86,112,134,156,0,0,166,188,0,0,206,214,0,0,0,0,0,0};
struct Captured {
 int fd;size_t n;const U*a;
 Captured(const Meta&m){
  string path=m.file.substr(0,m.file.size()-5)+".extra";fd=open(path.c_str(),O_RDONLY);assert(fd>=0);
  struct stat st;int rc=fstat(fd,&st);assert(!rc&&st.st_size>0);n=st.st_size;
  a=(const U*)mmap(nullptr,n,PROT_READ,MAP_PRIVATE,fd,0);assert(a!=MAP_FAILED);madvise((void*)a,n,MADV_SEQUENTIAL);
 }
 ~Captured(){munmap((void*)a,n);posix_fadvise(fd,0,0,POSIX_FADV_DONTNEED);close(fd);}
};
inline int whichGroup(int c){return c>=1362?20:st2::family[c];}
inline int head6(int g,int role){return g==1?role-1:g==10?role-10:g==13?role-13:g==6?role-20:g==14?role-24:0;}
struct Slot {
 int bias,sgn[4],raw[64];
 int value(int code,int role)const{return bias+sgn[role]*raw[code];}
};
struct Dictionary{
 Slot table[232]{};
 void get(){
  ifstream f("../sir-d5/meta/teacher.txt");int g,i,n=0;
  while(f>>g>>i){Slot t;f>>t.bias;for(int&x:t.sgn)f>>x;for(int&x:t.raw)f>>x;assert(f);
    if(width6[g]){assert(i<width6[g]);table[start6[g]+i]=t;n++;}
  }
  assert(n==232);
 }
} dic;
struct Cell6{
 int n=0,score=0,slots[30],key[30],value[30];
 void collect(int g,const U*p,const Tick&e){
  int part=head6(g,e.role);assert(part>=0&&part<4);
  for(int j=0;j<width6[g];j++)if(p[j]!=255){
   assert(p[j]<64);int id=start6[g]+j;slots[n]=id;key[n]=p[j];value[n]=dic.table[id].value(p[j],part);
   score+=value[n];n++;
  }
  assert(int(e10::oddsRow(e.base,clamp(score+194,0,384)/4))==e.host);
 }
};
