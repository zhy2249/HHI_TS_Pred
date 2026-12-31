#include "four.cpp"
// Fixed DQ entry/exit at every window of 4..16 positions (up to one coefficient group),
// or on the TU for sensitivity. Compare actual changes against the same anchor path.
struct Link{int start,m[4],s[4];double rate;};
extern "C" void windows(int nt,const int*L,const double*X,const int*O,const double*W,const double*D,const int*keys,const double*R,
 const int*In,const int*BM,const int*BS,const int*bank,int fixed,int restr,int width,double toll,double*out,int*M,int*S){
 (void)O; int off=0; Link tab[256][4];
 for(int u=0;u<nt;u++){
  int end=L[u];double d=D[u],J=0.,Rt=0.;long long vis=0;
  for(int j=0;j<=end;j+=width){
   int last=min(end,j+width-1),top=last/4*4;
   int entry=BS[off+last];int goal=step(BS[off+j],BM[off+j]);
   double prior[4]={inf,inf,inf,inf};prior[entry]=0;
   for(int k=top;k>=j;k-=4){
    double best[4]={inf,inf,inf,inf}; Site a[4];int orig[4];
    for(int i=0;i<4;i++){
     int id=k+3-i,l=off+min(id,end);orig[i]=id<=end?BM[l]:0;
     load(a[i],id,end,id<=end?X[l]:0,orig[i],d,W[u],R+keys[l]*16,fixed,-1,toll);
    }
    for(int start=0;start<4;start++)if(prior[start]<inf){
     for(int target=0;target<4;target++){
      if(k==j&&target!=goal)continue;
      int A=(start^target)>>1,B=(start^target)&1;
      for(int bits=0;bits<4;bits++){
       int p[]={bits>>1,bits&1,(bits>>1)^A,(bits&1)^B};int sq[4];
       int s=start;for(int i=0;i<4;i++){sq[i]=s;s=step(s,p[i]);}
       assert(s==target);
       auto r=lane(a[0],a[2],sq[0],sq[2],p[0],p[2],In[u],d,k+3<=end,restr,orig[0],orig[2],bank,vis);
       if(r.j>=inf)continue;
       auto t=lane(a[1],a[3],sq[1],sq[3],p[1],p[3],In[u],d,k+2<=end,restr,orig[1],orig[3],bank,vis);
       if(t.j>=inf)continue;
       double F=prior[start]+r.j+t.j;
       if(F<best[target]){
        best[target]=F;tab[k/4][target]={start,{r.a,t.a,r.b,t.b},{sq[0],sq[1],sq[2],sq[3]},r.r+t.r};
       }
      }
     }
    }
    copy(best,best+4,prior);
   }
   assert(prior[goal]<inf);J+=prior[goal];int state=goal;
   for(int k=j;k<=top;k+=4){
    const auto &b=tab[k/4][state];
    for(int i=0;i<4;i++)if(k+3-i<=end){int dest=off+k+3-i;S[dest]=b.s[i];M[dest]=b.m[i];}
    state=b.start;Rt+=b.rate;
   }
   assert(state==entry);
  }
  out[3*u]=J;out[3*u+1]=Rt;out[3*u+2]=vis;off+=end+1;
 }
}
