// Table of absolute minimum prices for each pair of small magnitudes and a reserved unchanged class.
// All signs are priced equally. Orientations are read after both signs have been recovered.
static inline double magfee(const Job &job,int st,int m,int j,int &after){
 auto z=job.f+14*j;
 if(!m&&(job.occupied||z[9]))return inf;
 int s=(st/2^(m&1))+2*(st%2);
 after=int(z[6])%2?s/2+2*(s%2):s;
 return job.rho*(job.fee(st,m,job.rates+int(z[5])*16)+(job.kind?0:z[10+s]))+job.trust*(m!=int(z[3]));
}
static double solo(const Job&b,int s,int j,bool high){
 auto z=b.f+14*j;double x=abs(b.source(z)),D=b.h[0],best=inf;
 int k=int(x/(2*D)),old=int(z[3]);
 auto put=[&](int m){
  int t=0;double price=magfee(b,s,m,j,t);
  double diff=x-center(m?2*m-(s&1):0,D);
  best=min(best,price+b.h[1]*diff*diff);
 };
 if(!high)put(0);
 if(high){
  for(int m=max(k-3,4);m<=k+4;m++)put(m);
  if(old>3)put(old);
 }
 return best;
}
extern "C" void atoms(int N,const double*f,const double*h,const double*r,int occ,int fld,int kind,double rho,double trust,
 const double *prefix,int L,const int*shape,int sub,int exact,double* out){
 for(int i=0;i<N;i++){
  Job b{f+i*84,h+i*14,r,occ,fld,kind,rho,trust};
  const double D=b.h[0],w=b.h[1],x=b.source(b.f),y=b.source(b.f+14);
  int nc=9*sub;
  double*z=out+i*(nc*L+1);fill_n(z,nc*L+1,inf);
  for(int s=0;s<4;s++){
   double pre=prefix[i*4+s]; if(pre>=inf/2)continue;
   int tag=sub==1?0:sub==2?((s>>1)^(s&1)):s;
   int k=int(abs(y)/(2*D)),old=int(b.f[17]);
   auto second=[&](int n){
    int v=0;double p1=magfee(b,s,n,1,v)+pre;if(p1>=inf/2)return;
    double B=center(n?2*n-(s&1):0,D),err=abs(y)-B;
    double rest=p1+w*err*err;
    z[nc*L]=min(z[nc*L],rest+min(solo(b,v,0,false),solo(b,v,0,true)));
    for(int m=1;m<=3;m++){
     int a=0;double pr=p1+magfee(b,v,m,0,a);double A=center(2*m-(v&1),D);
     if(n==0||n>3){
      double e=abs(x)-A;z[nc*L]=min(z[nc*L],rest+pr-p1+w*e*e);
     }else{
      int cl=9*tag+(n-1)*3+(m-1);
      for(int l=0;l<L;l++){
       int form=shape[l*2],q=shape[l*2+1];Angle ang=twist(q);
       double u=A,t=B,loss=inf;
       if(form==1){u=ang.c*A-ang.s*B;t=ang.s*A+ang.c*B;}
       if(form==2)u+=q*B/64.;
       if(form==3)t+=q*A/64.;
       if(form==4){u=ang.c*A+ang.s*B;t=ang.s*A+ang.c*B;}
       // Form 0 is a conventional linear rotation, 1..4 are sign-conjugated.
       if(form==0){
        for(int sg:{-1,1}){
         double e=ang.c*A-ang.s*sg*B,g=ang.s*A+ang.c*sg*B;
         if(exact){e=round(e);g=round(g);}
         loss=min(loss,x*x+y*y+e*e+g*g-2*abs(x*e+y*g));
        }
       }else{
        if(exact){u=round(u);t=round(t);}
        double e=abs(x)-abs(u),g=abs(y)-abs(t);loss=e*e+g*g;
       }
       z[cl*L+l]=min(z[cl*L+l],pr+w*loss);
      }
     }
    }
   };
   for(int n=0;n<=3;n++)second(n);
   for(int n=max(k-3,4);n<=k+4;n++)second(n);
   if(old>3)second(old);
  }
 }
}
