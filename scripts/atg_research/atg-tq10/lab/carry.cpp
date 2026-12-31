// Independent numeric min-sum calculation. See angles.cpp for the base geometry.
#include "angles.cpp"
static int eventBit(int scheme,int j,int position,int m){
 switch(scheme){
  case 0:return ((position&2)!=0)&&(m&1);
  case 1:return (m>>1)&1;
  case 2:return m>=2;
  case 3:return (j&2)!=0&&(m&1);
  case 4:return (m&1)&&(j==2);
  case 5:return m>=2&&j==2;
  case 6:return m>=2&&j<4;
  case 7:return m>=2&&j<6;
  case 8:return m>0&&j<4;
  default:return m&1;
 }
}
static int join(int scheme,int x,int q){return (scheme>=6&&scheme<=8)? (x&q):(x^q);}
static int initstate(int scheme){return scheme>=6&&scheme<=8;}
static void advance(const Job &b, double *V,int j,double x,int scheme){
 double W[8];fill_n(W,8,inf);
 const double *z=b.f+14*j,*r=b.rates+16*int(z[5]);int old=abs(int(z[3]));
 double D=b.h[0],w=b.h[1],t=abs(x);
 int k=int(t/(2*D));
 for(int s=0;s<4;s++)if(min(V[s],V[s+4])<inf/2){
  double best[4]={inf,inf,inf,inf};
  auto put=[&](int m){
    int flag=eventBit(scheme,j,int(z[8]),m),p=m&1;double err=t-center(m?2*m-(s&1):0,D);
    const double r0=b.fee(s,m,r);double c=w*err*err+b.rho*r0+b.trust*(m!=old);
    best[2*p+flag]=min(best[2*p+flag],c);
  };
  if(!(b.occupied||z[9]))put(0);
  for(int m=1;m<=min(3,k+4);m++)put(m);
  for(int m=max(4,k-3);m<=k+4;m++)put(m);
  if(old>3&&(old<k-3||old>k+4))put(old);
  for(int pi=0;pi<=1;pi++){
   int y=((s/2)^pi)+2*(s&1),q=(int(z[6])&1)?y/2+2*(y%2):y;
   for(int g=0;g<2;g++){
    if(best[2*pi+g]>=inf/2)continue;
    double d=best[2*pi+g]+(b.kind?0:b.rho*z[10+y]);
    for(int h=0;h<2;h++){
     // A joint rare trigger is the AND only over ranks 2..3 or 2..5.
     int h2=join(scheme,h,g);
     if((scheme==6&&j>=4)||(scheme==7&&j>=6)||(scheme==8&&j>=4))h2=h;
     W[4*h2+q]=min(W[4*h2+q],V[4*h+s]+d);
    }
   }
  }
 }
 copy_n(W,8,V);
}
extern "C" void collective(int N,const double*f,const double*h,const double*r,int occ,int fld,int kind,double rho,double trust,
 int M,const int*tv,int J,const int*schemes,double*tab,double*post){
 for(int i=0;i<N;i++){
  Job b{f+i*224,h+i*14,r,occ,fld,kind,rho,trust};
  int len=int(b.h[2]);
  for(int v=0;v<M;v++)for(int s=0;s<4;s++)post[(i*M+v)*4+s]=b.half(s,tv[v],0).v;
  for(int k=0;k<J;k++){
   int id=schemes[k];double V[8];fill_n(V,8,inf);V[4*initstate(id)+int(b.h[3])]=0;
   for(int j=len-1;j>=4;j--)advance(b,V,j,b.source(b.f+14*j),id);
   for(int v=0;v<M;v++){
    double x=b.source(b.f+28),y=b.source(b.f+42);Angle a=twist(tv[v]);double W[8];copy_n(V,8,W);
    advance(b,W,3,-a.s*x+a.c*y,id);advance(b,W,2,a.c*x+a.s*y,id);
    copy_n(W,8,tab+((i*J+k)*M+v)*8);
   }
  }
 }
}
#include "atoms.cpp"
#include "front.cpp"
#include "exits.cpp"
