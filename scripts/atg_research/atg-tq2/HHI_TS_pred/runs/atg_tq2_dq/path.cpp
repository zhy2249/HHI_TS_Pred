#include "cycle.h"
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
 Head u;Item q[1024];Trellis algo;int part=0;
 out<<"id,frame,intra,w,h,qp,K,n,base,den,refit,mode,mult,d,r,nom,win,alter,sgn\n"<<setprecision(13);
 while(input.read((char*)&u,sizeof(u))){
   int n=u.w*u.h;if(n<16||n>1024||u.last>=n||u.last<0||!input.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
   Scale sc(u);int s=0,K=0,wrong=0;double orig=0,den=0,ac=0;
   for(int j=n-1;j>=0;--j){
     int k=rec(s,q[j].q);if(sc(k)!=q[j].z)throw runtime_error("inverse");
     double e=(q[j].x-q[j].z)/sc.unit;
     den+=e*e;
     if(k){++K;ac+=abs(q[j].q)-1;orig+=e*e;if((q[j].x<0)!=(q[j].q<0))wrong++;}
     s=tr(s,q[j].q);
   }
   if(K!=u.nz)throw runtime_error("coverage");
   for(double m:{0.,1.}){
    Trellis::Fit f[4];
    for(int i=0;i<4;i++)f[i]=algo.best(u,q,i&1,i&2,m,sc);
    for(int i=0;i<4;i++){
      int change=0;for(int j=0;j<=u.last;j++)change+=f[i].levels[j]!=f[0].levels[j];
      out<<part<<','<<u.p<<','<<u.intra<<','<<u.w<<','<<u.h<<','<<u.q<<','<<K<<','<<u.last+1<<','<<orig<<','<<den<<','<<orig+ac*m-f[0].eff<<','<<i<<','<<m<<','<<f[i].d-f[0].d<<','<<f[i].r-f[0].r<<','<<f[0].eff-f[i].eff<<','<<int(f[0].eff-f[i].eff>1e-8)<<','<<change<<','<<wrong<<'\n';
    }
   }
   ++part;
 }
 cout<<part<<" blocks\n";
}
