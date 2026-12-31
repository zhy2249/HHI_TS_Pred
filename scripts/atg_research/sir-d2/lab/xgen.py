from base import *
s=(lab/'choose.cpp').read_text().replace('struct Cut{','int ordermax=6;\nbool mixdirect=false;\nstruct Cut{\n int nd=-1,who[20]{}; double beta[20]{};')
z=s.index('  r=best;')
s=s[:z]+r'''
  // Discrete characters of six bits, weighted by observed curvature.
  auto fwht=[](double *p){
   for(int k=1;k<64;k*=2)for(int i=0;i<64;i+=2*k)for(int j=i;j<i+k;j++){
    double v=p[j],w=p[j+k];p[j]=v+w;p[j+k]=v-w;
   }
  };
  double W[64],B[64],G[64][64];copy(h,h+64,W);copy(sum,sum+64,B);
  fwht(W);fwht(B);
  for(int i=0;i<64;i++)for(int j=0;j<64;j++)G[i][j]=W[i^j];
  int seen[64]{},used=0,chosen[20]{};double diag[20]{},rhs[20]{},U[20][64]{},val=0;
  double acc=0;
  if(!mixdirect)top=-1e100;
  for(int step=0;step<=ordermax;step++){
   int pivot=-1;double mx=-1;
   for(int a=step?1:0;a<(step?64:1);a++)if(!seen[a]){
    double val0=B[a]*B[a]/G[a][a];if(val0>mx){mx=val0;pivot=a;}
   }
   int p=pivot;assert(p>=0&&G[p][p]>0);
   seen[p]=1;chosen[step]=p;
   rhs[step]=B[p]/G[p][p];diag[step]=G[p][p];
   for(int k=0;k<64;k++)U[step][k]=G[p][k]/diag[step];
   for(int k=0;k<64;k++)if(!seen[k]){
    double w=G[k][p];B[k]-=w*rhs[step];
    for(int l=0;l<64;l++)if(!seen[l])G[k][l]-=w*U[step][l];
   }
   val+=mx;used|=p;
   if(step)acc+=(.54+.24*(__builtin_popcount(p)-1))*hits0[g][j]/cap0[g]+k0*4/cap0[g];
   double fee=acc;
   for(int i=0;i<6;i++)if(used>>i&1)fee+=price[i];
   if(val-fee*cost>top+1.e-8){
    top=val-fee*cost;Cut tmp;
    tmp.m=used;tmp.nd=step;
    for(int k=step;k>=0;k--){
     double u=rhs[k];
     for(int l=k+1;l<=step;l++)u-=U[k][chosen[l]]*tmp.beta[l];
     tmp.who[k]=squeeze(chosen[k],used);tmp.beta[k]=u;
    }
    int count=1<<__builtin_popcount(used);
    for(int a=0;a<count;a++)for(int i=0;i<=step;i++)tmp.v[a]+=__builtin_parity(a&tmp.who[i])?-tmp.beta[i]:tmp.beta[i];
    for(int a=0;a<64;a++)tmp.h[squeeze(a,used)]+=h[a];
    best=tmp;
   }
  }
''' + s[z:]
s=s.replace('double fee=3*hits0','double fee=6*hits0').replace('share,mem,i>=4','share,mem,false').replace('  r=best;','  r=best;')
s=s.replace('   out<<g','   out<<g').replace("   for(int i=0;i<n;i++)out<<' '<<r.h[i];",r"""   for(int i=0;i<n;i++)out<<' '<<r.h[i];
   out<<' '<<r.nd;
   for(int i=0;i<=r.nd;i++)out<<' '<<r.who[i]<<' '<<r.beta[i];""")
s=s.replace('double price=stoi(key.substr(1))*1e-6;',r"""mixdirect=key[0]=='Y';
  ordermax=mixdirect?9:stoi(key.substr(1));
  double price=mixdirect?stoi(key.substr(1))*1e-6:0;""")
(lab/'characters.cpp').write_text(s)

