#pragma once
#include <bits/stdc++.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
using U=uint8_t;
struct Rich{U geo,sp,fr,occupied,shape,quality,split,legal,route,loc,recency,vol;};
struct Event{uint16_t c,u,r,unused;U y,role,phase,plane,lw,lh,depth,mode,skip,merge,prior,earlier,run,ones,last,word,tail,prefix,already,history,index1,seq;Rich extra;};
static_assert(sizeof(Event)==42);
struct Meta{
 int id,seq;string cfg;int frames,bits,n,ep;string file;
 bool next(istream&f){return bool(f>>id>>seq>>cfg>>frames>>bits>>n>>ep>>file);}
};
struct Input{
 int fd=-1;size_t n;const Event*a;
 explicit Input(const Meta&m):n(m.n+m.ep){
  fd=open(m.file.c_str(),O_RDONLY);assert(fd>=0);struct stat st;
  int rc=fstat(fd,&st);assert(rc==0&&size_t(st.st_size)==n*sizeof(Event));
  a=(const Event*)mmap(nullptr,n*sizeof(Event),PROT_READ,MAP_PRIVATE,fd,0);assert(a!=MAP_FAILED);
  madvise((void*)a,n*sizeof(Event),MADV_SEQUENTIAL);
 }
 const Event&operator[](int i)const{return a[i];}
 ~Input(){munmap((void*)a,n*sizeof(Event));posix_fadvise(fd,0,0,POSIX_FADV_DONTNEED);close(fd);}
};
inline double p0(const Event&e){return e.role==37?.5:(e.r+.5)/512;}
inline double err(const Event&e){return e.y-p0(e);}
inline bool rootObserved(const Event&e){return e.role<4&&e.phase==1&&e.depth==0;}
inline int type(const Event&e){return e.role>=4&&e.role<=6?0:(e.role==7||e.role==8||e.role==29)?1:e.role==31?2:-1;}
