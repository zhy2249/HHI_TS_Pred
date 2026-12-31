#include <cstdint>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <array>
#include <stdexcept>
#include <iomanip>
using namespace std;
struct Head{int p,x,y,w,h,q,t,intra,org,pred,last,nz,lo,hi,qp,skip;};
struct Item{int q,x,z,pos;};
static_assert(sizeof(Head)==64&&sizeof(Item)==16);
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream in(argv[1],ios::binary);ofstream out(argv[2],ios::binary);
 if(!in||!out)return 2;
 int a[2][6]={{40,45,51,57,64,72},{57,64,72,80,90,102}};
 int correction[64]={0,63,31,21,15,12,10,9,7,7,6,5,5,4,4,4,3,3,3,3,3,3};
 for(int k=22;k<64;k++)correction[k]=k<=31?2:1;
 Head u;Item q[1024];long long count=0,blocks=0,mismatch=0;
 double sse=0,norm=0,excess=0,extreme=0;
 while(in.read((char*)&u,sizeof(u))){
   int n=u.last+1;
   if(n<1||n>u.w*u.h||n>1024||!in.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
   int w=__builtin_ctz(u.w),h=__builtin_ctz(u.h),alt=(w+h)&1;
   int trans=5-(w+h)/2;
   int inv=7-(u.q+1)/6-trans+alt;
   int sc=a[alt][(u.q+1)%6];
   auto level=[&](int j){return inv>0?(sc*j+(1<<(inv-1)))>>inv:sc*j*(1<<(-inv));};
   double step=ldexp(sc,-inv);
   int s=0,num=0,st[1024]{},kk[1024]{},plane[1024]{};
   double factor=ldexp(1.,-2*trans+alt);
   sse+=(u.lo+65536.*u.hi);blocks++;
   int unseen=n;
   for(int i=n-1;i>=0;i--){
       auto &v=q[i];
       if(v.pos>=u.w*u.h||v.pos<0)throw runtime_error("geometry");
       plane[v.pos]=v.q;st[i]=s;
       int x=abs(v.q);
       if(x){
          int k=2*x-(s&1);kk[i]=k;num++;
          int b=level(k);
          if(k<64)b=((1024-correction[k])*b+correction[k]*level(k+1))>>10;
          if(b!=abs(v.z))mismatch++;
          count++;
       }
       s=((s&1)<<1)^((s>>1)^(x&1));
       norm+=double(v.x-v.z)*(v.x-v.z)*factor;
   }
   if(num!=u.nz)throw runtime_error("nz");
   int age=1000;
   for(int i=0;i<n;i++){
       auto &v=q[i];if(!v.q)continue;
       int x=v.pos%u.w,y=v.pos/u.w;
       int plus=q[i].q<0?-1:1;
       int count0=0,count1=0,mass=0,flux=0,total=0,d0=0,d1=0;
       auto add=[&](int rx,int ry,int phase){
          if(rx<0||ry<0||rx>=u.w||ry>=u.h)return;
          int l=plane[rx+ry*u.w];if(l){
             if(phase)count1++;else count0++;
             mass+=min(5,abs(l));flux+=(l<0?-1:1)*plus;
             total+=plus*clamp(l,-4,4);
             if(phase)d1+=abs(l);else d0+=abs(l);
          }
       };
       add(x+1,y,1);add(x,y+1,1);add(x+1,y+1,1);add(x+2,y,1);add(x,y+2,1);
       add(x-1,y,0);add(x,y-1,0);add(x-1,y-1,0);add(x-2,y,0);add(x,y-2,0);
       int up=0;for(int j=i+1;j<n&&j<=i+12;j++)if(q[j].q){up=j-i;break;}
       double target=(v.x-v.z)*plus/step;
       if(abs(target)>4){extreme++;excess+=target*target;}
       double weight=step*step*factor;
       int gnum=0;for(int j=i&~15;j<min(n,(i|15)+1);j++)gnum+=q[j].q!=0;
       auto Q=[&](int j){return j<0||j>=n?0:min(abs(q[j].q),15);};
       float f[32];
       double z[32]={double(u.p),double(u.intra),double(u.q),double(w),double(h),double(i),double(n),double(u.nz),double(x),double(y),
        double(kk[i]),double(st[i]),double(Q(i+1)),double(Q(i-1)),double(count0),double(count1),double(mass),double(flux),double(total),
        double(min(d0,32)),double(min(d1,32)),double(gnum),double(min(12,age)),double(up),double(Q(i+2)),double(Q(i-2)),
        double(u.org),double(u.pred),double(v.z),step,target,weight};
       for(int j=0;j<32;j++)f[j]=float(z[j]);
       out.write((char*)f,sizeof(f));age=0;
       if(i+1<n)age=1;
       for(int j=i+1;j<n&&!q[j].q;j++)++age;
   }
   (void)unseen;
 }
 cout<<setprecision(16)<<blocks<<" "<<count<<" "<<mismatch<<" "<<sse<<" "<<norm<<" "<<extreme<<" "<<excess<<endl;
 return 0;
}
