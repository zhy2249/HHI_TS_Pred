// Compiled together with the other offline kernels. Four states, two distinct parity vectors per state.
struct Col{double row[4][2];};
struct Record{double best,other;};
struct Sheet{
 double w,D,rho;
 int ell,init,kind;
 const double *fees,*p;
 Col original[16];
 double signal[16];
 void col(Col &a,int j,double x)const{
  const double *v=p+7*j;
  int q=int(v[3]);int start=int(abs(x)/(2*D));int old=abs(int(v[4]));
  for(auto &b:a.row)b[0]=b[1]=inf;
  auto put=[&](int m){
   double tail=m>15?2*log2(m/15.):0.;
   for(int low=0;low<2;low++){
    double y=center(m?2*m-low:0,D);double d=w*y*(y-2*abs(x));
    for(int s=low;s<4;s+=2){
      double b=fees[(80*s+q)*16+min(m,15)]+tail;
      if(kind==1)b=m?2+2*floor(log2(m)):0;
      if(kind==2)b=m?3+1.25*log2(m):0;
      double cost=d+rho*b;
      a.row[s][m&1]=min(a.row[s][m&1],cost);
    }
   }
  };
  if(j!=ell)put(0);
  for(int m=1;m<=3;m++)put(m);
  for(int m=max(4,start-3);m<=start+4;m++)put(m);
  if(old>3)put(old);
 }
 void prepare(const double*head,const double*entries,const double*prices,int fld,int model,double mult){
  w=head[0];D=head[1];ell=int(head[2]);init=int(head[3]);rho=mult;kind=model;
  fees=prices;p=entries;
  for(int j=0;j<16;j++){
   signal[j]=fld==3?.75*p[j*7]+.25*p[j*7+1]:p[j*7+fld];
   col(original[j],j,signal[j]);
  }
 }
 static inline Record merge(const Record&a,double x,const Record&b,double y){
  double u=a.best+x,v=b.best+y;
  return u<=v?Record{u,min(v,a.other+x)}:Record{v,min(u,b.other+y)};
 }
 Record run(const Col *c)const{
  Record r[4]={{inf,inf},{inf,inf},{inf,inf},{inf,inf}};
  r[init].best=0;
  for(int j=min(15,ell);j>=0;j--){
    const auto &p=c[j].row;
    Record z0=merge(r[0],p[0][0],r[2],p[2][1]);
    Record z1=merge(r[2],p[2][0],r[0],p[0][1]);
    Record z2=merge(r[1],p[1][0],r[3],p[3][1]);
    Record z3=merge(r[3],p[3][0],r[1],p[1][1]);
    r[0]=z0;r[1]=z1;r[2]=z2;r[3]=z3;
  }
  return merge(merge(r[0],0,r[1],0),0,merge(r[2],0,r[3],0),0);
 }
};
extern "C" void sweep(int N,const double*H,const double*P,const double*prices,int fld,int kind,double rho,
                 int M,const int*pairs,int lookup,const int*orient,double*out){
 for(int n=0;n<N;n++){
  Sheet b;b.prepare(H+n*10,P+n*112,prices,fld,kind,rho);
  Col c[16];copy_n(b.original,16,c);Record ref=b.run(c);double*z=out+n*(M+1)*2;
  z[0]=ref.best;z[1]=ref.other;
  for(int k=0;k<M;k++){
    int u=pairs[3*k],v=pairs[3*k+1],t=pairs[3*k+2];
    Record w=ref;
    if(u<=b.ell&&t!=0){
     Angle a=twist(t*(lookup?orient[n*16+u]*orient[n*16+v]:1));
     double x=b.signal[u],y=b.signal[v];
     b.col(c[u],u,a.c*x+a.s*y);
     if(v<=b.ell)b.col(c[v],v,-a.s*x+a.c*y);
     w=b.run(c);c[u]=b.original[u];c[v]=b.original[v];
    }
    z[k*2+2]=w.best;z[k*2+3]=w.other;
  }
 }
}
