#pragma once
#include "trace.hpp"
#include "fields.hpp"
struct Extra{
 int fd=-1;size_t n;const Side*a;
 explicit Extra(const Meta&m):n(m.n+m.ep){
  ostringstream ss;ss<<"work/bvi/"<<setw(3)<<setfill('0')<<m.id<<"/fields.bin";
  fd=open(ss.str().c_str(),O_RDONLY);assert(fd>=0);struct stat st;
  int rc=fstat(fd,&st);assert(rc==0&&size_t(st.st_size)==n*sizeof(Side));
  a=(const Side*)mmap(nullptr,n*sizeof(Side),PROT_READ,MAP_PRIVATE,fd,0);assert(a!=MAP_FAILED);
  madvise((void*)a,n*sizeof(Side),MADV_SEQUENTIAL);
 }
 const Side&operator[](int i)const{return a[i];}
 ~Extra(){munmap((void*)a,n*sizeof(Side));posix_fadvise(fd,0,0,POSIX_FADV_DONTNEED);close(fd);}
};
inline int fold(int s){
 switch(s){case 1:case 4:case 11:case 14:case 16:case 20:case 30:return 0;
 case 3:case 7:case 15:case 18:case 21:case 27:return 1;
 case 6:case 10:case 19:case 29:case 31:case 32:return 2;}
 abort();
}
inline int len(unsigned x){return x?32-__builtin_clz(x):0;}
inline int epkind(int line){
 switch(line){
 case 4648:return 0;case 4160:return 1;case 4589:return 2;case 4609:return 3;case 4621:return 4;case 4849:case 4855:return 5;
 case 4378:case 4384:case 4423:case 4429:return 6;
 case 3658:case 3669:return 7;case 3660:case 3671:return 8;
 case 1712:case 1715:return 9;case 3690:case 3702:return 10;
 default: return 11;
 }
}
