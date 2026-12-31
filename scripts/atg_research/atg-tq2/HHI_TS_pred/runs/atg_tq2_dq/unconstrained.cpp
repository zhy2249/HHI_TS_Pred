#include "cycle.h"
using namespace std;
constexpr double HUGE_COST=1e90;
struct Fit{double cost=HUGE_COST,err=0;int nonzero=0,excess=0;int start=-1;};
struct Edge{int m;double e;};
// d = 0..2. Even positive, odd positive and zero alternatives have distinct paths.
struct Step{Edge mode[2][3];};
inline vector<Step> actions(const Item*q,int n,const Scale&sc,double slope){
  vector<Step> a(n);
  for(int j=0;j<n;++j){
    double v=abs(q[j].x),z=v/sc.unit;
    for(int s=0;s<2;++s){
      a[j].mode[s][0]={0,z*z};
      for(int p=0;p<=1;p++){
        int lo=p?1:2;
        int base=max(lo,p+2*int(floor((z+s-slope*.25-2*p)*.25)));
        auto &edge=a[j].mode[s][lo];
        double high=HUGE_COST;
        for(int k=max(lo,base-2);k<=base+4;k+=2){
          int v1=rec(s,k);if(v1>32767)continue;
          double e=(v-sc(v1))/sc.unit;
          double t=e*e+slope*(k-1);
          if(t<high){high=t;edge={k,e*e};}
        }
        if(high==HUGE_COST)throw runtime_error("large");
        // Certified lower bound for omitted magnitudes in each monotone parity series.
        for(int k:{base-4,base+6}){
          if(k<lo||rec(s,k)>32767)continue;
          double v0=(v-sc(rec(s,k)))/sc.unit;
          double lower=k<base?v0*v0:v0*v0+slope*(k-1);
          if((k<base?v0<0:v0>0)||lower+1e-9<high){
            for(int m=k;m>=lo&&rec(s,m)<=32767;m+=k<base?-2:2){
                double t1=(v-sc(rec(s,m)))/sc.unit;
                if(t1*t1+(m-1)*slope<high){high=t1*t1+(m-1)*slope;edge={m,t1*t1};}
                if((k<base?t1>=0:t1<=0)&&t1*t1>=high)break;
            }
          }
        }
      }
    }
  }
  return a;
}
inline Fit solve(const vector<Step>&v,int mode,double fee,double slope){
    // 0 original. 1 zero hold. 2 full twisted. 3 zero hold + twist.
    // 4 free start, explicit 2 bits paid separately. 5 free start, zero hold.
    int K=v.size();Fit win;
    const bool compact=mode&1,closed=mode==2||mode==3;
    for(int a=0;a<(mode<=1?1:4);a++){
       array<Fit,8> f{};f[a].cost=0;
       for(int j=K-1;j>=0;--j){
         array<Fit,8> b{};
         for(int l=0;l<(closed&&compact?8:4);l++)if(f[l].cost<HUGE_COST){
           for(int i=0;i<3;i++){
              auto &e=v[j].mode[l&1][i];
              int m=e.m;
              int t=compact&&!m?l&3:tr(l&3,m);
              if(closed&&compact)t|=((l>>2)^int(m>0))<<2;
              double u=f[l].cost+e.e+(m>0?fee+slope*(m-1):0.);
              if(u<b[t].cost)b[t]={u,f[l].err+e.e,f[l].nonzero+(m>0),f[l].excess+max(0,m-1),a};
           }
         }
         f=b;
       }
       for(int l=0;l<(closed&&compact?8:4);l++){
          if(closed&&(l&3)!=swapN(twist(a),compact?(l>>2):K))continue;
          if(f[l].cost<win.cost)win=f[l];
       }
    }
    if(win.cost>=HUGE_COST)throw runtime_error("no solution");
    return win;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
 Head u;Item q[1024];int part=0;
 out<<"id,frame,intra,w,h,qp,K,n,mode,fee,slope,D0,K0,L0,D,K1,L1,net,start\n"<<setprecision(12);
 while(input.read((char*)&u,sizeof(u))){
  int n=u.w*u.h;if(n>1024||u.last>=n||u.last<0||!input.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
  Scale sc(u);
  for(double slope:{0.,1.}){
     auto step=actions(q,n,sc,slope);
     for(double fee:{0.,1.,2.,4.}){
       if(slope==0&&fee>0)continue;if(slope==1&&fee==0)continue;
       Fit base=solve(step,0,fee,slope);
       for(int m:{1,2,3,4,5}){
         Fit a=solve(step,m,fee,slope);
         out<<part<<','<<u.p<<','<<u.intra<<','<<u.w<<','<<u.h<<','<<u.q<<','<<u.nz<<','<<n<<','<<m<<','<<fee<<','<<slope<<','<<base.err<<','<<base.nonzero<<','<<base.excess<<','<<a.err<<','<<a.nonzero<<','<<a.excess<<','<<(base.cost-a.cost)<<','<<a.start<<'\n';
       }
     }
  }
  ++part;
 }
}
