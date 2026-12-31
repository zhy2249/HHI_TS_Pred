// Exact per-exit scalar minima for a finite trellis. The bank can assign different bases to different exits.
static inline void pass(const Col& col,double *W){
 auto&m=col.row;
 double a=min(W[0]+m[0][0],W[2]+m[2][1]);
 double b=min(W[2]+m[2][0],W[0]+m[0][1]);
 double c=min(W[1]+m[1][0],W[3]+m[3][1]);
 double d=min(W[3]+m[3][0],W[1]+m[1][1]);
 W[0]=a;W[1]=b;W[2]=c;W[3]=d;
}
extern "C" void exitcost(int N,const double*H,const double*P,const double*prices,int fld,int kind,double rho,
                 int M,const int*pairs,double*out){
 for(int n=0;n<N;n++){
  Sheet b;b.prepare(H+n*10,P+n*112,prices,fld,kind,rho);
  double V[17][4];fill_n(V[16],4,inf);V[16][b.init]=0;
  for(int j=15;j>=0;j--){copy_n(V[j+1],4,V[j]);if(j<=b.ell)pass(b.original[j],V[j]);}
  double*z=out+n*(M+1)*4;copy_n(V[0],4,z);
  for(int k=0;k<M;k++){
   int u=pairs[3*k],v=pairs[3*k+1],t=pairs[3*k+2];double* w=z+4*(k+1);
   if(u>b.ell||t==0){copy_n(V[0],4,w);continue;}
   Angle a=twist(t);double x=b.signal[u],y=b.signal[v];Col cu,cv;
   b.col(cu,u,a.c*x+a.s*y);
   if(v<=b.ell)b.col(cv,v,-a.s*x+a.c*y);
   copy_n(V[v+1],4,w);
   for(int j=min(v,b.ell);j>=0;j--)pass(j==u?cu:j==v?cv:b.original[j],w);
  }
 }
}
