#include "four.cpp"
// Local sensitivity audit. Enumerate the fixed, finite support options, using exactly the original price array.
static inline int pop14(int x){return __builtin_popcount(unsigned(x));}
extern "C" void envelope(int nt,const int*L,const double*X,const double*W,const double*D,const int*key,const double*R,
 const int*BM,const int*BS,const int*In,const int*bank,double*out){
 int off=0;
 for(int t=0;t<nt;t++){
  int last=L[t];double w=W[t],h=D[t];
  for(int base=0;base<=last;base+=4){
   int ref[4],np[4],sbase=BS[off+min(last,base+3)],send=step(BS[off+base],BM[off+base]),mask0=0;
   double x[4],fees[4][4][4]={},y[4][4][2]={};
   for(int j=0;j<4;j++){
    int k=base+3-j;int idx=off+k;
    ref[j]=k<=last?BM[idx]:0;mask0|=(ref[j]>0)<<j;
    x[j]=k<=last?abs(X[idx]):0.;np[j]=k<=last?3+(ref[j]>2):1;
    if(k<=last)for(int r=0;r<np[j];r++){
     int m=r==3?ref[j]:r;
     for(int s=0;s<4;s++){
      auto p=R+16*key[idx]+1280*s;
      fees[j][r][s]=(m<=15?p[m]:p[15]+2*log2(m/15.));
      y[j][r][s&1]=center(m,s,h);
     }
    }
   }
   double lo[5][4],hi[5]={},orig=inf,near=inf,stack[5]={};
   double actual[4]={inf,inf,inf,inf},hold=inf;
   for(auto &v:lo)for(auto&r:v)r=inf;
   int count=0;
   for(int a=0;a<np[0];a++)for(int b=0;b<np[1];b++)for(int c=0;c<np[2];c++)for(int d=0;d<np[3];d++){
    int m[4],r[]={a,b,c,d},s[5]={sbase},mask=0;bool refword=true;
    for(int j=0;j<4;j++){
     m[j]=r[j]==3?ref[j]:r[j];mask|=(m[j]>0)<<j;refword&=(m[j]==ref[j]);s[j+1]=step(s[j],m[j]);
    }
    if(s[4]!=send||(base+3>=last&&!m[base+3-last]))continue;
    ++count;
    double old=0,real=0,L0[5]={},H[5]={};
    for(int j=0;j<4;j++){
     int peer=j^2;double fee=fees[j][r[j]][s[j]];
     bool ok=m[j]>0&&m[j]<=2&&m[peer]<=2&&base+3-(j&1)<=last;
     int n=int(y[j][r[j]][s[j]&1]);double diff=abs(x[j]-n);double w0=w*diff*diff;
     old+=fee+w0;
     int u=ok?key14(m[j],m[peer],s[j],s[peer],base+3-j==last,In[t],j/2):-1;
     double z=ok?adjust(bank,m[j],m[peer],s[j],s[peer],base+3-j==last,In[t],j/2,n,h):n;
     real+=fee+w*(x[j]-z)*(x[j]-z);
     for(int k=0;k<5;k++){
      int cap=ok?int(h*(k==4?abs(bank[u]):(1<<k))/64+.5):0;
      double up=diff+cap,down=max(0.,diff-cap);
      H[k]+=fee+w*up*up;L0[k]+=fee+w*down*down;
     }
    }
    int tag=mask==mask0?0:(pop14(mask)==pop14(mask0)?1:2);
    actual[tag]=min(actual[tag],real);
    if(refword){orig=old;hold=real;copy_n(H,5,hi);}
    else{
     near=min(near,old);actual[3]=min(actual[3],real);
     for(int k=0;k<5;k++){
      lo[k][tag]=min(lo[k][tag],L0[k]);lo[k][3]=min(lo[k][3],L0[k]);
      stack[k]+=L0[k]<real;
     }
    }
   }
   assert(orig<inf&&orig<=near+1e-6);
   double best=min(hold,actual[3]),noK=min(actual[0],actual[1]);
   for(int k=0;k<5;k++){
    double*v=out+((t*5+k)*18);
    double alt=lo[k][3],supp=min(lo[k][1],lo[k][2]),kc=lo[k][2];
    v[0]++;v[1]+=count-1;v[2]+=hi[k]>alt+1e-9;v[3]+=hi[k]>supp+1e-9;v[4]+=hi[k]>kc+1e-9;
    v[5]+=max(0.,orig-alt);v[6]+=max(0.,orig-supp);v[7]+=max(0.,orig-kc);
    v[8]+=max(0.,hi[k]-alt);v[9]+=max(0.,hi[k]-supp);v[10]+=max(0.,hi[k]-kc);
    v[11]+=hold-best;v[12]+=actual[0]-best;v[13]+=noK-best;
    v[14]+=orig-best;v[15]+=near-orig<1.;v[16]+=near-orig<.25;v[17]+=near-orig<.1;
    if(k==4||k==3){
     assert(max(0.,hi[k]-alt)+1e-6>=hold-best);
     assert(max(0.,hi[k]-supp)+1e-6>=actual[0]-best);
     assert(max(0.,hi[k]-kc)+1e-6>=noK-best);
    }
   }
  }
  off+=last+1;
 }
}
