// Sensitivity control only. Four previous decoded levels at each surviving prefix determine TQ9's row.
// Keep the best history per (state,letter), not per full history.
#include "loss.cpp"
static int address(int j,int m){return (m&1)*(1+j%3);}
static inline int cls(int j,int pool,int cnt,int first){
 return ((pool/4*4+(j>0)+(j>3)+(j>15))*5+(cnt>0)+(cnt>1)+(cnt>3)+(cnt>7))*2+first;
}
static inline int count4(int g){return (g&3)+((g>>2)&3)+((g>>4)&3)+((g>>6)&3);}
extern "C" void adaptive(int count,int n,const int*project,const double*step,const double*weight,
 const int*pool,const int*,const double*R,const double*last,const int*scan,
 int first,double rho,int span,int*mag,int*dec,double*score){
 for(int a=0;a<count;a++,project+=n){
  double v[16],without=0,w=weight[a],d=step[a];fill(v,v+16,huge);int hist[16]={};
  Link history[1024][16];
  for(int j=n-1;j>=0;j--){
   int x=abs(project[scan[j]]);double up[16],zero=w*x*x;fill(up,up+16,huge);int back[16]={};
   int base=int(x/(2*d));double val[5][2];int l[5]={0},cnt=1;val[0][0]=val[0][1]=zero;
   for(int m=max(1,base-span);m<=max(2,base+span+1);++m){
    int b=2*m;if(b>32767)break;assert(cnt<5);
    double t0=x-atom(b,d),t1=x-atom(b-1,d);
    val[cnt][0]=w*t0*t0;val[cnt][1]=w*t1*t1;l[cnt]=m;
    if(j>=first){
     int r=(m&1)+4*address(j,m);double p=fee(R+16*cls(j,pool[a],0,1),m)+last[j];
     double u=without+val[cnt][0]+rho*p;
     if(u<up[r]){up[r]=u;history[j][r]={16,m,p};back[r]=min(m,3);}
    }
    cnt++;
   }
   for(int x0=0;x0<16;x0++)if(v[x0]<huge/2){
    int s=x0%4;
    auto rate=R+16*(80*s+cls(j,pool[a],count4(hist[x0]),0));
    for(int k=0;k<cnt;k++){
     int m=l[k];double p=fee(rate,m),u=v[x0]+val[k][s&1]+rho*p;
     int r=next4(s,m)+4*((x0>>2)^address(j,m));
     if(u<up[r]){up[r]=u;history[j][r]={x0,m,p};back[r]=((hist[x0]<<2)&255)|min(m,3);}
    }
   }
   without+=zero;copy(up,up+16,v);copy(back,back+16,hist);
  }
  for(int t=0;t<16;t++,score+=4,mag+=n,dec+=n){
   int s=t,lastpos=-1,k=0;double p=0;
   for(int j=0;j<n;j++){
    int i=scan[j],q=0,b=0;
    if(s<16&&v[t]<huge/2){
     Link u=history[j][s];p+=u.price;
     if(u.level){int sg=project[i]<0?-1:1;q=sg*u.level;b=sg*atom(2*u.level-(u.parent&1),d);lastpos=j;k+=u.level;}
     s=u.parent;
    }
    mag[i]=q;dec[i]=b;
   }
   score[0]=v[t];score[1]=p;score[2]=lastpos;score[3]=k;
  }
 }
}
