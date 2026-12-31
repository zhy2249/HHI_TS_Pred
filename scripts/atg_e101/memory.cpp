#include "CommonLib/E101/State.h"
#include <cstdio>
int main(int argc,char**argv){
  if(argc!=2)return 1;
  using namespace e101;
  auto f=fopen(argv[1],"wb");
  if(!f)return 2;
  auto n=fwrite(families.data(),1,families.size(),f);
  if(fclose(f)||n!=families.size())return 3;
  printf("%zu %zu %zu %zu %zu\n",sizeof(State),sizeof(View),sizeof(Evidence),sizeof(Region),sizeof(Memory));
}
