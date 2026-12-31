#include "synthesis.h"
#include "signal.h"
#include <iostream>
int main(int argc,char**argv){
 if(argc!=2)return 2;
 Head u;Item q[1024];int part=0;ifstream input(argv[1],ios::binary);
 while(input.read((char*)&u,sizeof(u))){
  ++part;
  int n=u.w*u.h;if(n>1024||!input.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
  if(n!=16)continue;
  Scale sc(u);
  lift::Map a;int pos[1024];a.w=u.w;a.h=u.h;a.t=int(std::round(107019*sc.unit/1024));
  for(int i=0;i<n;++i){
     int p=pos[i]=q[i].pos;a.input[p]=q[i].z;a.label[p]=q[i].q;
  }
  a.geometry(pos);lift::Plane z;a.synth(3,z);
  for(int i=1;i<n;i++)if(!a.input[i]&&abs(z[i])>=2){
    cout<<"block "<<part-1<<" poc "<<u.p<<" x "<<u.x<<" y "<<u.y<<" phase "<<a.phase[i]<<" slot "<<i<<" value "<<z[i]<<" tau "<<a.t<<" step "<<sc.unit<<endl;
    for(int j=0;j<n;j++)cout<<a.label[j]<<(j%4==3?'\n':' ');
    for(int j=0;j<n;j++)cout<<a.input[j]<<(j%4==3?'\n':' ');
    for(int j=0;j<n;j++)cout<<z[j]<<(j%4==3?'\n':' ');
    return 0;
  }
 }
 return 1;
}
