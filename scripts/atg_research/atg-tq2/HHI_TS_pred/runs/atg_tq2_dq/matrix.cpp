#include "cost.h"
using namespace std;
using Mat=std::array<std::array<Fit,4>,4>;
Mat price(const vector<Step>&v,double fee,double slope){
    int N=v.size();Mat out;
    for(int a=0;a<4;a++){
        array<Fit,4> f{};f[a].cost=0;
        for(int j=N-1;j>=0;--j){
            array<Fit,4> b{};
            for(int s=0;s<4;s++)if(f[s].cost<HUGE_COST)
              for(int k=0;k<3;k++){
                auto&e=v[j].mode[s&1][k];int m=e.m;
                int t=tr(s,m);
                double score=f[s].cost+e.e+(m>0?fee+slope*(m-1):0.);
                if(score<b[t].cost)b[t]={score,f[s].err+e.e,f[s].nonzero+int(m>0),f[s].excess+max(0,m-1),a};
              }
            f=b;
        }
        for(int sy=0;sy<4;sy++)out[sy][a]=f[swapN(a,N)^sy];
    }
    return out;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
 Head u;Item q[1024];int part=0;
 out<<"id,frame,intra,w,h,qp,K,n,lamb,fee,slope,source";
 for(int i=0;i<16;i++)out<<",c"<<i;
 out<<"\n"<<setprecision(13);
 while(input.read((char*)&u,sizeof(u))){
  int n=u.w*u.h;if(n>1024||u.last>=n||u.last<0||!input.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
  Scale sc(u);double kappa=.57*exp2((u.q-12.)/3.)/(sc.unit*sc.unit*sc.pixel),sum=0;
  for(int j=0;j<n;j++)sum+=q[j].x*double(q[j].x)/(sc.unit*sc.unit);
  for(double m:{0.,1.,2.,4.,8.}){
    double fee=m*kappa,slope=m>0?kappa:0.;
    auto v=actions(q,n,sc,slope);auto a=price(v,fee,slope);
    out<<part<<','<<u.p<<','<<u.intra<<','<<u.w<<','<<u.h<<','<<u.q<<','<<u.nz<<','<<n<<','<<kappa<<','<<m<<','<<slope<<','<<sum;
    for(auto&t:a)for(auto&x:t)out<<','<<x.cost;
    out<<"\n";
  }
  ++part;
 }
}
