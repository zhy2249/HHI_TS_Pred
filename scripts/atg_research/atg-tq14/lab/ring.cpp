// Fully enumerate a finite four-site alphabet. Each parity sum is fixed modulo 2.
// Assign signed level coordinates along one step of the eight-point perimeter.
#include <cmath>
static double price(const double*r,int m){return m<=15?r[m]:r[15]+2*std::log2(m/15.);}
#include "four.cpp"
static const int ex[8]={2,1,0,-1,-2,-1,0,1},ey[8]={0,1,2,1,0,-1,-2,-1};
struct Best{
 double J=inf,R=0;int mask=0,phys=0,changes=0;
 void update(double x,double r,int a,int b,int c){if(x<J){J=x;R=r;mask=a;phys=b;changes=c;}}
};
inline int pop(int n){return __builtin_popcount((unsigned)n);}
inline int interp(int x,int y,int a){
 int z=(16-a)*x+a*y;return z>=0?(z+8)/16:-((-z+8)/16);
}
inline double err(double t){return t*t;}
inline double lane_cost(bool active,const double *x,const int *m,const int *s,const int *v,int lane,int index,int direction,int alpha,const int *cent){
 int j=lane,k=lane+2;
 if(!active){
  int d=interp(cent[2*j+(s[j]&1)],cent[2*j+(v[j]&1)],alpha);
  int e=interp(cent[2*k+(s[k]&1)],cent[2*k+(v[k]&1)],alpha);
  return err(abs(x[j])-d)+err(abs(x[k])-e);
 }
 double best=inf;
 // central inversion: one case per antipodal pair
 for(int h=index;h<4;h+=(index==1?2:4)){
  int to=(h+direction+8)%8;
  int p=(ex[h]<0?-1:1)*cent[2*j+(s[j]&1)];
  int q=(ey[h]<0?-1:1)*cent[2*k+(s[k]&1)];
  // the rotated levels may be zero at a position which was occupied; cached separately
  int r=(ex[to]<0?-1:1)*cent[2*j+(v[j]&1)+8+8*abs(ex[to])];
  int t=(ey[to]<0?-1:1)*cent[2*k+(v[k]&1)+8+8*abs(ey[to])];
  int u=interp(p,r,alpha),w=interp(q,t,alpha);
  best=min(best,min(err(x[j]-u)+err(x[k]-w),err(x[j]+u)+err(x[k]+w)));
 }
 (void)m;
 return best;
}
extern "C" void arc(int nt,const int*L,const double*X,const double*W,const double*D,const int*keys,const double*R,
 const int*BM,const int*BS,int trials,const int*alpha,const int*turn,int mask0,double*out) {
 int off=0;
 for(int t=0;t<nt;t++){
  int last=L[t];double d=D[t],w=W[t];
  for(int base=0;base<=last;base+=4){
   int eq[4],old[4];double x[4],rates[4][4][4]={};int top=min(last,base+3);
   int entry=BS[off+top],exit=step(BS[off+base],BM[off+base]);int oldMask=0;
   for(int j=0;j<4;j++){
    int k=base+3-j;int v=off+k;bool pad=k>last;
    old[j]=pad?0:BM[v];x[j]=pad?0:X[v];
    eq[j]=pad?1:3+(old[j]>2);
    if(old[j])oldMask|=1<<j;
    if(!pad)for(int a=0;a<eq[j];a++)for(int s=0;s<4;s++) rates[j][a][s]=price(R+16*keys[v]+1280*s,a==3?old[j]:a);
   }
   Best val[24];assert(trials<24);double ref=inf;double hold[24];fill_n(hold,trials,inf);
   int count=0,changed=0;
   for(int j=0;j<eq[0];j++)for(int k=0;k<eq[1];k++)for(int h=0;h<eq[2];h++)for(int l=0;l<eq[3];l++){
    int a[4]={j,k,h,l};int m[4],s[5]={entry};double fee=0;
    int support=0,revised=0;
    for(int u=0;u<4;u++){
     m[u]=a[u]==3?old[u]:a[u];s[u+1]=step(s[u],m[u]);fee+=rates[u][a[u]][s[u]];
     support|=(m[u]!=0)<<u;revised+=(m[u]!=old[u]);
    }
    if(s[4]!=exit||(top==last&&!m[base+3-top]))continue;
    count++;
    int y[4]={m[0],m[1],m[2],m[3]};bool on[2];int ring[2]={};int phys=support;
    for(int u=0;u<2;u++){
     on[u]=(mask0&(1<<u))&&(base+3-u<last)&&(m[u]+m[u+2]==2);
     if(!on[u])continue;
     ring[u]=2-m[u];
     int z=ring[u]+1;y[u]=abs(ex[z]);y[u+2]=abs(ey[z]);
    }
    int S[5]={entry},cent[32]={};
    double baseCost=fee;
    for(int u=0;u<4;u++){
     S[u+1]=step(S[u],y[u]);
     for(int b=0;b<2;b++){cent[2*u+b]=center(m[u],b,d);for(int r=0;r<=2;r++)cent[8+r*8+2*u+b]=center(r,b,d);}
     baseCost+=w*err(abs(x[u])-cent[2*u+(s[u]&1)]);
    }
    assert(S[4]==exit);ref=min(ref,baseCost);changed+=on[0]||on[1];
    for(int b=0;b<trials;b++){
     int f=alpha[b];double z=baseCost;
     if((on[0]||on[1])&&f){
      z=fee+w*(lane_cost(on[0],x,m,s,S,0,ring[0],turn[b],f,cent)
             +lane_cost(on[1],x,m,s,S,1,ring[1],turn[b],f,cent));
     }
     if(!revised)hold[b]=z;
     // phys marks which lanes are reinterpreted, not pixel-domain coverage
     phys=on[0]+2*on[1];
     val[b].update(z,fee,support,phys,revised);
    }
   }
   for(int b=0;b<trials;b++){
    auto &q=val[b];double*v=out+((t*trials+b)*11);
    assert(q.J<inf&&ref<inf&&hold[b]<inf);
    v[0]+=ref-q.J;v[1]+=ref-hold[b];v[2]+=q.changes>0;v[3]+=q.mask!=oldMask;v[4]+=pop(q.mask)!=pop(oldMask);
    v[5]+=q.phys!=0;v[6]+=q.R;v[7]+=max(0.,ref-q.J);v[8]+=min(0.,ref-q.J);
    v[9]+=count;v[10]+=changed;
   }
  }
  off+=last+1;
 }
}
