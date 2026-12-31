#include "shape.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <tuple>
using namespace std;
using namespace dq;
struct Head{int p,x,y,w,h,q,t,intra,org,pred,last,nz,lo,hi,qp,skip;};
struct Item{int q,x,z,pos;};
struct Group{int n=0;double err=0,sse=0,gain=0,den=0,basegain=0,source=0,gain2=0;};
struct Scale{
 int tr,alt,shift,scale;double unit,pixel;
 Scale(const Head&u){
   int a[2][6]={{40,45,51,57,64,72},{57,64,72,80,90,102}};
   int e=__builtin_ctz(u.w)+__builtin_ctz(u.h);alt=e&1;tr=5-e/2;shift=7-(u.q+1)/6-tr+alt;
   scale=a[alt][(u.q+1)%6];unit=ldexp(double(scale),-shift);pixel=ldexp(1.,-2*tr+alt);
 }
 int operator()(int k)const{
   const auto level=[&](int j){return shift>0?(scale*j+(1<<(shift-1)))>>shift:scale*j*(1<<(-shift));};
   int a=abs(k),v=level(a);if(a&&a<64){int b=63/a;v=((1024-b)*v+b*level(a+1))>>10;}
   return (k<0?-1:1)*min(v,32767);
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);
 if(!input||!out)return 2;
 Head u;Item q[1024];int st[1024],index[1024];Costs prefix[1024];
 int mismatch=0,total=0,blocks=0;double pixel=0;
 map<tuple<int,int,int,int,int,int>,Group> table;
 while(input.read((char*)&u,sizeof(u))){
  int n=u.w*u.h;if(n>1024||u.last>=n||u.last<0||!input.read((char*)q,n*sizeof(Item)))throw runtime_error("size");
  ++blocks;pixel+=u.lo+65536.*u.hi;
  Scale sc(u);int s=0;Costs a={0,INF,INF,INF};
  for(int j=n-1;j>=0;--j){
    st[j]=s;prefix[j]=a;int k=index[j]=rec(s,q[j].q);
    s=tr(s,q[j].q);a=advance(a,k,false);
    if(sc(k)!=q[j].z)mismatch++;
  }
  Costs b{};
  for(int j=0;j<n;++j){
    int k=index[j];int mag=abs(k);
    if(k){
     ++total;
     Width w=cell(mag,prefix[j],b);
     if(extra(mag,prefix[j],b)!=0||w.lhs<6||w.rhs<6)throw runtime_error("invariant");
     int shift=w.rhs-w.lhs;
     auto &z=table[{min(12,mag),w.lhs,w.rhs,j==0,j==u.last,u.p==0}];
     double v=sc.unit;int dir=k>0?1:-1;
     double e=(q[j].x-q[j].z)*dir/v;
     double y=q[j].x*dir/v-mag;double d=shift/24.;
     z.n++;z.err+=e;z.source+=y;z.sse+=e*e;z.gain+=(2*e*d-d*d);z.den+=d*d;
     z.basegain+=(2*y*d-d*d);z.gain2+=2*e*d;
    }
    b=advance(b,k,true);
  }
 }
 out<<"abs,lo,hi,dc,last,first,n,err,y,sse,gain,den,basegain,cross\n"<<setprecision(14);
 for(auto&[k,t]:table){
   auto [m,l,h,dc,last,first]=k;
   out<<m<<","<<l<<","<<h<<","<<dc<<","<<last<<","<<first<<","<<t.n<<","<<t.err<<","<<t.source<<","<<t.sse<<","<<t.gain<<","<<t.den<<","<<t.basegain<<","<<t.gain2<<"\n";
 }
 cout<<blocks<<" "<<total<<" "<<mismatch<<" "<<fixed<<pixel<<endl;
}
