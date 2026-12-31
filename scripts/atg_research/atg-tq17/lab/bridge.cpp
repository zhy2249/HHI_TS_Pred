#include "loss.cpp"
// Return each (selector, DQ exit) pair, keeping full-branch prices for matched controls.

static inline int address(int j,int m,int code){
 if(code==6)return ((m&1)*(1+j%3))^(m>0?((j/4)%3+1):0);
 if(code==7)return (m&1)*((j/2)%3+1);
 if(code==8)return (m>0?1:0) ^ ((m&1)*2);
 return label(j,m,code);
}
extern "C" void bridge(int count,int n,const int*project,const double*step,const double*weight,
 const int*pool,const int*ix,const double*R,const double*last,const int*scan,
 int first,double rho,int span,int*mag,int*dec,double*score,int rule){
 for(int a=0;a<count;a++,project+=n){
  double v[16],without=0,w=weight[a],d=step[a];fill(v,v+16,huge);
  Link history[1024][16];auto rate=R+pool[a]*22*5*16;
  for(int j=n-1;j>=0;j--){
   int x=abs(project[scan[j]]);auto pay=rate+ix[j]*80;
   double up[16],zero=w*x*x;fill(up,up+16,huge);
   double co[4][5];int level[4][5];double rc[4][5];
   for(int s=0;s<4;s++){
     co[s][0]=zero+rho*pay[16*s];rc[s][0]=pay[16*s];level[s][0]=0;
     for(int k=1;k<5;k++)co[s][k]=huge;
   }
   int base=int(x/(2*d)),bins=rule==3?4:2;
   for(int m=max(1,base-span);m<=max(2,base+span+1);++m){
    int b=2*m;if(b>32767)break;
    double t0=x-atom(b,d),t1=x-atom(b-1,d);
    t0*=w*t0;t1*=w*t1;int k=1+m%bins;
    for(int s=0;s<4;s++){
     double p=fee(pay+16*s,m),val=(s&1?t1:t0)+rho*p;
     if(val<co[s][k]){co[s][k]=val;level[s][k]=m;rc[s][k]=p;}
    }
    if(j>=first){
     int r=(m&1)+4*address(j,m,rule);double p=fee(pay+64,m)+last[j],val=without+t0+rho*p;
     if(val<up[r]){up[r]=val;history[j][r]={16,m,p};}
    }
   }
   for(int s=0;s<4;s++)for(int k=0;k<=bins;k++)if(co[s][k]<huge*.5){
     int m=level[s][k],p0=next4(s,m)+4*address(j,m,rule);
     for(int u=0;u<16;u+=4){
       int r=p0^u;double val=v[s+u]+co[s][k];
       if(val<up[r]){up[r]=val;history[j][r]={s+u,m,rc[s][k]};}
     }
   }
   without+=zero;copy(up,up+16,v);
  }
  for(int t=0;t<16;t++,score+=4,mag+=n,dec+=n){
   int s=t;
   double cost=v[s],p=0;int lastpos=-1,k=0;
   for(int j=0;j<n;j++){
    int l=scan[j],q=0,b=0;
    if(s<16&&cost<huge/2){
     Link u=history[j][s];p+=u.price;
     if(u.level){int sg=project[l]<0?-1:1;q=sg*u.level;b=sg*atom(2*u.level-(u.parent&1),d);lastpos=j;k+=u.level;}
     s=u.parent;
    }
    mag[l]=q;dec[l]=b;
   }
   score[0]=cost;score[1]=p;score[2]=lastpos;score[3]=k;
  }
 }
}
