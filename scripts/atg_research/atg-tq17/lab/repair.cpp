// Numerical four-state shortest paths with one predecessor replacement.
// No bitstream or software-library entrypoints.
#include "loss.cpp"
struct Choice {
 double cost;
 int pred,level,tag;
 double rate;
};
static inline void setmin(Choice& C,double v,int p,int m,int t,double r){
 if(v<C.cost) C={v,p,m,t,r};
}
static inline int channel(int j,int m){return (m&1)*(1+j%3);}
extern "C" void repair(int count,int n,const int*project,const double*step,const double*weight,
 const int*pool,const int*ix,const double*R,const double*last,const int*scan,
 int first,double rho,int span,int*mag,int*dec,double*score,int*mainTag){
 // Record the best unrestricted prefix for each predecessor. Only the best side entry per color is needed.
 Choice cells[1024][4][4];int tag[1024][4];
 for(int a=0;a<count;a++,project+=n,mainTag+=4){
  double v[4]={huge,huge,huge,huge},without=0,w=weight[a],d=step[a];
  int tags[4]={0,0,0,0};
  auto pay0=R+pool[a]*22*5*16;
  for(int j=n-1;j>=0;j--){
   int x=abs(project[scan[j]]);auto pay=pay0+ix[j]*80;double zero=w*x*x;
   auto row=cells[j];
   for(int r=0;r<4;r++)for(int z=0;z<4;z++)row[r][z]={huge,4,0,0,0.};
   for(int s=0;s<4;s++)if(v[s]<huge*.5){
    int r=next4(s,0);
    setmin(row[r][tags[s]],v[s]+zero+rho*pay[16*s],s,0,tags[s],pay[16*s]);
   }
   int base=int(x/(2*d));
   for(int m=max(1,base-span);m<=max(2,base+span+1);++m){
    int b=2*m;if(b>32767)break;
    double t0=x-atom(b,d),t1=x-atom(b-1,d);
    t0*=w*t0;t1*=w*t1;int l=channel(j,m);
    for(int s=0;s<4;s++)if(v[s]<huge*.5){
     int r=next4(s,m),q=tags[s]^l;
     double p=fee(pay+16*s,m),val=v[s]+(s&1?t1:t0)+rho*p;
     setmin(row[r][q],val,s,m,q,p);
    }
    if(j>=first){
     int r=m&1;double p=fee(pay+64,m)+last[j],val=without+t0+rho*p;
     setmin(row[r][l],val,4,m,l,p);
    }
   }
   without+=zero;
   for(int s=0;s<4;s++){
    int b=0;
    for(int h=1;h<4;h++)if(row[s][h].cost<row[s][b].cost)b=h;
    tag[j][s]=tags[s]=b;v[s]=row[s][b].cost;
   }
  }
  for(int t=0;t<4;t++){
    double inc[4]={0.,huge,huge,huge};int loc[4]={-1,-1,-1,-1};
    mainTag[t]=tags[t];
    int s=t;
    for(int j=0;j<n&&s<4;j++){
     int b=tag[j][s];auto col=cells[j][s];auto& win=col[b];
     for(int h=1;h<4;h++){
      double gap=col[b^h].cost-win.cost;
      if(gap<inc[h]){inc[h]=gap;loc[h]=j;}
     }
     s=win.pred;
    }
    for(int h=0;h<4;h++){
     int delta=h^tags[t],at=loc[delta],st=t,l=-1,k=0;
     double price=0.;int off=16*a+4*h+t;
     for(int j=0;j<n;j++){
      int pos=scan[j];int q=0,g=0;
      if(st<4&&inc[delta]<huge/2){
       auto link=cells[j][st][tag[j][st]^(at==j?delta:0)];price+=link.rate;
       if(link.level){
        int sg=project[pos]<0?-1:1;q=sg*link.level;
        g=sg*atom(2*link.level-(link.pred&1),d);l=j;k+=link.level;
       }
       st=link.pred;
      }
      mag[off*n+pos]=q;dec[off*n+pos]=g;
     }
     score[off*4]=v[t]+inc[delta];score[off*4+1]=price;score[off*4+2]=l;score[off*4+3]=k;
    }
  }
 }
}
