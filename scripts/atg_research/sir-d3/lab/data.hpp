#pragma once
// Reading a table of labeled observations only. No bitstream operations.
#include <bits/stdc++.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
#define CM_TRAINER 1
#include "../meta/E10Probability.h"
#include "../meta/family.h"
namespace old_ { 
#include "../meta/q1_data.h"
}
namespace new_ {
#include "../meta/data.h"
}
inline uint16_t word(const unsigned char*p){uint16_t v;memcpy(&v,p,2);return v;}
inline unsigned project(int raw,int v){return e10::oddsRow(raw,clamp(v+194,0,384)>>2);}
#include "../meta/m30.h"
struct File {
 size_t size,pos=0;
 const unsigned char *start;
 explicit File(string p){
  int fd=open(p.c_str(),O_RDONLY);if(fd<0)throw runtime_error(p);
  struct stat st;int r=fstat(fd,&st);assert(!r&&st.st_size>=0);size=st.st_size;
  start=size?(const unsigned char*)mmap(nullptr,size,PROT_READ,MAP_PRIVATE,fd,0):nullptr;
  assert(start!=MAP_FAILED);close(fd);if(size)madvise((void*)start,size,MADV_SEQUENTIAL);
 }
 const unsigned char* next(size_t k){assert(k+pos<=size);pos+=k;return start+pos-k;}
 unsigned byte(){return *next(1);}
 bool end()const{return pos==size;}
 ~File(){if(size)munmap((void*)start,size);}
};
struct Table{
 int g,cap,bits,n;int col[18],score[18][4][64];bool pre[18],active[18][4];
 void init(string file,bool alt){
  ifstream f("meta/"+file);f>>g>>cap>>bits>>n;assert(f&&n<=18);
  for(int j=0;j<n;j++){
   int dir[4],step,z;f>>col[j]>>dir[0]>>dir[1]>>dir[2]>>dir[3]>>step>>z;
   assert(col[j]>=0&&col[j]<(alt?new_::W[g]:old_::W[g]));
   pre[j]=(alt?new_::kind[g][col[j]]:old_::kind[g][col[j]])==0;
   for(int b=0;b<64;b++){int q;f>>q;assert(f&&q>=0&&q<(1<<bits));
    for(int k=0;k<4;k++){score[j][k][b]=dir[k]*step*(q-z);active[j][k]=dir[k]!=0;}
   }
  }
 }
 int row(const unsigned char*x,int raw,int &reads,int *scale=nullptr)const{
  int s=0;int task=x[6],flags=x[7],mx=flags&2?cap:n;
  reads=0;assert(task<4);
  for(int j=0;j<mx;j++){
   if(!active[j][task]||(!(flags&1)&&pre[j]))continue;
   int b=x[col[j]+8];assert(b<64);s+=score[j][task][b];++reads;
  }
  if(scale)*scale=clamp(s+194,0,384)/4-48;
  return int(project(raw,s));
 }
};
constexpr int groups=20;
constexpr int first[20]={0,30,56,86,112,134,292,302,156,171,324,193,-1,342,211,229,350,244,259,274};
constexpr int width[20]={30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18};
inline bool oldGroup(int g){return g==7||g==8||g==11||g>=15;}
inline int id(int a){for(int i=0;i<groups;i++)if(first[i]==a)return i;abort();}
inline uint8_t sub(int c){return c<10?0:c<16?1:c<21?2:3;}
constexpr int qbits[20]={0,0,0,0,0,0,0,10,0,0,0,0,0,0,0,8,2,0,0,0};
